from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone

from waste.models import SmartBin, WasteCategory


class Vehicle(models.Model):
    class VehicleType(models.TextChoices):
        TRUCK = 'truck', 'Compactor Truck'
        TEMPO = 'tempo', 'Mini Tempo'
        AUTO = 'auto', 'Auto Tipper'

    class Status(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        ON_ROUTE = 'on_route', 'On Route'
        MAINTENANCE = 'maintenance', 'Under Maintenance'

    vehicle_number = models.CharField(max_length=30, unique=True)
    vehicle_type = models.CharField(max_length=20, choices=VehicleType.choices, default=VehicleType.TRUCK)
    capacity_kg = models.PositiveIntegerField(default=1000)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)

    class Meta:
        ordering = ['vehicle_number']

    def __str__(self):
        return f'{self.vehicle_number} ({self.get_vehicle_type_display()})'


class CollectionRoute(models.Model):
    class Status(models.TextChoices):
        PLANNED = 'planned', 'Planned'
        IN_PROGRESS = 'in_progress', 'In Progress'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    name = models.CharField(max_length=150)
    area = models.CharField(max_length=120)
    category = models.ForeignKey(WasteCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='routes')
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name='routes')
    driver = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='driven_routes', limit_choices_to={'profile__role': 'collector'},
    )
    scheduled_date = models.DateField(default=timezone.localdate)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNED)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-scheduled_date', 'name']

    def __str__(self):
        return f'{self.name} — {self.scheduled_date}'

    def get_absolute_url(self):
        return reverse('operations:route_detail', args=[self.pk])

    @property
    def total_stops(self):
        return self.stops.count()

    @property
    def completed_stops(self):
        return self.stops.filter(status=RouteStop.Status.COLLECTED).count()

    @property
    def progress_percent(self):
        total = self.total_stops
        return int((self.completed_stops / total) * 100) if total else 0


class RouteStop(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        COLLECTED = 'collected', 'Collected'
        SKIPPED = 'skipped', 'Skipped'

    route = models.ForeignKey(CollectionRoute, on_delete=models.CASCADE, related_name='stops')
    bin = models.ForeignKey(SmartBin, on_delete=models.CASCADE, related_name='route_stops')
    sequence_order = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    collected_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['route', 'sequence_order']
        unique_together = ('route', 'bin')

    def __str__(self):
        return f'Stop {self.sequence_order}: {self.bin.bin_code} ({self.route.name})'


class PickupRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending Review'
        SCHEDULED = 'scheduled', 'Scheduled'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    class Priority(models.TextChoices):
        LOW = 'low', 'Low'
        MEDIUM = 'medium', 'Medium'
        HIGH = 'high', 'High'

    resident = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pickup_requests')
    category = models.ForeignKey(WasteCategory, on_delete=models.PROTECT, related_name='pickup_requests')
    description = models.TextField(blank=True)
    address = models.CharField(max_length=255)
    area = models.CharField(max_length=120, blank=True)
    preferred_date = models.DateField(default=timezone.localdate)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    photo = models.ImageField(upload_to='pickup_requests/', blank=True, null=True)
    route = models.ForeignKey(
        CollectionRoute, on_delete=models.SET_NULL, null=True, blank=True, related_name='pickup_requests')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Pickup #{self.pk} — {self.resident.username} ({self.get_status_display()})'

    def get_absolute_url(self):
        return reverse('operations:request_detail', args=[self.pk])


class Complaint(models.Model):
    class ComplaintType(models.TextChoices):
        MISSED_PICKUP = 'missed_pickup', 'Missed Pickup'
        ILLEGAL_DUMPING = 'illegal_dumping', 'Illegal Dumping'
        OVERFLOWING_BIN = 'overflowing_bin', 'Overflowing Bin'
        DAMAGED_BIN = 'damaged_bin', 'Damaged Bin'
        OTHER = 'other', 'Other'

    class Status(models.TextChoices):
        OPEN = 'open', 'Open'
        IN_PROGRESS = 'in_progress', 'In Progress'
        RESOLVED = 'resolved', 'Resolved'

    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='complaints')
    complaint_type = models.CharField(max_length=30, choices=ComplaintType.choices, default=ComplaintType.OTHER)
    related_bin = models.ForeignKey(
        SmartBin, on_delete=models.SET_NULL, null=True, blank=True, related_name='complaints')
    description = models.TextField()
    location = models.CharField(max_length=255, blank=True)
    photo = models.ImageField(upload_to='complaints/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.get_complaint_type_display()} — {self.reporter.username}'

    def get_absolute_url(self):
        return reverse('operations:complaint_detail', args=[self.pk])

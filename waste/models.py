from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone


class WasteCategory(models.Model):
    """A type of waste, e.g. Organic, Recyclable, Hazardous, E-Waste, General."""

    name = models.CharField(max_length=80, unique=True)
    code = models.SlugField(max_length=20, unique=True, help_text='Short code, e.g. ORG, REC, HAZ')
    description = models.TextField(blank=True)
    color_code = models.CharField(max_length=7, default='#4caf50', help_text='Hex color used for UI badges/charts')
    icon = models.CharField(max_length=40, default='trash', help_text='Simple keyword used to pick an icon')
    is_recyclable = models.BooleanField(default=False)
    is_hazardous = models.BooleanField(default=False)
    segregation_tips = models.TextField(
        blank=True, help_text='Guidance shown to residents on how to segregate this waste type')

    class Meta:
        ordering = ['name']
        verbose_name = 'Waste category'
        verbose_name_plural = 'Waste categories'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('waste:category_detail', args=[self.code])


class SmartBin(models.Model):
    """A physical smart bin fitted with a fill-level sensor."""

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        MAINTENANCE = 'maintenance', 'Under Maintenance'
        INACTIVE = 'inactive', 'Inactive'

    bin_code = models.CharField(max_length=20, unique=True)
    category = models.ForeignKey(WasteCategory, on_delete=models.PROTECT, related_name='bins')
    location_name = models.CharField(max_length=150)
    address = models.CharField(max_length=255, blank=True)
    area = models.CharField(max_length=120, help_text='Ward / zone, matches Profile.area for routing')
    latitude = models.DecimalField(max_digits=9, decimal_places=6, default=12.9716)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, default=77.5946)
    capacity_liters = models.PositiveIntegerField(default=240)
    current_fill_level = models.PositiveSmallIntegerField(
        default=0, validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text='Current fill percentage reported by the sensor (0-100)')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    installed_date = models.DateField(default=timezone.now)
    last_collected_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-current_fill_level', 'bin_code']
        indexes = [models.Index(fields=['area']), models.Index(fields=['status'])]

    def __str__(self):
        return f'{self.bin_code} — {self.location_name}'

    def get_absolute_url(self):
        return reverse('waste:bin_detail', args=[self.pk])

    @property
    def fill_status_label(self):
        if self.current_fill_level >= 80:
            return 'Urgent'
        if self.current_fill_level >= 50:
            return 'Moderate'
        return 'Low'

    @property
    def days_since_collection(self):
        if not self.last_collected_at:
            return None
        return (timezone.now() - self.last_collected_at).days


class BinFillReading(models.Model):
    """Historical sensor reading for a smart bin (simulated IoT data)."""

    bin = models.ForeignKey(SmartBin, on_delete=models.CASCADE, related_name='readings')
    fill_level = models.PositiveSmallIntegerField(validators=[MinValueValidator(0), MaxValueValidator(100)])
    recorded_at = models.DateTimeField(default=timezone.now)
    battery_level = models.PositiveSmallIntegerField(
        default=100, validators=[MinValueValidator(0), MaxValueValidator(100)])

    class Meta:
        ordering = ['-recorded_at']

    def __str__(self):
        return f'{self.bin.bin_code}: {self.fill_level}% @ {self.recorded_at:%Y-%m-%d %H:%M}'


class RecyclingCenter(models.Model):
    """A community recycling / drop-off center."""

    name = models.CharField(max_length=150)
    address = models.CharField(max_length=255)
    area = models.CharField(max_length=120, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, default=12.9716)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, default=77.5946)
    accepted_categories = models.ManyToManyField(WasteCategory, related_name='recycling_centers', blank=True)
    contact_phone = models.CharField(max_length=20, blank=True)
    operating_hours = models.CharField(max_length=120, default='Mon-Sat 9:00 AM - 6:00 PM')
    is_active = models.BooleanField(default=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('waste:recycling_detail', args=[self.pk])

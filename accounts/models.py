from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Profile(models.Model):
    """Extends the built-in User with SWMS-specific fields and a role."""

    class Role(models.TextChoices):
        RESIDENT = 'resident', 'Resident'
        COLLECTOR = 'collector', 'Collector / Driver'
        ADMIN = 'admin', 'City Administrator'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.RESIDENT)
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True, default='Bengaluru')
    pincode = models.CharField(max_length=10, blank=True)
    area = models.CharField(max_length=120, blank=True, help_text='Ward / zone name used for route assignment')
    profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)
    points_balance = models.PositiveIntegerField(default=0)
    is_verified = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} ({self.get_role_display()})'

    def get_absolute_url(self):
        return reverse('accounts:profile')

    @property
    def is_resident(self):
        return self.role == self.Role.RESIDENT

    @property
    def is_collector(self):
        return self.role == self.Role.COLLECTOR

    @property
    def is_city_admin(self):
        return self.role == self.Role.ADMIN or self.user.is_staff

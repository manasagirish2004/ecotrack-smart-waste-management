from django.conf import settings
from django.db import models
from django.urls import reverse


class RewardTransaction(models.Model):
    class Type(models.TextChoices):
        EARNED = 'earned', 'Earned'
        REDEEMED = 'redeemed', 'Redeemed'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reward_transactions')
    points = models.IntegerField(help_text='Positive for earned, positive value also for redeemed (deducted)')
    transaction_type = models.CharField(max_length=10, choices=Type.choices, default=Type.EARNED)
    reason = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        sign = '+' if self.transaction_type == self.Type.EARNED else '-'
        return f'{self.user.username}: {sign}{self.points} ({self.reason})'


class RewardItem(models.Model):
    """Catalog item residents can redeem their points for."""
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    points_required = models.PositiveIntegerField()
    stock = models.PositiveIntegerField(default=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['points_required']

    def __str__(self):
        return f'{self.name} ({self.points_required} pts)'


class Redemption(models.Model):
    class Status(models.TextChoices):
        REQUESTED = 'requested', 'Requested'
        FULFILLED = 'fulfilled', 'Fulfilled'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='redemptions')
    item = models.ForeignKey(RewardItem, on_delete=models.CASCADE, related_name='redemptions')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)
    redeemed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-redeemed_at']

    def __str__(self):
        return f'{self.user.username} redeemed {self.item.name}'


class Notification(models.Model):
    class Type(models.TextChoices):
        SYSTEM = 'system', 'System'
        PICKUP = 'pickup', 'Pickup'
        ROUTE = 'route', 'Route'
        COMPLAINT = 'complaint', 'Complaint'
        REWARD = 'reward', 'Reward'

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=150)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=Type.choices, default=Type.SYSTEM)
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} -> {self.user.username}'

    def get_absolute_url(self):
        return reverse('engagement:notifications')

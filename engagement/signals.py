from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import RewardTransaction


@receiver(post_save, sender=RewardTransaction)
def update_points_balance(sender, instance, created, **kwargs):
    if not created:
        return
    profile = instance.user.profile
    if instance.transaction_type == RewardTransaction.Type.EARNED:
        profile.points_balance += instance.points
    else:
        profile.points_balance = max(profile.points_balance - instance.points, 0)
    profile.save(update_fields=['points_balance'])

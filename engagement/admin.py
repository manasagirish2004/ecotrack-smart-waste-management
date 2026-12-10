from django.contrib import admin

from .models import Notification, Redemption, RewardItem, RewardTransaction


@admin.register(RewardTransaction)
class RewardTransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'transaction_type', 'points', 'reason', 'created_at')
    list_filter = ('transaction_type',)
    search_fields = ('user__username', 'reason')
    autocomplete_fields = ('user',)


@admin.register(RewardItem)
class RewardItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'points_required', 'stock', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(Redemption)
class RedemptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'item', 'status', 'redeemed_at')
    list_filter = ('status',)
    autocomplete_fields = ('user', 'item')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read')
    search_fields = ('title', 'message', 'user__username')
    autocomplete_fields = ('user',)

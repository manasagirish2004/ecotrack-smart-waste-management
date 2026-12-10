from django.contrib import admin
from django.utils import timezone

from .models import Complaint, CollectionRoute, PickupRequest, RouteStop, Vehicle


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('vehicle_number', 'vehicle_type', 'capacity_kg', 'status')
    list_filter = ('vehicle_type', 'status')
    search_fields = ('vehicle_number',)


class RouteStopInline(admin.TabularInline):
    model = RouteStop
    extra = 0
    autocomplete_fields = ('bin',)


@admin.register(CollectionRoute)
class CollectionRouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'area', 'category', 'vehicle', 'driver', 'scheduled_date', 'status', 'progress_percent')
    list_filter = ('status', 'area', 'category')
    search_fields = ('name', 'area')
    inlines = (RouteStopInline,)
    date_hierarchy = 'scheduled_date'
    autocomplete_fields = ('vehicle', 'driver', 'category')


@admin.register(RouteStop)
class RouteStopAdmin(admin.ModelAdmin):
    list_display = ('route', 'bin', 'sequence_order', 'status', 'collected_at')
    list_filter = ('status',)
    autocomplete_fields = ('bin', 'route')


@admin.register(PickupRequest)
class PickupRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'resident', 'category', 'area', 'priority', 'status', 'preferred_date', 'created_at')
    list_filter = ('status', 'priority', 'category', 'area')
    search_fields = ('resident__username', 'address', 'area')
    autocomplete_fields = ('resident', 'category', 'route')
    actions = ['mark_completed', 'mark_scheduled']

    @admin.action(description='Mark selected requests as completed')
    def mark_completed(self, request, queryset):
        updated = queryset.update(status=PickupRequest.Status.COMPLETED)
        self.message_user(request, f'{updated} request(s) marked completed.')

    @admin.action(description='Mark selected requests as scheduled')
    def mark_scheduled(self, request, queryset):
        updated = queryset.update(status=PickupRequest.Status.SCHEDULED)
        self.message_user(request, f'{updated} request(s) marked scheduled.')


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'reporter', 'complaint_type', 'status', 'created_at', 'resolved_at')
    list_filter = ('status', 'complaint_type')
    search_fields = ('reporter__username', 'description', 'location')
    autocomplete_fields = ('reporter', 'related_bin')
    actions = ['mark_resolved']

    @admin.action(description='Mark selected complaints as resolved')
    def mark_resolved(self, request, queryset):
        updated = queryset.update(status=Complaint.Status.RESOLVED, resolved_at=timezone.now())
        self.message_user(request, f'{updated} complaint(s) resolved.')

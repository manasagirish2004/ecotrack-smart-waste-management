from django.contrib.auth.models import User
from rest_framework import serializers

from engagement.models import Notification, RewardItem, RewardTransaction
from operations.models import Complaint, CollectionRoute, PickupRequest, RouteStop, Vehicle
from waste.models import BinFillReading, RecyclingCenter, SmartBin, WasteCategory


class UserBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name')


class WasteCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = WasteCategory
        fields = ('id', 'name', 'code', 'description', 'color_code', 'icon',
                   'is_recyclable', 'is_hazardous', 'segregation_tips')


class BinFillReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = BinFillReading
        fields = ('id', 'bin', 'fill_level', 'battery_level', 'recorded_at')
        read_only_fields = ('recorded_at',)


class SmartBinSerializer(serializers.ModelSerializer):
    category = WasteCategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=WasteCategory.objects.all(), source='category', write_only=True)
    fill_status_label = serializers.ReadOnlyField()

    class Meta:
        model = SmartBin
        fields = ('id', 'bin_code', 'category', 'category_id', 'location_name', 'address', 'area',
                   'latitude', 'longitude', 'capacity_liters', 'current_fill_level', 'fill_status_label',
                   'status', 'installed_date', 'last_collected_at')


class RecyclingCenterSerializer(serializers.ModelSerializer):
    accepted_categories = WasteCategorySerializer(many=True, read_only=True)

    class Meta:
        model = RecyclingCenter
        fields = ('id', 'name', 'address', 'area', 'latitude', 'longitude', 'accepted_categories',
                   'contact_phone', 'operating_hours', 'is_active', 'description')


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = ('id', 'vehicle_number', 'vehicle_type', 'capacity_kg', 'status')


class RouteStopSerializer(serializers.ModelSerializer):
    bin = SmartBinSerializer(read_only=True)

    class Meta:
        model = RouteStop
        fields = ('id', 'route', 'bin', 'sequence_order', 'status', 'collected_at')


class CollectionRouteSerializer(serializers.ModelSerializer):
    driver = UserBriefSerializer(read_only=True)
    vehicle = VehicleSerializer(read_only=True)
    stops = RouteStopSerializer(many=True, read_only=True)
    progress_percent = serializers.ReadOnlyField()

    class Meta:
        model = CollectionRoute
        fields = ('id', 'name', 'area', 'category', 'vehicle', 'driver', 'scheduled_date',
                   'status', 'notes', 'progress_percent', 'stops', 'created_at')


class PickupRequestSerializer(serializers.ModelSerializer):
    resident = UserBriefSerializer(read_only=True)
    category = WasteCategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=WasteCategory.objects.all(), source='category', write_only=True)

    class Meta:
        model = PickupRequest
        fields = ('id', 'resident', 'category', 'category_id', 'description', 'address', 'area',
                   'preferred_date', 'priority', 'status', 'photo', 'route', 'created_at', 'updated_at')
        read_only_fields = ('priority', 'status', 'route')

    def create(self, validated_data):
        validated_data['resident'] = self.context['request'].user
        return super().create(validated_data)


class ComplaintSerializer(serializers.ModelSerializer):
    reporter = UserBriefSerializer(read_only=True)

    class Meta:
        model = Complaint
        fields = ('id', 'reporter', 'complaint_type', 'related_bin', 'description', 'location',
                   'photo', 'status', 'created_at', 'resolved_at')
        read_only_fields = ('status', 'resolved_at')

    def create(self, validated_data):
        validated_data['reporter'] = self.context['request'].user
        return super().create(validated_data)


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'title', 'message', 'notification_type', 'link', 'is_read', 'created_at')
        read_only_fields = ('title', 'message', 'notification_type', 'link', 'created_at')


class RewardItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = RewardItem
        fields = ('id', 'name', 'description', 'points_required', 'stock', 'is_active')


class RewardTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RewardTransaction
        fields = ('id', 'points', 'transaction_type', 'reason', 'created_at')
        read_only_fields = fields

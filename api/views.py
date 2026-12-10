from django.utils import timezone
from rest_framework import filters, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.intelligence import bins_needing_attention, compute_pickup_priority
from engagement.models import Notification, RewardItem, RewardTransaction
from operations.models import Complaint, CollectionRoute, PickupRequest, Vehicle
from waste.models import RecyclingCenter, SmartBin, WasteCategory
from .permissions import IsOwnerOrAdmin, ReadOnlyOrAdmin
from .serializers import (
    CollectionRouteSerializer, ComplaintSerializer, NotificationSerializer, PickupRequestSerializer,
    RecyclingCenterSerializer, RewardItemSerializer, RewardTransactionSerializer, SmartBinSerializer,
    VehicleSerializer, WasteCategorySerializer,
)


class WasteCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = WasteCategory.objects.all()
    serializer_class = WasteCategorySerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'code']


class SmartBinViewSet(viewsets.ModelViewSet):
    queryset = SmartBin.objects.select_related('category').all()
    serializer_class = SmartBinSerializer
    permission_classes = [ReadOnlyOrAdmin]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['bin_code', 'location_name', 'area']
    ordering_fields = ['current_fill_level', 'installed_date']

    def get_queryset(self):
        qs = super().get_queryset()
        area = self.request.query_params.get('area')
        status_param = self.request.query_params.get('status')
        category = self.request.query_params.get('category')
        if area:
            qs = qs.filter(area=area)
        if status_param:
            qs = qs.filter(status=status_param)
        if category:
            qs = qs.filter(category__code=category)
        return qs

    @action(detail=False, methods=['get'])
    def needing_attention(self, request):
        urgent = bins_needing_attention(self.get_queryset())
        serializer = self.get_serializer(urgent, many=True)
        return Response(serializer.data)


class RecyclingCenterViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RecyclingCenter.objects.filter(is_active=True).prefetch_related('accepted_categories')
    serializer_class = RecyclingCenterSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'area']


class VehicleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer
    permission_classes = [permissions.IsAuthenticated]


class CollectionRouteViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CollectionRouteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = CollectionRoute.objects.select_related('vehicle', 'driver', 'category').prefetch_related('stops')
        if user.profile.is_city_admin:
            return qs
        if user.profile.is_collector:
            return qs.filter(driver=user)
        return qs.none()


class PickupRequestViewSet(viewsets.ModelViewSet):
    serializer_class = PickupRequestSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        qs = PickupRequest.objects.select_related('resident', 'category')
        if user.profile.is_city_admin:
            return qs
        return qs.filter(resident=user)

    def perform_create(self, serializer):
        pickup = serializer.save(resident=self.request.user)
        pickup.priority = compute_pickup_priority(pickup.category, pickup.preferred_date, timezone.localdate())
        pickup.save(update_fields=['priority'])


class ComplaintViewSet(viewsets.ModelViewSet):
    serializer_class = ComplaintSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        qs = Complaint.objects.select_related('reporter', 'related_bin')
        if user.profile.is_city_admin:
            return qs
        return qs.filter(reporter=user)


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_read(self, request, pk=None):
        notification = self.get_object()
        notification.is_read = True
        notification.save(update_fields=['is_read'])
        return Response(self.get_serializer(notification).data)


class RewardItemViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = RewardItem.objects.filter(is_active=True)
    serializer_class = RewardItemSerializer
    permission_classes = [permissions.IsAuthenticated]


class RewardTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = RewardTransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return RewardTransaction.objects.filter(user=self.request.user)

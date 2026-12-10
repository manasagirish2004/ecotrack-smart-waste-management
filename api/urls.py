from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register('categories', views.WasteCategoryViewSet, basename='category')
router.register('bins', views.SmartBinViewSet, basename='bin')
router.register('recycling-centers', views.RecyclingCenterViewSet, basename='recycling-center')
router.register('vehicles', views.VehicleViewSet, basename='vehicle')
router.register('routes', views.CollectionRouteViewSet, basename='route')
router.register('pickup-requests', views.PickupRequestViewSet, basename='pickup-request')
router.register('complaints', views.ComplaintViewSet, basename='complaint')
router.register('notifications', views.NotificationViewSet, basename='notification')
router.register('reward-items', views.RewardItemViewSet, basename='reward-item')
router.register('reward-transactions', views.RewardTransactionViewSet, basename='reward-transaction')

app_name = 'api'

urlpatterns = [
    path('', include(router.urls)),
    path('auth/', include('rest_framework.urls')),
]

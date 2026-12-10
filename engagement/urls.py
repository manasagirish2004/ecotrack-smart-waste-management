from django.urls import path

from . import views

app_name = 'engagement'

urlpatterns = [
    path('notifications/', views.notification_list, name='notifications'),
    path('notifications/<int:pk>/read/', views.notification_mark_read, name='notification_read'),
    path('notifications/read-all/', views.notification_mark_all_read, name='notification_read_all'),

    path('rewards/', views.rewards_dashboard, name='rewards'),
    path('rewards/redeem/<int:pk>/', views.redeem_item, name='redeem_item'),
]

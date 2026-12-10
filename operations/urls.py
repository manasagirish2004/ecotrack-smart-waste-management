from django.urls import path

from . import views

app_name = 'operations'

urlpatterns = [
    path('requests/', views.request_list, name='request_list'),
    path('requests/new/', views.request_create, name='request_create'),
    path('requests/<int:pk>/', views.request_detail, name='request_detail'),
    path('requests/<int:pk>/cancel/', views.request_cancel, name='request_cancel'),

    path('routes/', views.route_list, name='route_list'),
    path('routes/<int:pk>/', views.route_detail, name='route_detail'),
    path('routes/<int:pk>/optimize/', views.route_optimize, name='route_optimize'),
    path('routes/stop/<int:stop_id>/collect/', views.stop_mark_collected, name='stop_collect'),

    path('complaints/', views.complaint_list, name='complaint_list'),
    path('complaints/new/', views.complaint_create, name='complaint_create'),
    path('complaints/<int:pk>/', views.complaint_detail, name='complaint_detail'),
]

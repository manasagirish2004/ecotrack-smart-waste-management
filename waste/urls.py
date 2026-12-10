from django.urls import path

from . import views

app_name = 'waste'

urlpatterns = [
    path('', views.bin_list, name='bin_list'),
    path('<int:pk>/', views.bin_detail, name='bin_detail'),
    path('categories/', views.category_list, name='category_list'),
    path('categories/<slug:code>/', views.category_detail, name='category_detail'),
    path('recycling/', views.recycling_list, name='recycling_list'),
    path('recycling/<int:pk>/', views.recycling_detail, name='recycling_detail'),
]

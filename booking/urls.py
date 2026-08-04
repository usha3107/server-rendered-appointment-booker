from django.urls import path
from . import views

urlpatterns = [
    path('appointments/', views.appointment_list, name='appointment_list'),
    path('appointments/new', views.appointment_create, name='appointment_new'),
    path('appointments/create', views.appointment_create, name='appointment_create'),
    path('appointments/<int:pk>/edit', views.appointment_update, name='appointment_edit'),
    path('appointments/<int:pk>/update', views.appointment_update, name='appointment_update'),
    path('appointments/<int:pk>/cancel', views.appointment_cancel, name='appointment_cancel'),
    path('appointments/protected/', views.protected_view, name='protected_view'),
    path('accounts/login/', views.user_login, name='login'),
    path('accounts/logout/', views.user_logout, name='logout'),
]

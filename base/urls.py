from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('', views.main),

    path('set-power/', views.set_power),
    path('set-speed/', views.set_speed),
    path('set-mode/', views.set_mode),
    path('set-timer/', views.set_timer),

    path('get-state/', views.get_state),
    path('update-status/', views.update_status),

    path('emergency-stop/', views.emergency_stop),
]
from django.http import JsonResponse
from django.shortcuts import render
from .models import DeviceState
from django.utils import timezone
import threading
import time
from datetime import timedelta

# ========================
# HELPER FUNCTION
# ========================

def get_device():
    device, created = DeviceState.objects.get_or_create(id=1)
    return device


# ========================
# RENDER UI
# ========================

def main(request):
    return render(request, 'main.html')


# ========================
# CONTROL ENDPOINTS
# ========================

def set_power(request):
    device = get_device()
    state = request.GET.get("state") == "true"

    device.power = state

    if not state:
        device.timer = 0
        device.timer_end = None

    device.save()

    return JsonResponse({"status": "ok"})


def set_speed(request):
    device = get_device()

    # Only allow in manual mode and when ON
    if device.mode == "manual" and device.power:
        device.speed = int(request.GET.get("speed", 0))
        device.save()

    return JsonResponse({"status": "ok"})


def set_mode(request):
    device = get_device()
    mode = request.GET.get("mode")

    device.mode = mode

    # Apply predefined speeds
    if device.power:
        if mode == "gentle":
            device.speed = 80
        elif mode == "sleep":
            device.speed = 50

    device.save()
    return JsonResponse({"status": "ok"})


def set_timer(request):
    device = get_device()
    minutes = int(request.GET.get("time", 0))

    device.timer = minutes

    if minutes > 0:
        device.timer_end = timezone.now() + timedelta(minutes=minutes)
    else:
        device.timer_end = None

    device.save()

    return JsonResponse({"status": "ok"})


# ========================
# SAFETY
# ========================

def emergency_stop(request):
    device = get_device()
    device.power = False
    device.speed = 0
    device.timer = 0
    device.save()

    return JsonResponse({"status": "stopped"})


# ========================
# ESP COMMUNICATION
# ========================

def update_status(request):
    device = get_device()
    device.last_seen = timezone.now()
    device.save()

    return JsonResponse({"status": "ok"})


def get_state(request):
    device = get_device()

    remaining = 0

    if device.timer_end:
        remaining = (device.timer_end - timezone.now()).total_seconds()

        if remaining <= 0:
            device.power = False
            device.speed = 0
            device.timer = 0
            device.timer_end = None
            device.save()
            remaining = 0

    online = (timezone.now() - device.last_seen).total_seconds() < 5

    return JsonResponse({
        "power": device.power,
        "speed": device.speed if device.power else 0,
        "mode": device.mode,
        "timer": device.timer,
        "remaining": int(remaining),
        "connected": online
    })
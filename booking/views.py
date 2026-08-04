from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.conf import settings
from .models import Appointment
from .forms import AppointmentForm


def appointment_list(request):
    appointments = Appointment.objects.all().order_by('-datetime')
    return render(request, 'booking/appointment_list.html', {'appointments': appointments})


def appointment_create(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your appointment was scheduled successfully!')
            return redirect('/appointments/')
    else:
        form = AppointmentForm()

    return render(request, 'booking/appointment_form.html', {'form': form, 'is_update': False})


def appointment_cancel(request, pk):
    if request.method == 'POST':
        appointment = get_object_or_404(Appointment, pk=pk)
        appointment.status = 'Cancelled'
        appointment.save()
        messages.info(request, f'Appointment "{appointment.subject}" has been cancelled.')
        return redirect('/appointments/')
    return redirect('/appointments/')


def appointment_update(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            new_datetime = form.cleaned_data['datetime']
            one_hour = timedelta(hours=1)

            has_conflict = Appointment.objects.exclude(pk=pk).filter(
                datetime__gte=new_datetime - one_hour,
                datetime__lte=new_datetime + one_hour
            ).exists()

            if has_conflict:
                messages.warning(request, 'Warning: The selected time is within 1 hour of another scheduled appointment!')
                return render(
                    request,
                    'booking/appointment_form.html',
                    {'form': form, 'appointment': appointment, 'is_update': True},
                    status=200
                )

            form.save()
            messages.success(request, 'Your appointment was rescheduled successfully!')
            return redirect('/appointments/')
    else:
        form = AppointmentForm(instance=appointment)

    return render(
        request,
        'booking/appointment_form.html',
        {'form': form, 'appointment': appointment, 'is_update': True}
    )


def protected_view(request):
    if not request.user.is_authenticated:
        messages.error(request, 'You must be logged in to access this page.')
        login_url = getattr(settings, 'LOGIN_URL', '/accounts/login/')
        return redirect(f"{login_url}?next={request.path}")

    return render(request, 'booking/protected.html')


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next', '/appointments/')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()

    return render(request, 'booking/login.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('/appointments/')


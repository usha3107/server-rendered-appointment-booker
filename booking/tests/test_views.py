from datetime import timedelta
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.contrib.messages import constants as messages
from django.conf import settings
from booking.models import Appointment
from booking.forms import AppointmentForm


class AppointmentBookerTests(TestCase):
    def test_appointment_model_and_form(self):
        now = timezone.now()
        appointment = Appointment.objects.create(
            subject='Doctor Appointment',
            datetime=now,
            status='Scheduled'
        )
        self.assertEqual(appointment.subject, 'Doctor Appointment')
        self.assertEqual(appointment.status, 'Scheduled')

        form = AppointmentForm(data={
            'subject': 'Dentist Checkup',
            'datetime': '2026-08-10 14:30:00'
        })
        self.assertTrue(form.is_valid())

    def test_prg_create_appointment_and_message_consumption(self):
        response = self.client.post('/appointments/create', {
            'subject': 'Initial Consultation',
            'datetime': '2026-08-12 10:00:00'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/appointments/')
        self.assertEqual(Appointment.objects.count(), 1)

        get_response_1 = self.client.get('/appointments/')
        self.assertEqual(get_response_1.status_code, 200)
        self.assertContains(get_response_1, 'Your appointment was scheduled successfully!')

        get_response_2 = self.client.get('/appointments/')
        self.assertEqual(get_response_2.status_code, 200)
        self.assertNotContains(get_response_2, 'Your appointment was scheduled successfully!')

    def test_cancel_appointment_info_message(self):
        now = timezone.now()
        appointment = Appointment.objects.create(
            subject='Therapy Session',
            datetime=now,
            status='Scheduled'
        )

        response = self.client.post(f'/appointments/{appointment.id}/cancel')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers['Location'], '/appointments/')

        appointment.refresh_from_db()
        self.assertEqual(appointment.status, 'Cancelled')

        follow_response = self.client.get('/appointments/')
        self.assertContains(follow_response, 'has been cancelled.')

    def test_reschedule_within_1_hour_warning(self):
        base_time = timezone.now().replace(microsecond=0)
        appointment_a = Appointment.objects.create(
            subject='Appointment A',
            datetime=base_time,
            status='Scheduled'
        )
        appointment_b = Appointment.objects.create(
            subject='Appointment B',
            datetime=base_time + timedelta(hours=3),
            status='Scheduled'
        )

        conflicting_time = appointment_b.datetime - timedelta(minutes=30)
        conflicting_time_str = conflicting_time.strftime('%Y-%m-%d %H:%M:%S')

        response = self.client.post(f'/appointments/{appointment_a.id}/update', {
            'subject': 'Appointment A',
            'datetime': conflicting_time_str
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Warning: The selected time is within 1 hour of another scheduled appointment!')

        appointment_a.refresh_from_db()
        self.assertNotEqual(appointment_a.datetime, conflicting_time)
        self.assertEqual(appointment_a.datetime, base_time)

    def test_unauthenticated_protected_view_error_message(self):
        response = self.client.get('/appointments/protected/')
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/accounts/login/' in response.headers['Location'])

        login_response = self.client.get(response.headers['Location'])
        self.assertEqual(login_response.status_code, 200)
        self.assertContains(login_response, 'You must be logged in to access this page.')

    def test_settings_message_tags(self):
        self.assertEqual(settings.MESSAGE_TAGS[messages.SUCCESS], 'success')
        self.assertEqual(settings.MESSAGE_TAGS[messages.INFO], 'info')
        self.assertEqual(settings.MESSAGE_TAGS[messages.WARNING], 'warning')
        self.assertEqual(settings.MESSAGE_TAGS[messages.ERROR], 'danger')


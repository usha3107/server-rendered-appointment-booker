from django.db import models


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('Scheduled', 'Scheduled'),
        ('Cancelled', 'Cancelled'),
    ]

    subject = models.CharField(max_length=200)
    datetime = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Scheduled')

    def __str__(self):
        return f"{self.subject} - {self.datetime.strftime('%Y-%m-%d %H:%M')} ({self.status})"

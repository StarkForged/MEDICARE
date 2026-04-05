from django.db import models
from django.contrib.auth.models import User


class Hospital(models.Model):
    hospital_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class Client(models.Model):
    client_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, default='active')

    def __str__(self):
        return self.name


class Worker(models.Model):
    STATUS_CHOICES = [
        ('approved', 'Approved'),
        ('pending', 'Pending'),
        ('rejected', 'Rejected'),
    ]
    worker_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=200)
    role = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    phone = models.CharField(max_length=30)
    client = models.ForeignKey(Client, null=True, blank=True, on_delete=models.SET_NULL, related_name='workers')

    def __str__(self):
        return self.name


class Shift(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('filled', 'Filled'),
    ]
    URGENCY_CHOICES = [
        ('high', 'High'),
        ('medium', 'Medium'),
        ('low', 'Low'),
    ]
    shift_id = models.CharField(max_length=20, unique=True)
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='shifts')
    date = models.DateField()
    time = models.CharField(max_length=30)
    role = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    posted_at = models.CharField(max_length=50, default='Just now')
    urgency = models.CharField(max_length=20, choices=URGENCY_CHOICES, default='low')
    filled_by = models.ForeignKey(Worker, null=True, blank=True, on_delete=models.SET_NULL, related_name='filled_shifts')

    def __str__(self):
        return f"{self.shift_id} — {self.hospital.name}"


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('client', 'Client'),
        ('hospital', 'Hospital'),
        ('admin', 'Group Admin'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    client = models.ForeignKey(Client, null=True, blank=True, on_delete=models.SET_NULL)
    hospital = models.ForeignKey(Hospital, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"{self.user.username} ({self.role})"
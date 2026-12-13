
from django.db import models
from django.contrib.auth.models import User
from django.conf import settings


class StudentProfile(models.Model):

    DEPARTMENT_CHOICES = [
        ('BCA', 'Bachelor of Computer Applications'),
        ('BSC', 'Bachelor of Science'),
        ('BCOM', 'Bachelor of Commerce'),
        ('BA', 'Bachelor of Arts'),
        ('OTHER', 'Other'),
    ]

    YEAR_CHOICES = [
        ('1', 'First Year'),
        ('2', 'Second Year'),
        ('3', 'Third Year'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )

    student_id = models.CharField(max_length=30, unique=True)
    mobile = models.CharField(max_length=15)
    department = models.CharField(
        max_length=20,
        choices=DEPARTMENT_CHOICES
    )
    year = models.CharField(
        max_length=10,
        choices=YEAR_CHOICES
    )

    profile_image = models.ImageField(
        upload_to='student_profiles/',
        blank=True,
        null=True
    )

    bio = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Event(models.Model):

    EVENT_TYPES = [
        ('HACKATHON', 'Hackathon'),
        ('WORKSHOP', 'Workshop'),
        ('COMPETITION', 'Coding Competition'),
        ('SEMINAR', 'Technical Seminar'),
        ('OTHER', 'Other'),
    ]

    STATUS_CHOICES = [
        ('UPCOMING', 'Upcoming'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    event_type = models.CharField(
        max_length=20,
        choices=EVENT_TYPES,
        default='OTHER'
    )

    event_date = models.DateTimeField()
    registration_deadline = models.DateTimeField(
        null=True,
        blank=True
    )

    venue = models.CharField(max_length=200)

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='UPCOMING'
    )

    max_participants = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    winner = models.CharField(max_length=150, blank=True)
    runner_up = models.CharField(max_length=150, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-event_date']

    def __str__(self):
        return self.title


class EventRegistration(models.Model):

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name='registrations'
    )

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='event_registrations'
    )

    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registered_at']
        constraints = [
            models.UniqueConstraint(
                fields=['event', 'student'],
                name='unique_event_student_registration'
            )
        ]

    def __str__(self):
        return f'{self.student} - {self.event.title}'

# EVENT PARTICIPATION CERTIFICATE
class Certificate(models.Model):

    registration = models.OneToOneField(
        EventRegistration,
        on_delete=models.CASCADE,
        related_name='certificate'
    )

    certificate_id = models.CharField(
        max_length=50,
        unique=True
    )

    issued_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.certificate_id} - {self.registration.student}"

    
# NOTIFICATION MANAGEMENT
class Notification(models.Model):

    title = models.CharField(max_length=200)

    message = models.TextField()

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

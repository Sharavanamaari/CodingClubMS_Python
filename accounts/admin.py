
from django.contrib import admin
from .models import StudentProfile, Event, EventRegistration, Certificate, Notification

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'user', 'mobile', 'department', 'year')
    search_fields = ('student_id', 'user__username', 'user__first_name', 'user__email')
    list_filter = ('department', 'year')


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_type', 'event_date', 'venue', 'status')
    search_fields = ('title', 'venue')
    list_filter = ('event_type', 'status')


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ('event', 'student', 'registered_at')
    search_fields = ('event__title', 'student__student_id')


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('certificate_id', 'registration', 'issued_at')
    search_fields = (
        'certificate_id',
        'registration__student__student_id',
        'registration__event__title'
    )
    readonly_fields = ('certificate_id', 'issued_at')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = ('title', 'created_by', 'created_at', 'is_active')

    search_fields = ('title', 'message')

    list_filter = ('is_active', 'created_at')

    readonly_fields = ('created_at',)
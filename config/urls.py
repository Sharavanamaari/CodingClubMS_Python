
from django.contrib import admin
from django.urls import path
from accounts import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.home, name='home'),

    # Authentication
    path('register/', views.student_register, name='student_register'),
    path('student-login/', views.student_login, name='student_login'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('logout/', views.user_logout, name='logout'),

    # Dashboards
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),

    # Student Profile
    path('edit-profile/', views.edit_profile, name='edit_profile'),

    # Student Management
    path('students/', views.student_list, name='student_list'),
    path('student-details/<int:pk>/', views.student_detail, name='student_detail'),
    path('delete-student/<int:pk>/', views.delete_student, name='delete_student'),

    # Event Management
    path('admin-events/', views.admin_events, name='admin_events'),
    path('admin-events/add/', views.add_event, name='add_event'),
    path('admin-events/edit/<int:pk>/', views.edit_event, name='edit_event'),
    path('admin-events/delete/<int:pk>/', views.delete_event, name='delete_event'),
    path(
    'student-events/register/<int:event_id>/',
    views.register_event,
    name='register_event'
),
    path('student-events/', views.student_events, name='student_events'),
    path(
    'admin-event-registrations/',
    views.admin_event_registrations,
    name='admin_event_registrations'
),
# Admin Event Results
path(
    'admin-event-results/',
    views.admin_event_results,
    name='admin_event_results'
),
# Student Event Results
path(
    'student-event-results/',
    views.student_event_results,
    name='student_event_results'
),
# Admin Certificate Management
path(
    'admin-certificates/',
    views.admin_certificates,
    name='admin_certificates'
),
# Download Certificate PDF
path(
    'download-certificate/<str:certificate_id>/',
    views.download_certificate,
    name='download_certificate'
),
# Student My Certificates
path(
    'my-certificates/',
    views.student_certificates,
    name='student_certificates'
),
path('admin-notifications/', views.admin_notifications, name='admin_notifications'),
path(
    'student-notifications/',
    views.student_notifications,
    name='student_notifications'
),
path(
    'admin-notifications/edit/<int:notification_id>/',
    views.edit_notification,
    name='edit_notification'
),
path(
    'admin-notifications/delete/<int:notification_id>/',
    views.delete_notification,
    name='delete_notification'
),
path('admin-reports/', views.reports_analytics, name='reports_analytics'),
path(
    'admin-reports/download-events/',
    views.download_event_report,
    name='download_event_report'
),

path(
    'admin-reports/download-students/',
    views.download_student_report,
    name='download_student_report'
),
]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
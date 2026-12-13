
import uuid
from django.http import HttpResponse
from io import BytesIO
import csv
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db import transaction
from .models import StudentProfile, Event, EventRegistration, Certificate, Notification
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404
from .forms import EventForm
from django.utils import timezone

def home(request):
    return render(request, 'home.html')


def student_register(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        student_id = request.POST.get('student_id', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        department = request.POST.get('department', '')
        year = request.POST.get('year', '')
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        profile_image = request.FILES.get('profile_image')

        if not all([
            name, username, email, student_id, mobile,
            department, year, password, confirm_password
        ]):
            messages.error(request, 'Please fill in all required fields.')

        elif password != confirm_password:
            messages.error(request, 'Passwords do not match.')

        elif len(password) < 8:
            messages.error(request, 'Password must contain at least 8 characters.')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')

        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Email already registered.')

        elif StudentProfile.objects.filter(student_id=student_id).exists():
            messages.error(request, 'Student ID already registered.')

        elif department not in dict(StudentProfile.DEPARTMENT_CHOICES):
            messages.error(request, 'Invalid department selected.')

        elif year not in dict(StudentProfile.YEAR_CHOICES):
            messages.error(request, 'Invalid academic year selected.')

        elif not mobile.isdigit() or not 10 <= len(mobile) <= 15:
            messages.error(request, 'Enter a valid mobile number.')

        else:
            try:
                with transaction.atomic():
                    user = User.objects.create_user(
                        username=username,
                        email=email,
                        password=password,
                        first_name=name
                    )

                    StudentProfile.objects.create(
                        user=user,
                        student_id=student_id,
                        mobile=mobile,
                        department=department,
                        year=year,
                        profile_image=profile_image
                    )

                messages.success(
                    request,
                    'Registration successful! Please log in.'
                )
                return redirect('student_login')

            except Exception:
                messages.error(
                    request,
                    'Registration failed. Please check your details and try again.'
                )

    return render(request, 'accounts/register.html')


def student_login(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        return redirect('student_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and not user.is_staff:
            login(request, user)
            return redirect('student_dashboard')

        messages.error(request, 'Invalid student login details.')

    return render(request, 'accounts/student_login.html')


def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')

        messages.error(request, 'Invalid administrator login details.')

    return render(request, 'accounts/admin_login.html')


@login_required
def student_dashboard(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')

    return render(request, 'accounts/student_dashboard.html')



@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    total_students = StudentProfile.objects.count()

    department_stats = []

    for code, label in StudentProfile.DEPARTMENT_CHOICES:
        count = StudentProfile.objects.filter(
            department=code
        ).count()

        department_stats.append({
            'name': label,
            'count': count,
        })

    recent_students = StudentProfile.objects.select_related(
        'user'
    ).order_by('-created_at')[:10]

    context = {
        'total_students': total_students,
        'department_stats': department_stats,
        'recent_students': recent_students,
    }

    return render(
        request,
        'accounts/admin_dashboard.html',
        context
    )


@login_required
def edit_profile(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')

    profile = request.user.student_profile

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        mobile = request.POST.get('mobile', '').strip()
        bio = request.POST.get('bio', '').strip()
        profile_image = request.FILES.get('profile_image')

        if not name:
            messages.error(request, 'Name cannot be empty.')

        elif not mobile.isdigit() or not 10 <= len(mobile) <= 15:
            messages.error(request, 'Enter a valid mobile number.')

        else:
            request.user.first_name = name
            request.user.save()

            profile.mobile = mobile
            profile.bio = bio

            if profile_image:
                profile.profile_image = profile_image

            profile.save()

            messages.success(request, 'Profile updated successfully!')
            return redirect('student_dashboard')

    return render(
        request,
        'accounts/edit_profile.html',
        {'profile': profile}
    )

@require_POST
@login_required
def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def student_list(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    students = StudentProfile.objects.select_related('user').all()

    search = request.GET.get('search', '').strip()
    department = request.GET.get('department', '')
    year = request.GET.get('year', '')

    if search:
        students = students.filter(
            Q(user__first_name__icontains=search) |
            Q(user__username__icontains=search) |
            Q(user__email__icontains=search) |
            Q(student_id__icontains=search) |
            Q(mobile__icontains=search)
        )

    if department in dict(StudentProfile.DEPARTMENT_CHOICES):
        students = students.filter(department=department)

    if year in dict(StudentProfile.YEAR_CHOICES):
        students = students.filter(year=year)

    context = {
        'students': students.order_by('-created_at'),
        'search': search,
        'selected_department': department,
        'selected_year': year,
        'departments': StudentProfile.DEPARTMENT_CHOICES,
        'years': StudentProfile.YEAR_CHOICES,
    }

    return render(
        request,
        'accounts/student_list.html',
        context
    )


@login_required
def student_detail(request, pk):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    student = get_object_or_404(
        StudentProfile.objects.select_related('user'),
        pk=pk
    )

    return render(
        request,
        'accounts/student_detail.html',
        {'student': student}
    )


@require_POST
@login_required
def delete_student(request, pk):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    student = get_object_or_404(StudentProfile, pk=pk)

    student_name = student.user.first_name or student.user.username

    student.user.delete()

    messages.success(
        request,
        f'{student_name} has been deleted successfully.'
    )

    return redirect('student_list')


# ADMIN - VIEW ALL EVENTS
@login_required
def admin_events(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    events = Event.objects.all()

    context = {
        'events': events,
        'upcoming_count': Event.objects.filter(
            status='UPCOMING'
        ).count(),
        'completed_count': Event.objects.filter(
            status='COMPLETED'
        ).count(),
    }

    return render(
        request,
        'accounts/admin_events.html',
        context
    )

# ADMIN - ADD EVENT
@login_required
def add_event(request):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    if request.method == 'POST':
        form = EventForm(request.POST)

        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()

            messages.success(request, 'Event added successfully!')
            return redirect('admin_events')

    else:
        form = EventForm()

    return render(
        request,
        'accounts/event_form.html',
        {'form': form, 'page_title': 'Add New Event'}
    )


# ADMIN - EDIT EVENT
@login_required
def edit_event(request, pk):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    event = get_object_or_404(Event, pk=pk)

    if request.method == 'POST':
        form = EventForm(request.POST, instance=event)

        if form.is_valid():
            form.save()
            messages.success(request, 'Event updated successfully!')
            return redirect('admin_events')

    else:
        form = EventForm(instance=event)

    return render(
        request,
        'accounts/event_form.html',
        {'form': form, 'page_title': 'Edit Event'}
    )


# ADMIN - DELETE EVENT
@login_required
@require_POST
def delete_event(request, pk):
    if not request.user.is_staff:
        return redirect('student_dashboard')

    event = get_object_or_404(Event, pk=pk)
    event.delete()

    messages.success(request, 'Event deleted successfully!')

    return redirect('admin_events')

# STUDENT - VIEW UPCOMING EVENTS
@login_required
def student_events(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')

    events = Event.objects.filter(
        status='UPCOMING'
    ).order_by('event_date')

    registered_event_ids = EventRegistration.objects.filter(
        student=request.user.student_profile
    ).values_list('event_id', flat=True)

    context = {
        'events': events,
        'registered_event_ids': registered_event_ids,
    }

    return render(
        request,
        'accounts/student_events.html',
        context
    )

# STUDENT - REGISTER FOR EVENT
@login_required
@require_POST
def register_event(request, event_id):

    if request.user.is_staff:
        return redirect('admin_dashboard')

    event = get_object_or_404(
        Event,
        id=event_id,
        status='UPCOMING'
    )

    student = request.user.student_profile

    # Check registration deadline
    if event.registration_deadline and timezone.now() > event.registration_deadline:
        messages.error(request, 'Registration deadline has passed.')
        return redirect('student_events')

    # Check duplicate registration
    if EventRegistration.objects.filter(
        event=event,
        student=student
    ).exists():
        messages.warning(request, 'You are already registered for this event.')
        return redirect('student_events')

    # Check maximum participants
    if event.max_participants:
        if event.registrations.count() >= event.max_participants:
            messages.error(request, 'Sorry! This event is full.')
            return redirect('student_events')

    EventRegistration.objects.create(
        event=event,
        student=student
    )

    messages.success(request, 'Successfully registered for the event!')

    return redirect('student_events')

# ADMIN - VIEW EVENT REGISTRATIONS
@login_required
def admin_event_registrations(request):

    if not request.user.is_staff:
        return redirect('student_dashboard')

    events = Event.objects.all()

    registrations = EventRegistration.objects.select_related(
        'event',
        'student',
        'student__user'
    ).all()

    selected_event = request.GET.get('event', '')

    if selected_event.isdigit():
        registrations = registrations.filter(
            event_id=int(selected_event)
        )
    else:
        selected_event = ''

    context = {
        'events': events,
        'registrations': registrations,
        'selected_event': selected_event,
        'total_registrations': registrations.count(),
    }

    return render(
        request,
        'accounts/admin_event_registrations.html',
        context
    )

# ADMIN - MANAGE EVENT RESULTS
@login_required
def admin_event_results(request):

    if not request.user.is_staff:
        return redirect('student_dashboard')

    events = Event.objects.filter(
        status='COMPLETED'
    ).order_by('-event_date')

    if request.method == 'POST':
        event_id = request.POST.get('event_id')
        winner = request.POST.get('winner', '').strip()
        runner_up = request.POST.get('runner_up', '').strip()

        event = get_object_or_404(
            Event,
            id=event_id,
            status='COMPLETED'
        )

        event.winner = winner
        event.runner_up = runner_up
        event.save()

        messages.success(
            request,
            'Event results published successfully!'
        )

        return redirect('admin_event_results')

    return render(
        request,
        'accounts/admin_event_results.html',
        {'events': events}
    )

# STUDENT - VIEW EVENT RESULTS
@login_required
def student_event_results(request):

    if request.user.is_staff:
        return redirect('admin_dashboard')

    events = Event.objects.filter(
        status='COMPLETED'
    ).exclude(
        winner=''
    ).order_by('-event_date')

    return render(
        request,
        'accounts/student_event_results.html',
        {'events': events}
    )


# ADMIN - CERTIFICATE MANAGEMENT
@login_required
def admin_certificates(request):

    if not request.user.is_staff:
        return redirect('student_dashboard')

    if request.method == 'POST':

        registration_id = request.POST.get('registration_id')

        registration = get_object_or_404(
            EventRegistration,
            id=registration_id,
            event__status='COMPLETED'
        )

        certificate, created = Certificate.objects.get_or_create(
            registration=registration,
            defaults={
                'certificate_id': 'CC-' + uuid.uuid4().hex[:10].upper()
            }
        )

        if created:
            messages.success(
                request,
                f'Certificate {certificate.certificate_id} issued successfully!'
            )
        else:
            messages.warning(
                request,
                'A certificate has already been issued for this registration.'
            )

        return redirect('admin_certificates')

    registrations = EventRegistration.objects.filter(
        event__status='COMPLETED'
    ).select_related(
        'event',
        'student',
        'student__user'
    ).order_by('-registered_at')

    context = {
        'registrations': registrations,
    }

    return render(
        request,
        'accounts/admin_certificates.html',
        context
    )

# STUDENT - DOWNLOAD PARTICIPATION CERTIFICATE
@login_required
def download_certificate(request, certificate_id):

    certificate = get_object_or_404(
        Certificate.objects.select_related(
            'registration__student__user',
            'registration__event'
        ),
        certificate_id=certificate_id
    )

    # Students can download only their own certificates
    if not request.user.is_staff:
        if certificate.registration.student.user_id != request.user.id:
            return redirect('student_dashboard')

    # Create PDF in memory
    buffer = BytesIO()

    page_size = landscape(A4)
    pdf = canvas.Canvas(buffer, pagesize=page_size)

    width, height = page_size

    # Background
    pdf.setFillColor(HexColor('#F8FAFC'))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    # Outer border
    pdf.setStrokeColor(HexColor('#C49A35'))
    pdf.setLineWidth(5)
    pdf.rect(25, 25, width - 50, height - 50)

    # Inner border
    pdf.setStrokeColor(HexColor('#172554'))
    pdf.setLineWidth(1.5)
    pdf.rect(36, 36, width - 72, height - 72)

    # College heading
    pdf.setFillColor(HexColor('#172554'))
    pdf.setFont('Helvetica-Bold', 23)
    pdf.drawCentredString(
        width / 2,
        height - 85,
        'KUPPAM DEGREE COLLEGE'
    )

    pdf.setFont('Helvetica-Bold', 15)
    pdf.drawCentredString(
        width / 2,
        height - 112,
        'CODING CLUB'
    )

    # Certificate title
    pdf.setFillColor(HexColor('#B8860B'))
    pdf.setFont('Helvetica-Bold', 29)
    pdf.drawCentredString(
        width / 2,
        height - 170,
        'CERTIFICATE OF PARTICIPATION'
    )

    # Main content
    pdf.setFillColor(HexColor('#334155'))
    pdf.setFont('Helvetica', 15)
    pdf.drawCentredString(
        width / 2,
        height - 220,
        'This certificate is proudly presented to'
    )

    student_name = (
        certificate.registration.student.user.get_full_name()
        or certificate.registration.student.user.username
    )

    pdf.setFillColor(HexColor('#172554'))
    pdf.setFont('Helvetica-Bold', 27)
    pdf.drawCentredString(
        width / 2,
        height - 265,
        student_name[:60]
    )

    pdf.setStrokeColor(HexColor('#C49A35'))
    pdf.line(
        150, height - 278,
        width - 150, height - 278
    )

    pdf.setFillColor(HexColor('#334155'))
    pdf.setFont('Helvetica', 14)
    pdf.drawCentredString(
        width / 2,
        height - 320,
        'For successfully participating in the Coding Club event'
    )

    event_name = certificate.registration.event.title

    pdf.setFillColor(HexColor('#172554'))
    pdf.setFont('Helvetica-Bold', 20)
    pdf.drawCentredString(
        width / 2,
        height - 355,
        event_name[:65]
    )

    # Event date
    event_date = certificate.registration.event.event_date.strftime(
        '%d %B %Y'
    )

    pdf.setFillColor(HexColor('#475569'))
    pdf.setFont('Helvetica', 12)
    pdf.drawCentredString(
        width / 2,
        height - 385,
        f'Event Date: {event_date}'
    )

    # Certificate ID and issue date
    pdf.setFont('Helvetica', 10)
    pdf.drawString(
        65, 65,
        f'Certificate ID: {certificate.certificate_id}'
    )

    pdf.drawRightString(
        width - 65, 65,
        f'Issued: {certificate.issued_at.strftime("%d %B %Y")}'
    )

    pdf.save()

    buffer.seek(0)

    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        f'attachment; filename="Certificate_{certificate.certificate_id}.pdf"'
    )

    return response

# STUDENT - VIEW MY CERTIFICATES
@login_required
def student_certificates(request):

    if request.user.is_staff:
        return redirect('admin_dashboard')

    certificates = Certificate.objects.filter(
        registration__student__user=request.user
    ).select_related(
        'registration__event'
    ).order_by('-issued_at')

    return render(
        request,
        'accounts/student_certificates.html',
        {'certificates': certificates}
    )


# ADMIN - NOTIFICATION MANAGEMENT
@login_required
def admin_notifications(request):

    if not request.user.is_staff:
        return redirect('student_dashboard')

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        message = request.POST.get('message', '').strip()

        if title and message:

            Notification.objects.create(
                title=title,
                message=message,
                created_by=request.user
            )

            messages.success(
                request,
                'Notification published successfully!'
            )

        else:
            messages.error(
                request,
                'Please enter both title and message.'
            )

        return redirect('admin_notifications')

    notifications = Notification.objects.all()

    return render(
        request,
        'accounts/admin_notifications.html',
        {'notifications': notifications}
    )


# STUDENT - VIEW NOTIFICATIONS
@login_required
def student_notifications(request):

    if request.user.is_staff:
        return redirect('admin_dashboard')

    notifications = Notification.objects.filter(
        is_active=True
    ).order_by('-created_at')

    return render(
        request,
        'accounts/student_notifications.html',
        {'notifications': notifications}
    )


# ADMIN - EDIT NOTIFICATION
@login_required
def edit_notification(request, notification_id):

    if not request.user.is_staff:
        return redirect('student_dashboard')

    notification = get_object_or_404(
        Notification,
        id=notification_id
    )

    if request.method == 'POST':

        title = request.POST.get('title', '').strip()
        message = request.POST.get('message', '').strip()

        if title and message:

            notification.title = title
            notification.message = message
            notification.save()

            messages.success(
                request,
                'Notification updated successfully!'
            )

            return redirect('admin_notifications')

        messages.error(
            request,
            'Please enter both title and message.'
        )

    return render(
        request,
        'accounts/edit_notification.html',
        {'notification': notification}
    )


# ADMIN - DELETE NOTIFICATION
@login_required
@require_POST
def delete_notification(request, notification_id):

    if not request.user.is_staff:
        return redirect('student_dashboard')

    notification = get_object_or_404(
        Notification,
        id=notification_id
    )

    notification.delete()

    messages.success(
        request,
        'Notification deleted successfully!'
    )

    return redirect('admin_notifications')



# ADMIN - REPORTS AND ANALYTICS
@login_required
def reports_analytics(request):

    if not request.user.is_staff:
        return redirect('student_dashboard')

    total_students = StudentProfile.objects.count()

    total_events = Event.objects.count()

    completed_events = Event.objects.filter(
        status='COMPLETED'
    ).count()

    upcoming_events = Event.objects.filter(
        status='UPCOMING'
    ).count()

    total_registrations = EventRegistration.objects.count()

    total_certificates = Certificate.objects.count()

    event_reports = Event.objects.annotate(
        registration_count=Count('registrations')
    ).order_by('-event_date')

    # Convert event data into JSON-compatible data for charts
    event_chart_data = list(
        event_reports.values('title', 'registration_count')
    )

    student_reports = StudentProfile.objects.select_related(
        'user'
    ).annotate(
        participation_count=Count('event_registrations')
    ).order_by('-participation_count')

    context = {
        'total_students': total_students,
        'total_events': total_events,
        'completed_events': completed_events,
        'upcoming_events': upcoming_events,
        'total_registrations': total_registrations,
        'total_certificates': total_certificates,
        'event_reports': event_reports,
        'student_reports': student_reports,
        'event_chart_data': event_chart_data,
    }

    return render(
        request,
        'accounts/reports_analytics.html',
        context
    )


# DOWNLOAD EVENT REPORT
@login_required
def download_event_report(request):

    if not request.user.is_staff:
        return redirect('student_dashboard')

    response = HttpResponse(
        content_type='text/csv'
    )

    response['Content-Disposition'] = (
        'attachment; filename="coding_club_event_report.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'Event Name',
        'Event Date',
        'Event Type',
        'Venue',
        'Status',
        'Total Registrations'
    ])

    events = Event.objects.annotate(
        registration_count=Count('registrations')
    ).order_by('-event_date')

    for event in events:
        writer.writerow([
            event.title,
            event.event_date,
            event.event_type,
            event.venue,
            event.status,
            event.registration_count
        ])

    return response



# DOWNLOAD STUDENT REPORT
@login_required
def download_student_report(request):

    if not request.user.is_staff:
        return redirect('student_dashboard')

    response = HttpResponse(
        content_type='text/csv'
    )

    response['Content-Disposition'] = (
        'attachment; filename="coding_club_student_report.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'Student Name',
        'Student ID',
        'Department',
        'Year',
        'Mobile',
        'Total Participations'
    ])

    students = StudentProfile.objects.select_related(
        'user'
    ).annotate(
        participation_count=Count('event_registrations')
    ).order_by('-participation_count')

    for student in students:
        writer.writerow([
            student.user.get_full_name() or student.user.username,
            student.student_id,
            student.department,
            student.year,
            student.mobile,
            student.participation_count
        ])

    return response

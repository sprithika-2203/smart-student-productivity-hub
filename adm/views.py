
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.db.models import Q
from django.utils import timezone

from .models import Task, StudySession, Note


# ==========================================
# 1. STUDENT REGISTRATION
# ==========================================

def register(request):

    if request.method == 'POST':

        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()

            # Automatically login after registration
            login(request, user)

            return redirect('dashboard')

    else:
        form = UserCreationForm()

    return render(
        request,
        'registration/register.html',
        {'form': form}
    )


# ==========================================
# 2. TASK MANAGEMENT
# ==========================================

# Display all tasks
# Display tasks with search and filters
@login_required
def home(request):

    tasks = Task.objects.filter(user=request.user)

    # Get search and filter values
    search = request.GET.get('search', '').strip()
    priority = request.GET.get('priority', '')
    status = request.GET.get('status', '')

    # Search by task title or description
    if search:
        tasks = tasks.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search)
        )

    # Priority filter
    if priority in ['High', 'Medium', 'Low']:
        tasks = tasks.filter(priority=priority)

    # Status filter
    if status == 'Completed':
        tasks = tasks.filter(completed=True)

    elif status == 'Pending':
        tasks = tasks.filter(completed=False)

    # Sort tasks
    tasks = tasks.order_by('completed', 'due_date')

    today = timezone.localdate()

    context = {
        'tasks': tasks,
        'today': today,
        'search': search,
        'selected_priority': priority,
        'selected_status': status,
    }

    return render(request, 'home.html', context)


# Add new task
@login_required
def add_task(request):

    if request.method == 'POST':

        title = request.POST.get('title')
        description = request.POST.get('description', '')
        due_date = request.POST.get('due_date')
        priority = request.POST.get('priority', 'Medium')

        # Validate priority
        if priority not in ['High', 'Medium', 'Low']:
            priority = 'Medium'

        Task.objects.create(
            user=request.user,
            title=title,
            description=description,
            due_date=due_date,
            priority=priority
        )

        return redirect('home')

    return render(request, 'add.html')


# Update existing task
@login_required
def update_task(request, id):

    task = get_object_or_404(
        Task,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        task.title = request.POST.get('title')
        task.description = request.POST.get('description', '')
        task.due_date = request.POST.get('due_date')

        priority = request.POST.get('priority', 'Medium')

        if priority not in ['High', 'Medium', 'Low']:
            priority = 'Medium'

        task.priority = priority

        task.completed = (
            request.POST.get('completed') == 'on'
        )

        task.save()

        return redirect('home')

    return render(
        request,
        'update.html',
        {'task': task}
    )


# Delete task
@login_required
def delete_task(request, id):

    task = get_object_or_404(
        Task,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        task.delete()

    return redirect('home')


# ==========================================
# 3. STUDY PLANNER
# ==========================================

# Display study sessions
@login_required
def study_list(request):

    sessions = StudySession.objects.filter(
        user=request.user
    ).order_by('study_date', 'start_time')

    return render(
        request,
        'study_list.html',
        {'sessions': sessions}
    )


# Add study session
@login_required
def add_study(request):

    if request.method == 'POST':

        subject = request.POST.get('subject')
        study_date = request.POST.get('study_date')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')

        # Check study time
        if start_time >= end_time:

            return render(
                request,
                'add_study.html',
                {
                    'error': 'End time must be after start time.'
                }
            )

        StudySession.objects.create(
            user=request.user,
            subject=subject,
            study_date=study_date,
            start_time=start_time,
            end_time=end_time
        )

        return redirect('study_list')

    return render(request, 'add_study.html')


# Mark study session as completed
@login_required
def complete_study(request, id):

    session = get_object_or_404(
        StudySession,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        session.completed = True
        session.save()

    return redirect('study_list')


# Delete study session
@login_required
def delete_study(request, id):

    session = get_object_or_404(
        StudySession,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        session.delete()

    return redirect('study_list')


# ==========================================
# 4. PERSONAL NOTES
# ==========================================

# Display and search notes
@login_required
def notes_list(request):

    search = request.GET.get('search', '')

    notes = Note.objects.filter(
        user=request.user
    ).order_by('-created_at')

    # Search by title or subject
    if search:

        notes = notes.filter(
            Q(title__icontains=search) |
            Q(subject__icontains=search)
        )

    context = {
        'notes': notes,
        'search': search
    }

    return render(
        request,
        'notes_list.html',
        context
    )


# Add new note
@login_required
def add_note(request):

    if request.method == 'POST':

        title = request.POST.get('title')
        subject = request.POST.get('subject')
        content = request.POST.get('content')

        Note.objects.create(
            user=request.user,
            title=title,
            subject=subject,
            content=content
        )

        return redirect('notes_list')

    return render(request, 'add_note.html')


# Edit existing note
@login_required
def edit_note(request, id):

    note = get_object_or_404(
        Note,
        id=id,
        user=request.user
    )

    if request.method == 'POST':

        note.title = request.POST.get('title')
        note.subject = request.POST.get('subject')
        note.content = request.POST.get('content')

        note.save()

        return redirect('notes_list')

    return render(
        request,
        'edit_note.html',
        {'note': note}
    )


# Delete note
@login_required
def delete_note(request, id):

    note = get_object_or_404(
        Note,
        id=id,
        user=request.user
    )

    if request.method == 'POST':
        note.delete()

    return redirect('notes_list')


# ==========================================
# 5. STUDENT DASHBOARD
# ==========================================

@login_required
def dashboard(request):

    # Get logged-in student's data
    tasks = Task.objects.filter(user=request.user)

    sessions = StudySession.objects.filter(
        user=request.user
    )

    notes = Note.objects.filter(user=request.user)

    # Task statistics
    total_tasks = tasks.count()

    completed_tasks = tasks.filter(
        completed=True
    ).count()

    pending_tasks = tasks.filter(
        completed=False
    ).count()

    # Study statistics
    total_sessions = sessions.count()

    completed_sessions = sessions.filter(
        completed=True
    ).count()

    pending_sessions = sessions.filter(
        completed=False
    ).count()

    # Notes statistics
    total_notes = notes.count()

    # Task completion percentage
    if total_tasks > 0:

        task_percentage = round(
            (completed_tasks / total_tasks) * 100
        )

    else:
        task_percentage = 0

    # Study completion percentage
    if total_sessions > 0:

        study_percentage = round(
            (completed_sessions / total_sessions) * 100
        )

    else:
        study_percentage = 0

    # Upcoming tasks for next 7 days
    today = timezone.localdate()

    next_week = today + timedelta(days=7)

    upcoming_tasks = Task.objects.filter(
        user=request.user,
        completed=False,
        due_date__gte=today,
        due_date__lte=next_week
    ).order_by('due_date')[:5]

    # Dashboard context
    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'total_sessions': total_sessions,
        'completed_sessions': completed_sessions,
        'pending_sessions': pending_sessions,
        'total_notes': total_notes,
        'task_percentage': task_percentage,
        'study_percentage': study_percentage,
        'upcoming_tasks': upcoming_tasks,
    }

    return render(
        request,
        'dashboard.html',
        context
    )

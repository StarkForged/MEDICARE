import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import csrf_exempt

from .models import Shift, Worker, Client, Hospital, UserProfile


# ── Auth ──────────────────────────────────────────────────────────────────────

def login_view(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            error = 'Invalid username or password.'
    return render(request, 'dashboard/login.html', {'error': error})


def logout_view(request):
    logout(request)
    return redirect('login')


# ── Main SPA entry point ──────────────────────────────────────────────────────

@login_required(login_url='login')
def index(request):
    try:
        profile = request.user.profile
        role = profile.role
        label = _role_label(profile)
        sub = dict(UserProfile.ROLE_CHOICES).get(role, '')
    except UserProfile.DoesNotExist:
        role = 'admin'
        label = request.user.get_full_name() or request.user.username
        sub = 'Group Admin'

    context = {
        'role': role,
        'label': label,
        'sub': sub,
        'username': request.user.username,
    }
    return render(request, 'dashboard/index.html', context)


def _role_label(profile):
    if profile.role == 'client' and profile.client:
        return profile.client.name
    if profile.role == 'hospital' and profile.hospital:
        return profile.hospital.name
    return profile.user.get_full_name() or profile.user.username


# ── Helper: require login for API ─────────────────────────────────────────────

def api_login_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentication required'}, status=401)
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


# ── Me endpoint ───────────────────────────────────────────────────────────────

@api_login_required
@require_GET
def me(request):
    try:
        profile = request.user.profile
        role = profile.role
        label = _role_label(profile)
        sub = dict(UserProfile.ROLE_CHOICES).get(role, '')
    except UserProfile.DoesNotExist:
        role = 'admin'
        label = request.user.get_full_name() or request.user.username
        sub = 'Group Admin'
    return JsonResponse({'role': role, 'label': label, 'sub': sub, 'username': request.user.username})


# ── Shifts ────────────────────────────────────────────────────────────────────

@api_login_required
@require_GET
def shifts_list(request):
    hospital_name = request.GET.get('hospital')
    qs = Shift.objects.select_related('hospital', 'filled_by')
    try:
        profile = request.user.profile
        if profile.role == 'hospital' and profile.hospital:
            qs = qs.filter(hospital=profile.hospital)
    except UserProfile.DoesNotExist:
        pass
    if hospital_name:
        qs = qs.filter(hospital__name=hospital_name)
    data = []
    for s in qs:
        data.append({
            'id': s.shift_id,
            'hospital': s.hospital.name,
            'date': str(s.date),
            'time': s.time,
            'role': s.role,
            'location': s.location,
            'status': s.status,
            'postedAt': s.posted_at,
            'urgency': s.urgency,
            'filledBy': s.filled_by.name if s.filled_by else None,
        })
    return JsonResponse(data, safe=False)


@api_login_required
@csrf_exempt
@require_POST
def shift_assign(request, shift_id):
    data = json.loads(request.body)
    worker_id = data.get('worker_id')
    shift = get_object_or_404(Shift, shift_id=shift_id)
    worker = get_object_or_404(Worker, worker_id=worker_id)
    shift.status = 'filled'
    shift.filled_by = worker
    shift.save()
    return JsonResponse({'success': True, 'filledBy': worker.name})


@api_login_required
@csrf_exempt
@require_POST
def shift_post(request):
    data = json.loads(request.body)
    try:
        profile = request.user.profile
        hospital = profile.hospital if profile.role == 'hospital' and profile.hospital else get_object_or_404(Hospital, name="St. Mary's Hospital")
    except UserProfile.DoesNotExist:
        hospital = get_object_or_404(Hospital, name="St. Mary's Hospital")
    count = Shift.objects.count()
    new_id = f"SH-{str(count + 10).zfill(3)}"
    shift = Shift.objects.create(
        shift_id=new_id, hospital=hospital, date=data['date'], time=data['time'],
        role=data['role'], location=data['location'], status='open', posted_at='Just now', urgency='high',
    )
    return JsonResponse({
        'id': shift.shift_id, 'hospital': shift.hospital.name, 'date': str(shift.date),
        'time': shift.time, 'role': shift.role, 'location': shift.location,
        'status': shift.status, 'postedAt': shift.posted_at, 'urgency': shift.urgency, 'filledBy': None,
    })


# ── Workers ───────────────────────────────────────────────────────────────────

@api_login_required
@require_GET
def workers_list(request):
    qs = Worker.objects.all()
    try:
        profile = request.user.profile
        if profile.role == 'client' and profile.client:
            qs = qs.filter(client=profile.client)
    except UserProfile.DoesNotExist:
        pass
    data = [{'id': w.worker_id, 'name': w.name, 'role': w.role, 'status': w.status, 'phone': w.phone} for w in qs]
    return JsonResponse(data, safe=False)


@api_login_required
@csrf_exempt
@require_POST
def worker_action(request, worker_id):
    data = json.loads(request.body)
    action = data.get('action')
    worker = get_object_or_404(Worker, worker_id=worker_id)
    if action in ('approved', 'rejected'):
        worker.status = action
        worker.save()
    return JsonResponse({'success': True, 'status': worker.status})


# ── Clients ───────────────────────────────────────────────────────────────────

@api_login_required
@require_GET
def clients_list(request):
    qs = Client.objects.prefetch_related('workers')
    data = []
    for c in qs:
        data.append({
            'id': c.client_id, 'name': c.name,
            'workers': c.workers.count(),
            'shifts': Shift.objects.filter(filled_by__client=c, status='filled').count(),
            'status': c.status,
        })
    return JsonResponse(data, safe=False)


# ── Hospitals ─────────────────────────────────────────────────────────────────

@api_login_required
@require_GET
def hospitals_list(request):
    qs = Hospital.objects.prefetch_related('shifts')
    data = [{'id': h.hospital_id, 'name': h.name, 'location': h.location, 'shifts': h.shifts.count()} for h in qs]
    return JsonResponse(data, safe=False)
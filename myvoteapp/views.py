from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404

from .forms import RegisterForm
from .models import Candidate, Vote

CANDIDATE_NAMES = ['TVK', 'DMK', 'ADMK', 'BJP', 'NTK']


def ensure_candidates():
    for name in CANDIDATE_NAMES:
        Candidate.objects.get_or_create(name=name)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    next_page = request.GET.get('next') or request.POST.get('next') or 'home'
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        return redirect(next_page)

    return render(request, 'myvoteapp/login.html', {'form': form, 'next': next_page})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data['email']
        password = form.cleaned_data['password1'].lower()
        user.set_password(password)
        user.save()
        messages.success(request, 'Registration successful. Please login to continue.')
        return redirect('login')

    return render(request, 'myvoteapp/register.html', {'form': form})


@login_required
def home(request):
    ensure_candidates()
    candidates = Candidate.objects.all()
    user_vote = Vote.objects.filter(user=request.user).first()
    return render(request, 'myvoteapp/home.html', {'candidates': candidates, 'user_vote': user_vote})


@login_required
def vote_candidate(request, candidate_id):
    candidate = get_object_or_404(Candidate, pk=candidate_id)
    if Vote.objects.filter(user=request.user).exists():
        messages.warning(request, 'You have already voted. Only one vote is allowed per user.')
        return redirect('home')

    if request.method == 'POST':
        voter_unique_id = request.POST.get('voter_unique_id', '').strip()
        if not voter_unique_id:
            messages.error(request, 'Please enter your voter unique ID to vote.')
        else:
            Vote.objects.create(user=request.user, candidate=candidate, voter_unique_id=voter_unique_id)
            message_text = f'You voted for {candidate.name}.'
            if request.user.email:
                send_mail(
                    'Vote Confirmation',
                    message_text,
                    settings.DEFAULT_FROM_EMAIL,
                    [request.user.email],
                    fail_silently=True,
                )
            messages.success(request, message_text)
            return redirect('home')

    return render(request, 'myvoteapp/vote.html', {'candidate': candidate})


@login_required
def results(request):
    ensure_candidates()
    candidates = Candidate.objects.all()
    results_data = []
    for candidate in candidates:
        results_data.append({'name': candidate.name, 'votes': candidate.votes.count()})
    return render(request, 'myvoteapp/results.html', {'results_data': results_data})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

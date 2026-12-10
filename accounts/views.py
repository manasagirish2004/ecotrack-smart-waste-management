from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from engagement.models import Notification
from .forms import SignUpForm, ProfileForm


def register(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard')

    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            Notification.objects.create(
                user=user,
                title='Welcome to EcoTrack!',
                message='Your account was created successfully. Explore smart bins near you '
                        'and schedule your first pickup.',
                notification_type=Notification.Type.SYSTEM,
            )
            messages.success(request, 'Account created successfully. Welcome to EcoTrack!')
            return redirect('core:dashboard')
    else:
        form = SignUpForm()

    return render(request, 'registration/register.html', {'form': form})


@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=profile, user=request.user)

    return render(request, 'accounts/profile.html', {'form': form, 'profile': profile})

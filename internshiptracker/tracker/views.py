import json
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from django.contrib.auth.models import User
from webpush.utils import send_notification_to_user
from .forms import InternshipForm
from .models import Internship

def main(request):
    return render(request, 'home.html')

def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        if not User.objects.filter(username=username).exists():
            messages.error(request, 'Invalid username')
            return redirect('login')
        user = authenticate(username=username, password=password) # check
        if user is None:
            messages.error(request, "Invalid password")
            return redirect('login')
        else:
            login(request, user)
            return redirect('tracker')
    return render(request, 'login.html')

def signup_view(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        password = request.POST.get('password')
        if User.objects.filter(username=username).exists():
            messages.info(request, "username already taken!")
            return redirect('signup')
        user = User.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            password=password
        )
        messages.success(request, "account created successfully!")
        return redirect('login')
    return render(request, 'signup.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required(login_url="login")
def tracker(request):
    show_add_modal = False
    if request.method == "POST":
        form = InternshipForm(request.POST)
        if form.is_valid():
            internship = form.save(commit=False)
            internship.user = request.user
            internship.save()
            messages.success(request, "Internship added successfully.")
            return redirect("tracker")
        show_add_modal = True
    else:
        form = InternshipForm()

    search_query = request.GET.get("q", "").strip()
    internships = Internship.objects.filter(user=request.user)
    if search_query:
        internships = (
            internships.filter(company__icontains=search_query)
            | internships.filter(role__icontains=search_query)
        )

    context = {
        "form": form,
        "internships": internships,
        "internship_count": Internship.objects.filter(user=request.user).count(),
        "search_query": search_query,
        "show_add_modal": show_add_modal,
    }
    return render(request, "tracker.html", context)


@login_required(login_url="login")
@require_POST
def send_notification_confirmation(request):
    payload = json.dumps({
        "head": "Notifications enabled",
        "body": "You're all set to receive InternTrack updates.",
    })
    send_notification_to_user(request.user, payload, ttl=60)
    return JsonResponse({"success": True})
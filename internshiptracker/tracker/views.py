from django.http import HttpResponse
from django.template import loader
from django.shortcuts import render, redirect
from .models import User

def main(request):
    return render(request, 'home.html')

def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        return redirect('main')
    return render(request, 'login.html')

def signup(request):
    template = loader.get_template('signup.html')
    if request.method == 'POST':
        firstname = request.POST.get('firstname')
        lastname = request.POST.get('lastname')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = User.objects.create_user(
            first_name=firstname,
            last_name=lastname,
            username=username,
            email=email,
            password=password
        )
        return redirect('login')
    return render(request, 'signup.html')
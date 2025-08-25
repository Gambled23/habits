from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User

def register(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Prechecks if username/email in use
        existent_user = False
        context = {}
        if User.objects.filter(username = username):
            context['error_username'] = True
            existent_user = True
        if User.objects.filter(email = email):
            context['error_email'] = True
            existent_user = True
        if existent_user:
            return render(request, 'register.html', context)

        user = User.objects.create_user(username, email, password)
        user.first_name = first_name
        user.last_name = last_name
        # user.set_password = password
        user.save()
        return redirect("/users/login")
    else:
        return render(request, 'register.html')

def login_xd(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("/")
        else:
            context = {'error': 'Wrong username or password',}
            return render(request, 'login.html', context)
    else:
        return render(request, 'login.html')

def logout_xd(request):
    logout(request)
    return redirect("/users/login")
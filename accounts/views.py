from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden


def login_view(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('dashboard')

        messages.error(request, 'Invalid username or password')

    return render(request, 'accounts/login.html')


@login_required
def logout_view(request):

    if request.method == 'POST':
        logout(request)
        return redirect('login')

    return HttpResponseForbidden()


@login_required
def dashboard(request):

    if request.user.role == 'admin':
        return redirect('admin_dashboard')

    elif request.user.role == 'trainer':
        return redirect('trainer_dashboard')

    elif request.user.role == 'student':
        return redirect('student_dashboard')

    return HttpResponseForbidden()


@login_required
def admin_dashboard(request):

    if request.user.role != 'admin':
        return HttpResponseForbidden()

    return render(request, 'accounts/admin_dashboard.html')


@login_required
def trainer_dashboard(request):

    if request.user.role != 'trainer':
        return HttpResponseForbidden()

    return render(request, 'accounts/trainer_dashboard.html')


@login_required
def student_dashboard(request):

    if request.user.role != 'student':
        return HttpResponseForbidden()

    return render(request, 'accounts/student_dashboard.html')
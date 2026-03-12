from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse
from django.contrib import messages

from users.forms import LoginUserForm, RegistrationUserForm


def authorization(request):
    if request.method == 'POST':
        form = LoginUserForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(request, username=cd['username'], password=cd['password'])
            if user and user.is_active:
                login(request, user)
                return HttpResponseRedirect(reverse('pdf:index'))
            else:
                messages.error(request, "Неверное имя пользователя или пароль")
    else:
        form = LoginUserForm()

    return render(request, 'users/autorization.html', {'form': form})




def registration(request):
    if request.method == 'POST':
        form = RegistrationUserForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            return HttpResponseRedirect(reverse('users:autorization'))
    else:
        form = RegistrationUserForm()

    return render(request, 'users/registration.html', {'form': form})


def logout_user(request):
    logout(request)
    return redirect('pdf:index')
    
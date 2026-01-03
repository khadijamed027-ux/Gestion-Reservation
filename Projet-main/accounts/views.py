# accounts/views.py - VERSION CORRIGÉE
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from .forms import RegisterForm, LoginForm

def register_view(request):
    """Vue pour l'inscription"""
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            # Créer l'utilisateur
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            messages.success(request, "Compte créé avec succès ! Vous pouvez maintenant vous connecter.")
            
            # Rediriger vers la page de connexion
            return redirect('/accounts/login/')  # URL absolue pour éviter les erreurs
            
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = RegisterForm()

    # RENDER le bon template : register.html
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Vue pour la connexion"""
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']

            # Authentifier l'utilisateur
            user = authenticate(request, username=username, password=password)

            if user is not None:
                # Connexion réussie
                login(request, user)
                messages.success(request, f"Bienvenue {username} !")
                # Rediriger vers la page d'accueil
                return redirect('/gestion_reservation/')
            else:
                messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
        else:
            messages.error(request, "Veuillez corriger les erreurs ci-dessous.")
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Vue pour la déconnexion"""
    logout(request)
    messages.info(request, "Vous avez été déconnecté avec succès.")
    return redirect('/accounts/login/')
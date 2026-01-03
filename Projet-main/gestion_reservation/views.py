from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum, Count
from .models import Reservation, Ressource
from datetime import date, datetime
from django.contrib import messages
from django.core.exceptions import ValidationError
def index(request):
    # Récupérer toutes les réservations
    reservations = Reservation.objects.all().select_related('id_ressource', 'id_user')
    
    # Filtrer par statut si demandé
    statut_filter = request.GET.get('statut')
    if statut_filter:
        reservations = reservations.filter(statut=statut_filter)
    
    # Filtrer par date si demandé
    date_filter = request.GET.get('date')
    if date_filter:
        reservations = reservations.filter(
            Q(date_debut__lte=date_filter) & Q(date_fin__gte=date_filter)
        )
    
    # Calculer les statistiques
    total_reservations = reservations.count()
    montant_total = sum(res.montant_total for res in reservations)
    
    # Réservations en cours (aujourd'hui)
    aujourdhui = date.today()
    reservations_en_cours = reservations.filter(
        date_debut__lte=aujourdhui,
        date_fin__gte=aujourdhui,
        statut='CONFIRMEE'
    ).count()
    
    # Regrouper par statut
    reservations_par_statut = {}
    for statut_code, statut_label in Reservation.STATUT_CHOICES:
        count = reservations.filter(statut=statut_code).count()
        if count > 0:
            reservations_par_statut[statut_label] = count
    
    context = {
        'reservations': reservations,
        'total_reservations': total_reservations,
        'montant_total': montant_total,
        'reservations_en_cours': reservations_en_cours,
        'reservations_par_statut': reservations_par_statut,
        'statut_filter': statut_filter,
        'date_filter': date_filter,
        'statut_choices': Reservation.STATUT_CHOICES,
    }
    
    return render(request, 'index.html', context)

@login_required
def mes_reservations(request):
    """Vue pour voir ses propres réservations"""
    reservations = Reservation.objects.filter(
        id_user=request.user
    ).select_related('id_ressource')
    
    context = {
        'mes_reservations': reservations,
        'total_montant': sum(res.montant_total for res in reservations),
    }
    
    return render(request, 'gestion_reservation/mes_reservations.html', context)

@login_required
def creer_reservation(request):
    """Vue pour créer une nouvelle réservation"""
    ressources = Ressource.objects.filter(disponible=True)

    if request.method == 'POST':
        id_ressource = request.POST.get('id_ressource')
        date_debut = request.POST.get('date_debut')
        date_fin = request.POST.get('date_fin')
        statut = request.POST.get('statut')

        # Vérifier que tous les champs sont remplis
        if not id_ressource or not date_debut or not date_fin or not statut:
            messages.error(request, "Tous les champs sont obligatoires.")
            return render(request, 'gestion_reservation/creer_reservation.html', {'ressources': ressources})

        # Convertir les dates
        try:
            date_debut = datetime.strptime(date_debut, "%Y-%m-%d").date()
            date_fin = datetime.strptime(date_fin, "%Y-%m-%d").date()
        except ValueError:
            messages.error(request, "Format de date invalide (AAAA-MM-JJ).")
            return render(request, 'gestion_reservation/creer_reservation.html', {'ressources': ressources})

        # Vérifier que date_fin >= date_debut
        if date_fin < date_debut:
            messages.error(request, "La date de fin doit être postérieure ou égale à la date de début.")
            return render(request, 'gestion_reservation/creer_reservation.html', {'ressources': ressources})

        # Vérifier que la ressource existe et est disponible
        try:
            ressource = Ressource.objects.get(pk=id_ressource)
            if not ressource.disponible:
                messages.error(request, f"La ressource '{ressource.nom_ressource}' n’est pas disponible.")
                return render(request, 'gestion_reservation/creer_reservation.html', {'ressources': ressources})
        except Ressource.DoesNotExist:
            messages.error(request, "Ressource invalide.")
            return render(request, 'gestion_reservation/creer_reservation.html', {'ressources': ressources})

        # Créer la réservation
        reservation = Reservation(
            id_user=request.user,
            id_ressource=ressource,
            date_debut=date_debut,
            date_fin=date_fin,
            statut=statut
        )

        try:
            reservation.save()
        except ValidationError as e:
            messages.error(request, e.messages)
            return render(request, 'gestion_reservation/creer_reservation.html', {'ressources': ressources})

        # Mettre la ressource en indisponible après réservation
        ressource.disponible = False
        ressource.save()

        messages.success(request, f"Réservation confirmée pour la ressource '{ressource.nom_ressource}'.")
        return redirect('gestion_reservation:mes_reservations')

    # GET : afficher le formulaire avec les ressources disponibles
    return render(request, 'gestion_reservation/creer_reservation.html', {'ressources': ressources})
    
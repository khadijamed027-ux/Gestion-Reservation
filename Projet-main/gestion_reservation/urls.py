from django.urls import path
from . import views

app_name = 'gestion_reservation'

urlpatterns = [
    path('', views.index, name='index'),
    path('mes-reservations/', views.mes_reservations, name='mes_reservations'),
    path('nouvelle-reservation/', views.creer_reservation, name='creer_reservation'),
    # Ajoutez d'autres URLs au besoin
]
from django.urls import path
from . import views

urlpatterns = [
    path('movie/<int:movie_id>/shows/', views.show_select_view, name='show_select'),
    path('show/<int:show_id>/seats/', views.seat_select_view, name='seat_select'),
]

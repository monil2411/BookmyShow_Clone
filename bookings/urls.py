from django.urls import path
from . import views

urlpatterns = [
    path('book-seats/<int:show_id>/', views.book_seats_view, name='book_seats'),
    path('summary/<int:booking_id>/', views.booking_summary_view, name='booking_summary'),
    path('payment/<int:booking_id>/', views.payment_page_view, name='payment_page'),
    path('payment/process/<int:booking_id>/', views.payment_process_view, name='payment_process'),
    path('confirmation/<int:booking_id>/', views.booking_confirmation_view, name='booking_confirmation'),
    path('history/', views.booking_history_view, name='booking_history'),
]

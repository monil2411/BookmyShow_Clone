import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages
from django.utils import timezone
from theatres.models import Show, Seat
from .models import Booking, ShowSeat, Payment

@login_required
def book_seats_view(request, show_id):
    if request.method != 'POST':
        return redirect('seat_select', show_id=show_id)
        
    show = get_object_or_404(Show, id=show_id)
    selected_seats_str = request.POST.get('selected_seats', '')
    
    if not selected_seats_str:
        messages.error(request, 'Please select at least one seat to proceed.')
        return redirect('seat_select', show_id=show_id)
        
    try:
        seat_ids = [int(sid) for sid in selected_seats_str.split(',') if sid]
    except ValueError:
        messages.error(request, 'Invalid seat selection request.')
        return redirect('seat_select', show_id=show_id)

    # 1. DATABASE TRANSACTION WITH LOCKING TO PREVENT DOUBLE BOOKING
    try:
        with transaction.atomic():
            # Lock the ShowSeat rows for these specific seats
            show_seats = ShowSeat.objects.select_for_update().filter(
                show=show,
                seat_id__in=seat_ids
            )
            
            # Verify all requested seats exist
            if len(show_seats) != len(seat_ids):
                messages.error(request, 'Some selected seats are invalid for this show.')
                return redirect('seat_select', show_id=show_id)
                
            # Check availability of all seats
            for ss in show_seats:
                if ss.status != 'available':
                    messages.error(
                        request, 
                        f'Seat {ss.seat.row}{ss.seat.number} has just been booked by another user. Please choose different seats.'
                    )
                    return redirect('seat_select', show_id=show_id)
            
            # Calculate ticket prices subtotal
            subtotal = 0
            for ss in show_seats:
                if ss.seat.seat_type == 'vip':
                    subtotal += show.price_vip
                elif ss.seat.seat_type == 'premium':
                    subtotal += show.price_premium
                else:
                    subtotal += show.price_normal
            
            # Create a pending Booking
            booking = Booking.objects.create(
                user=request.user,
                show=show,
                total_price=subtotal,
                status='pending'
            )
            
            # Lock seats and associate them with the booking
            for ss in show_seats:
                ss.status = 'booked'
                ss.booking = booking
                ss.save()
                
            # Transaction commits, locks are released
            
    except Exception as e:
        messages.error(request, f'An unexpected error occurred while locking your seats: {str(e)}')
        return redirect('seat_select', show_id=show_id)

    return redirect('booking_summary', booking_id=booking.id)


@login_required
def booking_summary_view(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.status != 'pending':
        messages.warning(request, 'This booking has already been processed.')
        return redirect('booking_history')
        
    booked_seats = booking.booked_seats.all()
    seats_list = [bs.seat for bs in booked_seats]
    
    # Calculate fees
    subtotal = float(booking.total_price)
    # Convenience fee of ₹30 per ticket
    convenience_fee = len(seats_list) * 30.00
    # 18% Integrated GST on convenience fee
    gst = convenience_fee * 0.18
    grand_total = subtotal + convenience_fee + gst
    
    # Update grand total in booking
    booking.total_price = grand_total
    booking.save()
    
    context = {
        'booking': booking,
        'seats': seats_list,
        'subtotal': subtotal,
        'convenience_fee': convenience_fee,
        'gst': gst,
        'grand_total': grand_total
    }
    return render(request, 'bookings/summary.html', context)


@login_required
def payment_page_view(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.status != 'pending':
        return redirect('booking_history')
        
    booked_seats = booking.booked_seats.all()
    seats_list = [bs.seat for bs in booked_seats]
    
    context = {
        'booking': booking,
        'seats': seats_list
    }
    return render(request, 'bookings/payment.html', context)


@login_required
def payment_process_view(request, booking_id):
    if request.method != 'POST':
        return redirect('payment_page', booking_id=booking_id)
        
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.status != 'pending':
        return redirect('booking_history')
        
    payment_method = request.POST.get('payment_method', 'card')
    
    # Generate mock transaction ID
    txn_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
    
    # Create Payment object
    Payment.objects.create(
        booking=booking,
        transaction_id=txn_id,
        payment_method=payment_method,
        amount=booking.total_price,
        status='success'
    )
    
    # Confirm Booking
    booking.status = 'confirmed'
    booking.save()
    
    messages.success(request, 'Payment completed successfully! Your seats are secured.')
    return redirect('booking_confirmation', booking_id=booking.id)


@login_required
def booking_confirmation_view(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    payment = get_object_or_404(Payment, booking=booking)
    
    booked_seats = booking.booked_seats.all()
    seats_list = [bs.seat for bs in booked_seats]
    
    context = {
        'booking': booking,
        'payment': payment,
        'seats': seats_list
    }
    return render(request, 'bookings/confirmation.html', context)


@login_required
def booking_history_view(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-booking_time')
    return render(request, 'bookings/history.html', {'bookings': bookings})

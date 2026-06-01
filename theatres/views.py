from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from collections import defaultdict
from datetime import date, timedelta
from .models import Show
from movies.models import Movie
from bookings.models import ShowSeat


def show_select_view(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id, is_active=True)

    # Fetch ALL upcoming shows for this movie (next 7 days)
    now = timezone.now()
    all_shows = Show.objects.filter(
        movie=movie,
        start_time__gte=now
    ).select_related('screen__theatre').order_by('start_time')

    # Build a sorted list of unique available dates from existing shows
    available_dates = sorted(set(s.start_time.date() for s in all_shows))

    # Determine which date is selected (default = first available date)
    selected_date_str = request.GET.get('date', '')
    selected_date = parse_date(selected_date_str) if selected_date_str else None
    if selected_date is None and available_dates:
        selected_date = available_dates[0]

    # Filter shows to the selected date
    filtered_shows = [
        s for s in all_shows
        if s.start_time.date() == selected_date
    ] if selected_date else []

    # Group filtered shows by theatre
    shows_by_theatre = defaultdict(list)
    for show in filtered_shows:
        shows_by_theatre[show.screen.theatre].append(show)

    context = {
        'movie': movie,
        'available_dates': available_dates,
        'selected_date': selected_date,
        'shows_by_theatre': dict(shows_by_theatre),
    }
    return render(request, 'theatres/show_select.html', context)


def seat_select_view(request, show_id):
    show = get_object_or_404(Show, id=show_id)
    show_seats = ShowSeat.objects.filter(show=show).select_related('seat')

    # Count available/booked seats for summary stats
    available_count = show_seats.filter(status='available').count()
    booked_count = show_seats.filter(status='booked').count()
    total_count = show_seats.count()

    context = {
        'show': show,
        'show_seats': show_seats,
        'available_count': available_count,
        'booked_count': booked_count,
        'total_count': total_count,
    }
    return render(request, 'theatres/seat_select.html', context)

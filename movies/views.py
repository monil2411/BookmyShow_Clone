from django.shortcuts import render, get_object_or_404
from .models import Movie

def home_view(request):
    movies = Movie.objects.filter(is_active=True)
    
    # Extract filter parameters
    search_query = request.GET.get('search', '')
    genre_query = request.GET.get('genre', '')
    language_query = request.GET.get('language', '')
    
    # Filter catalog dynamically
    if search_query:
        movies = movies.filter(title__icontains=search_query)
    if genre_query:
        movies = movies.filter(genre__iexact=genre_query)
    if language_query:
        movies = movies.filter(language__iexact=language_query)
        
    # Get distinct genres and languages for filter dropdowns
    all_genres = Movie.objects.filter(is_active=True).values_list('genre', flat=True).distinct()
    all_languages = Movie.objects.filter(is_active=True).values_list('language', flat=True).distinct()
    
    # Clean lists of values
    genres = sorted(list(set(all_genres)))
    languages = sorted(list(set(all_languages)))
    
    context = {
        'movies': movies,
        'genres': genres,
        'languages': languages,
        'current_search': search_query,
        'current_genre': genre_query,
        'current_language': language_query,
    }
    return render(request, 'home.html', context)

def movie_detail_view(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id, is_active=True)
    return render(request, 'movies/movie_detail.html', {'movie': movie})

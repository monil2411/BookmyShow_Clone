import os
import django
from datetime import datetime, timedelta

# Initialize Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookmyshow_project.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from movies.models import Movie
from theatres.models import Theatre, Screen, Seat, Show
from bookings.models import Booking, ShowSeat, Payment

def seed_db():
    print("--- Starting Database Seeding ---")

    # 1. Clear existing database data
    print("Clearing old records...")
    Payment.objects.all().delete()
    Booking.objects.all().delete()
    ShowSeat.objects.all().delete()
    Show.objects.all().delete()
    Seat.objects.all().delete()
    Screen.objects.all().delete()
    Theatre.objects.all().delete()
    Movie.objects.all().delete()

    # 2. Setup Superuser and a Default User for convenience
    print("Setting up users...")
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@cinebook.com', 'admin123')
        print("Superuser created: admin / admin123")
    else:
        print("Superuser admin already exists.")

    if not User.objects.filter(username='user1').exists():
        User.objects.create_user('user1', 'user1@cinebook.com', 'user123')
        print("Standard user created: user1 / user123")
    else:
        print("Standard user user1 already exists.")

    # 3. Create Movies
    print("Seeding movies...")
    movies_data = [
        {
            "title": "Interstellar",
            "description": "In Earth's future, a global crop blight and second Dust Bowl are slowly rendering the planet uninhabitable. Professor Brand, a brilliant NASA physicist, is working on plans to save mankind by transporting Earth's population to a new home via a wormhole.\n\nBut first, Brand must send former NASA pilot Cooper and a team of researchers through the wormhole and across the galaxy to find out which of three planets could be mankind's new home.",
            "duration_minutes": 169,
            "language": "English",
            "genre": "Sci-Fi",
            "release_date": datetime(2014, 11, 7).date(),
            "rating": 8.7,
            "poster_url": "https://images.unsplash.com/photo-1451187580459-43490279c0fa?q=80&w=600&auto=format&fit=crop",
            "banner_url": "https://images.unsplash.com/photo-1506318137071-a8e063b4bec0?q=80&w=1600&auto=format&fit=crop"
        },
        {
            "title": "Dune: Part Two",
            "description": "Paul Atreides unites with Chani and the Fremen while seeking revenge against the conspirators who destroyed his family. Facing a choice between the love of his life and the fate of the universe, he endeavors to prevent a terrible future only he can foresee.",
            "duration_minutes": 166,
            "language": "English",
            "genre": "Action / Sci-Fi",
            "release_date": datetime(2024, 3, 1).date(),
            "rating": 8.9,
            "poster_url": "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?q=80&w=600&auto=format&fit=crop",
            "banner_url": "https://images.unsplash.com/photo-1547234935-80c7145ec969?q=80&w=1600&auto=format&fit=crop"
        },
        {
            "title": "Spirited Away",
            "description": "During her family's move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by gods, witches, and spirits, and where humans are changed into beasts.",
            "duration_minutes": 125,
            "language": "Japanese",
            "genre": "Fantasy / Anime",
            "release_date": datetime(2001, 7, 20).date(),
            "rating": 8.6,
            "poster_url": "https://images.unsplash.com/photo-1578632767115-351597cf2477?q=80&w=600&auto=format&fit=crop",
            "banner_url": "https://images.unsplash.com/photo-1534447677768-be436bb09401?q=80&w=1600&auto=format&fit=crop"
        },
        {
            "title": "The Dark Knight",
            "description": "Batman raises the stakes in his war on crime. With the help of Lt. Jim Gordon and District Attorney Harvey Dent, Batman sets out to dismantle the remaining criminal organizations that plague the streets. The partnership proves to be effective, but they soon find themselves prey to a reign of chaos unleashed by a rising criminal mastermind known to the terrified citizens of Gotham as the Joker.",
            "duration_minutes": 152,
            "language": "English",
            "genre": "Action / Drama",
            "release_date": datetime(2008, 7, 18).date(),
            "rating": 9.0,
            "poster_url": "https://images.unsplash.com/photo-1509248961158-e54f6934749c?q=80&w=600&auto=format&fit=crop",
            "banner_url": "https://images.unsplash.com/photo-1534796636912-3b95b3ab5986?q=80&w=1600&auto=format&fit=crop"
        }
    ]

    movies = []
    for m in movies_data:
        movie = Movie.objects.create(**m)
        movies.append(movie)
    print(f"Created {len(movies)} movies.")

    # 4. Create Theatres
    print("Seeding theatres...")
    theatres_data = [
        {
            "name": "PVR Director's Cut",
            "city": "Mumbai",
            "address": "4th Floor, Palladium Mall, Lower Parel",
            "contact_number": "+919876543210"
        },
        {
            "name": "INOX Megaplex",
            "city": "Bengaluru",
            "address": "Mantri Square Mall, Malleshwaram",
            "contact_number": "+919876543211"
        },
        {
            "name": "Cinepolis VIP",
            "city": "Delhi",
            "address": "DLF Avenue Mall, Saket",
            "contact_number": "+919876543212"
        }
    ]

    theatres = []
    for t in theatres_data:
        theatre = Theatre.objects.create(**t)
        theatres.append(theatre)
    print(f"Created {len(theatres)} theatres.")

    # 5. Create Screens and Seats
    print("Seeding screens and seat maps...")
    screens = []
    
    # We will generate a screen layout of 5 rows (A-E) x 10 seats = 50 seats per screen
    rows = ['A', 'B', 'C', 'D', 'E']
    
    for i, theatre in enumerate(theatres):
        # Create 2 screens per theatre (1 screen for Delhi)
        num_screens = 1 if theatre.city == 'Delhi' else 2
        for j in range(1, num_screens + 1):
            screen_name = f"Screen {j}"
            if j == 1 and i == 0:
                screen_name = "IMAX Laser"
            elif j == 1 and i == 1:
                screen_name = "Gold Lounge"
                
            screen = Screen.objects.create(
                theatre=theatre,
                name=screen_name,
                seating_capacity=50
            )
            screens.append(screen)
            
            # Create seats for this screen
            seats_to_create = []
            for r in rows:
                # Seat type mapping:
                # A, B = normal
                # C, D = premium
                # E = vip
                seat_type = 'normal'
                if r in ['C', 'D']:
                    seat_type = 'premium'
                elif r == 'E':
                    seat_type = 'vip'
                    
                for col in range(1, 11):
                    seats_to_create.append(
                        Seat(screen=screen, row=r, number=col, seat_type=seat_type)
                    )
            Seat.objects.bulk_create(seats_to_create)
            
    print(f"Created {len(screens)} screens with seat grids (50 seats per screen).")

    # 6. Create Shows
    # We will schedule shows dynamically starting from "today"
    print("Seeding shows (automatic seat statuses mapping will trigger)...")
    now = timezone.now()
    shows_created = 0

    # Let's map shows for the next 2 days
    for day_offset in range(7):
        base_date = now + timedelta(days=day_offset)
        
        # Schedule timings
        show_times = [
            (10, 0, 150.0, 220.0, 350.0),   # 10:00 AM (price_normal, price_premium, price_vip)
            (14, 30, 180.0, 260.0, 400.0),  # 02:30 PM
            (18, 15, 220.0, 320.0, 480.0),  # 06:15 PM
            (21, 45, 250.0, 350.0, 500.0)   # 09:45 PM
        ]
        
        # Distribute shows among movies and screens
        # Movie 0 on Screen 0, Movie 1 on Screen 1, Movie 2 on Screen 2, Movie 3 on Screen 3
        for movie_idx, movie in enumerate(movies):
            # Pick a screen based on index
            screen = screens[movie_idx % len(screens)]
            
            for hr, mn, p_norm, p_prem, p_vip in show_times:
                start_time = datetime(
                    base_date.year, base_date.month, base_date.day,
                    hr, mn, tzinfo=timezone.get_current_timezone()
                )
                
                # Only schedule future shows
                if start_time > now:
                    end_time = start_time + timedelta(minutes=movie.duration_minutes)
                    Show.objects.create(
                        movie=movie,
                        screen=screen,
                        start_time=start_time,
                        end_time=end_time,
                        price_normal=p_norm,
                        price_premium=p_prem,
                        price_vip=p_vip
                    )
                    shows_created += 1

    print(f"Successfully scheduled {shows_created} upcoming shows across screens.")
    print("--- Database Seeding Completed Successfully! ---")

if __name__ == "__main__":
    seed_db()

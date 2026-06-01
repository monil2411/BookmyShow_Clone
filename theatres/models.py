from django.db import models
from movies.models import Movie

class Theatre(models.Model):
    name = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    address = models.TextField()
    contact_number = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.city})"


class Screen(models.Model):
    theatre = models.ForeignKey(Theatre, on_delete=models.CASCADE, related_name='screens')
    name = models.CharField(max_length=100, help_text="e.g. Screen 1, Screen 2, IMAX")
    seating_capacity = models.IntegerField(default=100)

    def __str__(self):
        return f"{self.theatre.name} - {self.name}"


class Seat(models.Model):
    SEAT_TYPES = [
        ('normal', 'Normal'),
        ('premium', 'Premium'),
        ('vip', 'VIP'),
    ]
    
    screen = models.ForeignKey(Screen, on_delete=models.CASCADE, related_name='seats')
    row = models.CharField(max_length=5, help_text="e.g. A, B, C")
    number = models.IntegerField(help_text="Seat number in the row")
    seat_type = models.CharField(max_length=20, choices=SEAT_TYPES, default='normal')

    class Meta:
        unique_together = ('screen', 'row', 'number')
        ordering = ['row', 'number']

    def __str__(self):
        return f"{self.screen.name} | Seat {self.row}{self.number} ({self.get_seat_type_display()})"


class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='shows')
    screen = models.ForeignKey(Screen, on_delete=models.CASCADE, related_name='shows')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    
    # Pricing per seat category for this show
    price_normal = models.DecimalField(max_digits=6, decimal_places=2, default=150.00)
    price_premium = models.DecimalField(max_digits=6, decimal_places=2, default=250.00)
    price_vip = models.DecimalField(max_digits=6, decimal_places=2, default=400.00)

    def __str__(self):
        return f"{self.movie.title} at {self.screen} - {self.start_time.strftime('%Y-%m-%d %H:%M')}"

    class Meta:
        ordering = ['start_time']

from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=Show)
def create_show_seats(sender, instance, created, **kwargs):
    if created:
        from bookings.models import ShowSeat
        # Retrieve all seats for this screen
        seats = instance.screen.seats.all()
        # Bulk create ShowSeat instances for efficiency
        show_seats = [
            ShowSeat(show=instance, seat=seat, status='available')
            for seat in seats
        ]
        ShowSeat.objects.bulk_create(show_seats)

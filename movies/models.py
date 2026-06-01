from django.db import models

class Movie(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    duration_minutes = models.IntegerField(help_text="Duration in minutes")
    language = models.CharField(max_length=100)
    genre = models.CharField(max_length=100)
    release_date = models.DateField()
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0, help_text="Rating out of 10")
    poster_url = models.URLField(max_length=500, blank=True, null=True, help_text="Direct URL to movie poster image")
    banner_url = models.URLField(max_length=500, blank=True, null=True, help_text="Direct URL to movie banner landscape image")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-release_date']

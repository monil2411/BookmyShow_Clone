from django.contrib import admin
from .models import Theatre, Screen, Seat, Show

class ScreenInline(admin.TabularInline):
    model = Screen
    extra = 1

@admin.register(Theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'address', 'contact_number')
    list_filter = ('city',)
    search_fields = ('name', 'city', 'address')
    inlines = [ScreenInline]


@admin.register(Screen)
class ScreenAdmin(admin.ModelAdmin):
    list_display = ('name', 'theatre', 'seating_capacity')
    list_filter = ('theatre__city', 'theatre')
    search_fields = ('name', 'theatre__name')


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ('screen', 'row', 'number', 'seat_type')
    list_filter = ('seat_type', 'screen__theatre', 'screen')
    search_fields = ('row', 'number', 'screen__name', 'screen__theatre__name')


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ('movie', 'screen', 'start_time', 'end_time', 'price_normal', 'price_premium', 'price_vip')
    list_filter = ('screen__theatre', 'screen', 'start_time', 'movie')
    search_fields = ('movie__title', 'screen__name', 'screen__theatre__name')
    date_hierarchy = 'start_time'

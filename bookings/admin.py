from django.contrib import admin
from .models import Booking, ShowSeat, Payment

class PaymentInline(admin.StackedInline):
    model = Payment
    extra = 0
    readonly_fields = ('transaction_id', 'payment_method', 'amount', 'payment_time')

class ShowSeatInline(admin.TabularInline):
    model = ShowSeat
    extra = 0
    raw_id_fields = ('seat',)
    readonly_fields = ('seat', 'status')
    verbose_name = "Booked Seat"
    verbose_name_plural = "Booked Seats"
    
    def get_queryset(self, request):
        # Only show booked/reserved seats in the inline of the Booking
        qs = super().get_queryset(request)
        return qs.exclude(status='available')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'show', 'total_price', 'status', 'booking_time')
    list_filter = ('status', 'booking_time', 'show__movie')
    search_fields = ('id', 'user__username', 'show__movie__title', 'show__screen__theatre__name')
    date_hierarchy = 'booking_time'
    inlines = [PaymentInline, ShowSeatInline]
    ordering = ('-booking_time',)


@admin.register(ShowSeat)
class ShowSeatAdmin(admin.ModelAdmin):
    list_display = ('show', 'seat', 'booking', 'status')
    list_filter = ('status', 'show__movie', 'show__screen__theatre', 'show')
    search_fields = ('seat__row', 'seat__number', 'show__movie__title', 'booking__id')
    raw_id_fields = ('show', 'seat', 'booking')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('booking', 'transaction_id', 'payment_method', 'amount', 'status', 'payment_time')
    list_filter = ('status', 'payment_method', 'payment_time')
    search_fields = ('transaction_id', 'booking__id', 'booking__user__username')
    readonly_fields = ('booking', 'transaction_id', 'payment_method', 'amount', 'payment_time')

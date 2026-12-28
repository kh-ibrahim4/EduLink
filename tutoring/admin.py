from django.contrib import admin

from .models import AvailabilitySlot, Booking, Review


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ('tutor', 'date', 'start_time', 'end_time', 'booked')
    list_filter = ('date',)
    search_fields = ('tutor__username',)

    @admin.display(boolean=True, description='Booked')
    def booked(self, obj):
        return obj.is_booked


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'slot', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('student__username', 'slot__tutor__username', 'note')
    list_select_related = ('student', 'slot__tutor')
    # BR-7: the status is changed only by the student or tutor, on the website.
    readonly_fields = ('student', 'slot', 'status', 'created_at')

    def has_add_permission(self, request):
        return False


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('booking', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('comment', 'booking__student__username')

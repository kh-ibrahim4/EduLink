from django.urls import path

from . import views

app_name = 'tutoring'

urlpatterns = [
    path('tutors/', views.tutor_list, name='tutor_list'),
    path('tutors/<int:pk>/', views.tutor_detail, name='tutor_detail'),
    path('tutors/<int:pk>/book/', views.book, name='book'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('bookings/<int:pk>/status/', views.change_status, name='change_status'),
    path('bookings/<int:booking_pk>/review/', views.review_create, name='review_create'),

    # Tutor
    path('teach/dashboard/', views.dashboard, name='dashboard'),
    path('teach/bookings/', views.tutor_bookings, name='tutor_bookings'),
    path('teach/slots/', views.slot_list, name='slot_list'),
    path('teach/slots/<int:pk>/edit/', views.slot_edit, name='slot_edit'),
    path('teach/slots/<int:pk>/delete/', views.slot_delete, name='slot_delete'),
]

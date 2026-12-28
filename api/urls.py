from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token

from . import views

app_name = 'api'

urlpatterns = [
    path('courses/', views.CourseList.as_view(), name='course_list'),
    path('courses/<int:pk>/', views.CourseDetail.as_view(), name='course_detail'),
    path('bookings/', views.BookingList.as_view(), name='booking_list'),
    path('token/', obtain_auth_token, name='token'),
]

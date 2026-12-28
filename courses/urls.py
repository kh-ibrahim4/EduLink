from django.urls import path

from . import views

app_name = 'courses'

urlpatterns = [
    path('', views.home, name='home'),
    path('courses/', views.course_list, name='course_list'),
    path('courses/<int:pk>/', views.course_detail, name='course_detail'),
    path('courses/<int:pk>/enroll/', views.enroll, name='enroll'),
    path('courses/<int:pk>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('favorites/', views.favorite_list, name='favorites'),
    path('my-courses/', views.my_courses, name='my_courses'),
    path('lessons/<int:pk>/', views.lesson_detail, name='lesson_detail'),
    path('lessons/<int:pk>/complete/', views.toggle_lesson, name='toggle_lesson'),

    # Tutor
    path('teach/courses/', views.tutor_courses, name='tutor_courses'),
    path('teach/courses/new/', views.course_create, name='course_create'),
    path('teach/courses/<int:pk>/edit/', views.course_edit, name='course_edit'),
    path('teach/courses/<int:pk>/delete/', views.course_delete, name='course_delete'),
    path('teach/courses/<int:course_pk>/lessons/new/', views.lesson_create, name='lesson_create'),
    path('teach/lessons/<int:pk>/edit/', views.lesson_edit, name='lesson_edit'),
    path('teach/lessons/<int:pk>/delete/', views.lesson_delete, name='lesson_delete'),
]

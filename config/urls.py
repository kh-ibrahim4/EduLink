from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'EduLink Administration'
admin.site.site_title = 'EduLink Admin'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('accounts/', include('accounts.urls')),
    path('', include('courses.urls')),
    path('', include('tutoring.urls')),
]

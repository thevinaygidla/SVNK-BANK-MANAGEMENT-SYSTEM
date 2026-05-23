from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render
from . import views


def handler404(request, exception):
    return render(request, '404.html', status=404)


def handler500(request):
    return render(request, '500.html', status=500)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('', include('WELCOME_PAGE.urls')),
]

from django.urls import path
from . import views

urlpatterns = [
    path('calendar/', views.calendar_view, name='calendar'),
    path('api/bookings/', views.get_bookings, name='api_bookings'),
    path('api/create-booking/', views.create_booking, name='create_booking'),
]
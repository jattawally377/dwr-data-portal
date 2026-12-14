from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .api_views import SensorReadingIngestView

urlpatterns = [
    path('', views.home, name='home'),
    path('stations/', views.stations_list, name='stations_list'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='portal/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('submit/', views.submit_reading, name='submit_reading'),
    path('my-readings/', views.my_readings, name='my_readings'),
    path('review/', views.review_queue, name='review_queue'),
    path('review/<int:reading_id>/', views.review_reading, name='review_reading'),
    path('api/readings/', SensorReadingIngestView.as_view(), name='sensor_reading_ingest'),
]
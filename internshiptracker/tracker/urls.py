from django.urls import path
from . import views

urlpatterns = [
    path('', views.main, name='main'),
    path(
        'notifications/confirmation/',
        views.send_notification_confirmation,
        name='send_notification_confirmation',
    ),
]
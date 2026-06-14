
from django.urls import path ,include
from .views import *

urlpatterns = [
    path(
        'profile/',
        profile,
        name='profile'
    ),
    path(
        'about/',
        about_us,
        name='about_us'
    ),
    path(
        'contact/',
        contact_us,
        name='contact_us'
    ),

        
]

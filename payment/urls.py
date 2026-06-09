
from django.urls import path
from .views import buy_now, pysuccess, pyfail, pycancle

urlpatterns = [
    path('buy/<slug:slug>/', buy_now, name='buy_now'),
    path('success/', pysuccess, name='pysuccess'),
    path('fail/', pyfail, name='pyfail'),
    path('cancel/', pycancle, name='pycancle'),
]

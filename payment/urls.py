
from django.urls import path
from .views import buy_now, pysuccess, pyfail, pycancle
from .task import generate_invoice

urlpatterns = [
    path('buy/<slug:slug>/', buy_now, name='buy_now'),
    path('success/', pysuccess, name='pysuccess'),
    path('fail/', pyfail, name='pyfail'),
    path('cancel/', pycancle, name='pycancle'),
    path('invoice/<str:tran_id>/', generate_invoice, name='generate_invoice'),
]

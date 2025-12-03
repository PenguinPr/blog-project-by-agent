from django.urls import path
from . import views

app_name = 'pixelgen'

urlpatterns = [
    path('', views.index, name='index'),
    path('generate/', views.generate, name='generate'),
]

from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('', views.index, name='index'),
    path('room/<str:room_name>/', views.room, name='room'),
    path('api/send/', views.send_message, name='send_message'),
    path('api/messages/<str:room_name>/', views.get_messages, name='get_messages'),
]

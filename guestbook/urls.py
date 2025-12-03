from django.urls import path
from . import views

app_name = 'guestbook'

urlpatterns = [
    path('', views.index, name='index'),
    path('message/<int:pk>/', views.message_detail, name='message_detail'),
    path('message/<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('like/<int:pk>/', views.like_message, name='like_message'),
]


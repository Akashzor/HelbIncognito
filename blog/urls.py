from django.urls import path
from .views import (
    GameListView,
    GameDetailView,
    GameCreateView,
    GameUpdateView,
    GameDeleteView
)
from . import views

urlpatterns = [
    path('', GameListView.as_view(), name='game-home'),
    path('game/<int:pk>/', GameDetailView.as_view(), name='game-detail'),
    path('game/new/', GameCreateView.as_view(), name='game-create'),
    path('game/<int:pk>/update/', GameUpdateView.as_view(), name='game-update'),
    path('game/<int:pk>/delete/', GameDeleteView.as_view(), name='game-delete'),
    path('game/<int:pk>/send/', views.send_message, name='game-send-message'),
    path('game/<int:pk>/api/messages/', views.api_messages, name='game-api-messages'),
    path('game/<int:pk>/chat/', views.game_chat, name='game-chat'),
    path('about/', views.about, name='game-about'),
    path('contact/', views.contact, name='blog-contact'),
]

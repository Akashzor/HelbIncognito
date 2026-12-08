from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.urls import reverse
from . import constants


class Game(models.Model):
    title = models.CharField(max_length=100)
    short_description = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    creator = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Settings chosen when the game is created
    rounds_count = models.PositiveIntegerField(
        default=constants.DEFAULT_ROUNDS_COUNT, validators=[MinValueValidator(1)]
    )
    min_players = models.PositiveIntegerField(
        default=constants.DEFAULT_MIN_PLAYERS, validators=[MinValueValidator(1)]
    )
    cooldown_seconds = models.PositiveIntegerField(default=constants.DEFAULT_COOLDOWN_SECONDS)
    max_message_length = models.PositiveIntegerField(
        default=constants.DEFAULT_MAX_MESSAGE_LENGTH, validators=[MinValueValidator(1)]
    )

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('game-detail', kwargs={'pk': self.pk})

class Message(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="messages")
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.CharField(max_length=constants.MESSAGE_HARD_LIMIT)
    created_at = models.DateTimeField(default=timezone.now, db_index=True)

    def __str__(self):
        return f"{self.author.username}: {self.content[:30]}"

import math

from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import Message

class CooldownError(ValidationError):
    """Raised when a player writes before the end of the game's cooldown."""

    def __init__(self, remaining_seconds):
        super().__init__(f"Wait {remaining_seconds}s before sending another message.")
        # Kept as a number so the browser can run a live countdown
        self.remaining_seconds = remaining_seconds


def send_message(game, author, content):
    """Create a chat message after checking the game's rules.

    Rules checked, in order:
      1. the message is not empty,
      2. the message is not longer than the game's limit,
      3. the author respects the game's cooldown.

    Raises ValidationError with a readable message if a rule is broken.
    The view turns that error into a JSON response for the browser.
    """
    # Remove leading/trailing spaces so "   " counts as empty
    content = content.strip()

    if not content:
        raise ValidationError("Message cannot be empty.")

    # The limit is a setting of the game, chosen by its creator
    if len(content) > game.max_message_length:
        raise ValidationError(
            f"Message too long (max {game.max_message_length} characters)."
        )

    # Checked last: a rejected message must not be counted as "sent"
    _check_cooldown(game, author)

    return Message.objects.create(game=game, author=author, content=content)


def _check_cooldown(game, author):
    """Raise ValidationError if the author wrote too recently in this game.

    The cooldown is per player and per game: one player writing
    does not block the others.
    """
    # The author's most recent message in this game (None if they never wrote)
    last_message = (
        Message.objects.filter(game=game, author=author)
        .order_by("-created_at")
        .first()
    )

    # First message of this player: nothing to wait for
    if last_message is None:
        return

    # Time elapsed since the last message, and what is left of the cooldown
    elapsed_seconds = (timezone.now() - last_message.created_at).total_seconds()
    remaining_seconds = game.cooldown_seconds - elapsed_seconds

    if remaining_seconds > 0:
        # ceil: 2.3 seconds left is displayed as 3, never as "Wait 0s"
        raise CooldownError(math.ceil(remaining_seconds))
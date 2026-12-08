from django.shortcuts import render, get_object_or_404, redirect
from django.core.exceptions import ValidationError
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView
)
from .forms import MessageForm
from .models import Game
from . import services


def home(request):
    context = {
        'games': Game.objects.all()
    }
    return render(request, 'game/home.html', context)


class GameListView(ListView):
    model = Game
    template_name = 'blog/home.html'  # <app>/<model>_<viewtype>.html
    context_object_name = 'games'
    ordering = ['-created_at']


class GameDetailView(DetailView):
    model = Game


class GameCreateView(LoginRequiredMixin, CreateView):
    model = Game
    fields = ['title', 'short_description', 'rounds_count', 'min_players',
            'cooldown_seconds', 'max_message_length']

    def form_valid(self, form):
        form.instance.creator = self.request.user
        return super().form_valid(form)


class GameUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Game
    fields = ['title', 'short_description', 'rounds_count', 'min_players',
            'cooldown_seconds', 'max_message_length']

    def form_valid(self, form):
        form.instance.creator = self.request.user
        return super().form_valid(form)

    def test_func(self):
        game = self.get_object()
        if self.request.user == game.creator:
            return True
        return False


class GameDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Game
    success_url = '/'

    def test_func(self):
        game = self.get_object()
        if self.request.user == game.creator:
            return True
        return False

@login_required
def game_chat(request, pk):
    game = get_object_or_404(Game, pk=pk)
    return render(request, "blog/game_chat.html", {"object": game})

@login_required
@require_POST
def send_message(request, pk):
    game = get_object_or_404(Game, pk=pk)
    try:
        message = services.send_message(game, request.user, request.POST.get("content", ""))
    except services.CooldownError as error:
        # 429 = "Too Many Requests"; retry_after is the remaining delay in seconds
        return JsonResponse(
            {"error": error.messages[0], "retry_after": error.remaining_seconds},
            status=429,
        )
    except ValidationError as error:
        return JsonResponse({"error": error.messages[0]}, status=400)
    return JsonResponse({"id": message.id})

def api_messages(request, pk):
    """Return, as JSON, the messages of a game newer than the id given in ?after=."""
    game = get_object_or_404(Game, pk=pk)
    last_known_id = int(request.GET.get("after", 0))
    new_messages = (
        game.messages.filter(id__gt=last_known_id)
        .select_related("author")
        .order_by("id")
    )
    return JsonResponse({
        "messages": [
            {
                "id": message.id,
                "author": message.author.username,
                "content": message.content,
                "created_at": message.created_at.strftime("%H:%M:%S"),
            }
            for message in new_messages
        ]
    })

def about(request):
    return render(request, 'blog/about.html', {'title': 'About'})

def contact(request):
    return render(request, 'blog/contact.html', {'title': 'Contact'})
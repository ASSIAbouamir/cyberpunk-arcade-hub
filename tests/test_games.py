"""Chaque jeu démarre, tourne quelques images et revient au menu, sans écran."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

import main
from breakout_game import BreakoutGame
from pong_game import PongGame
from shared import STATE_MENU
from snake_game import SnakeGame


@pytest.mark.parametrize("game_class", [SnakeGame, PongGame, BreakoutGame])
def test_game_runs_and_returns_to_menu(game_class, monkeypatch):
    frames = 0

    def update():
        nonlocal frames
        frames += 1
        if frames == 30:
            pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))

    monkeypatch.setattr(pygame.display, "update", update)
    pygame.event.clear()
    assert game_class(main.fenetre, main.clock).run() == STATE_MENU
    assert frames >= 30


def test_breakout_brick_layout():
    game = BreakoutGame(main.fenetre, main.clock)
    game.reset(1000, 800)
    assert len(game.bricks) == 50
    assert game.lives == 3


def test_snake_food_stays_inside_the_window():
    game = SnakeGame(main.fenetre, main.clock)
    game.reset(1000, 800)
    for _ in range(200):
        x, y = game.spawn_food()
        assert 0 <= x < 1000 and 0 <= y < 800

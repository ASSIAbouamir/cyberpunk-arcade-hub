# Retro Arcade Hub

[Version française](README.fr.md)

Snake, Pong and Breakout in one neon-styled launcher, written in Python with Pygame.

![Menu, Snake, Pong and Breakout](docs/screenshots.png)

## Games

- **Snake**: eat the apples and avoid the walls. The game speeds up every 50 points.
- **Pong**: play against a computer opponent. First to 5 points wins.
- **Breakout**: clear the bricks with 3 lives. The bounce angle depends on where the ball hits the paddle, and each level starts faster.

All three share particle effects, and the window can be resized. The interface is in French.

## Run it

You need Python 3.10 or later.

```bash
git clone https://github.com/ASSIAbouamir/cyberpunk-arcade-hub.git
cd cyberpunk-arcade-hub
pip install -r requirements.txt
python main.py
```

## Controls

| | Move | Launch the ball |
|---|---|---|
| Snake | Arrow keys, WASD or ZQSD | |
| Pong | Mouse, or up/down arrows | |
| Breakout | Mouse, or left/right arrows | Click or space |

In every game, `P` pauses, `Esc` returns to the menu, and `C` restarts from the end screen.

## Code

| File | Role |
|---|---|
| `main.py` | Window, menu and game selection |
| `snake_game.py`, `pong_game.py`, `breakout_game.py` | One class per game |
| `shared.py` | Colors, glowing text and buttons |
| `tests/` | Runs each game without a display and checks that it returns to the menu |

```bash
pip install pytest
pytest
```

## License

[MIT](LICENSE)

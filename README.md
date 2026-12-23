# Little Snake

**Little Snake** is a classic arcade snake game built with Python and Pygame. Navigate the grid, collect apples, avoid obstacles and dangerous collisions, and complete five increasingly difficult levels. Starting from level 2, a purple enemy snake uses pathfinding to hunt the player.

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Pygame](https://img.shields.io/badge/Pygame-required-green)

## Features

- Five levels with unique walls and increasing speed
- Three difficulty levels: Easy, Normal, and Hard
- A purple enemy snake that appears from level 2
- Enemy movement based on breadth-first search pathfinding
- Random enemy mistakes according to the selected difficulty
- Three selectable player skins: Green, Blue, and Orange
- Score, level, and remaining-apples HUD
- Menu, settings, game-over, level-complete, and win screens
- 720 x 520 pixel game window

## Requirements

- Python 3
- Pygame

No additional game assets or external data files are required.

## Installation

Clone the repository:

```bash
git clone https://github.com/Atsibizov/snake_game.git
cd snake_game
```

Create and activate a virtual environment (recommended):

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

**Linux or macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install Pygame:

```bash
python -m pip install pygame
```

## Run the Game

From the project directory, run:

```bash
python main.py
```

## Controls

### Menu

| Key | Action |
| --- | --- |
| `W` / `Up Arrow` | Move selection up |
| `S` / `Down Arrow` | Move selection down |
| `Enter` / `Space` | Select an option |

### Settings

| Key | Action |
| --- | --- |
| `W` / `Up Arrow` | Move selection up |
| `S` / `Down Arrow` | Move selection down |
| `A` / `Left Arrow` | Change difficulty or snake color |
| `D` / `Right Arrow` | Change difficulty or snake color |
| `Enter` / `Space` | Activate the selected option |
| `Esc` | Return to the menu |

### Playing

| Key | Action |
| --- | --- |
| `W` / `Up Arrow` | Move up |
| `S` / `Down Arrow` | Move down |
| `A` / `Left Arrow` | Move left |
| `D` / `Right Arrow` | Move right |
| `Esc` | Exit to the menu |
| `Space` | Start a new game after winning or losing |

The snake cannot immediately reverse direction.

## How to Play

1. Start a game from the main menu.
2. Move over red apples to score points and grow the snake.
3. Collect five apples to complete the current level.
4. Avoid the grid borders, walls, the player's own tail, and the enemy snake.
5. Complete all five levels to win.

The enemy snake is introduced on level 2 and becomes longer and faster relative to its level. It searches for the shortest route toward the player and may occasionally make a random move based on the selected difficulty.

## Difficulty

| Difficulty | Base game speed | Enemy speed | Enemy mistake chance |
| --- | ---: | ---: | ---: |
| Easy | 85% | 50% | 15% |
| Normal | 100% | 65% | 8% |
| Hard | 110% | 80% | 3% |

Difficulty also affects the enemy snake's movement frequency and chance of choosing a suboptimal move.

## Levels

| Level | Walls | Enemy |
| --- | --- | --- |
| 1 | None | No |
| 2 | Horizontal barriers | Yes |
| 3 | Vertical barriers | Yes |
| 4 | Corner barriers | Yes |
| 5 | Central and horizontal barriers | Yes |

Each level requires five collected apples. The base movement speed and enemy length increase across later levels.

## Project Structure

```text
snake_game/
├── main.py       # Game loop, states, rendering, input, and logic
├── README.md     # Project documentation
└── .gitignore    # Git ignore rules
```

The `main.py` file contains:

- Game settings and constants
- Level layouts
- Pygame setup and main loop
- Snake and enemy movement
- Breadth-first search enemy pathfinding
- Menu, settings, HUD, and gameplay rendering

## Troubleshooting

**Pygame is not found**

Make sure Pygame is installed in the same Python environment used to run the game:

```bash
python -m pip install pygame
python -m pip show pygame
```

**The game opens in a window that is too small or too large**

The game uses a fixed resolution of 720 x 520 pixels.

**The enemy is not moving**

The enemy appears only after progressing to level 2. Its speed is lower than the player's, so its movement is intentionally less frequent.

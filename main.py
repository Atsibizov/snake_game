import random
import sys
from collections import deque

import pygame

# ---------- Settings ----------
CELL = 24                  # size of one square (pixels)
COLUMNS = 30               # grid width in squares
ROWS = 20                  # grid height in squares
HUD_HEIGHT = 40            # top bar for score and level
WIDTH = CELL * COLUMNS
HEIGHT = CELL * ROWS + HUD_HEIGHT
FOOD_PER_LEVEL = 5         # apples needed to finish a level

# Colors (R, G, B)
BG = (25, 30, 25)
BG_ALT = (30, 36, 30)      # second color for the checkerboard floor
HUD_BG = (15, 15, 15)
RED = (225, 55, 55)
LEAF = (60, 170, 60)
WALL = (110, 110, 120)
WALL_EDGE = (70, 70, 80)
WHITE = (240, 240, 240)
GRAY = (150, 150, 150)
YELLOW = (255, 210, 60)
BLACK = (0, 0, 0)

# Snake colors: (name, head, body, dark body stripe)
SKINS = [
    ("Green",  (70, 220, 90),   (50, 180, 70),  (35, 140, 55)),
    ("Blue",   (80, 170, 255),  (55, 130, 220), (40, 95, 170)),
    ("Orange", (255, 170, 60),  (230, 130, 40), (180, 95, 30)),
]
ENEMY_SKIN = ("Enemy", (200, 90, 240), (160, 60, 200), (120, 40, 150))

# Difficulty:
#   speed    = multiplies the game speed
#   enemy    = how fast the enemy is compared to you (1.0 = same speed)
#   mistakes = chance (0 to 1) that the enemy makes a random move
DIFFICULTIES = [
    ("Easy",   {"speed": 0.85, "enemy": 0.50, "mistakes": 0.15}),
    ("Normal", {"speed": 1.00, "enemy": 0.65, "mistakes": 0.08}),
    ("Hard",   {"speed": 1.10, "enemy": 0.80, "mistakes": 0.03}),
]

# Directions as (x, y) steps on the grid
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
ALL_DIRECTIONS = (UP, DOWN, LEFT, RIGHT)

# ---------- Levels ----------
# Each wall is a rectangle: (column, row, width, height) in grid squares.
# speed = frames per second (higher = faster snake).
# From the second level on (index 1) an enemy snake appears.
LEVELS = [
    {"speed": 7,  "walls": []},
    {"speed": 8,  "walls": [(8, 5, 14, 1), (8, 14, 14, 1)]},
    {"speed": 10, "walls": [(10, 2, 1, 7), (10, 12, 1, 6),
                            (20, 2, 1, 6), (20, 11, 1, 7)]},
    {"speed": 11, "walls": [(3, 3, 1, 4), (3, 3, 5, 1),
                            (3, 13, 1, 4), (3, 16, 5, 1),
                            (22, 3, 5, 1), (26, 3, 1, 4),
                            (22, 16, 5, 1), (26, 13, 1, 4)]},
    {"speed": 12, "walls": [(6, 6, 18, 1), (6, 13, 18, 1), (14, 8, 2, 5)]},
]


# ---------- Helper functions ----------
def make_wall_cells(level_index):
    """Turn the wall rectangles of a level into a set of (x, y) squares."""
    cells = set()
    for x, y, w, h in LEVELS[level_index]["walls"]:
        for i in range(w):
            for j in range(h):
                cells.add((x + i, y + j))
    return cells


def in_grid(pos):
    return 0 <= pos[0] < COLUMNS and 0 <= pos[1] < ROWS


def random_food(blocked):
    """Pick a random empty square. 'blocked' is a collection of used squares."""
    while True:
        pos = (random.randint(0, COLUMNS - 1), random.randint(0, ROWS - 1))
        if pos not in blocked:
            return pos


def enemy_next_step(enemy, target, walls, player, mistake_chance):
    """Decide where the enemy snake moves next.
    It uses BFS (breadth-first search) to find the shortest path to your head.
    Returns a direction like (1, 0), or None if the enemy is stuck."""
    start = enemy[0]
    blocked = set(walls) | set(enemy) | set(player[1:])   # target (your head) is free

    # all moves that are possible right now
    options = []
    for d in ALL_DIRECTIONS:
        n = (start[0] + d[0], start[1] + d[1])
        if in_grid(n) and n not in blocked:
            options.append(d)
    if not options:
        return None

    # sometimes the enemy makes a mistake (makes the game fairer)
    if random.random() < mistake_chance:
        return random.choice(options)

    # BFS: search outward from the enemy head until we reach the player's head
    came_from = {start: None}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        if current == target:
            break
        for d in ALL_DIRECTIONS:
            n = (current[0] + d[0], current[1] + d[1])
            if in_grid(n) and n not in blocked and n not in came_from:
                came_from[n] = current
                queue.append(n)

    if target not in came_from:          # no path found: move randomly
        return random.choice(options)

    # walk back from the target to find the very first step
    step = target
    while came_from[step] != start:
        step = came_from[step]
    return (step[0] - start[0], step[1] - start[1])


# ---------- Drawing functions ----------
def cell_rect(pos, shrink=0):
    """Pixel rectangle of a grid square (shrink makes it smaller)."""
    x, y = pos
    return pygame.Rect(x * CELL + shrink,
                       y * CELL + HUD_HEIGHT + shrink,
                       CELL - shrink * 2,
                       CELL - shrink * 2)


def draw_floor(screen):
    for x in range(COLUMNS):
        for y in range(ROWS):
            color = BG if (x + y) % 2 == 0 else BG_ALT
            pygame.draw.rect(screen, color, cell_rect((x, y)))


def draw_walls(screen, walls):
    for pos in walls:
        pygame.draw.rect(screen, WALL, cell_rect(pos), border_radius=4)
        pygame.draw.rect(screen, WALL_EDGE, cell_rect(pos), width=2, border_radius=4)


def draw_apple(screen, pos):
    rect = cell_rect(pos, shrink=3)
    pygame.draw.ellipse(screen, RED, rect)
    leaf = pygame.Rect(rect.centerx, rect.top - 3, 7, 5)
    pygame.draw.ellipse(screen, LEAF, leaf)


def draw_head(screen, pos, direction, color):
    rect = cell_rect(pos, shrink=1)
    pygame.draw.rect(screen, color, rect, border_radius=9)

    cx, cy = rect.center
    fx, fy = direction            # forward vector
    sx, sy = -fy, fx              # side vector (perpendicular)

    # tongue
    start = (cx + fx * 8, cy + fy * 8)
    end = (cx + fx * 15, cy + fy * 15)
    pygame.draw.line(screen, RED, start, end, 2)

    # two eyes
    for side in (-1, 1):
        ex = cx + fx * 4 + sx * 5 * side
        ey = cy + fy * 4 + sy * 5 * side
        pygame.draw.circle(screen, WHITE, (ex, ey), 4)
        pygame.draw.circle(screen, BLACK, (ex + fx, ey + fy), 2)


def draw_snake(screen, snake, direction, skin):
    """skin = (name, head color, body color, dark stripe color)"""
    _, head_color, body_color, dark_color = skin
    last = len(snake) - 1
    for i in range(last, 0, -1):          # tail first, head last (on top)
        shrink = 5 if i == last and last > 1 else 2
        color = body_color if i % 2 == 0 else dark_color
        pygame.draw.rect(screen, color, cell_rect(snake[i], shrink), border_radius=8)
    draw_head(screen, snake[0], direction, head_color)


def draw_hud(screen, font, score, level, apples_left):
    pygame.draw.rect(screen, HUD_BG, (0, 0, WIDTH, HUD_HEIGHT))
    screen.blit(font.render(f"Level: {level + 1}/{len(LEVELS)}", True, WHITE), (15, 10))
    screen.blit(font.render(f"Score: {score}", True, WHITE), (250, 10))
    screen.blit(font.render(f"Apples left: {apples_left}", True, WHITE), (440, 10))
    if level >= 1:
        screen.blit(font.render("ENEMY!", True, (200, 90, 240)), (WIDTH - 90, 10))


def draw_overlay(screen):
    """Dark see-through layer so text is easy to read."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))


def draw_text(screen, font, text, color, center):
    surface = font.render(text, True, color)
    screen.blit(surface, surface.get_rect(center=center))


# ---------- The game ----------
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Little Snake")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 28)
        self.mid_font = pygame.font.SysFont(None, 40)
        self.big_font = pygame.font.SysFont(None, 72)

        self.state = "menu"      # menu, settings, playing, level_up, game_over, win
        self.menu_index = 0
        self.settings_index = 0
        self.difficulty = 1      # index in DIFFICULTIES (1 = Normal)
        self.skin = 0            # index in SKINS
        self.death_reason = ""
        self.level_up_time = 0

    # ----- starting things -----
    def new_game(self):
        self.level = 0
        self.score = 0
        self.start_level()
        self.state = "playing"

    def start_level(self):
        """Set up the walls, snakes and apple for the current level."""
        middle = ROWS // 2
        self.walls = make_wall_cells(self.level)
        self.snake = [(5, middle), (4, middle), (3, middle)]     # head first
        self.direction = RIGHT
        self.next_direction = RIGHT
        self.apples = 0

        # the enemy snake appears from level 2 (index 1) on
        if self.level >= 1:
            length = min(3 + self.level, 8)
            head_x = COLUMNS - 8
            self.enemy = [(head_x + i, middle) for i in range(length)]
            self.enemy_direction = LEFT
        else:
            self.enemy = []
            self.enemy_direction = LEFT
        self.enemy_progress = 0.0     # fills up until the enemy may move

        self.food = random_food(set(self.snake) | self.walls | set(self.enemy))

    # ----- input -----
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
            if event.type == pygame.KEYDOWN:
                if self.state == "menu":
                    self.keys_menu(event.key)
                elif self.state == "settings":
                    self.keys_settings(event.key)
                else:
                    self.keys_game(event.key)

    def keys_menu(self, key):
        options = 3   # Start, Settings, Exit
        if key in (pygame.K_UP, pygame.K_w):
            self.menu_index = (self.menu_index - 1) % options
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.menu_index = (self.menu_index + 1) % options
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.menu_index == 0:
                self.new_game()
            elif self.menu_index == 1:
                self.state = "settings"
            else:
                self.quit()

    def keys_settings(self, key):
        options = 3   # Difficulty, Snake color, Back
        if key in (pygame.K_UP, pygame.K_w):
            self.settings_index = (self.settings_index - 1) % options
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.settings_index = (self.settings_index + 1) % options
        elif key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            change = 1 if key in (pygame.K_RIGHT, pygame.K_d) else -1
            if self.settings_index == 0:
                self.difficulty = (self.difficulty + change) % len(DIFFICULTIES)
            elif self.settings_index == 1:
                self.skin = (self.skin + change) % len(SKINS)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.settings_index == 2:
                self.state = "menu"
        elif key == pygame.K_ESCAPE:
            self.state = "menu"

    def keys_game(self, key):
        if key == pygame.K_ESCAPE:
            self.state = "menu"
        elif self.state in ("game_over", "win") and key == pygame.K_SPACE:
            self.new_game()

        # Save the wanted direction (can't turn back on yourself)
        if key in (pygame.K_UP, pygame.K_w) and self.direction != DOWN:
            self.next_direction = UP
        elif key in (pygame.K_DOWN, pygame.K_s) and self.direction != UP:
            self.next_direction = DOWN
        elif key in (pygame.K_LEFT, pygame.K_a) and self.direction != RIGHT:
            self.next_direction = LEFT
        elif key in (pygame.K_RIGHT, pygame.K_d) and self.direction != LEFT:
            self.next_direction = RIGHT

    def quit(self):
        pygame.quit()
        sys.exit()

    # ----- updating -----
    def update(self):
        if self.state == "playing":
            self.move_player()
            if self.state == "playing" and self.enemy:
                self.move_enemy()
        elif self.state == "level_up":
            # wait 2 seconds, then load the next level
            if pygame.time.get_ticks() - self.level_up_time > 2000:
                self.level += 1
                self.start_level()
                self.state = "playing"

    def move_player(self):
        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])

        if not in_grid(new_head):
            self.game_over("You hit the border!")
        elif new_head in self.walls:
            self.game_over("You hit a wall!")
        elif new_head in self.snake:
            self.game_over("You bit your own tail!")
        elif new_head in self.enemy:
            self.game_over("You ran into the enemy snake!")
        else:
            self.snake.insert(0, new_head)
            if new_head == self.food:
                self.score += 1
                self.apples += 1
                if self.apples >= FOOD_PER_LEVEL:
                    if self.level + 1 >= len(LEVELS):
                        self.state = "win"
                    else:
                        self.state = "level_up"
                        self.level_up_time = pygame.time.get_ticks()
                else:
                    blocked = set(self.snake) | self.walls | set(self.enemy)
                    self.food = random_food(blocked)
            else:
                self.snake.pop()

    def move_enemy(self):
        """The enemy is a bit slower than you; it moves only when its
        'progress' reaches 1 (see 'enemy' in DIFFICULTIES)."""
        settings = DIFFICULTIES[self.difficulty][1]
        self.enemy_progress += settings["enemy"]
        if self.enemy_progress < 1:
            return
        self.enemy_progress -= 1

        step = enemy_next_step(self.enemy, self.snake[0], self.walls,
                               self.snake, settings["mistakes"])
        if step is None:
            return                      # enemy is stuck this turn
        self.enemy_direction = step
        new_head = (self.enemy[0][0] + step[0], self.enemy[0][1] + step[1])
        self.enemy.insert(0, new_head)
        self.enemy.pop()

        if new_head in self.snake:
            self.game_over("The enemy snake caught you!")

    def game_over(self, reason):
        self.death_reason = reason
        self.state = "game_over"

    # ----- drawing -----
    def draw(self):
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "settings":
            self.draw_settings()
        else:
            self.draw_playing()
        pygame.display.flip()

    def draw_menu(self):
        draw_floor(self.screen)
        draw_overlay(self.screen)

        # a decorative snake under the title
        demo = [(17 - i, 6) for i in range(9)]
        draw_snake(self.screen, demo, RIGHT, SKINS[self.skin])

        draw_text(self.screen, self.big_font, "LITTLE SNAKE", WHITE, (WIDTH // 2, 120))
        names = ["Start", "Settings", "Exit"]
        for i, name in enumerate(names):
            selected = (i == self.menu_index)
            color = YELLOW if selected else WHITE
            text = f"> {name} <" if selected else name
            draw_text(self.screen, self.mid_font, text, color,
                      (WIDTH // 2, 260 + i * 60))
        draw_text(self.screen, self.font, "Up/Down: choose   Enter: select",
                  GRAY, (WIDTH // 2, HEIGHT - 30))

    def draw_settings(self):
        draw_floor(self.screen)
        draw_overlay(self.screen)
        draw_text(self.screen, self.big_font, "SETTINGS", WHITE, (WIDTH // 2, 120))

        rows = [
            f"Difficulty:  < {DIFFICULTIES[self.difficulty][0]} >",
            f"Snake color:  < {SKINS[self.skin][0]} >",
            "Back",
        ]
        for i, text in enumerate(rows):
            color = YELLOW if i == self.settings_index else WHITE
            draw_text(self.screen, self.mid_font, text, color,
                      (WIDTH // 2, 250 + i * 60))

        # preview of the chosen snake color
        preview = [(16 - i, 14) for i in range(6)]
        draw_snake(self.screen, preview, RIGHT, SKINS[self.skin])
        draw_text(self.screen, self.font, "Up/Down: choose   Left/Right: change   Esc: back",
                  GRAY, (WIDTH // 2, HEIGHT - 30))

    def draw_playing(self):
        draw_floor(self.screen)
        draw_walls(self.screen, self.walls)
        draw_apple(self.screen, self.food)
        if self.enemy:
            draw_snake(self.screen, self.enemy, self.enemy_direction, ENEMY_SKIN)
        draw_snake(self.screen, self.snake, self.direction, SKINS[self.skin])
        draw_hud(self.screen, self.font, self.score, self.level,
                 FOOD_PER_LEVEL - self.apples)

        center = WIDTH // 2
        if self.state == "level_up":
            draw_overlay(self.screen)
            draw_text(self.screen, self.big_font, f"Level {self.level + 1} complete!",
                      WHITE, (center, HEIGHT // 2 - 20))
            draw_text(self.screen, self.font, "Watch out: an enemy snake is hunting you!",
                      YELLOW, (center, HEIGHT // 2 + 30))
        elif self.state == "game_over":
            draw_overlay(self.screen)
            draw_text(self.screen, self.big_font, "Game over", WHITE,
                      (center, HEIGHT // 2 - 30))
            draw_text(self.screen, self.font, self.death_reason, YELLOW,
                      (center, HEIGHT // 2 + 15))
            draw_text(self.screen, self.font, "SPACE: play again   ESC: menu", WHITE,
                      (center, HEIGHT // 2 + 50))
        elif self.state == "win":
            draw_overlay(self.screen)
            draw_text(self.screen, self.big_font, "You win!", WHITE,
                      (center, HEIGHT // 2 - 30))
            draw_text(self.screen, self.font, f"Final score: {self.score}", YELLOW,
                      (center, HEIGHT // 2 + 15))
            draw_text(self.screen, self.font, "SPACE: play again   ESC: menu", WHITE,
                      (center, HEIGHT // 2 + 50))

    # ----- main loop -----
    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()

            if self.state == "playing":
                speed = LEVELS[self.level]["speed"] * DIFFICULTIES[self.difficulty][1]["speed"]
                self.clock.tick(speed)
            else:
                self.clock.tick(30)


if __name__ == "__main__":
    Game().run()
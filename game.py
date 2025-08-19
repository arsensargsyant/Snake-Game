import sys
import random
from dataclasses import dataclass
from typing import Deque, List
from collections import deque

import pygame


# --------- Configuration ---------
# Fixed window size
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Difficulty presets: cell_size only (larger cell = fewer blocks)
DIFFICULTIES = {
    "easy": 50,    # 16x12 grid (fewest blocks)
    "medium": 40,  # 20x15 grid
    "hard": 25,    # 32x24 grid (current block count)
}

# Font sizes per difficulty: (main_font_size, big_font_size)
FONT_SIZES = {
    "easy": (16, 36),
    "medium": (18, 42),
    "hard": (20, 48),
}

# Snake movement pacing (steps per second). Increases slightly as you eat apples
INITIAL_STEPS_PER_SECOND = 8.0
SPEED_INCREMENT_PER_APPLE = 0.35
MAX_STEPS_PER_SECOND = 24.0

# Colors
COLOR_BG = (18, 18, 18)
COLOR_GRID = (28, 28, 28)
COLOR_SNAKE = (60, 201, 60)
COLOR_SNAKE_HEAD = (100, 235, 100)
COLOR_APPLE = (220, 60, 60)
COLOR_TEXT = (235, 235, 235)
COLOR_TEXT_DIM = (170, 170, 170)



@dataclass(frozen=True)
class Point:
    x: int
    y: int


class Snake:
    def __init__(self, start: Point):
        # Deque left is the head
        self._segments: Deque[Point] = deque([start, Point(start.x - 1, start.y)])
        self._direction: Point = Point(1, 0)  # moving right initially
        self._growth_pending: int = 0

    def head(self) -> Point:
        return self._segments[0]

    def body(self) -> List[Point]:
        return list(self._segments)

    def set_direction(self, new_direction: Point) -> None:
        # Prevent reversing into itself (cannot go opposite of current direction)
        if (new_direction.x == -self._direction.x and new_direction.y == -self._direction.y):
            return
        # Do not allow zero vector
        if new_direction.x == 0 and new_direction.y == 0:
            return
        self._direction = new_direction

    def move(self) -> None:
        next_head = Point(self.head().x + self._direction.x, self.head().y + self._direction.y)
        self._segments.appendleft(next_head)
        if self._growth_pending > 0:
            self._growth_pending -= 1
        else:
            self._segments.pop()

    def grow(self, amount: int = 1) -> None:
        self._growth_pending += amount

    def collides_with_self(self) -> bool:
        head = self.head()
        # If head position appears again in body
        return any(seg.x == head.x and seg.y == head.y for seg in list(self._segments)[1:])

    def get_direction(self) -> Point:
        return self._direction


class Apple:
    def __init__(self, position: Point):
        self.position = position


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Snake")
        # Fixed-size window; difficulty changes the number of blocks via cell size
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font_main = pygame.font.SysFont("Menlo,Consolas,monospace", 20)
        self.font_big = pygame.font.SysFont("Menlo,Consolas,monospace", 48, bold=True)

        # Set difficulty via menu, then initialize game state
        self.current_difficulty = "hard"
        self.screen_width = SCREEN_WIDTH
        self.screen_height = SCREEN_HEIGHT
        self.cell_size = DIFFICULTIES["hard"]
        self.columns = self.screen_width // self.cell_size
        self.rows = self.screen_height // self.cell_size

        self.select_difficulty()
        self.reset()

    def set_difficulty(self, difficulty_key: str) -> None:
        if difficulty_key not in DIFFICULTIES:
            return
        self.current_difficulty = difficulty_key
        self.screen_width = SCREEN_WIDTH
        self.screen_height = SCREEN_HEIGHT
        self.cell_size = DIFFICULTIES[difficulty_key]
        self.columns = self.screen_width // self.cell_size
        self.rows = self.screen_height // self.cell_size
        # Window size stays the same
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        # Adjust fonts to match difficulty
        main_sz, big_sz = FONT_SIZES.get(difficulty_key, (20, 48))
        self.font_main = pygame.font.SysFont("Menlo,Consolas,monospace", main_sz)
        self.font_big = pygame.font.SysFont("Menlo,Consolas,monospace", big_sz, bold=True)

    def select_difficulty(self) -> None:
        # Simple blocking menu to select difficulty
        selecting = True
        while selecting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit(0)
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE,):
                        pygame.quit()
                        sys.exit(0)
                    if event.key in (pygame.K_1, pygame.K_KP1):
                        self.set_difficulty("easy")
                        selecting = False
                    elif event.key in (pygame.K_2, pygame.K_KP2):
                        self.set_difficulty("medium")
                        selecting = False
                    elif event.key in (pygame.K_3, pygame.K_KP3):
                        self.set_difficulty("hard")
                        selecting = False

            # Draw menu
            self.screen.fill((12, 12, 12))
            title = self.font_big.render("SNAKE", True, COLOR_TEXT)
            subtitle = self.font_main.render("Select difficulty:", True, COLOR_TEXT)
            opt1 = self.font_main.render("1 - Easy (few blocks)", True, COLOR_TEXT)
            opt2 = self.font_main.render("2 - Medium (medium blocks)", True, COLOR_TEXT)
            opt3 = self.font_main.render("3 - Hard (many blocks - current)", True, COLOR_TEXT)
            hint = self.font_main.render("Esc to quit", True, COLOR_TEXT_DIM)

            center_x = self.screen.get_width() // 2
            y = self.screen.get_height() // 2 - 90
            self.screen.blit(title, (center_x - title.get_width() // 2, y))
            y += 60
            self.screen.blit(subtitle, (center_x - subtitle.get_width() // 2, y))
            y += 40
            self.screen.blit(opt1, (center_x - opt1.get_width() // 2, y))
            y += 30
            self.screen.blit(opt2, (center_x - opt2.get_width() // 2, y))
            y += 30
            self.screen.blit(opt3, (center_x - opt3.get_width() // 2, y))
            y += 40
            self.screen.blit(hint, (center_x - hint.get_width() // 2, y))

            pygame.display.flip()
            self.clock.tick(60)

    def reset(self) -> None:
        start_point = Point(self.columns // 2, self.rows // 2)
        self.snake = Snake(start=start_point)
        self.apple = Apple(self._random_empty_cell())
        self.score = 0
        self.high_score = getattr(self, "high_score", 0)
        self.steps_per_second = INITIAL_STEPS_PER_SECOND
        self.is_paused = False
        self.is_game_over = False
        self._movement_accumulator_ms = 0.0

    def _random_empty_cell(self) -> Point:
        occupied = { (p.x, p.y) for p in self.snake.body() } if hasattr(self, 'snake') else set()
        while True:
            x = random.randint(0, self.columns - 1)
            y = random.randint(0, self.rows - 1)
            if (x, y) not in occupied:
                return Point(x, y)

    def _handle_input(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE,):
                    pygame.quit()
                    sys.exit(0)
                if event.key in (pygame.K_p,):
                    if not self.is_game_over:
                        self.is_paused = not self.is_paused
                if event.key in (pygame.K_r,):
                    self.reset()
                # Allow hot-switching difficulty (restarts the game)
                if event.key in (pygame.K_1, pygame.K_KP1):
                    self.set_difficulty("easy")
                    self.reset()
                if event.key in (pygame.K_2, pygame.K_KP2):
                    self.set_difficulty("medium")
                    self.reset()
                if event.key in (pygame.K_3, pygame.K_KP3):
                    self.set_difficulty("hard")
                    self.reset()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.snake.set_direction(Point(0, -1))
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.snake.set_direction(Point(0, 1))
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.snake.set_direction(Point(-1, 0))
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.snake.set_direction(Point(1, 0))

    def _update(self, dt_ms: float) -> None:
        if self.is_paused or self.is_game_over:
            return

        self._movement_accumulator_ms += dt_ms
        step_interval_ms = 1000.0 / self.steps_per_second
        while self._movement_accumulator_ms >= step_interval_ms:
            self._movement_accumulator_ms -= step_interval_ms
            self.snake.move()
            self._handle_collisions_and_scoring()

    def _handle_collisions_and_scoring(self) -> None:
        head = self.snake.head()
        # Wall collision
        if head.x < 0 or head.x >= self.columns or head.y < 0 or head.y >= self.rows:
            self.is_game_over = True
            self.high_score = max(self.high_score, self.score)
            return

        # Self collision
        if self.snake.collides_with_self():
            self.is_game_over = True
            self.high_score = max(self.high_score, self.score)
            return

        # Apple eaten
        if head.x == self.apple.position.x and head.y == self.apple.position.y:
            self.snake.grow(1)
            self.score += 1
            self.apple = Apple(self._random_empty_cell())
            self.steps_per_second = min(MAX_STEPS_PER_SECOND, self.steps_per_second + SPEED_INCREMENT_PER_APPLE)

    def _draw_grid(self) -> None:
        for x in range(0, self.screen_width, self.cell_size):
            pygame.draw.line(self.screen, COLOR_GRID, (x, 0), (x, self.screen_height))
        for y in range(0, self.screen_height, self.cell_size):
            pygame.draw.line(self.screen, COLOR_GRID, (0, y), (self.screen_width, y))

    def _draw_snake(self) -> None:
        # Draw head with a lighter color, body as rounded rectangles
        for index, segment in enumerate(self.snake.body()):
            rect = pygame.Rect(segment.x * self.cell_size, segment.y * self.cell_size, self.cell_size, self.cell_size)
            if index == 0:
                pygame.draw.rect(self.screen, COLOR_SNAKE_HEAD, rect, border_radius=5)
            else:
                pygame.draw.rect(self.screen, COLOR_SNAKE, rect, border_radius=4)

    def _draw_apple(self) -> None:
        rect = pygame.Rect(self.apple.position.x * self.cell_size, self.apple.position.y * self.cell_size, self.cell_size, self.cell_size)
        pygame.draw.rect(self.screen, COLOR_APPLE, rect, border_radius=6)

    def _draw_hud(self) -> None:
        info_left = f"Score: {self.score}   Best: {self.high_score}"
        info_right = f"Speed: {self.steps_per_second:.1f}  (P)ause  (R)estart  Esc Quit"

        text_surface_left = self.font_main.render(info_left, True, COLOR_TEXT)
        text_surface_right = self.font_main.render(info_right, True, COLOR_TEXT_DIM)

        self.screen.blit(text_surface_left, (12, 8))
        self.screen.blit(text_surface_right, (self.screen_width - text_surface_right.get_width() - 12, 8))

        if self.is_paused:
            overlay = self.font_big.render("PAUSED", True, COLOR_TEXT)
            self.screen.blit(overlay, ((self.screen_width - overlay.get_width()) // 2, (self.screen_height - overlay.get_height()) // 2))

        if self.is_game_over:
            overlay = self.font_big.render("GAME OVER", True, COLOR_TEXT)
            hint = self.font_main.render("Press R to restart", True, COLOR_TEXT_DIM)
            hint2 = self.font_main.render("Or press 1/2/3 to change level: Easy / Medium / Hard", True, COLOR_TEXT_DIM)
            center_x = (self.screen_width - overlay.get_width()) // 2
            center_y = (self.screen_height - overlay.get_height()) // 2
            self.screen.blit(overlay, (center_x, center_y - 24))
            self.screen.blit(hint, ((self.screen_width - hint.get_width()) // 2, center_y + 20))
            self.screen.blit(hint2, ((self.screen_width - hint2.get_width()) // 2, center_y + 48))

    def _render(self) -> None:
        self.screen.fill(COLOR_BG)
        self._draw_grid()
        self._draw_snake()
        self._draw_apple()
        self._draw_hud()
        pygame.display.flip()

    def run(self) -> None:
        while True:
            dt_ms = self.clock.tick(60)  # limit to 60 FPS
            self._handle_input()
            self._update(dt_ms)
            self._render()


def main() -> None:
    game = Game()
    game.run()


if __name__ == "__main__":
    main()



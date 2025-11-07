"""High level game management."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import pygame

from piece import Piece, SHAPE_TEMPLATES
from settings import (
    BASE_GRAVITY,
    BLACK,
    CELL_SIZE,
    COLUMNS,
    FPS,
    HARD_DROP_SCORE,
    LEVEL_LINE_REQUIREMENT,
    LINE_SCORES,
    GRAVITY_STEP,
    MIN_GRAVITY,
    OVERLAY_COLOR,
    PLAYFIELD_HEIGHT,
    PLAYFIELD_WIDTH,
    ROWS,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SHADOW_COLOR,
    SIDEBAR_WIDTH,
    SOFT_DROP_SCORE,
    WHITE,
)
from utils import (
    BagRandomiser,
    Grid,
    check_collision,
    clear_lines,
    create_empty_surface,
    draw_blocks,
    draw_grid,
    get_ghost_position,
    hard_drop,
    load_font,
    lock_piece,
    try_move,
    try_rotate,
)


@dataclass
class GameState:
    grid: Grid = field(default_factory=dict)
    active_piece: Optional[Piece] = None
    hold_piece: Optional[str] = None
    hold_locked: bool = False
    next_queue: List[str] = field(default_factory=list)
    score: int = 0
    level: int = 1
    lines_cleared: int = 0
    game_over: bool = False
    paused: bool = False


class Game:
    """Encapsulates the full game loop and rendering logic."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.state = GameState()
        self.randomiser = BagRandomiser()
        self.drop_timer = 0.0
        self.gravity_delay = BASE_GRAVITY
        self.font_medium = load_font(24)
        self.font_large = load_font(32)
        self.overlay_surface = create_empty_surface(SCREEN_WIDTH, SCREEN_HEIGHT)
        self._seed_queue()

    # ------------------------------------------------------------------
    # Game setup helpers
    # ------------------------------------------------------------------
    def _seed_queue(self) -> None:
        while len(self.state.next_queue) < 5:
            self.state.next_queue.append(self.randomiser.next_piece())
        self._spawn_piece()

    def _spawn_piece(self) -> None:
        if not self.state.next_queue:
            self.state.next_queue.append(self.randomiser.next_piece())
        shape = self.state.next_queue.pop(0)
        while len(self.state.next_queue) < 5:
            self.state.next_queue.append(self.randomiser.next_piece())
        piece = Piece(shape=shape, x=COLUMNS // 2 - 2, y=-1)
        if check_collision(piece, self.state.grid):
            self.state.game_over = True
        self.state.active_piece = piece
        self.state.hold_locked = False

    def reset(self) -> None:
        self.state = GameState()
        self.gravity_delay = BASE_GRAVITY
        self.drop_timer = 0.0
        self.overlay_surface = create_empty_surface(SCREEN_WIDTH, SCREEN_HEIGHT)
        self._seed_queue()

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------
    def run(self) -> None:
        """Main game loop which processes events, updates, and draws."""
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            # Collect inputs before updating game logic so pause/quit happen instantly.
            running = self._handle_events()
            if not running:
                break
            if not self.state.paused and not self.state.game_over:
                # Advance gameplay using the elapsed time since the last frame.
                self.update(dt)
            self.draw()
            pygame.display.flip()

    # ------------------------------------------------------------------
    # Event handling
    # ------------------------------------------------------------------
    def _handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_p:
                    self.state.paused = not self.state.paused
                if event.key == pygame.K_r:
                    self.reset()
                if self.state.paused or self.state.game_over:
                    continue
                if event.key in (pygame.K_UP, pygame.K_SPACE):
                    self._hard_drop()
                elif event.key == pygame.K_DOWN:
                    self._soft_drop()
                elif event.key == pygame.K_LEFT:
                    self._move(-1)
                elif event.key == pygame.K_RIGHT:
                    self._move(1)
                elif event.key == pygame.K_z:
                    self._rotate(-1)
                elif event.key == pygame.K_x:
                    self._rotate(1)
                elif event.key == pygame.K_c:
                    self._hold()
        keys = pygame.key.get_pressed()
        if not self.state.paused and not self.state.game_over:
            if keys[pygame.K_DOWN]:
                self._soft_drop(repeat=True)
            if keys[pygame.K_LEFT]:
                self._move(-1)
            elif keys[pygame.K_RIGHT]:
                self._move(1)
        return True

    # ------------------------------------------------------------------
    # Gameplay mechanics
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        self.drop_timer += dt
        # Levels increase gravity by shrinking the time between automatic drops.
        self.gravity_delay = max(MIN_GRAVITY, BASE_GRAVITY - (self.state.level - 1) * GRAVITY_STEP)
        if self.drop_timer >= self.gravity_delay:
            self.drop_timer -= self.gravity_delay
            if not self._move(0, dy=1):
                self._lock_active_piece()

    def _move(self, dx: int, dy: int = 0, *, add_soft_score: bool = False) -> bool:
        if not self.state.active_piece:
            return False
        moved = try_move(self.state.active_piece, self.state.grid, dx, dy)
        if moved:
            self.state.active_piece = moved
            if dy and add_soft_score:
                self.state.score += SOFT_DROP_SCORE * dy
            return True
        return False

    def _soft_drop(self, repeat: bool = False) -> None:
        if self.state.active_piece:
            if not self._move(0, dy=1, add_soft_score=True):
                if not repeat:
                    self._lock_active_piece()

    def _hard_drop(self) -> None:
        if not self.state.active_piece:
            return
        dropped, distance = hard_drop(self.state.active_piece, self.state.grid)
        self.state.active_piece = dropped
        self.state.score += distance * HARD_DROP_SCORE
        self._lock_active_piece()

    def _rotate(self, direction: int) -> None:
        if not self.state.active_piece:
            return
        rotated = try_rotate(self.state.active_piece, self.state.grid, direction)
        if rotated:
            self.state.active_piece = rotated

    def _hold(self) -> None:
        if self.state.hold_locked or not self.state.active_piece:
            return
        current_shape = self.state.active_piece.shape
        if self.state.hold_piece is None:
            # First time holding stores the shape and immediately spawns a new piece.
            self.state.hold_piece = current_shape
            self._spawn_piece()
        else:
            self.state.active_piece = Piece(
                shape=self.state.hold_piece,
                x=COLUMNS // 2 - 2,
                y=-1,
            )
            if check_collision(self.state.active_piece, self.state.grid):
                self.state.game_over = True
            self.state.hold_piece = current_shape
        # Prevent repeated holds without locking first to match modern Tetris rules.
        self.state.hold_locked = True

    def _lock_active_piece(self) -> None:
        if not self.state.active_piece:
            return
        lock_piece(self.state.active_piece, self.state.grid)
        lines_cleared, new_grid = clear_lines(self.state.grid)
        self.state.grid = new_grid
        if lines_cleared:
            # Update score/level based on the amount of lines removed in one lock.
            self._apply_line_clears(lines_cleared)
        self._spawn_piece()

    def _apply_line_clears(self, lines: int) -> None:
        self.state.lines_cleared += lines
        self.state.score += LINE_SCORES.get(lines, 0)
        self.state.level = self.state.lines_cleared // LEVEL_LINE_REQUIREMENT + 1

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def draw(self) -> None:
        self.screen.fill(BLACK)
        playfield_surface = pygame.Surface((PLAYFIELD_WIDTH, PLAYFIELD_HEIGHT))
        playfield_surface.fill(BLACK)
        draw_blocks(playfield_surface, self.state.grid)
        if self.state.active_piece:
            ghost = get_ghost_position(self.state.active_piece, self.state.grid)
            for x, y in ghost.get_blocks():
                if y < 0:
                    continue
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(playfield_surface, SHADOW_COLOR, rect, 1)
            for x, y in self.state.active_piece.get_blocks():
                if y < 0:
                    continue
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(playfield_surface, self.state.active_piece.color, rect)
                pygame.draw.rect(playfield_surface, WHITE, rect, 1)
        draw_grid(playfield_surface)
        self.screen.blit(playfield_surface, (0, 0))
        self._draw_sidebar()
        if self.state.paused:
            self._draw_overlay("Paused")
        if self.state.game_over:
            self._draw_overlay("Game Over — Press R to restart")

    def _draw_sidebar(self) -> None:
        sidebar_rect = pygame.Rect(PLAYFIELD_WIDTH, 0, SIDEBAR_WIDTH, SCREEN_HEIGHT)
        pygame.draw.rect(self.screen, (20, 20, 20), sidebar_rect)
        padding = 16
        x = PLAYFIELD_WIDTH + padding
        y = padding
        self._draw_text("Score", self.font_medium, WHITE, (x, y))
        y += 28
        self._draw_text(str(self.state.score), self.font_large, WHITE, (x, y))
        y += 48
        self._draw_text("Level", self.font_medium, WHITE, (x, y))
        y += 28
        self._draw_text(str(self.state.level), self.font_large, WHITE, (x, y))
        y += 48
        self._draw_text("Lines", self.font_medium, WHITE, (x, y))
        y += 28
        self._draw_text(str(self.state.lines_cleared), self.font_large, WHITE, (x, y))
        y += 48
        self._draw_text("Hold", self.font_medium, WHITE, (x, y))
        y += 28
        self._draw_mini_piece(self.state.hold_piece, (x, y))
        y += 96
        self._draw_text("Next", self.font_medium, WHITE, (x, y))
        y += 24
        for shape in self.state.next_queue[:5]:
            self._draw_mini_piece(shape, (x, y))
            y += 70

    def _draw_mini_piece(self, shape: Optional[str], position: Tuple[int, int]) -> None:
        if not shape:
            return
        matrix = SHAPE_TEMPLATES[shape][0]
        offset_x, offset_y = position
        for row_idx, row in enumerate(matrix):
            for col_idx, value in enumerate(row):
                if value:
                    rect = pygame.Rect(
                        offset_x + col_idx * (CELL_SIZE // 2),
                        offset_y + row_idx * (CELL_SIZE // 2),
                        CELL_SIZE // 2,
                        CELL_SIZE // 2,
                    )
                    pygame.draw.rect(self.screen, Piece(shape, 0, 0).color, rect)
                    pygame.draw.rect(self.screen, WHITE, rect, 1)

    def _draw_text(self, text: str, font: pygame.font.Font, color: Tuple[int, int, int], pos: Tuple[int, int]) -> None:
        surface = font.render(text, True, color)
        self.screen.blit(surface, pos)

    def _draw_overlay(self, message: str) -> None:
        self.overlay_surface.fill((0, 0, 0, 0))
        pygame.draw.rect(self.overlay_surface, OVERLAY_COLOR, (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        text_surface = self.font_large.render(message, True, WHITE)
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.overlay_surface.blit(text_surface, text_rect)
        self.screen.blit(self.overlay_surface, (0, 0))

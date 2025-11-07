"""Helper routines for the Tetris game."""

from __future__ import annotations

import random
from typing import Dict, List, Optional, Tuple

import pygame

from piece import Piece
from settings import (
    CELL_SIZE,
    COLUMNS,
    GRAY,
    LIGHT_GRAY,
    PLAYFIELD_HEIGHT,
    PLAYFIELD_WIDTH,
    ROWS,
)

Grid = Dict[Tuple[int, int], Tuple[int, int, int]]


class BagRandomiser:
    """Implements the 7-bag randomiser used in modern Tetris games."""

    def __init__(self) -> None:
        self.bag: List[str] = []

    def next_piece(self) -> str:
        if not self.bag:
            self.bag = ["I", "O", "T", "S", "Z", "J", "L"]
            random.shuffle(self.bag)
        return self.bag.pop()


def check_collision(piece: Piece, grid: Grid) -> bool:
    """Return True if the piece collides with the field or existing blocks."""
    for x, y in piece.get_blocks():
        if x < 0 or x >= COLUMNS or y >= ROWS:
            return True
        if (x, y) in grid:
            return True
    return False


def lock_piece(piece: Piece, grid: Grid) -> None:
    """Add the blocks from the piece to the grid."""
    for x, y in piece.get_blocks():
        if y >= 0:
            grid[(x, y)] = piece.color


def clear_lines(grid: Grid) -> Tuple[int, Grid]:
    """Remove all filled lines, returning the number of lines cleared and a new grid."""
    lines_cleared = 0
    new_grid: Grid = {}
    for y in range(ROWS - 1, -1, -1):
        row_blocks = [(x, y) for x in range(COLUMNS) if (x, y) in grid]
        if len(row_blocks) == COLUMNS:
            lines_cleared += 1
        else:
            for x, _ in row_blocks:
                new_grid[(x, y + lines_cleared)] = grid[(x, y)]
    return lines_cleared, new_grid


def draw_grid(surface: pygame.Surface) -> None:
    """Render the playfield grid lines."""
    for x in range(COLUMNS + 1):
        pygame.draw.line(
            surface,
            GRAY,
            (x * CELL_SIZE, 0),
            (x * CELL_SIZE, PLAYFIELD_HEIGHT),
            1,
        )
    for y in range(ROWS + 1):
        pygame.draw.line(
            surface,
            GRAY,
            (0, y * CELL_SIZE),
            (PLAYFIELD_WIDTH, y * CELL_SIZE),
            1,
        )


def draw_blocks(surface: pygame.Surface, grid: Grid) -> None:
    """Draw each stored block onto the surface."""
    for (x, y), color in grid.items():
        rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(surface, color, rect)
        pygame.draw.rect(surface, LIGHT_GRAY, rect, 1)


def get_ghost_position(piece: Piece, grid: Grid) -> Piece:
    """Return a copy of the piece dropped until it collides."""
    ghost = piece.clone_with()
    while not check_collision(ghost, grid):
        ghost = ghost.clone_with(y=ghost.y + 1)
    return ghost.clone_with(y=ghost.y - 1)


def load_font(size: int) -> pygame.font.Font:
    """Cache and return pygame fonts using the default font name."""
    return pygame.font.Font(None, size)


def try_move(piece: Piece, grid: Grid, dx: int, dy: int) -> Optional[Piece]:
    """Attempt to move the piece by dx/dy; return the moved piece when valid."""
    moved = piece.clone_with(x=piece.x + dx, y=piece.y + dy)
    if check_collision(moved, grid):
        return None
    return moved


def try_rotate(piece: Piece, grid: Grid, direction: int) -> Optional[Piece]:
    """Attempt to rotate piece, applying simple wall kicks for tight spaces."""
    rotated = piece.rotated(direction)
    for offset_x in (0, -1, 1, -2, 2):
        kicked = rotated.clone_with(x=rotated.x + offset_x)
        if not check_collision(kicked, grid):
            return kicked
    return None


def hard_drop(piece: Piece, grid: Grid) -> Tuple[Piece, int]:
    """Drop a piece to the ghost location, returning the new piece and distance."""
    drop_distance = 0
    dropped = piece.clone_with()
    while True:
        next_piece = dropped.clone_with(y=dropped.y + 1)
        if check_collision(next_piece, grid):
            break
        dropped = next_piece
        drop_distance += 1
    return dropped, drop_distance


def create_empty_surface(width: int, height: int) -> pygame.Surface:
    """Create a transparent surface used for overlays."""
    surface = pygame.Surface((width, height), pygame.SRCALPHA)
    return surface

"""Tetromino definitions and behaviour."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from settings import PIECE_COLORS

# Shape definitions are expressed as 4x4 matrices for each rotation state.
# Using matrices keeps the rotation logic compact and predictable.
SHAPE_TEMPLATES: Dict[str, List[List[List[int]]]] = {
    "I": [
        [
            [0, 0, 0, 0],
            [1, 1, 1, 1],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 0, 1, 0],
            [0, 0, 1, 0],
            [0, 0, 1, 0],
            [0, 0, 1, 0],
        ],
    ],
    "O": [
        [
            [0, 1, 1, 0],
            [0, 1, 1, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ]
    ],
    "T": [
        [
            [0, 1, 0, 0],
            [1, 1, 1, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 1, 0, 0],
            [0, 1, 1, 0],
            [0, 1, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 0, 0, 0],
            [1, 1, 1, 0],
            [0, 1, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 1, 0, 0],
            [1, 1, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 0, 0],
        ],
    ],
    "S": [
        [
            [0, 1, 1, 0],
            [1, 1, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 1, 0, 0],
            [0, 1, 1, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 0],
        ],
    ],
    "Z": [
        [
            [1, 1, 0, 0],
            [0, 1, 1, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 0, 1, 0],
            [0, 1, 1, 0],
            [0, 1, 0, 0],
            [0, 0, 0, 0],
        ],
    ],
    "J": [
        [
            [1, 0, 0, 0],
            [1, 1, 1, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 1, 1, 0],
            [0, 1, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 0, 0, 0],
            [1, 1, 1, 0],
            [0, 0, 1, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 1, 0, 0],
            [0, 1, 0, 0],
            [1, 1, 0, 0],
            [0, 0, 0, 0],
        ],
    ],
    "L": [
        [
            [0, 0, 1, 0],
            [1, 1, 1, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 1, 0, 0],
            [0, 1, 0, 0],
            [0, 1, 1, 0],
            [0, 0, 0, 0],
        ],
        [
            [0, 0, 0, 0],
            [1, 1, 1, 0],
            [1, 0, 0, 0],
            [0, 0, 0, 0],
        ],
        [
            [1, 1, 0, 0],
            [0, 1, 0, 0],
            [0, 1, 0, 0],
            [0, 0, 0, 0],
        ],
    ],
}


@dataclass
class Piece:
    """Represents a tetromino in the playfield."""

    shape: str
    x: int
    y: int
    rotation: int = 0

    @property
    def color(self) -> Tuple[int, int, int]:
        return PIECE_COLORS[self.shape]

    @property
    def matrix(self) -> List[List[int]]:
        rotations = SHAPE_TEMPLATES[self.shape]
        return rotations[self.rotation % len(rotations)]

    def rotated(self, direction: int) -> "Piece":
        """Return a new piece rotated by the given direction (±1)."""
        return Piece(
            shape=self.shape,
            x=self.x,
            y=self.y,
            rotation=(self.rotation + direction) % len(SHAPE_TEMPLATES[self.shape]),
        )

    def get_blocks(self) -> List[Tuple[int, int]]:
        """Return grid coordinates occupied by the piece."""
        blocks: List[Tuple[int, int]] = []
        for row_index, row in enumerate(self.matrix):
            for col_index, value in enumerate(row):
                if value:
                    blocks.append((self.x + col_index, self.y + row_index))
        return blocks

    def get_offset_blocks(self, offset_x: int, offset_y: int) -> List[Tuple[int, int]]:
        """Return positions after applying the provided offsets."""
        return [(x + offset_x, y + offset_y) for x, y in self.get_blocks()]

    def clone_with(self, *, x: int | None = None, y: int | None = None, rotation: int | None = None) -> "Piece":
        """Create a copy with the provided attributes replaced."""
        return Piece(
            shape=self.shape,
            x=x if x is not None else self.x,
            y=y if y is not None else self.y,
            rotation=rotation if rotation is not None else self.rotation,
        )


def create_piece(shape: str, x: int, y: int) -> Piece:
    """Factory helper mainly used in tests and the piece queue."""
    return Piece(shape=shape, x=x, y=y)

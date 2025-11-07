"""Game configuration constants for the Tetris clone."""

import pygame

# Screen configuration
CELL_SIZE = 32
COLUMNS = 10
ROWS = 20
PLAYFIELD_WIDTH = COLUMNS * CELL_SIZE
PLAYFIELD_HEIGHT = ROWS * CELL_SIZE
SIDEBAR_WIDTH = 160
SCREEN_WIDTH = PLAYFIELD_WIDTH + SIDEBAR_WIDTH
SCREEN_HEIGHT = PLAYFIELD_HEIGHT
FPS = 60

# Colours
BLACK = (10, 10, 10)
WHITE = (245, 245, 245)
GRAY = (40, 40, 40)
LIGHT_GRAY = (90, 90, 90)
SHADOW_COLOR = (80, 80, 80)
OVERLAY_COLOR = (0, 0, 0, 160)

# Tetromino colours
PIECE_COLORS = {
    "I": (0, 240, 240),
    "O": (240, 240, 0),
    "T": (160, 0, 240),
    "S": (0, 240, 0),
    "Z": (240, 0, 0),
    "J": (0, 0, 240),
    "L": (240, 160, 0),
}

# Gameplay tuning
LINE_SCORES = {1: 100, 2: 300, 3: 500, 4: 800}
LEVEL_LINE_REQUIREMENT = 10
BASE_GRAVITY = 0.8  # seconds between drops on level 1
GRAVITY_STEP = 0.07  # gravity reduction per level
MIN_GRAVITY = 0.05
SOFT_DROP_SCORE = 1
HARD_DROP_SCORE = 2

FONT_NAME = pygame.font.get_default_font()

# Sound placeholders (paths can be swapped with actual files if available)
SOUND_CONFIG = {
    "move": None,
    "rotate": None,
    "lock": None,
    "line": None,
}

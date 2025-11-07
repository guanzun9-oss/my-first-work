"""Entry point for the pygame Tetris clone."""

from __future__ import annotations

import pygame

from game import Game
from settings import SCREEN_HEIGHT, SCREEN_WIDTH


def main() -> None:
    pygame.init()
    pygame.display.set_caption("Tetris")
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    game = Game(screen)
    game.run()
    pygame.quit()


if __name__ == "__main__":
    main()

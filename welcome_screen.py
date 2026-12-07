"""Defines WelcomeScreen of the game.

Welcome screen of the game displays:
1. Game actors
2. Keys to control digger
3. Players with high score
"""
import pygame

import util

from consts import *

IMG_BY_NAME = util.load_img_by_name(NAMES)


class WelcomeScreen(util.BaseScreen):
    """Welcome screen:
     - displays high scores
     - display legend of actors
     - display control keys
    """
    def __init__(self, screen, score_by_player=None):
        super().__init__(screen)
        if score_by_player is None:
            score_by_player = []
        self.score_by_player = score_by_player

        # create rectables for left and right pannels``
        self.left = pygame.Rect(B_BORDER, SB_HEIGHT, SCREEN_WIDTH / 2 - B_BORDER, B_HEIGHT)
        self.right = pygame.Rect(SCREEN_WIDTH / 2, SB_HEIGHT, SCREEN_WIDTH / 2 - B_BORDER, B_HEIGHT)

    def draw(self):
        """Draw welcome screen"""
        self.screen.fill('black')

        y = SB_HEIGHT / 2
        self.add_text("D I G G E R", TITLE_COLOR, SCREEN_WIDTH / 2, y, ha='c')

        # draw left frame
        pygame.draw.rect(self.screen, "dark red", self.left, width=B_BORDER)
        y += SB_HEIGHT + B_BORDER
        self.add_text("H I G H  S C O R E S", TITLE_COLOR, SCREEN_WIDTH / 4, y, ha='c')

        # draw scores (highest score at the top)
        # score_by_player is a list of tuples (name, score)
        _get_score = lambda t: t[1]
        for (name, score) in sorted(self.score_by_player, key=_get_score, reverse=True):
            y += SB_HEIGHT
            self.add_text(name.upper(), TEXT_COLOR, B_X_OFFSET, y, ha='l')
            self.add_text(f'{score}', TEXT_COLOR, self.left.right - B_X_OFFSET, y, ha='r')

        # draw right frame
        pygame.draw.rect(self.screen, "dark red", self.right, width=B_BORDER)
        y = SB_HEIGHT * 1.5 + B_BORDER
        self.add_text("L E G E N D", TITLE_COLOR, SCREEN_WIDTH * 3 / 4, y, ha='c')
        # draw actors
        for i, n in enumerate(LEGEND_NAMES):
            img = IMG_BY_NAME[n]
            y += SB_HEIGHT
            pos = (SCREEN_WIDTH / 2 + B_X_OFFSET, TILE_HEIGHT * (i + 2))
            self.screen.blit(img, pos)
            self.add_text(n.upper(), TEXT_COLOR, SCREEN_WIDTH / 2 + B_X_OFFSET + img.get_width() + B_X_OFFSET, y, ha='l')

        # add controls
        self.add_text("MOVE: arrows   FIRE: F1   PAUSE: Space   QUIT: Esc", TITLE_COLOR,
                      SCREEN_WIDTH / 2, SCREEN_HEIGHT - SB_HEIGHT / 2)

        pygame.display.update()

    def run(self):
        """Run welcome screen"""
        # Instance of game Clock.  It measures game time in ms
        clock = pygame.time.Clock()
        # KEYDOWN events represent a key press; disable OS-style key repeat.
        pygame.key.set_repeat(0)

        while True:
            clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'QUIT'

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return 'QUIT'

                    return 'PLAY'

            self.draw()

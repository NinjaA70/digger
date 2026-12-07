"""Main digger game loop
"""
import pygame

from consts import *
from welcome_screen import WelcomeScreen
import game_screen


class DiggerGame:
    def __init__(self):
        # create window of size (SCREEN_WIDTH, SCREEN_HEIGHT)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Digger')
        # list of tuples (name, score)
        self.score_by_player = []

        self.welcome_screen = WelcomeScreen(self.screen, self.score_by_player)
        self.game_screen = None

    def play_game(self):
        """Play game"""
        game_state = game_screen.GameState()
        while game_state.get_status() == 'running':
            gc = game_screen.GameScreen(self.screen, game_state)
            gc.run()

            if game_state.get_status() == 'won':
                game_state.game_level += 1
                game_state.init_level()
            elif game_state.get_status() == 'lost':
                # add auto generated player's name and score to list of scores
                self.score_by_player.append(("player_%s" % game_state.game_level, game_state.score))
                break
            elif game_state.get_status() == 'escaped':
                break

    def run(self):
        """Main gampe loop"""
        while True:
            state = self.welcome_screen.run()
            if state == 'QUIT':
                return

            if state == 'PLAY':
                self.play_game()


def main():
    # Initialize pygame
    pygame.init()
    # init fonts
    pygame.font.init()

    game = DiggerGame()
    game.run()


if __name__ == '__main__':
    main()

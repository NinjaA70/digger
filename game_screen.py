"""Defines main game screen

Shows map, digger, monsters, defines interaction between all actors.

Classes:
 - `GameState` --- defines state of the game (it leaves through all levels)
 - `GameScreen` --- class is repsonsible for drawing all actors and parsing events
"""
import pygame
import sys

import map_tool
import actors
import util

from consts import *


class GameState:
    """Contains game state:
     - current game level
     - number of diggers
     - score
     - level specific stats: number of monstors, etc
    """
    def __init__(self, level=0, n_diggers=3):
        self.game_level = level
        self.level = level # id of a map
        self.n_diggers = n_diggers
        self.score = 0
        self.next_digger_score = NEXT_DIGGER_SCORE

        self.init_level()

        # pasue game for this number of seconds (applied after digger is killed)
        self.wait_seconds = 0

    def init_level(self):
        """Initialize level-specific variables"""
        # levels (map id) go in the order 0,1,...,7,8,7,6,...,1,0,1,2...
        period = 2 * N_LEVELS - 2
        self.level = self.game_level % period
        if self.level >= N_LEVELS:
            self.level = period - self.level

        # init other state vars
        self.time_to_fire = 0.0
        self.is_bonus = False
        self.n_monsters = 0
        self.n_killed_monsters = 0
        self.n_max_monsters = 5 + 2 * self.game_level
        self.last_monster_birth = 0
        self.n_emeralds = -1

        self.escaped = False
        self.is_paused = False
        self.is_digger_killed = False

    def get_status(self):
        """Game status"""
        if self.escaped:
            return 'escaped'

        if self.n_diggers == 0:
            return 'lost'

        if (self.n_killed_monsters == self.n_max_monsters) or (self.n_emeralds == 0):
            return 'won'

        return 'running'

    def is_time_for_new_monster(self, time_seconds):
        """Return `True` if it is time to add a new monster"""
        return ((self.n_monsters + self.n_killed_monsters < self.n_max_monsters) and
                (time_seconds >= self.last_monster_birth + MONSTER_TIME_SEP_SECONDS))

    def add_monster(self, map, time_seconds, digger):
        mon = actors.Monster(map, map.img_by_name, birth_time=time_seconds, digger=digger)
        self.last_monster_birth = time_seconds
        self.n_monsters += 1
        return mon

    def add_digger(self, map, time_seconds):
        if self.n_diggers == 0:
            return None
        return actors.Digger(map, map.img_by_name, birth_time=time_seconds, game_state=self)

    def check_fire_monster_collision(self, fires, monsters):
        """Check if any fire hits any monster"""
        for fire in fires:
            if not fire.is_active:
                continue

            hit = False
            i = 0
            while i < len(monsters):
                mon = monsters[i]
                if ((mon.pos[0] == fire.pos[0] and abs(mon.pos[1] - fire.pos[1]) < 0.5 * TILE_HEIGHT) or
                    (mon.pos[1] == fire.pos[1] and abs(mon.pos[0] - fire.pos[0]) < 0.5 * TILE_WIDTH)):
                    hit = True
                    self.n_killed_monsters += 1
                    self.n_monsters -= 1
                    self.score += 1500 if self.is_bonus else 250
                    monsters.pop(i)
                else:
                    i += 1
            if hit:
                fire.is_active = False

    def check_digger_monster_collision(self, digger, monsters):
        """Check if any fire hits any monster"""
        for mon in monsters:
            if ((mon.pos[0] == digger.pos[0] and abs(mon.pos[1] - digger.pos[1]) < 0.9 * TILE_HEIGHT) or
                (mon.pos[1] == digger.pos[1] and abs(mon.pos[0] - digger.pos[0]) < 0.9 * TILE_WIDTH)):
                self.is_digger_killed = True
                self.n_diggers -= 1
                self.wait_seconds = 2

    def check_add_new_digger(self):
        """Checks if new digger should be added"""
        if self.score > self.next_digger_score:
            self.n_diggers += 1
            self.next_digger_score += NEXT_DIGGER_SCORE


class GameScreen(util.BaseScreen):
    """Main game screen:
    - displays the map, monsters, digger, and fires
    - handles user input
    """
    def __init__(self, screen, game_state):
        super().__init__(screen)
        self.game_state = game_state
        self.map = map_tool.Map.from_level(self.game_state.level, self.screen)
        self.monsters = []
        self.digger = None
        self.fires = []

    def draw(self):
        """Draw"""
        self.map.draw(self.game_state, self.time_seconds)

        if self.digger:
            self.digger.draw()

        for mon in self.monsters:
            mon.draw()

        for fire in self.fires:
            fire.draw(self.time_seconds)

        pygame.display.update()

    def move_actors(self):
        """Move all actors (monsters, fire)"""
        # move monsters
        for mon in self.monsters:
            mon.move_one_frame(self.digger)

        # move fire
        for fire in self.fires:
            fire.move_one_frame()

    def run(self):
        """Main gampe loop"""
        running = True

        # Instance of game Clock.  It measures game time in ms
        clock = pygame.time.Clock()
        n_frame = 0
        self.time_seconds = 0
        self.digger = self.game_state.add_digger(self.map, self.time_seconds)

        # KEYDOWN events represent a key press; disable OS-style key repeat.
        pygame.key.set_repeat(0)

        while running:
            # seconds since last run
            dt = clock.tick(FPS) / 1000.0

            if not self.game_state.is_paused:
                # update clock
                n_frame += 1
                self.time_seconds += dt

                self.digger.update_time_to_fire(dt)

            if len(self.fires) > 0 and not self.fires[0].is_active:
                self.fires.pop(0)

            if self.game_state.is_digger_killed:
                self.game_state.wait_seconds = max(self.game_state.wait_seconds - dt, 0)
                if self.game_state.wait_seconds > 0:
                    self.draw()
                    continue
                else:
                    self.digger = self.game_state.add_digger(self.map, self.time_seconds)
                    self.game_state.init_level()
                    self.fires.clear()
                    self.monsters.clear()

            if self.game_state.get_status() in ('won', 'lost'):
                running = False
                break

            # Check events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    self.game_state.escaped = True
                    break

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                        self.game_state.escaped = True
                        break

                    if not self.game_state.is_paused and event.key == pygame.K_SPACE and not getattr(event, 'repeat', False):
                        self.game_state.is_paused = True
                    elif self.game_state.is_paused and event.type == pygame.KEYDOWN:
                        self.game_state.is_paused = False

            if self.game_state.is_paused:
                self.draw()
                continue

            # React of pressed control keys
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                self.digger.move('L')
            elif keys[pygame.K_RIGHT]:
                self.digger.move('R')
            elif keys[pygame.K_UP]:
                self.digger.move('U')
            elif keys[pygame.K_DOWN]:
                self.digger.move('D')
            elif keys[pygame.K_F1]:
                if self.digger.can_fire:
                    if len(self.fires) < 1:
                        self.fires.append(self.digger.fire())

            if (n_frame == 1) or self.game_state.is_time_for_new_monster(self.time_seconds):
                # add a new monster
                mon = self.game_state.add_monster(self.map, self.time_seconds, self.digger)
                self.monsters.append(mon)

            self.move_actors()

            self.game_state.check_fire_monster_collision(self.fires, self.monsters)
            self.game_state.check_digger_monster_collision(self.digger, self.monsters)
            self.game_state.check_add_new_digger()

            self.draw()


###
## Testing
###

def test_game_screen(lvl, draw_grid=False):
    """Test the map tool by displaying the map for level `lvl`."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    game_state = GameState(level=lvl)
    GameScreen(screen, game_state).run()


if __name__ == "__main__":
    # test the map display
    lvl = 0 if len(sys.argv) < 2 else int(sys.argv[1])
    draw_grid = len(sys.argv) > 2 and sys.argv[2] == "--draw-grid"
    test_game_screen(lvl, draw_grid=draw_grid)

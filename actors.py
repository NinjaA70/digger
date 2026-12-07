"""Module that describes monsters
"""
import pygame
import random
import numpy

from consts import *
import util

class Monster:
    """Class that describes and draws monster in the game.

    Monster state:
    - `can_dig`: False for nobbin and True for hobbin
    - `grid_pos=(col, row)`: monster coordinate on a map
    - `pos=(x, y)`: monster coordinate in pixels on the screen
    - `lifetime`: time in seconds since the monster was created
    - `n_meets`: number of times the monster met another monster (hobbin or nobbin)
    - `speed`: speed of the monster in pixels per second
    - `direction`: a direction of the monster's velocity (a unit 2d vector)
    - `distance`: distance (in tiles) passed since last tile
    """
    def __init__(self, map, img_by_name, birth_time, digger):
        """
        Parameters:
        - `map`: an instance of `Map` class
        - `birth_time`: birth time of the monster
        """
        self.map = map
        self.screen = map.screen
        self.img_by_name = img_by_name
        self.birth_time = birth_time

        # init state
        self.can_dig = False
        self.grid_pos = numpy.array([GRID_DIM_X - 1, 0], dtype='i8')
        self.pos = self.map.get_pos(*self.grid_pos)
        self.lifetime = 0
        self.n_meets = 0
        self.speed = MONSTER_SPEED
        self.direction = None
        self.direction = self.get_direction(digger)
        self.distance = 0

    def get_direction(self, digger):
        """Returns direction of the velocity of the monster.  Higher probabilities are given to
        the directions towards the `digger`.
        """
        dir_k2 = self.map.get_direction_k(self.grid_pos)

        # weights for probabilities: prob_k = w_k / w_k.sum()
        w_k = numpy.ones(dir_k2.shape[0])
        # direction backward has weight 0 (unless it is the only choice)
        if (self.direction is not None) and (w_k.size > 1):
            w_k[(dir_k2 == -self.direction[None, :]).all(axis=1)] = 0.0
        # if there are more then 2 directions (one direction is always backward):
        # - add more weights for the directions towards the digger
        # - allow a monster to go backward only if there are more than 3 directions to choose from
        if (digger is not None) and (w_k.size > 2):
            dir_to_digger_2 = numpy.sign(digger.grid_pos - self.grid_pos)
            # add 0.3 to directions towards the digger
            numpy.add.at(w_k, dir_k2[:, 0] == dir_to_digger_2[0], MONSTER_TO_DIGGER_ATTRACTION)
            numpy.add.at(w_k, dir_k2[:, 1] == dir_to_digger_2[1], MONSTER_TO_DIGGER_ATTRACTION)

        assert w_k.sum() > 0
        prob_k = w_k / w_k.sum()
        k_idx = numpy.random.choice(numpy.arange(dir_k2.shape[0]), p=prob_k)

        if IS_DEBUG and len(dir_k2) > 1:
            print(f"{self.grid_pos = };  {dir_k2 = }; chose {k_idx = }")
        return dir_k2[k_idx]

    def move_one_frame(self, digger):
        """Move monster
        """
        if self.distance >= 1:
            # update grid position
            self.grid_pos += self.direction
            self.pos = self.map.get_pos(*self.grid_pos)
            self.direction = self.get_direction(digger)
            self.distance = 0

        if self.distance < 1:
            self.distance += self.speed
            self.pos = self.map.get_pos(*self.grid_pos) + self.direction * self.distance * TILE_PX

    def draw(self):
        """Draw monster at (x, y) with name"""
        name = 'hobbin' if self.can_dig else 'nobbin'
        img = self.img_by_name[name]
        self.screen.blit(img, self.pos)


class Digger:
    """Class that describes and draws digger.

    Digger state:
    - `can_fire`: True if can fire
    - `grid_pos=(col, row)`: digger's coordinate on a map
    - `pos=(x, y)`: digger's coordinate in pixels on the screen
    - `time_to_fire`: time in seconds for reloading
    - `speed`: speed of the monster in pixels per second
    - `direction`: a direction of the diggers's velocity (unit 2d vector)
    - `distance`: distance (in tiles) passed since last tile
    """

    def __init__(self, map, img_by_name, birth_time, game_state):
        """
        Parameters:
        - `map`: an instance of `Map` class
        - `birth_time`: birth time of the monster
        """
        self.map = map
        self.screen = map.screen
        self.img_by_name = img_by_name
        self.add_rotated_imgs()
        self.birth_time = birth_time
        self.game_state = game_state
        self.game_state.time_to_fire = 0.0

        # init state
        self.grid_pos = numpy.array([7, GRID_DIM_Y - 1], dtype='i8')
        self.pos = self.map.get_pos(*self.grid_pos)
        self.speed = DIGGER_SPEED

        self.dir_char = 'R'
        self.dir_by_char = {'L': numpy.array([-1, 0], 'i8'),
                            'R': numpy.array([1, 0], 'i8'),
                            'U': numpy.array([0, -1], 'i8'),
                            'D': numpy.array([0, 1], 'i8')}
        self.distance = 0

    def add_rotated_imgs(self):
        """Add images of digger rotated on 90 and -90 degrees, and flipped horizontally"""
        for name in ['digger', 'digger_no']:
            orig_img = self.img_by_name[name]
            self.img_by_name[f"{name}_R"] = orig_img
            self.img_by_name[f"{name}_U"] = pygame.transform.rotate(orig_img, 90)
            self.img_by_name[f"{name}_D"] = pygame.transform.rotate(orig_img, -90)
            self.img_by_name[f"{name}_L"] = pygame.transform.flip(orig_img, True, False)

    def can_move(self, dir):
        """Return True if digger can move in `dir` direction"""
        new_grid_pos = self.grid_pos + dir
        return (0 <= new_grid_pos[0] < self.map.n_cols) and (0 <= new_grid_pos[1] < self.map.n_rows)

    def move(self, dir_char):
        """Move digger in `dir_char` direction (one of 'L', 'R', 'U', 'D')
        """
        # if the digger has moved one tile in the saved direction or
        # if the digger has changed direction but has moved some distance in the saved direction
        # => update grid position and reset distance
        new_dir = self.dir_by_char[dir_char]
        cur_dir = self.dir_by_char[self.dir_char]
        if (self.distance >= 1) or (self.dir_char != dir_char and self.distance > 0):
            # update grid position
            self.grid_pos += self.dir_by_char[self.dir_char]

            # Check if tag is emerald => collect it
            cur_tag = self.map.map_cr[self.grid_pos[0], self.grid_pos[1]]
            if cur_tag == 'C':
                self.game_state.score += 25
                self.map.map_cr[self.grid_pos[0], self.grid_pos[1]] = ' '
            elif cur_tag == 'B':
                self.game_state.score += 500
                self.map.map_cr[self.grid_pos[0], self.grid_pos[1]] = ' '

            # update map: digger digs tunnel under itself
            tag = 'H' if self.dir_char in 'LR' else 'V'
            self.map.update_tile(*self.grid_pos, tag)

            # update position in pixels
            self.pos = self.map.get_pos(*self.grid_pos)
            if (new_dir == -cur_dir).all():
                # position is counted from another grid point
                # update distance, so that digger's position is preserved
                self.distance = max(1 - self.distance, 0)
            else:
                self.distance = 0

        # apply new move
        dir = self.dir_by_char[dir_char]
        if self.dir_char == dir_char:
            # continue moving in the same direction
            if (self.distance < 1) and self.can_move(dir):
                self.distance += self.speed
                self.pos = self.map.get_pos(*self.grid_pos) + dir * self.distance * TILE_PX
        else:
            # change direction
            assert self.distance >= 0

            self.dir_char = dir_char
            if self.can_move(dir):
                self.distance += self.speed
                self.pos = self.map.get_pos(*self.grid_pos) + dir * self.distance * TILE_PX

    def draw(self):
        """Draw digger at (x, y) with name"""
        # 1. before drawing the digger we need to dig (draw) tunnel under the digger
        tag = 'H' if self.dir_char in 'LR' else 'V'
        ref_pos = self.map.get_pos(*self.grid_pos)
        self.map.tunnel_obj.draw_tile(self.pos[0], self.pos[1], tag, ref_pos=ref_pos)

        # 2. draw digger
        name = '%s_%s' % ('digger' if self.can_fire else 'digger_no', self.dir_char)
        if self.game_state.is_digger_killed:
            if f"{name}_grey" not in self.img_by_name:
                self.img_by_name[f"{name}_grey"] = util.to_greyscale(self.img_by_name[name])
            name = "%s_grey" % name

        img = self.img_by_name[name]
        self.screen.blit(img, self.pos)

    @property
    def can_fire(self):
        """Return True if digger can fire"""
        return self.game_state.time_to_fire == 0

    def fire(self):
        """Creates a firball at the digger's position and returns it"""
        self.game_state.time_to_fire = FIRE_RELOAD_TIME
        return Fire(self.map, self.img_by_name, self)

    def update_time_to_fire(self, dt):
        """Update time to fire"""
        if self.game_state.time_to_fire > 0:
            self.game_state.time_to_fire = max(0, self.game_state.time_to_fire - dt)


class Fire:
    """Class that describes and draws fire.

    Fire state:
    - `grid_pos=(col, row)`: fire's coordinate on a map
    - `pos=(x, y)`: fire's coordinate in pixels on the screen
    """

    def __init__(self, map, img_by_name, digger):
        """
        Parameters:
        - `map`: an instance of `Map` class
        - `birth_time`: birth time of the monster
        """
        self.map = map
        self.screen = map.screen
        self.img_by_name = img_by_name
        self.grid_pos = digger.grid_pos.copy()
        self.pos = digger.pos.copy()
        self.speed = FIRE_SPEED
        self.direction = digger.dir_by_char[digger.dir_char]
        self.distance = digger.distance
        self.is_active = True

    def can_move(self, dir):
        """Return True if digger can move in `dir` direction"""
        new_grid_pos = self.grid_pos + dir
        if not ((0 <= new_grid_pos[0] < self.map.n_cols) and (0 <= new_grid_pos[1] < self.map.n_rows)):
            return False

        new_tag = self.map.map_cr[new_grid_pos[0], new_grid_pos[1]]
        return new_tag in ['H', 'V', 'S']

    def move_one_frame(self):
        """Move fire one frame"""
        if self.distance >= 1:
            # update grid position
            if self.can_move(self.direction):
                self.grid_pos += self.direction
                self.pos = self.map.get_pos(*self.grid_pos)
                self.distance = 0
            else:
                self.is_active = False

        if self.distance < 1:
            self.distance += self.speed
            self.pos += self.direction * self.speed * TILE_PX

    def draw(self, time_seconds):
        """Draw fire at (x, y)"""
        if self.is_active:
            # rotate fire with time
            angle = (time_seconds * FIRE_ROTATION_SPEED) % 360
            original = self.img_by_name['fire']
            # pygame enlarges the surface to fix the rotated surface
            rotated = pygame.transform.rotate(original, angle)

            # => create rectange of the original size
            original_rect = original.get_rect(topleft=self.pos)
            # place (enlarged) rotated image in the center of new rectangle
            rotated_rect = rotated.get_rect(center=original_rect.center)
            self.screen.blit(rotated, rotated_rect.topleft)

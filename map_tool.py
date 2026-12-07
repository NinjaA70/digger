"""Level Configuration

- Each map is a 2D array (n_row, n_cols) = (10, 15) consising of tiles.
- Each tile has dimension of (50, 50) pixels.
- Tile can be one of the following types:
    - 'H' = horizontal tunnel (□) 
    - 'V' = vertical tunnel □ 
    - 'S' = spot = H+V (circle)
    - 'B' = gold
    - 'C' = emerald
    - ' ' = empty space

Main functions:
- `test_map_tool(lvl)`: Tests the map tool by displaying the map for a specific level.

Main classes:
- `Map`: Class that displays map from text description.

To test this module run:
python map_tool.py <lvl>
"""
import sys
import pygame
import numpy

from consts import *
import util

class Map(util.BaseScreen):
    """Class that displays map from text description"""

    def __init__(self, screen, map_cr, img_by_name, draw_grid=False):
        """
        Parameters:
         - `screen`: an instance of pygame screen
         - `map_cr`: 2D array of characters describing map.
           Each character represents a tile (see module doc)
         - `img_by_name`: dict with loaded images for gold, emerald, etc.
        """
        super().__init__(screen)
        # transform map to objects
        self.map_cr = map_cr
        self.n_cols, self.n_rows = map_cr.shape
        self.img_by_name = img_by_name
        self.bk_img = create_wave_tile(TILE_WIDTH, TILE_HEIGHT, n_waves=2, n_stripes=4)
        # tunnel_obj is responsible for drawing tunnels
        self.tunnel_obj = Tunnel(screen)
        # draw grid for debugging
        self.draw_grid = draw_grid

    @classmethod
    def from_level(cls, level, screen, is_debug=False, **kwargs):
        """Initializes class from level"""
        tags = util.load_levels("levels.txt")
        map_cr = tags[level]
        if is_debug:
            print(f"\nMap for the level {level}, shape {map_cr.T.shape}:")
            print(map_cr.T)

        img_by_name = util.load_img_by_name(NAMES)
        return cls(screen, map_cr, img_by_name, **kwargs)

    def get_pos(self, col, row):
        """Returns corrdinates of the top left corner of the tile on the screen"""
        return numpy.array([SCREEN_X_OFFSET + col * TILE_WIDTH,
                            SCREEN_Y_OFFSET + SB_HEIGHT + row * TILE_HEIGHT], dtype='f8')

    def get_direction_k(self, grid_pos):
        """Returns list of directions in which one can move from `grid_pos`.  Directions
        are specified by unit vectors, e.g. (1, 0) - move right, (-1, 0) move left, etc.

        >>> map = Map.from_level(0, None)
        >>> d = lambda c, r: numpy.array(map.get_direction_k(numpy.array([c, r], dtype='i8')))
        >>> d(14, 0)
        array([[-1,  0]])
        >>> d(10, 0)
        array([[1, 0],
               [0, 1]])
        >>> d(10, 9)
        array([[-1,  0],
               [ 0, -1]])
        >>> d(8, 9)
        array([[ 1,  0],
               [-1,  0]])
        >>> d(4, 9)
        array([[ 1,  0],
               [ 0, -1]])
        >>> d(4, 7)
        array([[-1,  0],
               [ 0,  1]])
        
        """
        c, r = grid_pos
        cur_tag = self.map_cr[c, r]

        def get_allowed_moves(hor_or_ver, allowed_new_tags):
            """Returns list of allowed directions"""
            dir_k = []
            for delta in [1, -1]:
                if hor_or_ver == 'hor':
                    if 0 <= c + delta < self.n_cols:
                        new_tag = self.map_cr[c + delta, r]
                        if new_tag in allowed_new_tags:
                            dir_k.append(numpy.array([delta, 0], dtype='i8'))
                elif hor_or_ver == 'ver':
                    if 0 <= r + delta < self.n_rows:
                        new_tag = self.map_cr[c, r + delta]
                        if new_tag in allowed_new_tags:
                            dir_k.append(numpy.array([0, delta], dtype='i8'))

            return dir_k

        dir_k = []
        if cur_tag == 'H':
            dir_k += get_allowed_moves('hor', 'SVH')
            dir_k += get_allowed_moves('ver', 'SV')
        elif cur_tag == 'V':
            dir_k += get_allowed_moves('hor', 'SH')
            dir_k += get_allowed_moves('ver', 'SVH')
        elif cur_tag == 'S':
            dir_k += get_allowed_moves('hor', 'SVH')
            dir_k += get_allowed_moves('ver', 'SVH')

        #print(f"{cur_tag = } ", dir_k)
        dir_k = numpy.array(dir_k, dtype='i8')
        assert len(dir_k) > 0
        return dir_k

    def draw_status_bar(self, game_state=None):
        """Draw status bar"""
        pygame.draw.rect(self.screen, "black", (0, 0, SCREEN_WIDTH, SB_HEIGHT))
        if game_state is not None:
            if game_state.is_paused:
                self.add_text("Press Any Key to Resume", 'greenyellow', SCREEN_WIDTH / 2, SB_HEIGHT / 2)
            else:
                # draw score
                text = self.add_text("%05d" % game_state.score, TITLE_COLOR,
                                     SCREEN_X_OFFSET, SB_HEIGHT / 2, ha='l')

                # draw available digger icons
                x0 = text.get_width() + SCREEN_X_OFFSET + B_X_OFFSET
                for i in range(game_state.n_diggers - 1):
                    self.screen.blit(self.img_by_name['digger'], (x0 + i * TILE_WIDTH, 0))

                # draw time to fire
                x0 = SCREEN_WIDTH / 2
                if 'fire_grey' not in self.img_by_name:
                    self.img_by_name['fire_grey'] = util.to_greyscale(self.img_by_name['fire'])
                self.screen.blit(self.img_by_name['fire' if game_state.time_to_fire == 0 else 'fire_grey'], (x0, 0))
                x0 += TILE_WIDTH
                text = self.add_text("%3.01f s" % game_state.time_to_fire, TITLE_COLOR, x0, SB_HEIGHT / 2, ha='l')

                # draw number of killed monsters
                x0 += text.get_width() + B_X_OFFSET
                if 'nobbin_grey' not in self.img_by_name:
                    self.img_by_name['nobbin_grey'] = util.to_greyscale(self.img_by_name['nobbin'])
                self.screen.blit(self.img_by_name['nobbin_grey'], (x0, 0))
                x0 += TILE_WIDTH
                text = self.add_text("%02d" % game_state.n_killed_monsters, TITLE_COLOR, x0, SB_HEIGHT / 2, ha='l')

                # draw number of monsters to be kill
                x0 += text.get_width() + B_X_OFFSET
                self.screen.blit(self.img_by_name['nobbin'], (x0, 0))
                x0 += TILE_WIDTH
                text = self.add_text("%02d" % (game_state.n_max_monsters - game_state.n_killed_monsters),
                                     TITLE_COLOR, x0, SB_HEIGHT / 2, ha='l')


    def draw(self, game_state=None, time_seconds=0):
        """Draw the map"""
        # 1. draw background
        for r in range(-1, self.n_rows + 1):
            for c in range(-1, self.n_cols + 1):
                self.screen.blit(self.bk_img, self.get_pos(c, r))

        # 2. draw status bar
        self.draw_status_bar(game_state)

        # 3. draw tiles
        for c, row_r in enumerate(self.map_cr):
            for r, tag in enumerate(row_r):
                pos = self.get_pos(c, r)

                if tag in ('H', 'V', 'S'):
                    self.tunnel_obj.draw_tile(pos[0], pos[1], tag)
                elif tag == 'B':
                    # draw gold
                    self.screen.blit(self.img_by_name['gold'], pos)
                elif tag == 'C':
                    # draw emerald
                    self.screen.blit(self.img_by_name['emerald'], pos)
                else:
                    # empty space, do nothing
                    pass

        # 4. draw grid on top of the tiles
        if self.draw_grid:
            self.draw_tile_grid()

    def draw_tile_grid(self, color=(0, 0, 0)):
        """Plot a 1-pixel grid on the tile's edges."""
        # Horizontal edges
        for r in range(self.n_rows + 1):
            pygame.draw.line(self.screen, color, self.get_pos(0, r), self.get_pos(self.n_cols, r), 1)

        # Vertical edges
        for c in range(self.n_cols + 1):
            pygame.draw.line(self.screen, color, self.get_pos(c, 0), self.get_pos(c, self.n_rows), 1)

    def update_tile(self, col, row, new_tag):
        """Update the tile at (col, row) with the new tag"""
        tag = self.map_cr[col, row]
        #print(tag, new_tag)
        if tag == 'S':
            # keep it as 'S'
            new_tag = 'S'
        elif (tag == 'H' and new_tag == 'V') or (tag == 'V' and new_tag == 'H'):
            # if we are changing H to V or V to H => change to S
            new_tag = 'S'

        self.map_cr[col, row] = new_tag


class Tunnel:
    """Helper class to draw tunnels on the map"""

    def __init__(self, screen):
        self.screen = screen
        self.tunnel_surfs = util.load_tunnel_surfs()

    def draw_one(self, x, y, tag):
        """Draw tunnel at (x, y) with tag"""
        if tag in self.tunnel_surfs:
            surf, step = self.tunnel_surfs[tag]
            self.screen.blit(surf, (x, y))

    def draw_tile(self, x, y, tag, ref_pos=None):
        """Draw tile at (x, y) with tag. We need to repeat the tunnel surface several
        times.

        Parameters:
         - x, y: top-left corner of the tile
         - ref_pos: reference position of the tile (used to adjust offset of the tunnel surface)
        """
        assert tag in ('H', 'V', 'S'), f"Invalid tag {tag=}"

        if tag in ('H', 'S'):
            surf, step = self.tunnel_surfs['H']
            offset = (surf.get_width() - step) / 2
            if ref_pos is not None:
                offset += (x - ref_pos[0]) % step
            for k in range(0, TILE_WIDTH, step):
                self.screen.blit(surf, (x - offset + k, y))

        if tag in ('V', 'S'):
            surf, step = self.tunnel_surfs['V']
            offset = (surf.get_height() - step) / 2
            if ref_pos is not None:
                offset += (y - ref_pos[1]) % step
            for i in range(0, TILE_HEIGHT, step):
                self.screen.blit(surf, (x, y - offset + i))


###
## Helper functions
###

def create_wave_tile(width, height, n_waves, n_stripes=3):
    """Generate wave tile like in original differ."""
    if width < 2:
        raise ValueError("width must be at least 2")

    array = numpy.zeros((width, height, 3), dtype=numpy.uint8)

    DARK_RED = numpy.array([130, 0, 0], dtype=numpy.uint8)
    BROWN = numpy.array([135, 75, 0], dtype=numpy.uint8)

    x = numpy.arange(width)[:, None]
    y = numpy.arange(height)[None, :]

    # width - 1 makes the first and last columns periodic endpoints.
    stripe_period = height / n_stripes
    stripe_half = stripe_period / 2.5
    wave_amplitude = stripe_period / 5

    phase = x * (2 * numpy.pi * n_waves / (width - 1))
    wave_offset = wave_amplitude * numpy.sin(phase)

    offset_y = (y + wave_offset) % stripe_period
    red_mask = offset_y < stripe_half

    array[red_mask] = DARK_RED
    array[~red_mask] = BROWN

    return pygame.surfarray.make_surface(array)


###
## Testing
###

def run_map_tool_test(lvl, draw_grid=False):
    """Test the map tool by displaying the map for level `lvl`."""
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    map_ = Map.from_level(lvl, screen, draw_grid=draw_grid, is_debug=True)
    map_.draw()
    pygame.display.update()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                exit()


if __name__ == "__main__":
    # test the map display
    lvl = 0 if len(sys.argv) < 2 else int(sys.argv[1])
    draw_grid = len(sys.argv) > 2 and sys.argv[2] == "--draw-grid"
    run_map_tool_test(lvl, draw_grid=draw_grid)

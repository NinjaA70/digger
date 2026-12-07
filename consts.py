"""Constants that define and control the game
"""
import numpy

SCALE = 3
TILE_WIDTH = 20 * SCALE
TILE_HEIGHT = 18 * SCALE
TILE_PX = numpy.array([TILE_WIDTH, TILE_HEIGHT], dtype='i8')
GRID_DIM_X = 15
GRID_DIM_Y = 10
SCREEN_X_OFFSET = 10 * SCALE
SCREEN_Y_OFFSET = 7 * SCALE
# hight of status bar
SB_HEIGHT = TILE_HEIGHT
SCREEN_WIDTH = TILE_WIDTH * GRID_DIM_X + 2 * SCREEN_X_OFFSET
SCREEN_HEIGHT = TILE_HEIGHT * GRID_DIM_Y + 2 * SCREEN_Y_OFFSET + SB_HEIGHT

N_LEVELS = 8
NAMES = ('nobbin', 'hobbin', 'digger', 'digger_no', 'fire', 'gold', 'gold_open', 'emerald', 'bonus')
LEGEND_NAMES = ('nobbin', 'hobbin', 'digger', 'gold', 'emerald', 'bonus')

FPS = 60

# speed in tiles per frame
# - 1 tile per second at FPS = 30
MONSTER_SPEED = 1.0 / 30.0
MONSTER_TIME_SEP_SECONDS = 3.0
# additional weight for choosing direction towards the digger
MONSTER_TO_DIGGER_ATTRACTION = 0.4

# digger
DIGGER_SPEED = 0.9 * MONSTER_SPEED
# add new digger for every NEXT_DIGGER_SCORE scores
NEXT_DIGGER_SCORE = 20_000
FIRE_RELOAD_TIME = 2 * MONSTER_TIME_SEP_SECONDS  # seconds
FIRE_SPEED = 2 * MONSTER_SPEED
# degrees per second
FIRE_ROTATION_SPEED = 360

# Gold Bag
GOLD_BAG_SHAKING_TIME = 1.5
GOLD_BAG_SPEED = MONSTER_SPEED * 2

# Screen
FONT_SIZE = 35
FONT_NAME = 'Copperplate Gothic'
#FONT_NAME = 'Kristen ITC'
#FONT_NAME = 'Cascadia Mono'

TITLE_COLOR = 'yellow' #'greenyellow'
TEXT_COLOR = 'indianred'

# size of main table
B_HEIGHT = SCREEN_HEIGHT - 2 * SB_HEIGHT
B_BORDER = 6
B_X_OFFSET = FONT_SIZE
B_Y_OFFSET = FONT_SIZE / 2

# Debugging
IS_DEBUG = False
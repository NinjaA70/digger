"""Shared helper functions and classes

Classes:
- `BasecScreen` --- base class for Screens

Functions to work with images
- `load_img_by_name` --- loads actror png files as pygame surfaces
- `get_surface_from_mask` --- converts a 2-dimensional boolean mask into pygame surface.
- `to_greyscale` --- converts colorfull pygame surface into grey surface.

Functions to work with text config files:
- `load_levels` --- Loads maps for each level from a text file.
- `load_tunnel_surfs` --- loads tunnel masks from a text file
"""
import pygame
import numpy
import os

from consts import *


class BaseScreen:
    """Base class for Screen.  Adds method `add_text` for displaying text.
    """
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont(FONT_NAME, FONT_SIZE)

    def add_text(self, s, color, x, y, ha='c'):
        """Draw string `s` at (x, y) with horizontal alignment `ha` ('c', 'l', 'r')
        and vertical alginment `center`.
        """
        text = self.font.render(s, 1, color)
        if ha == 'c':
            # (x, y) mean center
            self.screen.blit(text, (x - text.get_width() / 2, y - text.get_height() / 2))
        elif ha == 'l':
            # (x, y) mean left side
            self.screen.blit(text, (x, y - text.get_height() / 2))
        elif ha == 'r':
            # (x, y) mean right side
            self.screen.blit(text, (x - text.get_width(), y - text.get_height() / 2))
        else:
            raise NotImplementedError(f'Alignment {ha=} is not implemented')

        return text


###
##  Functions to work with images
###


def load_img_by_name(names, scale_mult=0.85):
    """Load images, scale and centr them on tile surfaces."""
    img_by_name = {}

    for name in names:
        fname = os.path.join("orig_digger_icons", f"{name}.png")
        image = pygame.image.load(fname)

        # The two steps below are needed because the images for Digger actor were taken
        # using Windows snipping tool and edited in Paint.  It was hard to make them the same size,
        # so we scale and center them to fit into the tile size.

        # 1. Rescale the image to fit into a fraction of the tile size
        scaled_size = (int(TILE_WIDTH * scale_mult), int(TILE_HEIGHT * scale_mult))
        scaled_image = pygame.transform.smoothscale(image, scaled_size)

        # 2. Create a transparent tile-sized surface and center the scaled image.
        tile_image = pygame.Surface((TILE_WIDTH, TILE_HEIGHT), pygame.SRCALPHA)
        pos = ((TILE_WIDTH - scaled_size[0]) // 2, (TILE_HEIGHT - scaled_size[1]) // 2)
        tile_image.blit(scaled_image, pos)

        img_by_name[name] = tile_image

    return img_by_name


def get_surface_from_mask(mask_ik, color=0):
    """Return pygame surface from a boolean mask."""
    height, width = mask_ik.shape

    # create transparent surface of size (width, height)
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    # fill color with black
    pixels = pygame.surfarray.pixels3d(surf)
    pixels[:] = color

    # fill alpha with:
    # - 255 (opaque) where mask_ik is True
    # - 0 (transparent) where mask_ik is False
    alpha = pygame.surfarray.pixels_alpha(surf)
    alpha[:] = numpy.where(mask_ik.T, 255, 0)

    # scale the surface by SCALE factor
    return pygame.transform.scale(surf, (width * SCALE, height * SCALE))


def to_greyscale(image):
    """Return a grayscale copy of a Pygame surface while preserving alpha."""
    gray_image = image.copy()
    rgb_xy3 = pygame.surfarray.pixels3d(gray_image)

    mult_3 = numpy.array([299, 587, 114], dtype=numpy.uint32)
    gray_xy = rgb_xy3.dot(mult_3).astype('uint32') // 1000
    rgb_xy3[:] = gray_xy[:, :, None]
    return gray_image


###
## Functions to parse text files with map and tunnel
###

def load_levels(fname):
    """Loads maps for each level from the text file.
    Special comment lines start with #@.
    """
    shape = None
    tags = []

    # parsing state:
    # - lvl is not None means that we are parsing map for level no. lvl
    # - tag_rc is map of the level
    lvl, tag_rc, r = None, None, 0
    with open(fname, encoding='latin-1') as fh:
        for line in fh:
            line = line.rstrip('\n')  # remove \n at the end of line

            if line.startswith('#@shape'):
                shape = eval(line[len('#@shape '):])
            elif line.startswith('#@level'):
                if tag_rc is not None:
                    # save previous map
                    tags.append(tag_rc.T)
                    tag_rc = None

                # reset parsing state (create new empty map)
                lvl = int(line[len('#@level '):])
                # array of shape (10x15) filled with ' ' =
                tag_rc = numpy.full(shape, ' ', dtype='U1')
                r = 0
            elif line.startswith('#'):
                # a comment
                continue
            else:
                assert lvl is not None
                # read line no. i of the map for lvl
                assert tag_rc is not None

                for c, tag in enumerate(line):
                    tag_rc[r, c] = tag
                r += 1

    if tag_rc is not None:
        # store transposed tag_rc because x-corrdiante is column, y-coordinate is row
        tags.append(tag_rc.T)

    return tags


def load_tunnel_surfs(fname='tunnel_shapes.txt'):
    """Read tunnel masks from a text file `fname` and return a dict with surfaces by name."""
    surf_by_name = {}

    def mask_iter(fh):
        """Iterate over masks in the file and yield (name, mask_ik, step)"""
        # parsing states
        name, shape = None, None
        mask_ik, i, step = None, 0, 0
        for line in fh:
            line = line.rstrip('\n')
            if line.startswith('#@name'):
                # name of the shape
                if name is not None:
                    # yield previous state
                    yield (name, mask_ik, step)

                # parse new shape name and reset parsing state
                name = line[len('#@name '):]
                mask_ik, i, step = None, 0, 0
            elif line.startswith('#@shape'):
                shape = eval(line[len('#@shape '):])
                mask_ik = numpy.zeros(shape, dtype='?')
            elif line.startswith('#@step'):
                step = int(line[len('#@step '):])
            elif line.startswith('#'):
                # a comment
                continue
            else:
                assert mask_ik is not None
                # read line no. i of the shape for name
                for k, c in enumerate(line):
                    mask_ik[i, k] = (c == '1')
                i += 1

        if (name is not None) and (mask_ik is not None):
            yield (name, mask_ik, step)

    with open(fname, 'r', encoding='latin-1') as fh:
        for name, mask_ik, step in mask_iter(fh):
            surf_by_name[name] = (get_surface_from_mask(mask_ik), step * SCALE)

    return surf_by_name        

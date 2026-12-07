# Package Overview
The package `digger` consists of the following modules and files:
1. `digger.py` --- the driver of the game (it calls all the module below). The game Digger consists of two screens the `WelcomeScreen` that provides description of the game and the `GameScreen` that runs the game itself.  The driver `digger.py` is essentially switching betweeen these two screens.
2. `welcome_screen.py` --- implementation of `WelcomeScreen`.  It introduces main game characters, shows names of players with top scores, displays control keys.
2. `game_screen.py` --- implementation of `GameScreen`.  It displays the map and all movable charcters on it (digger, monsters), and responds on control keys.
3. `map_tool.py` --- the module that draws game map (tunnels, emeralds, gold bags).
4. `consts.py` --- contains all constants that control the appearance and run of the game.
5. `actors.py` --- defines movable game objects (actors): `Monster`, `Digger`, `Fire`.
6. `util.py` --- various common helper functions.
7. `levels.txt` --- text file that described maps (location of tunnels, emeralds, and gold bags) for all 8 levels of the game.
8. `tunnel_shapes.txt` --- define masks (black and white images) that can be repeated to produce horizontal and vertical tunnels.
9. `orig_digger_icons` --- directory with `.png` icons of the main characters.

# Key Design Descisions and Challenges
This is the first time I have ever wrote a game from beginning to end. So, my design descisions are most likely not optimal. Moreover, I had to change some of them while I was writing more and more code.

I started the implemntation of the game from coding static objects (e.g. welcome screen and game map). Later I added monsters and digger independently.  And, finally, I added interactions between all the actors and objects. Below I describe the main design descisions.

## Game Constants
To simplify tunning and later modification of the game I decided to define all improtant constants in a dedicated module `consts.py`.

## Game Setup and Visualization
### Tile size
The original digger game is defined on the map that consists of 10x15 tiles (10 rows and 15 columns).  Each tile has a size of 20x18 pixels.  I decided to keep the same sizes.  Of course, 20x18 pixels is barely visible on the modern high resolution screens, therefore I introduced a scaling factor `SCALE=3` (in `consts.py`).  All sizes in pixels in the game are multiples of `TILE_WIDTH = 20 * SCALE` and `TILE_HIGHT = 18 * SCALE`.  Therefore, I can easily magnify the game screen by changing just a single constant `SCALE`.

### Icons
For the first pass, I decided to use the original icons for the game characters. I snipped them using Windows snipping tool from the original digger game [link](https://www.playdosgames.com/play/digger/). Then I used Windows Paint and Photo editors to remove background and rescale them to the size `19 * (20x18)` (the integral multiple of `20x18`).  Later, I planned to replace these images by my own ones.

## Welcome Screen
This is the first module that I implemented just after watching a tutorial on `pygame`.  Here are the key descisions that I made:
1. `WelcomeScreen` is implemented as a class.
2. It has two main methods that resemble typical `pygame`-cycle:
 - method `draw` that does all the drawing.
 - method `run` that runs the main event loop.
3. There are quite a few lines of text on the `WelcomeScreen`, therefore I decided to factor out `BaseScreen` class that implents the method `add_text`.  Later, I reused `BaseScreen` for `GameScreen`.

Here is a schematic representation of the wlecome screeen:
```
Top status bar of height SB_HEIGHT
| | Left rectangle || Right rectangle | |
| | (high score)   || Legend          | |
| |                ||                 | |
Bottom status bar of height SB_HEIGHT
```

## Game Map
The `map_tool.py` is the 2nd module that I implemented.  In implementing the map one has to take into account 2 aspects:
- it has a grid structure (i.e. tiles on the 10x15 grid).
- it should support continuous transitions (i.e. movements of monsters, digger, and gold bags).

### Grid Structure
The grid structure is represented by a table of tiles of shape `(n_row, n_col) = 10x15`. Each tile can be one of 4 types:
 - `B` - Gold Bag.
 - `C` - Emerald.
 - `' '` - empty cell (earth).
 - tunnel of type `H`, `V`, or `S`.

There are 3 types of tunnels and tunnel-connectors in the game: vertical `V`, horizontal `H`, and spot `S`.  These different connectors define how monster `nobbin` can travel betweeen the tunnels. For example,
  - `nobbin` cannot transition between adjecent vertical tunnels: `VV`.
  - `nobbin` can travel over horizontal tunnel: `HH`.
  - `nobbin` can travel between adjacent vertical and horizontal tunnels: `VH` or `HV`.
  - `nobbin` can travel between adjacent spot and any tunnnel: `SV`, `SH`, `SS`, etc.

I decided to represent this grid structure in a text file `levels.txt`.  Later, I discovered a similar representation in [C-implemented digger](https://github.com/sobomax/digger/blob/master/game.c), and I copied all levels from it to my `levels.txt`.

Implementation details:
- `levels.txt` is a self-descriptive text file.
- I wrote a parser for this file that returns a list of 2-dimensional NumPy arrays of characters `map_cr` (`map_cr[c, r]` element on the map at column `c` and row `r`).  See functions `util.load_levels`.  I was not familiar with NumPy: my father helped me to write this code.

### Continuous Structure
The map is implemented as a class `Map` that is initialized by an array `map_cr` that defines text representation of the map.  The class contains several methods:
 - `get_pos(c, r)` --- converts grid position at column `c` and row `r` to the coordinates of upper left corner of the tile in pixels.
 - `draw` and `draw_status_bar` --- draws the map and status bar

Suprprsingly to me, the most complicated elements on the map are tunnels.  There are 2 requirements for the tunnels:
1. We should draw nicely-looking connectors between both `HH` and `HV` tunnels.
2. A digger can dig a tunnel, therefore we should be able to increase it continuosly (instead of by the whole tile).

It took me a while to figure out a correct way of drawing the tunnels.  I ended up with the following idea:
 - I create an image of small fragment of the tunnel together with its connectors (the connectors are drawn outside of the tile cell).
 - To draw the tunnel I just repeatedly draw a small piece of the tunnel translating it(horizonally or vertically) by a `step`.
 - I drew these small fragments of tunnels by hand as a boolean mask and stored them in a self-descriptive file `tunnel_shapes.txt`.  It took me several iterations to create correct masks.
 - Tunnel is implemented as the class `Tunnel` in `map_tool.py`.

A picture is worth thousand words, so run the following code to see my results:
```
python map_tool.py 0 --draw-grid
python map_tool.py 1 --draw-grid
...
python map_tool.py 7 --draw-grid
```

## Monsters and Digger
Monsters are represented by the class `Monster` in the module `actors.py`.  There are two aspects of this object:
- discrete --- actors should clearly belong to some grid point.
- continuous --- actors should continuously move between grid points.

I decided to parameterize the position and movement of the actors by the following variables:
- `grid_pos` --- current (`col`, `row`) position on the grid.
- `direction` --- a unit vector `(0, 1)` (down), `(0, -1)` (up), `(1, 0)` (right), `(-1, 0)` (left) representing the direction in which object moves.
- `distance` --- a variable between `0` and `1` that represents a fraction of tile size an object moved in the `direction`.
- `speed` --- object's speed as fraction of tile size per second.

In the code `direction` and `pos` are represented by NumPy arrays, because this significantly simplifies vector operations on them (addtion and multiplication by a number).

### For Monsters
When monster gets to a tunnel intersection it has to randomly decide which road to go.  I wrote this part of the code with the help of AI, and then my father helped me to simplify it even more.  See functions `Map.get_direction_k` and `Monster.get_direction`.


### For digger
The complication for continuous transition for digger is as follows: digger can travel some `distance < 1` towards the next grid point, and then the user dicides to change the direction.  In this case one should correctly update all the variables describing transitional movement.  The code is in function `Digger.move`.


# A challenge you overcome
## Bug in tunnel drawing
There was a bug resulting in incorrect offsets when drawing the tunnels.  I fixed the bug by trial and error. The bug was in two places: in the code (incorrectly computed offset) and in the mask in `tunnel_shapes.txt`.

## Adding continuous transition of the monsters and the digger
There were issues with the transitional movement for digger in function `Digger.move`: digger was jumping into incorrect grid point under certain values of `distance < 1` when user was changing digger's direction.  I fixed this bug with the help of AI agent: it was a logical bug.

## Issues with animation of the fireball
I wanted the fireball (fired by the digger) to rotate.  I wrote code myself by simply applying `pygame.transform.rotate` to the original fireball image.  However, the resulting animation during the game looked like rotation around a corner point rather then over image's center.  AI agent helped me to fix this bug: the main problem was that `pygame` changes size (enlarges) of the image when it rotates it.  See comments in the function `Fire.draw`.

# Looking back


# AI disclosure
I used Copilot in VSCode for writing code and fixing bugs.  Examples of bug fixes are presented in the previous section.  I also used Copilot to write code for:
- rotating images (`actors.Digger.add_rotated_images`)
- centering images (`util.load_img_by_name`)
- constructing grey scale image (`util.to_greyscale`)
- converting boolean mask to surface (`util.get_surface_from_mask`)

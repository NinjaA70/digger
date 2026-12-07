# Digger Game in Python
My name is Greta. For my CS50 final project, I decided to recreate Digger, a classic 1983 MS-DOS game developed by Windmill Software that was very popular in the 1980s and early 1990s. Today, you can play the original Digger in a web browser at this [link](https://www.playdosgames.com/play/digger/).

The main character is the digger, who digs tunnels and collects emeralds and gold while avoiding monsters (nobbins and hobbins) hunting him. The digger can defend himself in two ways:
- Shooting monsters: His gun needs time to reload, so he cannot fire continuously.
- Dropping gold bags on monsters: He can use falling bags to crush enemies.

To clear a level, the player must either collect all the emeralds or defeat all the monsters. Even today, the game is still a lot of fun to play.

# Project Goals
I set two main goals for this project:
1. Learn how to build games using [pygame](https://www.pygame.org/docs/).
2. Customize the game by updating the appearance of the main characters and adding new features and enemies.

I started coding in Python only a few months ago, and Digger is the first game I have ever tried to build in it. At first, I thought I could finish both goals in two weeks with help from an AI coding agent, but the project turned out to be much more challenging than expected. I only partially met my goals by building a simplified version of Digger with the following omissions:
1. Gold bags are static objects and cannot be dropped onto monsters.
2. There are no level bonuses.
3. Nobbins do not transform into hobbins.

and the following additions:
1. customized status bar with monster counters and gun reloading time.

# Video
You can see the demo of my project at [link](https://youtu.be/yIntEfp1eh8?si=fxRHWrIzljdFI1gd)

# Setup
To run the game one needs Python 3.12 or higher with 2 libraries (and their dependencies) installed: `numpy` and `pygame`.

Run one of the following commands depnding on how Python is installed in your environment:
- using `pip`
  ```
  pip install -r requirements.txt
  ```
- using `conda`
  ```
  conda install numpy
  conda install -c conda-forge pygame
  ```

# Running
To play the game run:
```bash
python digger.py
```
and follow instructions on the screen.

# Using
One can play the simplified digger game: shoot the monsters and collect emeralds and gold bags.  The original digger game has 8 levels, I replicated all of them.

There are 3 main modules:
1. `digger.py` --- the main game module
2. `map_tool.py` --- module that displays the map
3. `game_screen.py` --- runs the game on given level.

Here is how one can test the last 2 modules
- show map of a given level (e.g. level 4)
  ```
  python map_tool.py 4 --draw-grid
  ```
- play game on a given level (e.g. level 4)
  ```
  python game_screen.py 4
  ```

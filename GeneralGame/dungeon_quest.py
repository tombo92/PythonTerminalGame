#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Date    : 2022-05-24 15:31:29
# @Author  : Tom Brandherm
# @Python  : 3.10
# @Link    : https://github.com/tombo92
# @Version : 1.2.0
"""
dugeon game
--> buggy!!! has to be refactored!
"""

# =========================================================================== #
#  SECTION: Imports
# =========================================================================== #
from abc import ABC
import time
import emoji
from colorama import Fore, Style
from GeneralGame.helper_functions import clear_terminal, rainbow_str, replace_character
from GeneralGame.icons import Icons

# pynput hooks the OS keyboard, which needs a local session with a display.
# The game is also played through a web terminal and over SSH, where no such
# device exists and importing this used to abort the whole game on startup.
# It is therefore optional, with a typed-command fallback below.
try:
    from pynput import keyboard
    _HAS_KEYBOARD = True
except Exception:  # ImportError, or no display to attach to
    keyboard = None
    _HAS_KEYBOARD = False


# =========================================================================== #
#  SECTION: Global definitions
# =========================================================================== #

def _move_hint() -> str:
    """The hint must match the input the player can actually give.

    Redrawing the dungeon reprinted "use the arrow keys" on every step, so
    the web terminal contradicted its own opening instructions.
    """
    if _HAS_KEYBOARD:
        return "\nUse the arrow keys to move."
    return "\nType w/a/s/d (or up/down/left/right) and press Enter to move."


# =========================================================================== #
#  SECTION: Class definitions
# =========================================================================== #
class MovingObject(ABC):
    """
        abstract Moving_Object class
    """

    # ----------------------------------------------------------------------- #
    #  SUBSECTION: Constructor
    # ----------------------------------------------------------------------- #
    def __init__(self):
        self._symbol = None
        self._x: int = None
        self._y: int = None
        self._map: list = None

    # ----------------------------------------------------------------------- #
    #  SUBSECTION: Getter/Setter
    # ----------------------------------------------------------------------- #
    @property
    def x(self) -> int:
        return self._x

    @property
    def y(self) -> int:
        return self._y

    @property
    def symbol(self) -> emoji:
        return self._symbol

    @x.setter
    def x(self, value: int) -> None:
        self._x = value

    @y.setter
    def y(self, value: int) -> None:
        self._y = value
    # ----------------------------------------------------------------------- #
    #  SUBSECTION: Public Methods
    # ----------------------------------------------------------------------- #

    def _inside_borders(self, x_shift: int = 0, y_shift: int = 0) -> bool:
        width: int = max([len(i) for i in self._map])
        in_x_range: bool = 6 <= (self._x + x_shift) <= width
        in_y_range: bool = 0 <= (self._y + y_shift) <= len(self._map)
        return in_x_range and in_y_range

    def _spot_is_empty(self, x_shift: int = 0, y_shift: int = 0) -> bool:
        possible_move_list: list = [' ', 'X', 'U', '∩']
        empty = self._map[self._y + y_shift][self._x +
                                             x_shift] in possible_move_list
        exit_quest = self._found_exit(x_shift, y_shift)
        return empty or exit_quest

    def _found_exit(self, x_shift: int = 0, y_shift: int = 0) -> bool:
        x_exit_range = range(23, 27)
        y_exit_range = 3
        return (self._x + x_shift) in x_exit_range and (self._y + y_shift) == y_exit_range

    def _perform_move(self, x_shift: int = 0, y_shift: int = 0, repeat: int = 1) -> None:
        for _ in range(repeat):
            if self._inside_borders(x_shift, y_shift) and self._spot_is_empty(x_shift, y_shift):
                self._x += x_shift
                self._y += y_shift


class Passenger(MovingObject):

    def __init__(self, x: int, y: int, dungeon_map: list):
        super(MovingObject).__init__()
        self.opend_exit: bool = False
        self._symbol = f'{Fore.GREEN}O{Style.RESET_ALL}'
        self._x: int = x
        self._y: int = y
        self._map: list = dungeon_map

    def move(self, x_shift: int = 0, y_shift: int = 0):
        self._perform_move(x_shift, y_shift)
        self._check_and_open_exit(x_shift, y_shift)

    def _check_and_open_exit(self, x_shift: int = 0, y_shift: int = 0):
        if (self._x + x_shift) in [11, 12] and (self._y + y_shift) == 37:
            self.opend_exit = True


class Persecuter(MovingObject):

    def __init__(self, x: int, y: int, dungeon_map: list):
        super(MovingObject).__init__()
        self._x = x
        self._y = y
        # emoji.emojize(':ogre:', language='alias')
        self._symbol = f'{Fore.RED}X{Style.RESET_ALL}'
        self._map = dungeon_map
        self._pursued_x: int = 1000  # to high value
        self._pursued_y: int = 1000  # to high value
        self._range_counter: int = 0

    def move(self, pursued: Passenger) -> None:
        if (self._pursued_x, self._pursued_y) != (pursued.x, pursued.y):
            self._pursued_x = pursued.x
            self._pursued_y = pursued.y
        else:
            return
        self._range_counter += 1
        if pursued.x - self._x != 0:
            x_shift: int = (pursued.x - self._x) // abs((pursued.x - self._x))
        else:
            x_shift = 0
        if pursued.y - self._y != 0:
            y_shift: int = (pursued.y - self._y) // abs((pursued.y - self._y))
        else:
            y_shift = 0
        if self._range_counter <= 40:
            self._perform_move(x_shift, y_shift)
        elif self._range_counter <= 200:
            self._perform_move(x_shift, y_shift, 2)
        else:
            self._perform_move(x_shift, y_shift, 3)

    def _perform_move(self, x_shift: int = 0, y_shift: int = 0, repeat: int = 1) -> None:
        for _ in range(repeat):
            killed_persued: bool = (self._pursued_x, self._pursued_y) != (self._x, self._y)
            if self._inside_borders(x_shift, y_shift) and self._spot_is_empty(x_shift, y_shift) and killed_persued:
                self._x += x_shift
                self._y += y_shift


class Dungeon:

    def __init__(self, dungeon_map: str):
        self._map: list = dungeon_map.split('\n')
        self._persecuter: Persecuter = Persecuter(
            x=27, y=50, dungeon_map=self._map)
        self._pursued: Passenger = Passenger(
            x=8, y=49,
            dungeon_map=self._map)
        self._exit_open: bool = False
        self._puzzle_solved: bool = False

    def _read_direction(self) -> str | None:
        """Return 'up'/'down'/'left'/'right', 'quit', or None to ignore.

        Uses real key events when a keyboard can be hooked, and falls back
        to typed lines everywhere else (web terminal, SSH, containers).
        """
        if _HAS_KEYBOARD:
            with keyboard.Events() as events:
                event = events.get(1e6)
            mapping = {
                keyboard.Key.up: "up",
                keyboard.Key.down: "down",
                keyboard.Key.left: "left",
                keyboard.Key.right: "right",
                keyboard.Key.esc: "quit",
            }
            return mapping.get(getattr(event, "key", None))

        try:
            raw = input("> ").strip().lower()
        except EOFError:
            return "quit"
        return {
            "w": "up", "up": "up",
            "s": "down", "down": "down",
            "a": "left", "left": "left",
            "d": "right", "right": "right",
            "q": "quit", "quit": "quit", "exit": "quit",
        }.get(raw)

    def start_quest(self) -> bool:
        rainbow: bool = False
        self._draw_dungeon()
        print(_move_hint())
        while not self._puzzle_solved:
            direction = self._read_direction()
            if direction is None:
                continue
            if direction == "quit":
                return False
            if direction == "up":
                self._pursued.move(y_shift=-1)
                if self._pursued.opend_exit and not self._exit_open:
                    rainbow = False
                    self._open_exit()
                elif self._pursued.y <= 3:
                    break
                elif self._pursued.y <= 23 and self._persecuter.y >= 38:
                    self._persecuter.x = 36
                    self._persecuter.y = 36
            elif direction == "down":
                self._pursued.move(y_shift=1)
            elif direction == "left":
                self._pursued.move(x_shift=-1)
            elif direction == "right":
                self._pursued.move(x_shift=1)
                if (self._pursued.x, self._pursued.y) == (47, 23) and not rainbow:
                    rainbow: bool = True
            else:
                continue

            self._persecuter.move(self._pursued)
            time.sleep(0.05)
            clear_terminal()
            # print(self._pursued.x, self._pursued.y)
            # persecuter killed pursued
            if (self._persecuter.x, self._persecuter.y) == (self._pursued.x, self._pursued.y):
                return False
            self._draw_dungeon(center=True, rainbow=rainbow)
            print(_move_hint())
        return True

    def _draw_dungeon(self, center: bool = False, rainbow: bool = False):
        upper_line: int = min(len(self._map), self._pursued.y + 5)
        lower_line: int = max(0, self._pursued.y - 5)
        if center:
            print('\n' * 10)
        for y, line in enumerate(self._map):
            if y == self._persecuter.y:
                line = replace_character('X', line, self._persecuter.x)
            if y == self._pursued.y:
                line = replace_character('O', line, self._pursued.x)
            if rainbow:
                line = rainbow_str(line)
            line = self._add_color(line)
            if lower_line <= y <= upper_line:
                # Centred in a wide console; a browser on a phone is about
                # as wide as the map itself, so no indent there.
                print(('\t' * 5 if _HAS_KEYBOARD else '') + line)

    def _open_exit(self):
        """
        open exit and change the map
        """
        self._map: list = Icons.tunnel_open.value.split('\n')
        self._exit_open: bool = True
        self._draw_dungeon()
        clear_terminal()

    def _add_color(self, line: str) -> str:
        line = line.replace('X', self._persecuter.symbol)
        line = line.replace('O', self._pursued.symbol)
        line = line.replace(f'E{self._persecuter.symbol}IT',
                            f'{Fore.YELLOW}EXIT{Style.RESET_ALL}')
        return line.replace('*', f'{Fore.YELLOW}*{Style.RESET_ALL}')


# =========================================================================== #
#  SECTION: Function definitions
# =========================================================================== #


# =========================================================================== #
#  SECTION: Main Body
# =========================================================================== #

if __name__ == '__main__':
    pass

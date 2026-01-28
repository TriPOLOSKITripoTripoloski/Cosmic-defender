import arcade
from constants import *


def main():
    from game_window import GameWindow

    window = GameWindow()
    window.setup()
    arcade.run()


if __name__ == "__main__":
    main()
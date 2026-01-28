import arcade
from constants import *


import arcade
from constants import *


class HelpView(arcade.View):
    def __init__(self):
        super().__init__()

    def setup(self):
        pass

    def on_draw(self):
        arcade.start_render()

        arcade.draw_text(
            TEXT_CONTROLS,
            UI_CENTER_X,
            SCREEN_HEIGHT - UI_MARGIN * 3,
            (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
            FONT_SIZE_TITLE,
            anchor_x="center",
            font_name=FONT_NAME
        )

        controls = [
            TEXT_WASD,
            "Q/E - ВРАЩЕНИЕ КОРАБЛЯ",  # Добавили новое управление
            TEXT_SPACE,
            TEXT_ESC
        ]

        for i, control in enumerate(controls):
            arcade.draw_text(
                control,
                UI_CENTER_X,
                UI_CENTER_Y - i * 40,
                (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
                FONT_SIZE_NORMAL,
                anchor_x="center",
                anchor_y="center",
                font_name=FONT_NAME
            )

        arcade.draw_text(
            TEXT_BACK,
            UI_CENTER_X,
            UI_MARGIN * 3,
            (COLOR_BLUE_R, COLOR_BLUE_G, COLOR_BLUE_B),
            FONT_SIZE_NORMAL,
            anchor_x="center",
            font_name=FONT_NAME
        )

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ENTER or key == KEY_PAUSE:
            self.window.show_view("menu")

    def on_mouse_press(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.window.show_view("menu")
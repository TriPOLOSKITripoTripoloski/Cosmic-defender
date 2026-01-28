import arcade
from services.data_manager import DataManager
from constants import *


import arcade
from services.data_manager import DataManager
from constants import *


class ScoresView(arcade.View):
    def __init__(self):
        super().__init__()
        self.data_manager = DataManager()
        self.high_scores = []

    def setup(self):
        self.high_scores = self.data_manager.get_high_scores()

    def on_draw(self):
        arcade.start_render()

        arcade.draw_text(
            "ТАБЛИЦА РЕКОРДОВ",
            UI_CENTER_X,
            SCREEN_HEIGHT - UI_MARGIN * 3,
            (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
            FONT_SIZE_TITLE,
            anchor_x="center",
            font_name=FONT_NAME
        )

        for i, score in enumerate(self.high_scores[:MAX_HIGH_SCORES]):
            y_pos = UI_CENTER_Y + 100 - i * 40

            arcade.draw_text(
                f"{i + 1}. {score['player_name']}",
                UI_CENTER_X - 150,
                y_pos,
                (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
                FONT_SIZE_NORMAL,
                font_name=FONT_NAME
            )

            arcade.draw_text(
                str(score["score"]),
                UI_CENTER_X + 150,
                y_pos,
                (COLOR_YELLOW_R, COLOR_YELLOW_G, COLOR_YELLOW_B),
                FONT_SIZE_NORMAL,
                anchor_x="right",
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
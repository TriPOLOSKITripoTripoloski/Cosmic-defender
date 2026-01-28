import arcade
from constants import *


class GameOverView(arcade.View):
    def __init__(self):
        super().__init__()
        self.final_score = 0
        self.is_new_record = False

    def setup(self):
        game_view = self.window.get_view("game")
        if game_view:
            self.final_score = game_view.score
            self.is_new_record = self.final_score > game_view.high_score

    def on_draw(self):
        arcade.start_render()

        arcade.draw_text(
            TEXT_GAME_OVER,
            SCREEN_WIDTH // EXPLOSION_GENERATION_SEGMENTS,
            SCREEN_HEIGHT - UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS,
            (COLOR_RED_R, COLOR_RED_G, COLOR_RED_B),
            FONT_SIZE_TITLE,
            anchor_x="center",
            font_name=FONT_NAME
        )

        arcade.draw_text(
            f"{TEXT_SCORE}{self.final_score}",
            SCREEN_WIDTH // EXPLOSION_GENERATION_SEGMENTS,
            SCREEN_HEIGHT // EXPLOSION_GENERATION_SEGMENTS + UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS,
            (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
            FONT_SIZE_SUBTITLE,
            anchor_x="center",
            anchor_y="center",
            font_name=FONT_NAME
        )

        if self.is_new_record:
            arcade.draw_text(
                TEXT_NEW_RECORD,
                SCREEN_WIDTH // EXPLOSION_GENERATION_SEGMENTS,
                SCREEN_HEIGHT // EXPLOSION_GENERATION_SEGMENTS - UI_MARGIN,
                (COLOR_YELLOW_R, COLOR_YELLOW_G, COLOR_YELLOW_B),
                FONT_SIZE_NORMAL,
                anchor_x="center",
                anchor_y="center",
                font_name=FONT_NAME
            )

        arcade.draw_text(
            TEXT_RESTART,
            SCREEN_WIDTH // EXPLOSION_GENERATION_SEGMENTS - UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS,
            SCREEN_HEIGHT // EXPLOSION_GENERATION_SEGMENTS - UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS,
            (COLOR_GREEN_R, COLOR_GREEN_G, COLOR_GREEN_B),
            FONT_SIZE_NORMAL,
            anchor_x="center",
            anchor_y="center",
            font_name=FONT_NAME
        )

        arcade.draw_text(
            TEXT_MAIN_MENU,
            SCREEN_WIDTH // EXPLOSION_GENERATION_SEGMENTS + UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS,
            SCREEN_HEIGHT // EXPLOSION_GENERATION_SEGMENTS - UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS,
            (COLOR_BLUE_R, COLOR_BLUE_G, COLOR_BLUE_B),
            FONT_SIZE_NORMAL,
            anchor_x="center",
            anchor_y="center",
            font_name=FONT_NAME
        )

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ENTER:
            self.window.get_view("game").setup()
            self.window.show_view("game")
        elif key == KEY_PAUSE:
            self.window.show_view("menu")

    def on_mouse_press(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            if SCREEN_WIDTH // EXPLOSION_GENERATION_SEGMENTS - UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS < x < SCREEN_WIDTH // EXPLOSION_GENERATION_SEGMENTS - UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS:
                self.window.get_view("game").setup()
                self.window.show_view("game")
            elif SCREEN_WIDTH // EXPLOSION_GENERATION_SEGMENTS + UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS < x < SCREEN_WIDTH // EXPLOSION_GENERATION_SEGMENTS + UI_MARGIN * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS:
                self.window.show_view("menu")
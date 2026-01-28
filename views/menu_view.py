import arcade
import os
from constants import *


class MenuView(arcade.View):
    def __init__(self):
        super().__init__()
        self.menu_items = []
        self.selected_index = 0
        self.sound_manager = None
        self.menu_buttons = []

    def setup(self):
        self.menu_items = [
            TEXT_START,
            TEXT_CONTINUE,
            TEXT_SCORES,
            TEXT_HELP,
            TEXT_EXIT
        ]

        self.menu_buttons = []

        try:
            from managers.sound_manager import SoundManager
            self.sound_manager = SoundManager()
            if hasattr(self.sound_manager, 'load_sounds'):
                self.sound_manager.load_sounds()
            if hasattr(self.sound_manager, 'play_music'):
                # Всегда останавливаем старую музыку и запускаем новую
                self.sound_manager.stop_music()
                self.sound_manager.play_music(True)
        except:
            self.sound_manager = None

    def on_draw(self):
        arcade.start_render()

        # Фон
        arcade.draw_rectangle_filled(
            UI_CENTER_X,
            UI_CENTER_Y,
            SCREEN_WIDTH,
            SCREEN_HEIGHT,
            (BACKGROUND_COLOR_R, BACKGROUND_COLOR_G, BACKGROUND_COLOR_B)
        )

        # Заголовок
        arcade.draw_text(
            TEXT_TITLE,
            UI_CENTER_X,
            SCREEN_HEIGHT - UI_MARGIN * 4,
            (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
            FONT_SIZE_TITLE,
            anchor_x="center",
            anchor_y="top",
            font_name=FONT_NAME
        )

        # Пункты меню
        menu_start_y = UI_CENTER_Y + 100
        button_width = 400
        button_height = 50

        for index, item in enumerate(self.menu_items):
            if index == self.selected_index:
                bg_color = (COLOR_BLUE_R, COLOR_BLUE_G, COLOR_BLUE_B, 100)
                text_color = (COLOR_YELLOW_R, COLOR_YELLOW_G, COLOR_YELLOW_B)
            else:
                bg_color = (COLOR_BLACK_R, COLOR_BLACK_G, COLOR_BLACK_B, 100)
                text_color = (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B)

            item_y = menu_start_y - index * 70

            # Фон кнопки
            arcade.draw_rectangle_filled(
                UI_CENTER_X,
                item_y,
                button_width,
                button_height,
                bg_color
            )

            # Контур кнопки
            arcade.draw_rectangle_outline(
                UI_CENTER_X,
                item_y,
                button_width,
                button_height,
                (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B, 50)
            )

            # Текст
            arcade.draw_text(
                item,
                UI_CENTER_X,
                item_y,
                text_color,
                FONT_SIZE_NORMAL,
                anchor_x="center",
                anchor_y="center",
                font_name=FONT_NAME
            )

            # Сохраняем границы кнопки
            if index < len(self.menu_buttons):
                self.menu_buttons[index] = {
                    'left': UI_CENTER_X - button_width // 2,
                    'right': UI_CENTER_X + button_width // 2,
                    'bottom': item_y - button_height // 2,
                    'top': item_y + button_height // 2
                }
            else:
                self.menu_buttons.append({
                    'left': UI_CENTER_X - button_width // 2,
                    'right': UI_CENTER_X + button_width // 2,
                    'bottom': item_y - button_height // 2,
                    'top': item_y + button_height // 2
                })

        # Рекорд
        game_view = self.window.get_view("game")
        high_score_value = 0
        if game_view and hasattr(game_view, 'high_score'):
            high_score_value = game_view.high_score

        arcade.draw_text(
            f"{TEXT_HIGH_SCORE}{high_score_value}",
            UI_MARGIN,
            UI_MARGIN,
            (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
            FONT_SIZE_SMALL,
            font_name=FONT_NAME
        )

    def on_key_press(self, key, modifiers):
        menu_item_count = len(self.menu_items)

        if key == KEY_UP or key == KEY_ALT_UP:
            self.selected_index = (self.selected_index - 1) % menu_item_count

        elif key == KEY_DOWN or key == KEY_ALT_DOWN:
            self.selected_index = (self.selected_index + 1) % menu_item_count

        elif key == arcade.key.ENTER:
            self.handle_menu_selection()

        elif key == KEY_PAUSE:
            self.stop_music()
            arcade.close_window()

    def handle_menu_selection(self):
        selected_item_value = self.selected_index

        if selected_item_value == 0:
            self.stop_music()
            self.window.show_view("game")

        elif selected_item_value == 1:
            game_view = self.window.get_view("game")
            if game_view and hasattr(game_view, 'game_active') and game_view.game_active:
                self.stop_music()
                self.window.show_view("game")

        elif selected_item_value == 2:
            self.window.show_view("scores")

        elif selected_item_value == 3:
            self.window.show_view("help")

        elif selected_item_value == 4:
            self.stop_music()
            arcade.close_window()

    def stop_music(self):
        if self.sound_manager and hasattr(self.sound_manager, 'stop_music'):
            self.sound_manager.stop_music()

    def on_mouse_motion(self, x, y, dx, dy):
        # Проверяем наведение мыши на кнопки меню
        for index, button in enumerate(self.menu_buttons):
            if (button['left'] <= x <= button['right'] and
                    button['bottom'] <= y <= button['top']):
                self.selected_index = index
                break

    def on_mouse_press(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            # Проверяем клик по кнопкам меню
            for index, menu_button in enumerate(self.menu_buttons):
                if (menu_button['left'] <= x <= menu_button['right'] and
                        menu_button['bottom'] <= y <= menu_button['top']):
                    self.selected_index = index
                    self.handle_menu_selection()
                    break
import arcade
from constants import *


class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color((BACKGROUND_COLOR_R, BACKGROUND_COLOR_G, BACKGROUND_COLOR_B))

        self.current_view_instance = None
        self.views_dict = {}

    def setup(self):
        from views.menu_view import MenuView
        from views.game_view import GameView
        from views.game_over_view import GameOverView
        from views.scores_view import ScoresView
        from views.help_view import HelpView

        self.views_dict["menu"] = MenuView()
        self.views_dict["game"] = GameView()
        self.views_dict["game_over"] = GameOverView()
        self.views_dict["scores"] = ScoresView()
        self.views_dict["help"] = HelpView()

        self.current_view_instance = self.views_dict["menu"]
        self.current_view_instance.setup()

    def on_draw(self):
        arcade.start_render()
        self.current_view_instance.on_draw()

    def on_update(self, delta_time):
        self.current_view_instance.on_update(delta_time)

    def on_key_press(self, key, modifiers):
        self.current_view_instance.on_key_press(key, modifiers)

    def on_key_release(self, key, modifiers):
        self.current_view_instance.on_key_release(key, modifiers)

    def on_mouse_press(self, x, y, button, modifiers):
        self.current_view_instance.on_mouse_press(x, y, button, modifiers)

    def on_mouse_motion(self, x, y, dx, dy):
        self.current_view_instance.on_mouse_motion(x, y, dx, dy)

    def show_view(self, view_name):
        if view_name in self.views_dict:
            self.current_view_instance = self.views_dict[view_name]
            self.current_view_instance.setup()

    def get_view(self, view_name):
        return self.views_dict.get(view_name)
import arcade
import os
from constants import *


class Bullet:
    def __init__(self, x, y, dx, dy, from_player):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.from_player = from_player
        self.lifetime = BULLET_LIFETIME
        self.size = PLAYER_BULLET_SIZE if from_player else ENEMY_BULLET_SIZE

        try:
            if from_player:
                self.texture = arcade.load_texture(os.path.join(IMAGES_PATH, IMAGE_BULLET))
            else:
                self.texture = arcade.load_texture(os.path.join(IMAGES_PATH, IMAGE_BULLET))
            self.has_texture = True
        except:
            self.has_texture = False
            self.color = (COLOR_CYAN_R, COLOR_CYAN_G, COLOR_CYAN_B) if from_player else (
            COLOR_RED_R, COLOR_RED_G, COLOR_RED_B)

    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.lifetime -= 1

    def draw(self):
        if self.has_texture:
            arcade.draw_texture_rectangle(
                self.x,
                self.y,
                self.size * EXPLOSION_GENERATION_SEGMENTS,
                self.size * EXPLOSION_GENERATION_SEGMENTS,
                self.texture,
                math.atan2(self.dy, self.dx)
            )
        else:
            arcade.draw_circle_filled(self.x, self.y, self.size, self.color)
import arcade
import math
import os
from constants import *


class Bonus:
    def __init__(self, x, y, bonus_type):
        self.x = x
        self.y = y
        self.bonus_type = bonus_type
        self.lifetime = BONUS_LIFETIME
        self.collision_radius = BONUS_COLLISION_RADIUS
        self.animation_timer = 0

        if bonus_type == BonusType.LIFE:
            image_file = IMAGE_LIFE_BONUS
            self.color = (COLOR_RED_R, COLOR_RED_G, COLOR_RED_B)
        elif bonus_type == BonusType.SPEED:
            image_file = IMAGE_SPEED_BONUS
            self.color = (COLOR_GREEN_R, COLOR_GREEN_G, COLOR_GREEN_B)
        else:
            image_file = IMAGE_WEAPON_BONUS
            self.color = (COLOR_YELLOW_R, COLOR_YELLOW_G, COLOR_YELLOW_B)

        try:
            self.texture = arcade.load_texture(os.path.join(IMAGES_PATH, image_file))
            self.has_texture = True
        except:
            self.has_texture = False

    def update(self):
        self.lifetime -= 1
        self.animation_timer += 1

    def draw(self):
        alpha = min(COLOR_WHITE_R, self.lifetime * EXPLOSION_GENERATION_SEGMENTS)
        size = self.collision_radius + math.sin(self.animation_timer * EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER / (
                    EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS)) * EXPLOSION_GENERATION_SEGMENTS

        if self.has_texture:
            arcade.draw_texture_rectangle(
                self.x,
                self.y,
                size * EXPLOSION_GENERATION_SEGMENTS,
                size * EXPLOSION_GENERATION_SEGMENTS,
                self.texture,
                0,
                alpha
            )
        else:
            if self.bonus_type == BonusType.LIFE:
                arcade.draw_circle_filled(self.x, self.y, size, (*self.color, alpha))
                arcade.draw_circle_outline(self.x, self.y, size, (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B, alpha),
                                           EXPLOSION_GENERATION_SEGMENTS)
            elif self.bonus_type == BonusType.SPEED:
                points = [
                    (self.x, self.y + size),
                    (self.x - size * (EXPLOSION_GENERATION_SEGMENTS + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER) / (
                                EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS),
                     self.y - size * EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER),
                    (self.x + size * (EXPLOSION_GENERATION_SEGMENTS + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER) / (
                                EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS),
                     self.y - size * EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER)
                ]
                arcade.draw_polygon_filled(points, (*self.color, alpha))
            elif self.bonus_type == BonusType.WEAPON:
                arcade.draw_rectangle_filled(self.x, self.y, size * EXPLOSION_GENERATION_SEGMENTS,
                                             size * EXPLOSION_GENERATION_SEGMENTS, (*self.color, alpha))
                arcade.draw_rectangle_outline(self.x, self.y, size * EXPLOSION_GENERATION_SEGMENTS,
                                              size * EXPLOSION_GENERATION_SEGMENTS,
                                              (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B, alpha),
                                              EXPLOSION_GENERATION_SEGMENTS)
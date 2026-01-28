import arcade
import math
import random
import os
from constants import *
from entities.bullet import Bullet


class Enemy:
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        self.enemy_type = enemy_type
        self.angle = 0
        self.shoot_timer = 0
        self.health = ENEMY_BASIC_HEALTH if enemy_type == EnemyType.BASIC else ENEMY_FAST_HEALTH
        self.score_value = ENEMY_BASIC_SCORE if enemy_type == EnemyType.BASIC else ENEMY_FAST_SCORE
        self.collision_radius = ENEMY_BASIC_COLLISION_RADIUS if enemy_type == EnemyType.BASIC else ENEMY_FAST_COLLISION_RADIUS
        self.speed = ENEMY_BASIC_SPEED if enemy_type == EnemyType.BASIC else ENEMY_FAST_SPEED

        if enemy_type == EnemyType.BASIC:
            image_file = IMAGE_ENEMY_BASIC
            self.color = (COLOR_RED_R, COLOR_RED_G, COLOR_RED_B)
        else:
            image_file = IMAGE_ENEMY_FAST
            self.color = (COLOR_ORANGE_R, COLOR_ORANGE_G, COLOR_ORANGE_B)

        try:
            self.texture = arcade.load_texture(os.path.join(IMAGES_PATH, image_file))
            self.has_texture = True
        except:
            self.has_texture = False

    def update(self, target_x, target_y):
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > 0:
            self.angle = math.atan2(dy, dx)
            move_distance = min(distance, self.speed)
            self.x += (dx / distance) * move_distance
            self.y += (dy / distance) * move_distance

        if self.shoot_timer > 0:
            self.shoot_timer -= 1

    def should_shoot(self):
        if self.shoot_timer <= 0:
            chance = ENEMY_BASIC_SHOOT_CHANCE if self.enemy_type == EnemyType.BASIC else ENEMY_FAST_SHOOT_CHANCE
            if random.randint(1, COLOR_WHITE_R) <= chance:
                self.shoot_timer = ENEMY_BASIC_SHOOT_COOLDOWN if self.enemy_type == EnemyType.BASIC else ENEMY_FAST_SHOOT_COOLDOWN
                return True
        return False

    def shoot(self, target_x, target_y):
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > 0:
            bullet_dx = (dx / distance) * BULLET_SPEED
            bullet_dy = (dy / distance) * BULLET_SPEED
            return Bullet(self.x, self.y, bullet_dx, bullet_dy, False)
        return None

    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0

    def is_out_of_bounds(self, map_width, map_height):
        return (self.x < -BORDER_SIZE or self.x > map_width + BORDER_SIZE or
                self.y < -BORDER_SIZE or self.y > map_height + BORDER_SIZE)

    def draw(self):
        if self.has_texture:
            arcade.draw_texture_rectangle(
                self.x,
                self.y,
                self.collision_radius * EXPLOSION_GENERATION_SEGMENTS,
                self.collision_radius * EXPLOSION_GENERATION_SEGMENTS,
                self.texture,
                self.angle
            )
        else:
            arcade.draw_circle_filled(self.x, self.y, self.collision_radius, self.color)

            if self.enemy_type == EnemyType.BASIC:
                arcade.draw_circle_outline(self.x, self.y, self.collision_radius,
                                           (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B), EXPLOSION_GENERATION_SEGMENTS)
            else:
                wing_count = EXPLOSION_GENERATION_SEGMENTS
                for i in range(wing_count):
                    wing_angle = self.angle + math.pi * EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER + i * math.pi * (
                                EXPLOSION_PROGRESS_MIDDLE + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER)
                    wing_x = self.x + math.cos(wing_angle) * self.collision_radius * (
                                EXPLOSION_GENERATION_SEGMENTS + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER)
                    wing_y = self.y + math.sin(wing_angle) * self.collision_radius * (
                                EXPLOSION_GENERATION_SEGMENTS + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER)
                    arcade.draw_circle_filled(wing_x, wing_y, self.collision_radius * (
                                EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER / (
                                    EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS)), self.color)


class Asteroid:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = random.uniform(0, math.pi * EXPLOSION_PROGRESS_MULTIPLIER)
        self.rotation = 0
        self.health = ASTEROID_HEALTH
        self.score_value = ASTEROID_SCORE
        self.collision_radius = ASTEROID_COLLISION_RADIUS
        self.speed = random.uniform(ASTEROID_SPEED_MIN, ASTEROID_SPEED_MAX)
        self.rotation_speed = random.uniform(-ASTEROID_ROTATION_SPEED, ASTEROID_ROTATION_SPEED)

        try:
            self.texture = arcade.load_texture(os.path.join(IMAGES_PATH, IMAGE_ASTEROID))
            self.has_texture = True
        except:
            self.has_texture = False

    def update(self, target_x, target_y):
        self.x += math.cos(self.angle) * self.speed
        self.y += math.sin(self.angle) * self.speed
        self.rotation += self.rotation_speed

    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0

    def is_out_of_bounds(self, map_width, map_height):
        return (self.x < -BORDER_SIZE or self.x > map_width + BORDER_SIZE or
                self.y < -BORDER_SIZE or self.y > map_height + BORDER_SIZE)

    def draw(self):
        if self.has_texture:
            arcade.draw_texture_rectangle(
                self.x,
                self.y,
                self.collision_radius * EXPLOSION_GENERATION_SEGMENTS,
                self.collision_radius * EXPLOSION_GENERATION_SEGMENTS,
                self.texture,
                self.rotation
            )
        else:
            arcade.draw_circle_filled(self.x, self.y, self.collision_radius, (
            COLOR_WHITE_R - EXPLOSION_COLOR_VARIATION * EXPLOSION_GENERATION_SEGMENTS,
            COLOR_WHITE_G - EXPLOSION_COLOR_VARIATION * EXPLOSION_GENERATION_SEGMENTS,
            COLOR_WHITE_B - EXPLOSION_COLOR_VARIATION * EXPLOSION_GENERATION_SEGMENTS))

            spike_count = EXPLOSION_GENERATION_SEGMENTS + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER
            for i in range(int(spike_count)):
                spike_angle = self.rotation + i * math.pi * (
                            EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER)
                spike_x = self.x + math.cos(spike_angle) * self.collision_radius * (
                            EXPLOSION_GENERATION_SEGMENTS + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER)
                spike_y = self.y + math.sin(spike_angle) * self.collision_radius * (
                            EXPLOSION_GENERATION_SEGMENTS + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER)
                arcade.draw_line(self.x, self.y, spike_x, spike_y, (
                COLOR_WHITE_R - EXPLOSION_COLOR_VARIATION * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS,
                COLOR_WHITE_G - EXPLOSION_COLOR_VARIATION * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS,
                COLOR_WHITE_B - EXPLOSION_COLOR_VARIATION * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS),
                                 EXPLOSION_GENERATION_SEGMENTS)


class Boss:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = 0
        self.health = BOSS_HEALTH
        self.score_value = BOSS_SCORE
        self.collision_radius = BOSS_COLLISION_RADIUS
        self.speed = BOSS_SPEED
        self.shoot_timer = 0
        self.pattern_index = 0

        try:
            self.texture = arcade.load_texture(os.path.join(IMAGES_PATH, IMAGE_BOSS))
            self.has_texture = True
        except:
            self.has_texture = False

    def update(self, target_x, target_y):
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        if distance > BORDER_SIZE * EXPLOSION_GENERATION_SEGMENTS:
            self.angle = math.atan2(dy, dx)
            move_distance = min(distance, self.speed)
            self.x += (dx / distance) * move_distance
            self.y += (dy / distance) * move_distance
        else:
            self.angle += EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER / (
                        EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS)

        if self.shoot_timer > 0:
            self.shoot_timer -= 1

    def should_shoot(self):
        if self.shoot_timer <= 0:
            self.shoot_timer = BOSS_SHOOT_COOLDOWN
            return True
        return False

    def shoot(self, target_x, target_y):
        bullets = []
        for i in range(BOSS_SHOOT_PATTERN_COUNT):
            angle = self.pattern_index * (EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER / (
                        EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS)) + i * (
                                math.pi * EXPLOSION_PROGRESS_MULTIPLIER / BOSS_SHOOT_PATTERN_COUNT)
            bullet_dx = math.cos(angle) * BULLET_SPEED * (
                        EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER / (
                            EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS))
            bullet_dy = math.sin(angle) * BULLET_SPEED * (
                        EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER / (
                            EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS))
            bullets.append(Bullet(self.x, self.y, bullet_dx, bullet_dy, False))

        self.pattern_index += 1
        return bullets

    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0

    def is_out_of_bounds(self, map_width, map_height):
        return False

    def draw(self):
        if self.has_texture:
            arcade.draw_texture_rectangle(
                self.x,
                self.y,
                self.collision_radius * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS,
                self.collision_radius * EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS,
                self.texture,
                self.angle
            )
        else:
            arcade.draw_circle_filled(self.x, self.y, self.collision_radius,
                                      (COLOR_PURPLE_R, COLOR_PURPLE_G, COLOR_PURPLE_B))

            segment_count = EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS
            for i in range(int(segment_count)):
                segment_angle = self.angle + i * math.pi * (EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER / (
                            EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS))
                segment_x = self.x + math.cos(segment_angle) * self.collision_radius * (
                            EXPLOSION_GENERATION_SEGMENTS + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER)
                segment_y = self.y + math.sin(segment_angle) * self.collision_radius * (
                            EXPLOSION_GENERATION_SEGMENTS + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER)
                arcade.draw_circle_filled(segment_x, segment_y, self.collision_radius * (
                            EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER + EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER / (
                                EXPLOSION_GENERATION_SEGMENTS * EXPLOSION_GENERATION_SEGMENTS)),
                                          (COLOR_RED_R, COLOR_RED_G, COLOR_RED_B))

        arcade.draw_text(
            str(self.health),
            self.x,
            self.y + self.collision_radius * EXPLOSION_GENERATION_SEGMENTS,
            (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
            FONT_SIZE_SMALL,
            anchor_x="center",
            anchor_y="center"
        )
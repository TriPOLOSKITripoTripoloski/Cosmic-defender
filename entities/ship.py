import arcade
import math
import os
from constants import *
from entities.bullet import Bullet


class Ship:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = 0
        self.speed = PLAYER_SPEED
        self.lives = PLAYER_INITIAL_LIVES
        self.moving_up = False
        self.moving_down = False
        self.moving_left = False
        self.moving_right = False
        self.rotating_left = False
        self.rotating_right = False
        self.shooting = False
        self.shoot_cooldown = 0
        self.speed_multiplier = 1.0
        self.damage_timer = 0
        self.rotation_speed = PLAYER_ROTATION_SPEED

        try:
            self.texture = arcade.load_texture(os.path.join(IMAGES_PATH, IMAGE_SHIP))
            self.has_texture = True
        except:
            self.has_texture = False

    def update(self):
        # Управление движением
        dx = 0
        dy = 0

        if self.moving_up:
            dy += self.speed * self.speed_multiplier
        if self.moving_down:
            dy -= self.speed * self.speed_multiplier
        if self.moving_left:
            dx -= self.speed * self.speed_multiplier
        if self.moving_right:
            dx += self.speed * self.speed_multiplier

        # Управление вращением
        if self.rotating_left:
            self.angle += self.rotation_speed * self.speed_multiplier
        if self.rotating_right:
            self.angle -= self.rotation_speed * self.speed_multiplier

        # Нормализация угла
        if self.angle > math.pi * 2:
            self.angle -= math.pi * 2
        elif self.angle < 0:
            self.angle += math.pi * 2

        # Если есть движение, корректируем угол в направлении движения
        if dx != 0 or dy != 0:
            target_angle = math.atan2(dy, dx)
            angle_diff = target_angle - self.angle

            # Нормализация разницы углов
            while angle_diff > math.pi:
                angle_diff -= math.pi * 2
            while angle_diff < -math.pi:
                angle_diff += math.pi * 2

            # Плавное вращение в сторону движения
            self.angle += angle_diff * 0.1

        # Применение движения с учетом текущего угла
        if dx != 0 or dy != 0:
            move_angle = math.atan2(dy, dx)
            move_distance = math.sqrt(dx * dx + dy * dy)
            self.x += math.cos(self.angle) * move_distance
            self.y += math.sin(self.angle) * move_distance
        else:
            self.x += math.cos(self.angle) * dx + math.sin(self.angle) * dy
            self.y += math.sin(self.angle) * dx - math.cos(self.angle) * dy

        # Ограничение движения по границам карты
        self.x = max(BORDER_SIZE, min(MAP_WIDTH - BORDER_SIZE, self.x))
        self.y = max(BORDER_SIZE, min(MAP_HEIGHT - BORDER_SIZE, self.y))

        if self.damage_timer > 0:
            self.damage_timer -= 1

    def shoot(self):
        # Выстрел из носа корабля (вперед по направлению)
        bullet_x = self.x + math.cos(self.angle) * PLAYER_COLLISION_RADIUS * 1.5
        bullet_y = self.y + math.sin(self.angle) * PLAYER_COLLISION_RADIUS * 1.5

        bullet_dx = math.cos(self.angle) * PLAYER_SHOOT_SPEED
        bullet_dy = math.sin(self.angle) * PLAYER_SHOOT_SPEED

        return Bullet(bullet_x, bullet_y, bullet_dx, bullet_dy, True)

    def take_damage(self, damage):
        if self.damage_timer <= 0:
            self.lives -= damage
            self.damage_timer = FPS

    def draw(self):
        if self.damage_timer > 0 and self.damage_timer % 20 < 10:
            return

        if self.has_texture:
            arcade.draw_texture_rectangle(
                self.x,
                self.y,
                PLAYER_COLLISION_RADIUS * 2,
                PLAYER_COLLISION_RADIUS * 2,
                self.texture,
                self.angle
            )
        else:
            # Рисуем корабль
            arcade.draw_circle_filled(
                self.x,
                self.y,
                PLAYER_COLLISION_RADIUS,
                (COLOR_BLUE_R, COLOR_BLUE_G, COLOR_BLUE_B)
            )

            # Нос корабля (указывает направление)
            nose_length = PLAYER_COLLISION_RADIUS * 1.5
            nose_x = self.x + math.cos(self.angle) * nose_length
            nose_y = self.y + math.sin(self.angle) * nose_length

            # Бока корабля
            left_x = self.x + math.cos(self.angle + math.pi * 0.8) * PLAYER_COLLISION_RADIUS
            left_y = self.y + math.sin(self.angle + math.pi * 0.8) * PLAYER_COLLISION_RADIUS
            right_x = self.x + math.cos(self.angle - math.pi * 0.8) * PLAYER_COLLISION_RADIUS
            right_y = self.y + math.sin(self.angle - math.pi * 0.8) * PLAYER_COLLISION_RADIUS

            arcade.draw_triangle_filled(
                nose_x, nose_y,
                left_x, left_y,
                right_x, right_y,
                (COLOR_CYAN_R, COLOR_CYAN_G, COLOR_CYAN_B)
            )
import arcade
import random
import math
import json
import os
from constants import *
from entities.ship import Ship
from entities.enemies import Enemy, Asteroid, Boss
from entities.bullet import Bullet
from entities.bonus import Bonus
from managers.physics_manager import PhysicsManager
from managers.particle_manager import ParticleManager
from managers.sound_manager import SoundManager
from services.data_manager import DataManager


class GameView(arcade.View):
    def __init__(self):
        super().__init__()
        self.game_active = False
        self.score = 0
        self.level = 1
        self.high_score = 0
        self.enemies = []
        self.bullets = []
        self.bonuses = []
        self.ship = None
        self.physics_manager = None
        self.particle_manager = None
        self.sound_manager = None
        self.data_manager = None
        self.camera = None
        self.gui_camera = None
        self.map_width = MAP_WIDTH
        self.map_height = MAP_HEIGHT
        self.stars = []
        self.nebulas = []
        self.enemy_spawn_timer = 0
        self.bonus_effects = {}
        self.game_over = False
        self.level_complete = False
        self.level_transition_timer = 0
        self.boss_warning_timer = 0

    def setup(self):
        self.game_active = True
        self.game_over = False
        self.level_complete = False
        self.score = 0
        self.level = 1
        self.enemies.clear()
        self.bullets.clear()
        self.bonuses.clear()

        # Создаем камеры
        self.camera = arcade.Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
        self.gui_camera = arcade.Camera(SCREEN_WIDTH, SCREEN_HEIGHT)

        self.physics_manager = PhysicsManager()
        self.particle_manager = ParticleManager()
        self.sound_manager = SoundManager()
        self.data_manager = DataManager()

        self.sound_manager.load_sounds()

        self.load_high_score()
        self.create_stars()
        self.create_nebulas()

        # Корабль создаем в центре карты
        start_x = self.map_width // 2
        start_y = self.map_height // 2
        self.ship = Ship(start_x, start_y)

        # Немедленно обновляем камеру на корабль
        self.update_camera(force=True)

        self.spawn_initial_enemies()

        if hasattr(self.sound_manager, 'play_music'):
            self.sound_manager.play_music(True)

    def create_stars(self):
        for _ in range(STAR_COUNT):
            x = random.randint(0, self.map_width)
            y = random.randint(0, self.map_height)
            size = random.randint(STAR_SIZE_MIN, STAR_SIZE_MAX)
            brightness = random.randint(COLOR_BLACK_R + 150, COLOR_WHITE_R)
            self.stars.append((x, y, size, brightness))

    def create_nebulas(self):
        for _ in range(NEBULA_COUNT):
            x = random.randint(0, self.map_width)
            y = random.randint(0, self.map_height)
            size = random.randint(NEBULA_MIN_SIZE, NEBULA_MAX_SIZE)
            color = random.choice([
                (COLOR_RED_R, COLOR_RED_G, COLOR_RED_B),
                (COLOR_BLUE_R, COLOR_BLUE_G, COLOR_BLUE_B),
                (COLOR_PURPLE_R, COLOR_PURPLE_G, COLOR_PURPLE_B)
            ])
            self.nebulas.append((x, y, size, color))

    def spawn_initial_enemies(self):
        enemy_count = LEVEL_ENEMY_COUNT_BASE + (self.level - 1) * LEVEL_ENEMY_INCREASE
        asteroid_count = LEVEL_ASTEROID_COUNT_BASE + (self.level - 1) * LEVEL_ASTEROID_INCREASE

        for _ in range(enemy_count):
            self.spawn_enemy(EnemyType.BASIC)

        for _ in range(asteroid_count):
            self.spawn_enemy(EnemyType.ASTEROID)

        if self.level % BOSS_SPAWN_LEVEL == 0:
            self.spawn_enemy(EnemyType.BOSS)
            self.boss_warning_timer = FPS * 3

    def spawn_enemy(self, enemy_type):
        angle = random.uniform(0, math.pi * 2)
        distance = ENEMY_SPAWN_DISTANCE
        x = self.ship.x + math.cos(angle) * distance
        y = self.ship.y + math.sin(angle) * distance

        x = max(BORDER_SIZE, min(self.map_width - BORDER_SIZE, x))
        y = max(BORDER_SIZE, min(self.map_height - BORDER_SIZE, y))

        if enemy_type == EnemyType.BASIC:
            enemy = Enemy(x, y, EnemyType.BASIC)
        elif enemy_type == EnemyType.FAST:
            enemy = Enemy(x, y, EnemyType.FAST)
        elif enemy_type == EnemyType.ASTEROID:
            enemy = Asteroid(x, y)
        elif enemy_type == EnemyType.BOSS:
            enemy = Boss(x, y)

        self.enemies.append(enemy)

    def create_explosion(self, x, y):
        if hasattr(self.particle_manager, 'create_explosion_particles'):
            self.particle_manager.create_explosion_particles(x, y)

    def create_hit_effect(self, x, y):
        if hasattr(self.particle_manager, 'create_hit_particles'):
            self.particle_manager.create_hit_particles(x, y)

    def on_draw(self):
        arcade.start_render()

        if not self.camera or not self.gui_camera:
            return

        self.camera.use()

        try:
            bg_path = os.path.join(IMAGES_PATH, IMAGE_BACKGROUND)
            if os.path.exists(bg_path):
                bg_texture = arcade.load_texture(bg_path)
                bg_tile_width = SCREEN_WIDTH
                bg_tile_height = SCREEN_HEIGHT

                # Рисуем фон с учетом камеры
                camera_pos = self.camera.position
                start_x = int(camera_pos[0] / bg_tile_width) * bg_tile_width
                start_y = int(camera_pos[1] / bg_tile_height) * bg_tile_height

                for bg_x in range(start_x - bg_tile_width, self.map_width + bg_tile_width, bg_tile_width):
                    for bg_y in range(start_y - bg_tile_height, self.map_height + bg_tile_height, bg_tile_height):
                        arcade.draw_texture_rectangle(
                            bg_x + bg_tile_width // 2,
                            bg_y + bg_tile_height // 2,
                            bg_tile_width,
                            bg_tile_height,
                            bg_texture
                        )
            else:
                # Рисуем фон из звезд и туманностей
                camera_pos = self.camera.position
                view_left = camera_pos[0]
                view_bottom = camera_pos[1]

                for nebula in self.nebulas:
                    nebula_x, nebula_y, nebula_size, nebula_color = nebula
                    # Рисуем только видимые туманности
                    if (view_left - nebula_size <= nebula_x <= view_left + SCREEN_WIDTH + nebula_size and
                            view_bottom - nebula_size <= nebula_y <= view_bottom + SCREEN_HEIGHT + nebula_size):
                        arcade.draw_circle_filled(nebula_x, nebula_y, nebula_size, (*nebula_color, NEBULA_ALPHA))

                for star in self.stars:
                    star_x, star_y, star_size, star_brightness = star
                    # Рисуем только видимые звезды
                    if (view_left - star_size <= star_x <= view_left + SCREEN_WIDTH + star_size and
                            view_bottom - star_size <= star_y <= view_bottom + SCREEN_HEIGHT + star_size):
                        arcade.draw_circle_filled(star_x, star_y, star_size,
                                                  (star_brightness, star_brightness, star_brightness))
        except:
            pass

        # Рисуем границы
        try:
            border_path = os.path.join(IMAGES_PATH, IMAGE_BORDER)
            if os.path.exists(border_path):
                border_texture = arcade.load_texture(border_path)

                # Верхняя и нижняя границы
                for border_x in range(0, self.map_width, BORDER_SIZE * 2):
                    arcade.draw_texture_rectangle(border_x, BORDER_SIZE // 2, BORDER_SIZE, BORDER_SIZE,
                                                  border_texture)
                    arcade.draw_texture_rectangle(border_x, self.map_height - BORDER_SIZE // 2,
                                                  BORDER_SIZE, BORDER_SIZE, border_texture)

                # Левая и правая границы
                for border_y in range(0, self.map_height, BORDER_SIZE * 2):
                    arcade.draw_texture_rectangle(BORDER_SIZE // 2, border_y, BORDER_SIZE, BORDER_SIZE,
                                                  border_texture)
                    arcade.draw_texture_rectangle(self.map_width - BORDER_SIZE // 2, border_y, BORDER_SIZE,
                                                  BORDER_SIZE, border_texture)
            else:
                # Альтернативные границы
                # Верхняя граница
                for border_x in range(0, self.map_width, BORDER_SIZE * 2):
                    arcade.draw_rectangle_filled(border_x, BORDER_SIZE // 2, BORDER_SIZE, BORDER_SIZE,
                                                 (COLOR_GREEN_R, COLOR_GREEN_G, COLOR_GREEN_B, NEBULA_ALPHA))
                    arcade.draw_rectangle_filled(border_x, self.map_height - BORDER_SIZE // 2, BORDER_SIZE,
                                                 BORDER_SIZE,
                                                 (COLOR_GREEN_R, COLOR_GREEN_G, COLOR_GREEN_B, NEBULA_ALPHA))

                # Боковые границы
                for border_y in range(0, self.map_height, BORDER_SIZE * 2):
                    arcade.draw_rectangle_filled(BORDER_SIZE // 2, border_y, BORDER_SIZE, BORDER_SIZE,
                                                 (COLOR_GREEN_R, COLOR_GREEN_G, COLOR_GREEN_B, NEBULA_ALPHA))
                    arcade.draw_rectangle_filled(self.map_width - BORDER_SIZE // 2, border_y, BORDER_SIZE,
                                                 BORDER_SIZE,
                                                 (COLOR_GREEN_R, COLOR_GREEN_G, COLOR_GREEN_B, NEBULA_ALPHA))
        except:
            pass

        # Рисуем игровые объекты
        for bonus in self.bonuses:
            bonus.draw()

        for enemy in self.enemies:
            enemy.draw()

        for bullet in self.bullets:
            bullet.draw()

        if self.ship:
            self.ship.draw()

        if self.particle_manager and hasattr(self.particle_manager, 'draw_particles'):
            self.particle_manager.draw_particles()

        # Переключаемся на GUI камеру
        self.gui_camera.use()

        # Рисуем интерфейс
        arcade.draw_text(
            f"{TEXT_SCORE}{self.score}",
            UI_MARGIN,
            SCREEN_HEIGHT - UI_MARGIN,
            (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
            FONT_SIZE_NORMAL,
            font_name=FONT_NAME
        )

        arcade.draw_text(
            f"{TEXT_LEVEL}{self.level}",
            SCREEN_WIDTH // 2 - 100,
            SCREEN_HEIGHT - UI_MARGIN,
            (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
            FONT_SIZE_NORMAL,
            font_name=FONT_NAME
        )

        if self.ship:
            life_icon_count = self.ship.lives
            life_icon_spacing = UI_ICON_SIZE + UI_TEXT_MARGIN

            for life_index in range(life_icon_count):
                life_icon_x = SCREEN_WIDTH - UI_MARGIN - life_index * life_icon_spacing
                life_icon_y = SCREEN_HEIGHT - UI_MARGIN - UI_ICON_SIZE // 2

                try:
                    life_texture_path = os.path.join(IMAGES_PATH, IMAGE_LIFE_BONUS)
                    if os.path.exists(life_texture_path):
                        life_texture = arcade.load_texture(life_texture_path)
                        arcade.draw_texture_rectangle(life_icon_x, life_icon_y, UI_ICON_SIZE, UI_ICON_SIZE,
                                                      life_texture)
                    else:
                        raise FileNotFoundError
                except:
                    arcade.draw_rectangle_filled(life_icon_x, life_icon_y, UI_ICON_SIZE, UI_ICON_SIZE,
                                                 (COLOR_RED_R, COLOR_RED_G, COLOR_RED_B))

        if self.boss_warning_timer > 0:
            warning_alpha = min(255, self.boss_warning_timer * 2)
            arcade.draw_text(
                TEXT_BOSS_WARNING,
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT // 2,
                (COLOR_RED_R, COLOR_RED_G, COLOR_RED_B, warning_alpha),
                FONT_SIZE_TITLE,
                anchor_x="center",
                anchor_y="center",
                font_name=FONT_NAME
            )

        if self.level_complete:
            arcade.draw_text(
                TEXT_NEXT_LEVEL,
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT // 2,
                (COLOR_GREEN_R, COLOR_GREEN_G, COLOR_GREEN_B),
                FONT_SIZE_TITLE,
                anchor_x="center",
                anchor_y="center",
                font_name=FONT_NAME
            )

        if self.game_over:
            arcade.draw_text(
                TEXT_GAME_OVER,
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT // 2 + 100,
                (COLOR_RED_R, COLOR_RED_G, COLOR_RED_B),
                FONT_SIZE_TITLE,
                anchor_x="center",
                anchor_y="center",
                font_name=FONT_NAME
            )

            arcade.draw_text(
                f"{TEXT_SCORE}{self.score}",
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT // 2,
                (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
                FONT_SIZE_SUBTITLE,
                anchor_x="center",
                anchor_y="center",
                font_name=FONT_NAME
            )

            if self.score > self.high_score:
                arcade.draw_text(
                    TEXT_NEW_RECORD,
                    SCREEN_WIDTH // 2,
                    SCREEN_HEIGHT // 2 - 50,
                    (COLOR_YELLOW_R, COLOR_YELLOW_G, COLOR_YELLOW_B),
                    FONT_SIZE_NORMAL,
                    anchor_x="center",
                    anchor_y="center",
                    font_name=FONT_NAME
                )

    def on_update(self, delta_time):
        if not self.game_active or self.game_over:
            return

        if not self.ship:
            return

        self.ship.update()

        if self.ship.shooting and self.ship.shoot_cooldown <= 0:
            bullet = self.ship.shoot()
            if bullet:
                self.bullets.append(bullet)
                if self.sound_manager and hasattr(self.sound_manager, 'play_sound'):
                    self.sound_manager.play_sound(SOUND_SHOOT, SOUND_SHOOT_VOLUME)
            self.ship.shoot_cooldown = PLAYER_SHOOT_COOLDOWN

        if self.ship.shoot_cooldown > 0:
            self.ship.shoot_cooldown -= 1

        self.update_camera()

        self.update_enemies()

        self.update_bullets()

        self.update_bonuses()

        if self.particle_manager and hasattr(self.particle_manager, 'update_particles'):
            self.particle_manager.update_particles()

        self.check_collisions()

        self.update_effects()

        if self.boss_warning_timer > 0:
            self.boss_warning_timer -= 1

        if self.level_complete:
            self.level_transition_timer += 1
            if self.level_transition_timer > FPS * 3:
                self.next_level()

        if len(self.enemies) < MAX_ENEMIES_ON_SCREEN:
            self.enemy_spawn_timer += 1
            if self.enemy_spawn_timer > FPS:
                self.enemy_spawn_timer = 0
                if random.randint(1, 100) <= 50:
                    enemy_type = random.choice([EnemyType.BASIC, EnemyType.FAST])
                    self.spawn_enemy(enemy_type)

    def update_camera(self, force=False):
        if not self.ship or not self.camera:
            return

        # Центрируем камеру на корабле
        camera_x = self.ship.x - SCREEN_WIDTH // 2
        camera_y = self.ship.y - SCREEN_HEIGHT // 2

        # Ограничиваем движение камеры границами карты
        camera_x = max(0, min(self.map_width - SCREEN_WIDTH, camera_x))
        camera_y = max(0, min(self.map_height - SCREEN_HEIGHT, camera_y))

        if force:
            # Принудительно устанавливаем камеру
            self.camera.move_to((camera_x, camera_y))
        else:
            # Плавное движение камеры
            self.camera.move_to((camera_x, camera_y), CAMERA_SPEED)

    def update_enemies(self):
        if not self.ship:
            return

        for enemy in self.enemies[:]:
            enemy.update(self.ship.x, self.ship.y)

            if hasattr(enemy, 'should_shoot') and enemy.should_shoot():
                bullet = enemy.shoot(self.ship.x, self.ship.y)
                if bullet:
                    if isinstance(bullet, list):
                        for b in bullet:
                            self.bullets.append(b)
                    else:
                        self.bullets.append(bullet)
                    if self.sound_manager and hasattr(self.sound_manager, 'play_sound'):
                        self.sound_manager.play_sound(SOUND_SHOOT, SOUND_SHOOT_VOLUME)

            if enemy.is_out_of_bounds(self.map_width, self.map_height):
                self.enemies.remove(enemy)

    def update_bullets(self):
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.lifetime <= 0:
                self.bullets.remove(bullet)

    def update_bonuses(self):
        for bonus in self.bonuses[:]:
            bonus.update()
            if bonus.lifetime <= 0:
                self.bonuses.remove(bonus)

    def check_collisions(self):
        if not self.ship or not self.physics_manager:
            return

        for bullet in self.bullets[:]:
            if bullet.from_player:
                for enemy in self.enemies[:]:
                    if self.physics_manager.check_collision(bullet, enemy):
                        enemy.take_damage(PLAYER_BULLET_DAMAGE * (
                            BONUS_WEAPON_MULTIPLIER if BONUS_TYPE_WEAPON in self.bonus_effects else 1))
                        self.bullets.remove(bullet)

                        if enemy.health <= 0:
                            self.score += enemy.score_value
                            self.enemies.remove(enemy)
                            self.create_explosion(enemy.x, enemy.y)
                            if self.sound_manager and hasattr(self.sound_manager, 'play_sound'):
                                self.sound_manager.play_sound(SOUND_EXPLOSION, SOUND_EXPLOSION_VOLUME)
                            self.spawn_bonus(enemy.x, enemy.y)

                        break
            else:
                if self.physics_manager.check_collision(bullet, self.ship):
                    self.ship.take_damage(ENEMY_BULLET_DAMAGE)
                    self.bullets.remove(bullet)
                    if self.sound_manager and hasattr(self.sound_manager, 'play_sound'):
                        self.sound_manager.play_sound(SOUND_DAMAGE, SOUND_DAMAGE_VOLUME)
                    self.create_hit_effect(self.ship.x, self.ship.y)

        for enemy in self.enemies[:]:
            if self.physics_manager.check_collision(self.ship, enemy):
                self.ship.take_damage(ENEMY_BULLET_DAMAGE * 2)
                enemy.take_damage(PLAYER_BULLET_DAMAGE)
                if self.sound_manager and hasattr(self.sound_manager, 'play_sound'):
                    self.sound_manager.play_sound(SOUND_DAMAGE, SOUND_DAMAGE_VOLUME)
                self.create_explosion(enemy.x, enemy.y)

                if enemy.health <= 0:
                    self.score += enemy.score_value
                    self.enemies.remove(enemy)
                    self.spawn_bonus(enemy.x, enemy.y)

        for bonus in self.bonuses[:]:
            if self.physics_manager.check_collision(self.ship, bonus):
                self.apply_bonus(bonus.bonus_type)
                self.bonuses.remove(bonus)
                if self.sound_manager and hasattr(self.sound_manager, 'play_sound'):
                    self.sound_manager.play_sound(SOUND_BONUS, SOUND_BONUS_VOLUME)

        if self.ship.lives <= 0:
            self.game_over = True
            self.game_active = False
            self.save_score()
            if self.window:
                self.window.show_view("game_over")

        if not self.level_complete and len(self.enemies) == 0:
            self.level_complete = True
            self.level_transition_timer = 0

    def spawn_bonus(self, x, y):
        chance = random.randint(1, 100)

        if chance <= BONUS_LIFE_CHANCE:
            bonus_type = BonusType.LIFE
        elif chance <= BONUS_LIFE_CHANCE + BONUS_SPEED_CHANCE:
            bonus_type = BonusType.SPEED
        elif chance <= BONUS_LIFE_CHANCE + BONUS_SPEED_CHANCE + BONUS_WEAPON_CHANCE:
            bonus_type = BonusType.WEAPON
        else:
            return

        bonus = Bonus(x, y, bonus_type)
        self.bonuses.append(bonus)

    def apply_bonus(self, bonus_type):
        if bonus_type == BonusType.LIFE:
            self.ship.lives = min(PLAYER_MAX_LIVES, self.ship.lives + 1)
            self.bonus_effects[BONUS_TYPE_LIFE] = BONUS_LIFETIME

        elif bonus_type == BonusType.SPEED:
            self.ship.speed_multiplier = BONUS_SPEED_MULTIPLIER
            self.bonus_effects[BONUS_TYPE_SPEED] = BONUS_SPEED_DURATION

        elif bonus_type == BonusType.WEAPON:
            self.bonus_effects[BONUS_TYPE_WEAPON] = BONUS_WEAPON_DURATION

    def update_effects(self):
        for bonus_type in list(self.bonus_effects.keys()):
            self.bonus_effects[bonus_type] -= 1
            if self.bonus_effects[bonus_type] <= 0:
                if bonus_type == BONUS_TYPE_SPEED:
                    self.ship.speed_multiplier = 1.0
                del self.bonus_effects[bonus_type]

    def next_level(self):
        self.level += 1
        self.level_complete = False
        self.level_transition_timer = 0
        self.spawn_initial_enemies()

    def load_high_score(self):
        try:
            if os.path.exists(SAVE_FILE):
                with open(SAVE_FILE, 'r') as f:
                    data = json.load(f)
                    self.high_score = data.get("high_score", 0)
            else:
                self.high_score = 0
        except:
            self.high_score = 0

    def save_score(self):
        if self.score > self.high_score:
            self.high_score = self.score

        data = {
            "high_score": self.high_score,
            "last_score": self.score,
            "level_reached": self.level
        }

        try:
            with open(SAVE_FILE, 'w') as f:
                json.dump(data, f, indent=2)

            if self.data_manager and hasattr(self.data_manager, 'save_score'):
                self.data_manager.save_score(TEXT_START.split()[0], self.score, self.level)
        except:
            pass

    def on_key_press(self, key, modifiers):
        if not self.ship:
            return

        if key == KEY_UP or key == KEY_ALT_UP:
            self.ship.moving_up = True
        elif key == KEY_DOWN or key == KEY_ALT_DOWN:
            self.ship.moving_down = True
        elif key == KEY_LEFT or key == KEY_ALT_LEFT:
            self.ship.moving_left = True
        elif key == KEY_RIGHT or key == KEY_ALT_RIGHT:
            self.ship.moving_right = True
        elif key == KEY_ROTATE_LEFT:  # Q
            self.ship.rotating_left = True
        elif key == KEY_ROTATE_RIGHT:  # E
            self.ship.rotating_right = True
        elif key == KEY_SHOOT:
            self.ship.shooting = True
        elif key == KEY_PAUSE:
            self.game_active = not self.game_active

    def on_key_release(self, key, modifiers):
        if not self.ship:
            return

        if key == KEY_UP or key == KEY_ALT_UP:
            self.ship.moving_up = False
        elif key == KEY_DOWN or key == KEY_ALT_DOWN:
            self.ship.moving_down = False
        elif key == KEY_LEFT or key == KEY_ALT_LEFT:
            self.ship.moving_left = False
        elif key == KEY_RIGHT or key == KEY_ALT_RIGHT:
            self.ship.moving_right = False
        elif key == KEY_ROTATE_LEFT:  # Q
            self.ship.rotating_left = False
        elif key == KEY_ROTATE_RIGHT:  # E
            self.ship.rotating_right = False
        elif key == KEY_SHOOT:
            self.ship.shooting = False
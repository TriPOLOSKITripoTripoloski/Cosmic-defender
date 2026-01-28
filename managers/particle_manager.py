import arcade
import random
import math
from constants import *


class ParticleManager:
    def __init__(self):
        self.particles = []

    def create_explosion_particles(self, x, y):
        for _ in range(PARTICLE_COUNT_EXPLOSION):
            angle = random.uniform(0, math.pi * EXPLOSION_PROGRESS_MULTIPLIER)
            speed = random.uniform(PARTICLE_SPEED_MIN, PARTICLE_SPEED_MAX)
            lifetime = random.randint(PARTICLE_LIFETIME_MIN, PARTICLE_LIFETIME_MAX)
            size = random.randint(PARTICLE_SIZE_MIN, PARTICLE_SIZE_MAX)

            if random.random() < EXPLOSION_RADIUS_PROGRESS_FACTOR:
                color = (COLOR_YELLOW_R, COLOR_YELLOW_G, COLOR_YELLOW_B)
            elif random.random() < EXPLOSION_PROGRESS_MIDDLE:
                color = (COLOR_ORANGE_R, COLOR_ORANGE_G, COLOR_ORANGE_B)
            else:
                color = (COLOR_RED_R, COLOR_RED_G, COLOR_RED_B)

            self.particles.append({
                "x": x,
                "y": y,
                "dx": math.cos(angle) * speed,
                "dy": math.sin(angle) * speed,
                "lifetime": lifetime,
                "size": size,
                "color": color,
                "type": ParticleType.EXPLOSION
            })

    def create_hit_particles(self, x, y):
        for _ in range(PARTICLE_COUNT_EXPLOSION // EXPLOSION_GENERATION_SEGMENTS):
            angle = random.uniform(0, math.pi * EXPLOSION_PROGRESS_MULTIPLIER)
            speed = random.uniform(PARTICLE_SPEED_MIN, PARTICLE_SPEED_MAX) * EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER
            lifetime = random.randint(PARTICLE_LIFETIME_MIN // EXPLOSION_GENERATION_SEGMENTS,
                                      PARTICLE_LIFETIME_MAX // EXPLOSION_GENERATION_SEGMENTS)
            size = random.randint(PARTICLE_SIZE_MIN, PARTICLE_SIZE_MAX)

            self.particles.append({
                "x": x,
                "y": y,
                "dx": math.cos(angle) * speed,
                "dy": math.sin(angle) * speed,
                "lifetime": lifetime,
                "size": size,
                "color": (COLOR_WHITE_R, COLOR_WHITE_G, COLOR_WHITE_B),
                "type": ParticleType.SPARK
            })

    def update_particles(self):
        for particle in self.particles[:]:
            particle["lifetime"] -= 1
            particle["x"] += particle["dx"]
            particle["y"] += particle["dy"]
            particle["dy"] -= EXPLOSION_SPARK_LENGTH_MIN_MULTIPLIER

            if particle["lifetime"] <= 0:
                self.particles.remove(particle)

    def draw_particles(self):
        for particle in self.particles:
            alpha = min(COLOR_WHITE_R, particle["lifetime"] * EXPLOSION_GENERATION_SEGMENTS)
            color = (*particle["color"], alpha)

            if particle["type"] == ParticleType.EXPLOSION:
                arcade.draw_circle_filled(particle["x"], particle["y"], particle["size"], color)
            elif particle["type"] == ParticleType.SPARK:
                end_x = particle["x"] - particle["dx"] * EXPLOSION_GENERATION_SEGMENTS
                end_y = particle["y"] - particle["dy"] * EXPLOSION_GENERATION_SEGMENTS
                arcade.draw_line(particle["x"], particle["y"], end_x, end_y, color, particle["size"])
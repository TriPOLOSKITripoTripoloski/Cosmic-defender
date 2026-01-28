import math
from constants import *


class PhysicsManager:
    def __init__(self):
        pass

    def check_collision(self, obj1, obj2):
        dx = obj1.x - obj2.x
        dy = obj1.y - obj2.y
        distance = math.sqrt(dx * dx + dy * dy)

        radius1 = getattr(obj1, 'collision_radius', getattr(obj1, 'size', 0))
        radius2 = getattr(obj2, 'collision_radius', getattr(obj2, 'size', 0))

        return distance < (radius1 + radius2)

    def check_boundary_collision(self, x, y, radius, map_width, map_height):
        return (x - radius < BORDER_SIZE or x + radius > map_width - BORDER_SIZE or
                y - radius < BORDER_SIZE or y + radius > map_height - BORDER_SIZE)
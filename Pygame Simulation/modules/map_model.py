from pygame.math import Vector2

from modules.constants import *


class Map:
    def __init__(self, x, y):
        self.pos = Vector2(x, y)
        self.dim = Vector2(MAP_WIDTH, MAP_HEIGHT)
        self.border = BORDER

    def update(self, dt, pos):
        self.pos.x = pos.x
        self.pos.y = pos.y
        # print("Map position:",self.pos)

    def check_boundary(self, pos_valid, x, y, car):
        if x >= car["pos"].x + self.get_dim().x - car["length"] - self.get_border():
            pos_valid[0] = False
        if x <= car["pos"].x + self.get_border():
            pos_valid[0] = False

        if y >= car["pos"].y + self.get_dim().y - car["length"] - self.get_border():
            pos_valid[1] = False
        if y <= car["pos"].y + self.get_border():
            pos_valid[1] = False

        return pos_valid

    def get_pos(self):
        return self.pos

    def get_dim(self):
        return self.dim

    def get_border(self):
        return self.border

from math import cos, pi, sin, radians, degrees

from pygame.math import Vector2

from modules.config import Config
from modules.constants import *
from modules.generators import runge_kutta_generator, euler_approximation_generator


class Car:
    def __init__(self, x, y, config: Config, is_euler: bool = False, orient=180):
        self.pos = Vector2(x, y)
        self.vel = Vector2(0.0, 0.0)
        self.steer_angle = 0.0
        self.orient = orient
        self.prev_pos = Vector2(0, 0)
        self.pos_buf = Vector2(0, 0)

        self.config = config
        if is_euler:
            print("Setting generator to euler kutta")
            self.approx_generator = euler_approximation_generator(A=self.config.A, B=self.config.B, X=self.config.X_euler,
                                                                  delta=self.config.delta,
                                                                  step_size=self.config.step_size)
        else:
            print("Setting generator to runge kutta")
            self.approx_generator = runge_kutta_generator(A=self.config.A, B=self.config.B, X=self.config.X_rk,
                                                          delta=self.config.delta, step_size=self.config.step_size)
        next(self.approx_generator)

        self.sum_yaw_rk = radians(orient)

    def calculate(self, dt):
        """Calculate vehicle position"""
        pos_local = Vector2(0.0, 0.0)
        vel_local = Vector2(0.0, 0.0)

        steer_angle_rads = radians(self.steer_angle)

        x_new_rk = self.approx_generator.send((self.config.A, self.config.B, steer_angle_rads))
        v_lateral_value_rk, v_yaw_value_rk = x_new_rk[0, 0], x_new_rk[1, 0]
        max_limit = 50 / 180 * pi

        if abs(v_yaw_value_rk) > max_limit:
            v_yaw_value_rk = -max_limit if v_yaw_value_rk < 0 else max_limit

        self.sum_yaw_rk += v_yaw_value_rk * self.config.step_size
        self.orient = degrees(self.sum_yaw_rk) % 360

        vel_local.x = self.config.v_long * cos(self.sum_yaw_rk) * self.config.step_size
        vel_local.y = self.config.v_long * sin(pi + self.sum_yaw_rk) * self.config.step_size
        pos_local.x = self.pos.x + vel_local.x
        pos_local.y = self.pos.y + vel_local.y
        length = self.get_length()
        width = self.get_width()

        info = {
            "pos": pos_local, "vel": vel_local,
            "length": length, "width": width
        }
        # print("car_model.info: ", info)
        return info

    def update(self, dt, car_info, pos_valid):
        """Update the vehicle information"""
        if pos_valid[0]:
            self.pos.x = car_info["pos"].x
            self.vel.x = car_info["vel"].x
        else:
            self.vel.x = 0
        if pos_valid[1]:
            self.pos.y = car_info["pos"].y
            self.vel.y = car_info["vel"].y
        else:
            self.vel.y = 0

        # print("Car position=",self.pos)
        # print("Car velocity=",self.vel)

    def set_steer_angle(self, a):
        self.steer_angle = a

    @staticmethod
    def get_length():
        return VEHICLE_LENGTH

    @staticmethod
    def get_width():
        return VEHICLE_WIDTH

    def get_position(self):
        return self.pos

    def get_vel(self):
        return self.vel

    def get_prev_pos(self):
        return self.prev_pos

    def get_orientation(self):
        return self.orient

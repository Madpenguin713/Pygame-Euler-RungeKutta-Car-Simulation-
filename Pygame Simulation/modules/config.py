from typing import Optional

import numpy as np


class Config:
    __default_config = {
        "m": 1712,
        "la": 1.544,
        "lb": 1.364,
        "cf": 111,
        "cr": 121,
        "v_long": 50,
        "inertia": 100,
        "delta": 0,
        "r0": 0,
        "v0": 0,
        "step_size": 0.04,
        "time_interval": 50,
    }

    def __init__(self, custom_dict: Optional[dict] = None):
        if custom_dict is not None:
            self.__default_config.update(custom_dict)
        self.m = self.__default_config["m"]
        self.la = self.__default_config["la"]
        self.lb = self.__default_config["lb"]
        self.cf = self.__default_config["cf"]
        self.cr = self.__default_config["cr"]
        self.v_long = self.__default_config["v_long"]
        self.inertia = self.__default_config["inertia"]
        self.delta = self.__default_config["delta"]
        self.r0 = self.__default_config["r0"]
        self.v0 = self.__default_config["v0"]
        self.step_size = self.__default_config["step_size"]
        self.time_interval = self.__default_config["time_interval"]
        self.A = np.matrix([[(- self.cf - self.cr) / (self.m * self.v_long),
                             ((-(self.cf * self.la) + self.cr * self.lb) / (self.m * self.v_long)) - self.v_long],
                            [(-self.cf * self.la + self.cr * self.lb) / (self.inertia * self.v_long),
                             (-self.cf * (self.la ** 2) - self.cr * (self.lb ** 2)) / (
                                     self.inertia * self.v_long)]])
        self.B = np.matrix([[self.cf / self.m], [self.cf * self.la / self.inertia]])
        self.X_rk = np.matrix([[self.v0], [self.r0]], dtype='float64')
        self.X_euler = np.matrix([[self.v0], [self.r0]], dtype='float64')

    def get_m(self):
        return self.m

    def get_la(self):
        return self.la

    def get_lb(self):
        return self.lb

    def get_cf(self):
        return self.cf

    def get_cr(self):
        return self.cr

    def get_v_long(self):
        return self.v_long

    def get_inertia(self):
        return self.inertia

    def get_delta(self):
        return self.delta

    def get_r0(self):
        return self.r0

    def get_v0(self):
        return self.v0

    def get_step_size(self):
        return self.step_size

    def get_time_interval(self):
        return self.time_interval

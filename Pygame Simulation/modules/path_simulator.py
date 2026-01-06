import numpy as np

from modules.constants import cf, cr, m, v_long, la, lb, inertia, v0, r0, delta, time_interval, step_size


import matplotlib.pyplot as plt


def runge_kutta_generator(A, B, X, delta, step_size):
    while True:
        A, B, delta = yield X
        k1 = step_size * (A * X + B * delta)
        k2 = step_size * (A * (X + 0.5 * k1) + B * delta)
        k3 = step_size * (A * (X + 0.5 * k2) + B * delta)
        k4 = step_size * (A * (X + k3) + B * delta)
        X += (k1 + 2 * k2 + 2 * k3 + k4) / 6


def euler_approximation_generator(A, B, X, delta, step_size):
    x_new = X + step_size * (A * X + B * delta)
    while True:
        A, B, delta = yield x_new
        x_new += step_size * (A * x_new + B * delta)


def main():
    time_interval_adjusted = time_interval + (time_interval % step_size)

    t_s = np.arange(0, time_interval_adjusted, step_size)

    A = np.matrix([[(- cf - cr) / (m * v_long), ((-(cf * la) + cr * lb) / (m * v_long)) - v_long],
                   [(-cf * la + cr * lb) / (inertia * v_long),
                    ((-cf * (la ** 2) - cr * (lb ** 2))) / ((inertia) * v_long)]])
    print(f"1. {A}")
    B = np.matrix([[cf / m], [cf * la / inertia]])

    X_rk = np.matrix([[v0], [r0]], dtype='float64')
    X_euler = np.matrix([[v0], [r0]], dtype='float64')

    rk_generator = runge_kutta_generator(A=A, B=B, X=X_rk, delta=delta, step_size=step_size)
    euler_generator = euler_approximation_generator(A=A, B=B, X=X_euler, delta=delta, step_size=step_size)

    next(rk_generator)
    next(euler_generator)

    v_lateral_values_rk = []
    v_yaw_values_rk = []
    v_lateral_values_euler = []
    v_yaw_values_euler = []

    for t in t_s:
        x_new_rk = rk_generator.send((A, B, delta))
        x_new_euler = euler_generator.send((A, B, delta))

        v_lateral_rk, v_yaw_rk = x_new_rk[0, 0], x_new_rk[1, 0]
        v_lateral_euler, v_yaw_euler = x_new_euler[0, 0], x_new_euler[1, 0]

        v_lateral_values_rk.append(v_lateral_rk)
        v_yaw_values_rk.append(v_yaw_rk)
        v_lateral_values_euler.append(v_lateral_euler)
        v_yaw_values_euler.append(v_yaw_euler)

    x_positions_rk = np.zeros_like(t_s)
    y_positions_rk = np.zeros_like(t_s)

    x_positions_euler = np.zeros_like(t_s)
    y_positions_euler = np.zeros_like(t_s)

    x_rk, y_rk = 0, 0
    x_euler, y_euler = 0, 0

    sum_yaw_rk = 0
    sum_yaw_euler = 0

    for i, t in enumerate(t_s):
        x_positions_rk[i] = x_rk
        y_positions_rk[i] = y_rk

        x_positions_euler[i] = x_euler
        y_positions_euler[i] = y_euler

        sum_yaw_rk += v_yaw_values_rk[i] * step_size
        sum_yaw_euler += v_yaw_values_euler[i] * step_size

        delta_x_rk = v_long * np.cos(sum_yaw_rk) * step_size
        delta_y_rk = v_long * np.sin(sum_yaw_rk) * step_size

        delta_x_euler = v_long * np.cos(sum_yaw_euler) * step_size
        delta_y_euler = v_long * np.sin(sum_yaw_euler) * step_size

        x_rk += delta_x_rk
        y_rk += delta_y_rk

        x_euler += delta_x_euler
        y_euler += delta_y_euler

    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    plt.plot(x_positions_rk, y_positions_rk, label='Runge-Kutta')
    plt.title('Vehicle Positions (Runge-Kutta)')
    plt.xlabel('X Position')
    plt.ylabel('Y Position')
    plt.legend()

    plt.subplot(1, 2, 2)
    plt.plot(x_positions_euler, y_positions_euler, label='Euler')
    plt.title('Vehicle Positions (Euler)')
    plt.xlabel('X Position')
    plt.ylabel('Y Position')
    plt.legend()

    plt.tight_layout()
    plt.show()


if __name__ == '__main__':
    main()

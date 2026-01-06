def runge_kutta_generator(A, B, X, delta, step_size):
    old_delta = delta
    while True:
        A, B, delta = yield X
        if delta != old_delta:
            X[0, 0] = 0
            X[1, 0] = 0
            old_delta = delta
        k1 = step_size * (A * X + B * delta)
        k2 = step_size * (A * (X + 0.5 * k1) + B * delta)
        k3 = step_size * (A * (X + 0.5 * k2) + B * delta)
        k4 = step_size * (A * (X + k3) + B * delta)
        X += (k1 + 2 * k2 + 2 * k3 + k4) / 6


def euler_approximation_generator(A, B, X, delta, step_size):
    old_delta = delta
    x_new = X + step_size * (A * X + B * delta)
    while True:
        A, B, delta = yield x_new
        if delta != old_delta:
            X[0, 0] = 0
            X[1, 0] = 0
            old_delta = delta
            x_new = X + step_size * (A * X + B * delta)
        x_new += step_size * (A * x_new + B * delta)

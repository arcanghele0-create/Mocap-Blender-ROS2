import math


class OneEuroFilter:

    def __init__(self, min_cutoff=1.0, beta=0.05,
                 d_cutoff=1.0):

        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff

        self.x_anterior = None
        self.dx_anterior = 0.0
        self.t_anterior = None

    def alpha(self, cutoff, dt):

        r = 2 * math.pi * cutoff * dt

        return r / (r + 1)

    def suavizar(self, alpha, x, anterior):

        return alpha * x + (1 - alpha) * anterior

    def filtrar(self, x, t):

        if self.t_anterior is None:

            self.x_anterior = x
            self.t_anterior = t

            return x

        dt = max(t - self.t_anterior, 0.000001)

        dx = (x - self.x_anterior) / dt

        alpha_d = self.alpha(self.d_cutoff, dt)

        dx_filtrado = self.suavizar(
            alpha_d, dx, self.dx_anterior
        )

        cutoff = self.min_cutoff + (
            self.beta * abs(dx_filtrado)
        )

        alpha_x = self.alpha(cutoff, dt)

        x_filtrado = self.suavizar(
            alpha_x, x, self.x_anterior
        )

        self.x_anterior = x_filtrado
        self.dx_anterior = dx_filtrado
        self.t_anterior = t

        return x_filtrado

import random

from game.constants import NEUTRAL, PALETTE


class Board:
    def __init__(self, n, k, palette, colors, owners, neighbors=None):
        self.n = n
        self.k = k
        self.palette = palette
        self.colors = colors
        self.owners = owners
        if neighbors is None:
            self.neighbors = self.find_neighbors()
        else:
            self.neighbors = neighbors

    def index(self, r, c):
        return r * self.n + c

    def position(self, i):
        r = i // self.n
        c = i % self.n
        return r, c

    def find_neighbors(self):
        neighbors = []
        for i in range(self.n * self.n):
            r, c = self.position(i)
            near = []
            if r > 0:
                near.append(self.index(r - 1, c))
            if r < self.n - 1:
                near.append(self.index(r + 1, c))
            if c > 0:
                near.append(self.index(r, c - 1))
            if c < self.n - 1:
                near.append(self.index(r, c + 1))
            neighbors.append(near)
        return neighbors

    def copy(self):
        colors = list(self.colors)
        owners = list(self.owners)
        return Board(self.n, self.k, self.palette, colors, owners, self.neighbors)


def create_random_board(n, k):
    colors = []
    owners = []
    for i in range(n * n):
        colors.append(random.randrange(k))
        owners.append(NEUTRAL)
    return Board(n, k, PALETTE[:k], colors, owners)

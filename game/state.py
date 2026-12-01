import random

from game.board import create_random_board
from game.constants import MAX_K, MAX_N, MIN_K, MIN_N, NEUTRAL, P1, P2
from game.player import PlayerInfo


def flood_fill(board, start):
    color = board.colors[start]
    region = {start}
    stack = [start]
    while len(stack) > 0:
        i = stack.pop()
        for j in board.neighbors[i]:
            if j not in region and board.colors[j] == color:
                region.add(j)
                stack.append(j)
    return region


def create_initial_state(n, k, first_player):
    if n < MIN_N or n > MAX_N:
        raise ValueError(f"N mora biti od {MIN_N} do {MAX_N}")
    if k < MIN_K or k > MAX_K:
        raise ValueError(f"K mora biti od {MIN_K} do {MAX_K}")

    board = create_random_board(n, k)
    start1 = board.index(0, 0)
    start2 = board.index(n - 1, n - 1)

    while board.colors[start1] == board.colors[start2]:
        board.colors[start2] = random.randrange(k)

    region1 = flood_fill(board, start1)
    for i in region1:
        board.owners[i] = P1

    region2 = flood_fill(board, start2)
    for i in region2:
        board.owners[i] = P2

    players = {
        P1: PlayerInfo(board, start1, region1),
        P2: PlayerInfo(board, start2, region2)
    }
    return GameState(board, players, first_player)


class GameState:
    def __init__(self, board, players, current_player):
        self.board = board
        self.players = players
        self.current_player = current_player

    def opponent(self, player):
        if player == P1:
            return P2
        return P1

    def legal_moves(self):
        player = self.current_player
        info = self.players[player]
        moves = set()
        for i in info.region:
            for j in self.board.neighbors[i]:
                color = self.board.colors[j]
                if self.board.owners[j] != player and color != info.get_color():
                    moves.add(color)
        return sorted(moves)

    def is_valid_move(self, color):
        return color in self.legal_moves()

    def is_game_over(self):
        if self.players[P1].get_size() == 0 or self.players[P2].get_size() == 0:
            return True
        return len(self.legal_moves()) == 0

    def winner(self):
        if not self.is_game_over():
            return None
        size1 = self.players[P1].get_size()
        size2 = self.players[P2].get_size()
        if size1 > size2:
            return P1
        if size2 > size1:
            return P2
        return NEUTRAL

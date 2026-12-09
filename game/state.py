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


def conquer(board, region, color, player):
    visited = set(region)
    new_fields = set()
    stack = list(region)
    while len(stack) > 0:
        i = stack.pop()
        for j in board.neighbors[i]:
            if j not in visited and board.colors[j] == color and board.owners[j] != player:
                visited.add(j)
                new_fields.add(j)
                stack.append(j)
    return new_fields


def create_initial_state(n, k, first_player):
    if n < MIN_N or n > MAX_N:
        raise ValueError(f"N mora biti od {MIN_N} do {MAX_N}")
    if k < MIN_K or k > MAX_K:
        raise ValueError(f"K mora biti od {MIN_K} do {MAX_K}")

    board = create_random_board(n, k)
    start1 = board.index(0, 0)
    start2 = board.index(n - 1, n - 1)
    board.owners[start1] = P1
    board.owners[start2] = P2

    players = {
        P1: PlayerInfo(board, start1, {start1}),
        P2: PlayerInfo(board, start2, {start2})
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
        moves = set()
        for i in self.players[player].region:
            for j in self.board.neighbors[i]:
                if self.board.owners[j] != player:
                    moves.add(self.board.colors[j])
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

    def apply_move(self, color):
        if not self.is_valid_move(color):
            raise ValueError(f"Boja {color} nije dozvoljen potez")

        player = self.current_player
        opponent = self.opponent(player)
        new_fields = conquer(self.board, self.players[player].region, color, player)

        for i in new_fields:
            if self.board.owners[i] == opponent:
                self.players[opponent].region.discard(i)
            self.board.owners[i] = player
            self.players[player].region.add(i)

        for i in self.players[player].region:
            self.board.colors[i] = color

        self.current_player = opponent

    def clone(self):
        board = self.board.copy()
        old1 = self.players[P1]
        old2 = self.players[P2]
        players = {
            P1: PlayerInfo(board, old1.start, set(old1.region)),
            P2: PlayerInfo(board, old2.start, set(old2.region))
        }
        return GameState(board, players, self.current_player)

    def next_states(self):
        states = []
        for color in self.legal_moves():
            new_state = self.clone()
            new_state.apply_move(color)
            states.append((color, new_state))
        return states

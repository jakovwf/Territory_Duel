from game.constants import DEFAULT_DEPTH, P1

HUMAN_VS_HUMAN = "human_vs_human"
HUMAN_VS_COMPUTER = "human_vs_computer"


class GameConfig:
    def __init__(self, n, k, first_player=P1, computer_player=None, depth=DEFAULT_DEPTH):
        self.n = n
        self.k = k
        self.first_player = first_player
        self.computer_player = computer_player
        self.depth = depth

    def is_computer(self, player):
        return self.computer_player == player

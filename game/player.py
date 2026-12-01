class PlayerInfo:
    def __init__(self, board, start, region):
        self.board = board
        self.start = start
        self.region = region

    def get_color(self):
        return self.board.colors[self.start]

    def get_size(self):
        return len(self.region)

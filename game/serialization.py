import json

from game.board import Board
from game.constants import P1, P2
from game.player import PlayerInfo
from game.state import GameState


def load_state(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    palette = []
    for i in range(len(data["palette"])):
        palette.append(data["palette"][str(i)])

    rows = data["board"]
    n = len(rows)
    k = len(palette)

    colors = []
    owners = []
    region1 = set()
    region2 = set()
    for row in rows:
        for color, owner in row:
            i = len(owners)
            colors.append(color)
            owners.append(owner)
            if owner == P1:
                region1.add(i)
            elif owner == P2:
                region2.add(i)

    board = Board(n, k, palette, colors, owners)
    start1 = board.index(0, 0)
    start2 = board.index(n - 1, n - 1)
    players = {
        P1: PlayerInfo(board, start1, region1),
        P2: PlayerInfo(board, start2, region2)
    }
    return GameState(board, players, data["current_player"])

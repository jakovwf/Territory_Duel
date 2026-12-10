import json

from game.board import Board
from game.constants import MAX_K, MAX_N, MIN_K, MIN_N, NEUTRAL, P1, P2
from game.player import PlayerInfo
from game.state import GameState


def save_state(state, path):
    data = {}

    data["palette"] = {}
    for i in range(len(state.board.palette)):
        data["palette"][str(i)] = state.board.palette[i]

    data["board"] = []
    for r in range(state.board.n):
        row = []
        for c in range(state.board.n):
            i = state.board.index(r, c)
            row.append([state.board.colors[i], state.board.owners[i]])
        data["board"].append(row)

    data["current_player"] = state.current_player

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


def is_hex_color(text):
    if type(text) != str:
        return False
    if len(text) != 7:
        return False
    if text[0] != "#":
        return False
    for ch in text[1:]:
        if ch not in "0123456789abcdefABCDEF":
            return False
    return True


def check_data(data):
    if type(data) != dict:
        raise ValueError("Fajl mora da sadrzi JSON objekat")
    for key in ["palette", "board", "current_player"]:
        if key not in data:
            raise ValueError(f"Nedostaje kljuc '{key}'")

    palette = data["palette"]
    if type(palette) != dict:
        raise ValueError("Paleta mora biti recnik")
    k = len(palette)
    if k < MIN_K or k > MAX_K:
        raise ValueError(f"Broj boja mora biti od {MIN_K} do {MAX_K}")
    for i in range(k):
        if str(i) not in palette:
            raise ValueError(f"U paleti nedostaje boja sa kljucem '{i}'")
        if not is_hex_color(palette[str(i)]):
            raise ValueError(f"Boja '{i}' u paleti nije ispravan HEX zapis")

    board = data["board"]
    if type(board) != list:
        raise ValueError("Tabla mora biti lista")
    n = len(board)
    if n < MIN_N or n > MAX_N:
        raise ValueError(f"Dimenzija table mora biti od {MIN_N} do {MAX_N}")

    for r in range(n):
        row = board[r]
        if type(row) != list or len(row) != n:
            raise ValueError(f"Red {r} nije lista duzine {n}, tabla mora biti kvadratna")
        for c in range(n):
            field = row[c]
            if type(field) != list or len(field) != 2:
                raise ValueError(f"Polje ({r}, {c}) mora biti lista [boja, vlasnik]")
            color = field[0]
            owner = field[1]
            if type(color) != int or type(owner) != int:
                raise ValueError(f"Boja i vlasnik polja ({r}, {c}) moraju biti celi brojevi")
            if color < 0 or color >= k:
                raise ValueError(f"Boja polja ({r}, {c}) mora biti od 0 do {k - 1}")
            if owner not in (NEUTRAL, P1, P2):
                raise ValueError(f"Vlasnik polja ({r}, {c}) mora biti 0, 1 ili 2")

    if type(data["current_player"]) != int or data["current_player"] not in (P1, P2):
        raise ValueError("Igrac na potezu mora biti 1 ili 2")


def check_region(board, region, name):
    if len(region) == 0:
        return

    first = None
    for i in region:
        first = i
        break

    color = board.colors[first]
    for i in region:
        if board.colors[i] != color:
            raise ValueError(f"Polja igraca {name} nisu iste boje")

    visited = {first}
    stack = [first]
    while len(stack) > 0:
        i = stack.pop()
        for j in board.neighbors[i]:
            if j in region and j not in visited:
                visited.add(j)
                stack.append(j)

    if len(visited) != len(region):
        raise ValueError(f"Region igraca {name} nije povezan")


def load_state(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    check_data(data)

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
    check_region(board, region1, "P1")
    check_region(board, region2, "P2")

    start1 = board.index(0, 0)
    start2 = board.index(n - 1, n - 1)
    players = {
        P1: PlayerInfo(board, start1, region1),
        P2: PlayerInfo(board, start2, region2)
    }
    return GameState(board, players, data["current_player"])

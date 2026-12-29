from game.constants import NEUTRAL, P1, P2, SAFE_MOVES_WEIGHT, SIZE_WEIGHT, WIN_SCORE


def regions_touch(state):
    board = state.board
    for i in state.players[P1].region:
        for j in board.neighbors[i]:
            if board.owners[j] == P2:
                return True
    return False


def count_safe_moves(state, player):
    board = state.board
    opponent = state.opponent(player)
    colors = set()
    unsafe = set()
    visited = set()
    stack = []

    for i in state.players[player].region:
        for j in board.neighbors[i]:
            if board.owners[j] == NEUTRAL and j not in visited:
                visited.add(j)
                stack.append(j)
                colors.add(board.colors[j])

    while len(stack) > 0:
        i = stack.pop()
        for j in board.neighbors[i]:
            if board.owners[j] == opponent:
                unsafe.add(board.colors[i])
            elif board.owners[j] == NEUTRAL and j not in visited and board.colors[j] == board.colors[i]:
                visited.add(j)
                stack.append(j)

    return len(colors) - len(unsafe)


def evaluate(state, player, depth):
    opponent = state.opponent(player)
    my_size = state.players[player].get_size()
    opponent_size = state.players[opponent].get_size()

    if opponent_size == 0:
        return WIN_SCORE + depth
    if my_size == 0:
        return -WIN_SCORE - depth

    if regions_touch(state):
        if state.current_player == player:
            return WIN_SCORE + depth - 1
        return -WIN_SCORE - depth + 1

    size_diff = my_size - opponent_size
    safe_diff = count_safe_moves(state, player) - count_safe_moves(state, opponent)
    return SIZE_WEIGHT * size_diff + SAFE_MOVES_WEIGHT * safe_diff

from game.heuristic import evaluate, regions_touch


def alphabeta(state, depth, alpha, beta, player):
    if depth == 0 or state.is_game_over() or regions_touch(state):
        return evaluate(state, player, depth)

    if state.current_player == player:
        best = float("-inf")
        for color, new_state in state.next_states():
            score = alphabeta(new_state, depth - 1, alpha, beta, player)
            best = max(best, score)
            alpha = max(alpha, best)
            if alpha >= beta:
                break
        return best

    best = float("inf")
    for color, new_state in state.next_states():
        score = alphabeta(new_state, depth - 1, alpha, beta, player)
        best = min(best, score)
        beta = min(beta, best)
        if alpha >= beta:
            break
    return best


def best_move(state, player, depth):
    best_color = None
    best_score = float("-inf")
    for color, new_state in state.next_states():
        score = alphabeta(new_state, depth - 1, best_score, float("inf"), player)
        if score > best_score:
            best_score = score
            best_color = color
    return best_color

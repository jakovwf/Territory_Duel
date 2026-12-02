import unittest

from game.board import Board
from game.constants import P1, P2, PALETTE
from game.player import PlayerInfo
from game.state import GameState, create_initial_state, flood_fill


def napravi_stanje(n, boje, vlasnici):
    board = Board(n, 5, PALETTE[:5], boje, vlasnici)
    region1 = set()
    region2 = set()
    for i in range(n * n):
        if vlasnici[i] == P1:
            region1.add(i)
        elif vlasnici[i] == P2:
            region2.add(i)
    players = {
        P1: PlayerInfo(board, 0, region1),
        P2: PlayerInfo(board, n * n - 1, region2)
    }
    return GameState(board, players, P1)


class TestIgre(unittest.TestCase):

    def test_pocetno_stanje(self):
        stanje = create_initial_state(5, 3, P2)
        self.assertEqual(len(stanje.board.colors), 25)
        self.assertEqual(stanje.current_player, P2)
        self.assertEqual(stanje.board.owners[0], P1)
        self.assertEqual(stanje.board.owners[24], P2)
        self.assertEqual(stanje.board.owners.count(0), 23)
        self.assertEqual(stanje.players[P1].region, {0})
        self.assertEqual(stanje.players[P2].region, {24})

    def test_povezana_polja(self):
        stanje = napravi_stanje(3, [0, 0, 1,
                                    1, 0, 2,
                                    0, 3, 4],
                                   [1, 1, 0,
                                    0, 1, 0,
                                    0, 0, 2])
        self.assertEqual(flood_fill(stanje.board, 0), {0, 1, 4})

    def test_dozvoljeni_potezi(self):
        stanje = napravi_stanje(3, [0, 1, 2,
                                    3, 1, 2,
                                    2, 3, 4],
                                   [1, 0, 0,
                                    0, 0, 0,
                                    0, 0, 2])
        self.assertEqual(stanje.legal_moves(), [1, 3])
        self.assertTrue(stanje.is_valid_move(1))
        self.assertFalse(stanje.is_valid_move(0))
        self.assertFalse(stanje.is_valid_move(2))
        self.assertFalse(stanje.is_game_over())

        stanje.current_player = P2
        self.assertEqual(stanje.legal_moves(), [2, 3])

        stanje = napravi_stanje(2, [0, 0,
                                    1, 1],
                                   [1, 0,
                                    0, 2])
        self.assertEqual(stanje.legal_moves(), [0, 1])

    def test_regioni_se_dodiruju(self):
        stanje = napravi_stanje(2, [0, 1,
                                    2, 1],
                                   [1, 2,
                                    0, 2])
        self.assertEqual(stanje.legal_moves(), [1, 2])

        stanje = napravi_stanje(2, [0, 0,
                                    1, 0],
                                   [1, 2,
                                    0, 2])
        self.assertEqual(stanje.legal_moves(), [0, 1])

    def test_kraj_igre(self):
        stanje = napravi_stanje(2, [0, 0,
                                    1, 0],
                                   [1, 1,
                                    0, 1])
        self.assertTrue(stanje.is_game_over())
        self.assertEqual(stanje.winner(), P1)

        stanje = napravi_stanje(2, [0, 0,
                                    0, 0],
                                   [2, 2,
                                    2, 2])
        self.assertEqual(stanje.legal_moves(), [])
        self.assertTrue(stanje.is_game_over())
        self.assertEqual(stanje.winner(), P2)


if __name__ == "__main__":
    unittest.main()

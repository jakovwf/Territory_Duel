import tkinter as tk
from tkinter import filedialog

from game.ai import best_move
from game.constants import NEUTRAL, P1, P2
from game.serialization import save_state
from game.state import create_initial_state

DOT_COLORS = {P1: "black", P2: "white"}


class GameView(tk.Frame):
    def __init__(self, master, state, config, on_back):
        super().__init__(master, padx=10, pady=10)
        self.state = state
        self.settings = config
        self.on_back = on_back
        self.color_buttons = []
        self.computer_move_id = None

        self._build()
        self._build_palette()
        self.after_move()

    def _build(self):
        self.canvas = tk.Canvas(self, width=450, height=450, bg="white", highlightthickness=0)
        self.canvas.pack(side="top", fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.redraw())

        self.palette_frame = tk.Frame(self)
        self.palette_frame.pack(side="top", pady=5)

        self.turn_label = tk.Label(self, text="", font=("Arial", 11, "bold"))
        self.turn_label.pack(side="top")
        self.size_label = tk.Label(self, text="")
        self.size_label.pack(side="top")
        self.message_label = tk.Label(self, text="", fg="blue")
        self.message_label.pack(side="top")

        buttons = tk.Frame(self)
        buttons.pack(side="top", pady=5)
        tk.Button(buttons, text="Nazad u meni", command=self.go_back).pack(side="left", padx=5)
        tk.Button(buttons, text="Nova igra", command=self.new_game).pack(side="left", padx=5)
        tk.Button(buttons, text="Sačuvaj stanje", command=self.save_game).pack(side="left", padx=5)

    def _build_palette(self):
        for b in self.color_buttons:
            b.destroy()
        self.color_buttons = []
        for color in range(self.state.board.k):
            b = tk.Button(self.palette_frame, width=3, bg=self.state.board.palette[color],
                          activebackground=self.state.board.palette[color],
                          disabledforeground="black",
                          command=lambda c=color: self.on_color_chosen(c))
            b.pack(side="left", padx=2)
            self.color_buttons.append(b)

    def redraw(self):
        board = self.state.board
        n = board.n
        self.canvas.delete("all")
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        cell = max(1, min(width, height) // n)
        x0 = (width - cell * n) // 2
        y0 = (height - cell * n) // 2

        starts = {}
        for player, info in self.state.players.items():
            starts[info.start] = player

        for i in range(n * n):
            r, c = board.position(i)
            x = x0 + c * cell
            y = y0 + r * cell
            self.canvas.create_rectangle(x, y, x + cell, y + cell,
                                         fill=board.palette[board.colors[i]], outline="gray30")
            owner = board.owners[i]
            cx, cy = x + cell / 2, y + cell / 2
            if i in starts:
                player = starts[i]
                size = max(6, cell // 3)
                self.canvas.create_text(cx, cy, text=f"P{player}",
                                        fill=DOT_COLORS[player], font=("Arial", size, "bold"))
            elif owner != NEUTRAL:
                d = max(2, cell // 6)
                self.canvas.create_oval(cx - d, cy - d, cx + d, cy + d,
                                        fill=DOT_COLORS[owner], outline=DOT_COLORS[owner])

    def update_palette(self):
        legal = []
        if not self.state.is_game_over() and not self.settings.is_computer(self.state.current_player):
            legal = self.state.legal_moves()
        for color, b in enumerate(self.color_buttons):
            if color in legal:
                b.config(state="normal", text="")
            else:
                b.config(state="disabled", text="X")

    def update_status(self):
        player = self.state.current_player
        if self.state.is_game_over():
            self.turn_label.config(text="")
        elif self.settings.is_computer(player):
            self.turn_label.config(text=f"Na potezu: P{player} (računar)")
        else:
            self.turn_label.config(text=f"Na potezu: P{player} (čovek)")
        p1 = self.state.players[P1].get_size()
        p2 = self.state.players[P2].get_size()
        self.size_label.config(text=f"Region P1: {p1}   Region P2: {p2}")

    def set_message(self, text):
        self.message_label.config(text=text)

    def on_color_chosen(self, color):
        if self.state.is_game_over():
            return
        if self.settings.is_computer(self.state.current_player):
            return
        self.play(color)

    def play(self, color):
        if not self.state.is_valid_move(color):
            self.set_message(f"Potez nije ispravan (boja {color}), izaberite drugu boju")
            return
        self.state.apply_move(color)
        self.set_message("")
        self.after_move()

    def end_message(self):
        size1 = self.state.players[P1].get_size()
        size2 = self.state.players[P2].get_size()
        winner = self.state.winner()
        if size1 == 0 or size2 == 0:
            return f"Kraj igre: P{winner} je preuzeo ceo protivnički region i pobedio"
        if winner == NEUTRAL:
            return (f"Kraj igre: P{self.state.current_player} nema dozvoljen potez, "
                    f"nerešeno ({size1} : {size2})")
        return (f"Kraj igre: P{self.state.current_player} nema dozvoljen potez, "
                f"pobednik je P{winner} ({size1} : {size2})")

    def save_game(self):
        path = filedialog.asksaveasfilename(
            title="Sačuvaj stanje",
            defaultextension=".json",
            filetypes=[("JSON fajlovi", "*.json"), ("Svi fajlovi", "*.*")])
        if not path:
            return
        try:
            save_state(self.state, path)
        except Exception as e:
            self.set_message(f"Greška pri čuvanju: {e}")
            return
        self.set_message("Stanje je sačuvano")

    def after_move(self):
        self.update_status()
        self.update_palette()
        self.redraw()
        if self.state.is_game_over():
            self.set_message(self.end_message())
        elif self.settings.is_computer(self.state.current_player):
            self.request_computer_move()

    def request_computer_move(self):
        self.set_message("Računar razmišlja...")
        self.computer_move_id = self.after(0, self.play_computer_move)

    def play_computer_move(self):
        self.computer_move_id = None
        self.update_idletasks()
        color = best_move(self.state, self.state.current_player, self.settings.depth)
        self.play(color)

    def cancel_computer_move(self):
        if self.computer_move_id is not None:
            self.after_cancel(self.computer_move_id)
            self.computer_move_id = None

    def go_back(self):
        self.cancel_computer_move()
        self.on_back()

    def new_game(self):
        self.cancel_computer_move()
        self.state = create_initial_state(self.settings.n, self.settings.k,
                                          self.settings.first_player)
        self.set_message("")
        self._build_palette()
        self.after_move()

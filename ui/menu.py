import tkinter as tk
from tkinter import filedialog

from game.constants import DEFAULT_DEPTH, MAX_DEPTH, MAX_K, MAX_N, MIN_DEPTH, MIN_K, MIN_N, P1, P2
from game.serialization import load_state
from game.state import create_initial_state
from ui.config import HUMAN_VS_COMPUTER, HUMAN_VS_HUMAN, GameConfig


class MenuFrame(tk.Frame):
    def __init__(self, master, on_start):
        super().__init__(master, padx=20, pady=20)
        self.on_start = on_start

        self.mode_var = tk.StringVar(value=HUMAN_VS_HUMAN)
        self.first_var = tk.StringVar(value="human")
        self.human_as_var = tk.IntVar(value=P1)
        self.hh_first_var = tk.IntVar(value=P1)
        self.n_var = tk.StringVar(value="10")
        self.k_var = tk.StringVar(value="8")
        self.depth_var = tk.StringVar(value=str(DEFAULT_DEPTH))

        self._build()
        self._update_mode_options()

    def _build(self):
        tk.Label(self, text="Borba za teritoriju", font=("Arial", 16, "bold")).pack(pady=(0, 10))

        mode_box = tk.LabelFrame(self, text="Režim", padx=10, pady=5)
        mode_box.pack(fill="x", pady=5)
        tk.Radiobutton(mode_box, text="Dva igrača", variable=self.mode_var,
                       value=HUMAN_VS_HUMAN, command=self._update_mode_options).pack(anchor="w")
        tk.Radiobutton(mode_box, text="Igrač protiv računara", variable=self.mode_var,
                       value=HUMAN_VS_COMPUTER, command=self._update_mode_options).pack(anchor="w")

        self.options_box = tk.Frame(self)
        self.options_box.pack(fill="x")

        self.hh_frame = tk.LabelFrame(self.options_box, text="Prvi igra", padx=10, pady=5)
        tk.Radiobutton(self.hh_frame, text="P1", variable=self.hh_first_var, value=P1).pack(side="left")
        tk.Radiobutton(self.hh_frame, text="P2", variable=self.hh_first_var, value=P2).pack(side="left")

        self.hc_frame = tk.Frame(self.options_box)
        first_box = tk.LabelFrame(self.hc_frame, text="Ko igra prvi", padx=10, pady=5)
        first_box.pack(fill="x", pady=5)
        tk.Radiobutton(first_box, text="Čovek", variable=self.first_var, value="human").pack(side="left")
        tk.Radiobutton(first_box, text="Računar", variable=self.first_var, value="computer").pack(side="left")
        as_box = tk.LabelFrame(self.hc_frame, text="Čovek igra kao", padx=10, pady=5)
        as_box.pack(fill="x", pady=5)
        tk.Radiobutton(as_box, text="P1", variable=self.human_as_var, value=P1).pack(side="left")
        tk.Radiobutton(as_box, text="P2", variable=self.human_as_var, value=P2).pack(side="left")

        depth_box = tk.LabelFrame(self.hc_frame, text="Računar", padx=10, pady=5)
        depth_box.pack(fill="x", pady=5)
        tk.Label(depth_box, text=f"Dubina ({MIN_DEPTH}-{MAX_DEPTH}):").pack(side="left")
        tk.Spinbox(depth_box, from_=MIN_DEPTH, to=MAX_DEPTH, textvariable=self.depth_var, width=5).pack(side="left", padx=5)

        size_box = tk.LabelFrame(self, text="Tabla", padx=10, pady=5)
        size_box.pack(fill="x", pady=5)
        tk.Label(size_box, text=f"N ({MIN_N}-{MAX_N}):").grid(row=0, column=0, sticky="w")
        tk.Spinbox(size_box, from_=MIN_N, to=MAX_N, textvariable=self.n_var, width=5).grid(row=0, column=1, padx=5)
        tk.Label(size_box, text=f"K ({MIN_K}-{MAX_K}):").grid(row=1, column=0, sticky="w")
        tk.Spinbox(size_box, from_=MIN_K, to=MAX_K, textvariable=self.k_var, width=5).grid(row=1, column=1, padx=5)

        tk.Button(self, text="Igraj", width=25, command=self._on_play).pack(pady=(10, 3))
        tk.Button(self, text="Učitaj stanje iz fajla", width=25, command=self._on_load).pack(pady=3)

        self.error_label = tk.Label(self, text="", fg="red", wraplength=300, justify="left")
        self.error_label.pack(pady=5)

    def _update_mode_options(self):
        self.hh_frame.pack_forget()
        self.hc_frame.pack_forget()
        if self.mode_var.get() == HUMAN_VS_COMPUTER:
            self.hc_frame.pack(fill="x")
        else:
            self.hh_frame.pack(fill="x", pady=5)

    def _show_error(self, text):
        self.error_label.config(text=text)

    def _read_int(self, var, name, low, high):
        try:
            value = int(var.get().strip())
        except ValueError:
            self._show_error(f"{name} mora biti ceo broj.")
            return None
        if value < low or value > high:
            self._show_error(f"{name} mora biti od {low} do {high}.")
            return None
        return value

    def _read_depth(self):
        if self.mode_var.get() == HUMAN_VS_HUMAN:
            return DEFAULT_DEPTH
        return self._read_int(self.depth_var, "Dubina", MIN_DEPTH, MAX_DEPTH)

    def _make_config(self, n, k, depth):
        if self.mode_var.get() == HUMAN_VS_COMPUTER:
            human = self.human_as_var.get()
            if human == P1:
                computer = P2
            else:
                computer = P1
            if self.first_var.get() == "human":
                first = human
            else:
                first = computer
            return GameConfig(n, k, first, computer, depth)
        return GameConfig(n, k, self.hh_first_var.get())

    def _on_play(self):
        n = self._read_int(self.n_var, "N", MIN_N, MAX_N)
        if n is None:
            return
        k = self._read_int(self.k_var, "K", MIN_K, MAX_K)
        if k is None:
            return
        depth = self._read_depth()
        if depth is None:
            return
        config = self._make_config(n, k, depth)
        state = create_initial_state(n, k, config.first_player)
        self._show_error("")
        self.on_start(state, config)

    def _on_load(self):
        path = filedialog.askopenfilename(
            title="Učitaj stanje",
            filetypes=[("JSON fajlovi", "*.json"), ("Svi fajlovi", "*.*")])
        if not path:
            return
        self.load_from_path(path)

    def load_from_path(self, path):
        depth = self._read_depth()
        if depth is None:
            return
        try:
            state = load_state(path)
        except Exception as e:
            self._show_error(f"Greška pri učitavanju: {e}")
            return
        config = self._make_config(state.board.n, state.board.k, depth)
        config.first_player = state.current_player
        self._show_error("")
        self.on_start(state, config)

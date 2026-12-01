import tkinter as tk

from ui.game_view import GameView
from ui.menu import MenuFrame


class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Borba za teritoriju")
        self.root.minsize(400, 450)
        self.current = None
        self.show_menu()

    def _set_frame(self, frame):
        if self.current is not None:
            self.current.destroy()
        self.current = frame
        frame.pack(fill="both", expand=True)

    def show_menu(self):
        self._set_frame(MenuFrame(self.root, self.show_game))

    def show_game(self, state, config):
        self._set_frame(GameView(self.root, state, config, self.show_menu))

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()

import tkinter as tk
from tkinter import messagebox, ttk

from game import COLUMNS, ROWS, DIRECTIONS, SnakeGame

MIN_WIDTH, MIN_HEIGHT = 480, 400


def window_size(width_text, height_text, max_width, max_height):
    try:
        width, height = int(width_text), int(height_text)
    except ValueError:
        raise ValueError("Введите ширину и высоту целыми числами.") from None
    if not (MIN_WIDTH <= width <= max_width and MIN_HEIGHT <= height <= max_height):
        raise ValueError(f"Ширина: {MIN_WIDTH}–{max_width}, высота: {MIN_HEIGHT}–{max_height}.")
    return width, height


class App:
    def __init__(self, root):
        self.root = root
        self.game = SnakeGame()
        root.title("Змейка")
        self.max_width = max(MIN_WIDTH, root.winfo_screenwidth() - 40)
        self.max_height = max(MIN_HEIGHT, root.winfo_screenheight() - 100)
        root.geometry(f"{min(720, self.max_width)}x{min(560, self.max_height)}")
        root.minsize(MIN_WIDTH, MIN_HEIGHT)
        menu = tk.Menu(root)
        play = tk.Menu(menu, tearoff=False)
        play.add_command(label="Новая игра", command=self.start)
        play.add_command(label="Пауза / Продолжить", command=self.toggle)
        play.add_separator()
        play.add_command(label="Выход", command=root.destroy)
        menu.add_cascade(label="Игра", menu=play)
        settings = tk.Menu(menu, tearoff=False)
        settings.add_command(label="Размер окна…", command=self.settings)
        menu.add_cascade(label="Настройки", menu=settings)
        root.config(menu=menu)

        self.score = tk.StringVar(value="Счёт: 0")
        ttk.Label(root, textvariable=self.score, anchor="center").pack(fill="x", pady=6)
        self.canvas = tk.Canvas(root, bg="#142620", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        ttk.Label(root, text="Стрелки — движение    •    Пробел — старт / пауза",
                  anchor="center").pack(fill="x", pady=6)
        self.canvas.bind("<Configure>", self.draw)
        for key in DIRECTIONS:
            root.bind(f"<{key}>", lambda event: self.game.turn(event.keysym))
        root.bind("<space>", self.toggle)
        root.after(160, self.tick)

    def start(self):
        self.game = SnakeGame()
        self.game.state = "playing"
        self.draw()

    def toggle(self, event=None):
        if self.game.state == "playing":
            self.game.state = "paused"
        elif self.game.state == "paused":
            self.game.state = "playing"
        else:
            self.start()
            return
        self.draw()

    def tick(self):
        if self.game.state == "playing":
            self.game.step()
            self.draw()
        self.root.after(160, self.tick)

    def draw(self, event=None):
        c = self.canvas
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        size = max(1, min(w // COLUMNS, h // ROWS))
        left, top = (w - COLUMNS * size) // 2, (h - ROWS * size) // 2
        c.create_rectangle(left, top, left + COLUMNS * size, top + ROWS * size,
                           fill="#203c30", outline="")
        for i, (x, y) in enumerate(self.game.body):
            a, b = left + x * size, top + y * size
            c.create_rectangle(a+1, b+1, a+size-1, b+size-1,
                               fill="#c6ef83" if i == 0 else "#75bd81", outline="")
        if self.game.food is not None:
            x, y = self.game.food
            a, b = left + x * size, top + y * size
            c.create_oval(a+2, b+2, a+size-2, b+size-2, fill="#ff9770", outline="")
        self.score.set(f"Счёт: {self.game.score}")
        titles = {"ready": "Пробел — начать игру", "paused": "Пауза",
                  "lost": "Игра окончена", "won": "Поле заполнено! Победа!"}
        if self.game.state in titles:
            c.create_rectangle(0, h//2-24, w, h//2+24, fill="#142620", outline="")
            c.create_text(w//2, h//2, text=titles[self.game.state],
                          fill="white", font=("Arial", 16, "bold"))

    def settings(self):
        if self.game.state == "playing":
            self.toggle()
        dialog = tk.Toplevel(self.root)
        dialog.title("Размер окна")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        panel = ttk.Frame(dialog, padding=16)
        panel.pack()
        fields = []
        for row, (label, value) in enumerate([
            ("Ширина", self.root.winfo_width()), ("Высота", self.root.winfo_height())
        ]):
            ttk.Label(panel, text=label).grid(row=row, column=0, sticky="w")
            entry = ttk.Entry(panel, width=12)
            entry.insert(0, str(value))
            entry.grid(row=row, column=1, pady=4)
            fields.append(entry)

        def apply(event=None):
            try:
                w, h = window_size(fields[0].get(), fields[1].get(),
                                   self.max_width, self.max_height)
                self.root.geometry(f"{w}x{h}")
            except (ValueError, tk.TclError) as error:
                messagebox.showerror("Размер окна", str(error), parent=dialog)
                return
            dialog.destroy()

        ttk.Button(panel, text="Применить", command=apply).grid(row=2, column=0)
        ttk.Button(panel, text="Отмена", command=dialog.destroy).grid(row=2, column=1)
        dialog.bind("<Return>", apply)
        dialog.bind("<Escape>", lambda event: dialog.destroy())
        dialog.grab_set()
        fields[0].focus_set()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()

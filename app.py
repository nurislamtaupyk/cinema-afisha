import sys
import tkinter as tk
from tkinter import ttk, messagebox
from config import HALL_SEATS
from models import Movie

BG = "#0f172a"
PANEL = "#1e293b"
RED = "#991b1b"


def check_popular(movie):
    if hasattr(movie, "is_popular"):
        return movie.is_popular()
    return movie._rating > 7.5


def fix_kazakh_input(event):
    """Windows-та Tkinter қазақ әріптерін бұзбауы үшін таңбаны тікелей Windows-тан алады."""
    if event.state & 0x4:  # Ctrl+C, Ctrl+V сияқты тіркесімдерге тимейміз
        return None

    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    user32.GetKeyboardLayout.restype = wintypes.HKL
    user32.ToUnicodeEx.argtypes = [
        wintypes.UINT, wintypes.UINT, ctypes.POINTER(ctypes.c_ubyte),
        wintypes.LPWSTR, ctypes.c_int, wintypes.UINT, wintypes.HKL,
    ]

    state = (ctypes.c_ubyte * 256)()
    user32.GetKeyboardState(state)
    buffer = ctypes.create_unicode_buffer(8)
    scan = user32.MapVirtualKeyW(event.keycode, 0)
    count = user32.ToUnicodeEx(event.keycode, scan, state, buffer, len(buffer), 4,
                               user32.GetKeyboardLayout(0))

    char = buffer.value[:count] if count > 0 else ""
    if not char or ord(char[0]) < 128:  # латын, сандар, Enter, Backspace: әдеттегідей
        return None

    entry = event.widget
    if entry.selection_present():
        entry.delete("sel.first", "sel.last")
    entry.insert("insert", char)
    return "break"


class CinemaAfishaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Кинотеатр афишасы — №17 нұсқа")
        self.geometry("900x660")
        self.minsize(780, 540)
        self.configure(bg=BG)

        self.movies = [
            Movie("Interstellar", "Sci-Fi", 8.7),
            Movie("Dune: Part Two", "Sci-Fi", 8.6),
            Movie("Томирис", "Тарихи", 7.8),
            Movie("Қазақ хандығы", "Тарихи", 8.1),
            Movie("Edge Case", "Drama", 7.5),
            Movie("Обычный вечер", "Комедия", 6.4),
        ]

        self._setup_styles()
        self._build_ui()
        self._refresh_table()

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background=PANEL, foreground="#f8fafc",
                        fieldbackground=PANEL, rowheight=32, borderwidth=0,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background=RED, foreground="#ffffff",
                        font=("Segoe UI", 10, "bold"), relief="flat", padding=(0, 6))
        style.map("Treeview", background=[("selected", "#dc2626")],
                  foreground=[("selected", "#ffffff")])
        style.configure("TCheckbutton", background=PANEL, foreground="#e2e8f0",
                        font=("Segoe UI", 10))
        style.map("TCheckbutton", background=[("active", PANEL)],
                  foreground=[("active", "#ffffff")])

    def _build_ui(self):
        # Тақырып
        header = tk.Frame(self, bg=RED, padx=24, pady=16)
        header.pack(fill="x")

        title_box = tk.Frame(header, bg=RED)
        title_box.pack(side="left")
        tk.Label(title_box, text="КИНОТЕАТР АФИШАСЫ", bg=RED, fg="#ffffff",
                 font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(title_box, text="№17 нұсқа  •  cinema-afisha  •  v1.17.0", bg=RED,
                 fg="#fecaca", font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))

        badge = tk.Frame(header, bg="#7f1d1d", padx=14, pady=8)
        badge.pack(side="right")
        tk.Label(badge, text=f"Залдағы орындар: {HALL_SEATS}", bg="#7f1d1d",
                 fg="#fef2f2", font=("Segoe UI", 11, "bold")).pack()

        # Статистика
        stats_frame = tk.Frame(self, bg=BG)
        stats_frame.pack(fill="x", padx=20, pady=(14, 6))
        self.stat_total = self._create_stat_card(stats_frame, "Барлық фильмдер", "#38bdf8")
        self.stat_popular = self._create_stat_card(stats_frame, "Танымал (> 7.5)", "#4ade80")
        self.stat_avg = self._create_stat_card(stats_frame, "Орташа рейтинг", "#fbbf24")

        # Іздеу және сүзгі
        filter_bar = tk.Frame(self, bg=PANEL, padx=16, pady=10)
        filter_bar.pack(fill="x", padx=20, pady=8)
        tk.Label(filter_bar, text="Іздеу:", bg=PANEL, fg="#cbd5e1",
                 font=("Segoe UI", 10)).pack(side="left", padx=(0, 8))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_table())
        self._create_entry(filter_bar, 26, textvariable=self.search_var).pack(
            side="left", ipady=5, padx=(0, 18))

        self.only_popular_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(filter_bar, text="Тек танымал фильмдер (> 7.5)",
                        variable=self.only_popular_var,
                        command=self._refresh_table).pack(side="left")

        tk.Button(filter_bar, text="Жою", bg="#334155", fg="#f8fafc",
                  activebackground="#475569", activeforeground="#ffffff",
                  relief="flat", font=("Segoe UI", 9, "bold"), padx=12, pady=4,
                  cursor="hand2", command=self._delete_selected).pack(side="right")

        # Фильм қосу панелі (кестеден бұрын орналасады, сондықтан әрқашан көрінеді)
        add_frame = tk.Frame(self, bg=PANEL, padx=16, pady=14)
        add_frame.pack(side="bottom", fill="x", padx=20, pady=(8, 18))

        self.title_entry = self._add_field(add_frame, "Атауы:", 0, 22)
        self.genre_entry = self._add_field(add_frame, "Жанр:", 2, 14)
        self.rating_entry = self._add_field(add_frame, "Рейтинг:", 4, 7)

        tk.Button(add_frame, text="+ Фильм қосу", bg="#dc2626", fg="#ffffff",
                  activebackground="#b91c1c", activeforeground="#ffffff",
                  relief="flat", font=("Segoe UI", 10, "bold"), padx=16, pady=4,
                  cursor="hand2", command=self._add_movie).grid(row=0, column=6)

        # Enter басқанда да фильм қосылады
        for entry in (self.title_entry, self.genre_entry, self.rating_entry):
            entry.bind("<Return>", lambda _: self._add_movie())

        # Кесте
        table_frame = tk.Frame(self, bg=BG)
        table_frame.pack(fill="both", expand=True, padx=20, pady=4)

        cols = ("title", "genre", "rating", "status")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=6)
        for col, text, width, anchor in (
            ("title", "Фильм атауы", 320, "w"),
            ("genre", "Жанр", 160, "center"),
            ("rating", "Рейтинг", 100, "center"),
            ("status", "Танымалдығы", 180, "center"),
        ):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor=anchor)

        self.tree.tag_configure("popular", foreground="#4ade80")
        self.tree.tag_configure("regular", foreground="#cbd5e1")

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

    def _create_entry(self, parent, width, **kwargs):
        entry = tk.Entry(parent, bg=BG, fg="#f8fafc", insertbackground="#ffffff",
                         relief="flat", width=width, font=("Segoe UI", 10), **kwargs)
        if sys.platform == "win32":
            entry.bind("<KeyPress>", fix_kazakh_input)
        return entry

    def _add_field(self, parent, label, column, width):
        tk.Label(parent, text=label, bg=PANEL, fg="#cbd5e1",
                 font=("Segoe UI", 9)).grid(row=0, column=column, padx=(0, 6))
        entry = self._create_entry(parent, width)
        entry.grid(row=0, column=column + 1, ipady=5, padx=(0, 14))
        return entry

    def _create_stat_card(self, parent, label, color):
        card = tk.Frame(parent, bg=PANEL, padx=16, pady=10)
        card.pack(side="left", fill="x", expand=True, padx=4)
        tk.Label(card, text=label, bg=PANEL, fg="#94a3b8",
                 font=("Segoe UI", 9)).pack(anchor="w")
        value = tk.Label(card, text="0", bg=PANEL, fg=color, font=("Segoe UI", 16, "bold"))
        value.pack(anchor="w", pady=(2, 0))
        return value

    def _refresh_table(self):
        query = self.search_var.get().strip().lower()
        only_pop = self.only_popular_var.get()

        self.tree.delete(*self.tree.get_children())

        for idx, m in enumerate(self.movies):
            if query and query not in m._title.lower() and query not in m._genre.lower():
                continue
            is_pop = check_popular(m)
            if only_pop and not is_pop:
                continue
            status = "★ Танымал" if is_pop else "Қалыпты"
            tag = "popular" if is_pop else "regular"
            self.tree.insert("", "end", iid=str(idx), tags=(tag,),
                             values=(m._title, m._genre, f"{m._rating:.1f}", status))

        total = len(self.movies)
        pop_count = sum(1 for m in self.movies if check_popular(m))
        avg_rating = sum(m._rating for m in self.movies) / total if total else 0.0

        self.stat_total.config(text=str(total))
        self.stat_popular.config(text=str(pop_count))
        self.stat_avg.config(text=f"{avg_rating:.2f}")

    def _add_movie(self):
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        rating_raw = self.rating_entry.get().strip().replace(",", ".")

        if not title or not genre or not rating_raw:
            messagebox.showwarning("Ескерту", "Барлық өрісті толтырыңыз.")
            return
        try:
            rating = float(rating_raw)
        except ValueError:
            messagebox.showerror("Қате", "Рейтинг сан болуы керек (мысалы: 8.2).")
            return
        if not (0.0 <= rating <= 10.0):
            messagebox.showerror("Қате", "Рейтинг 0.0 мен 10.0 аралығында болуы керек.")
            return

        self.movies.append(Movie(title, genre, rating))
        for entry in (self.title_entry, self.genre_entry, self.rating_entry):
            entry.delete(0, "end")
        # Жаңа фильм көрінуі үшін сүзгілерді тазалаймыз
        self.only_popular_var.set(False)
        self.search_var.set("")
        self._refresh_table()
        self.tree.see(str(len(self.movies) - 1))

    def _delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Ақпарат", "Жоятын фильмді таңдаңыз.")
            return
        for index in sorted((int(i) for i in selected), reverse=True):
            del self.movies[index]
        self._refresh_table()


if __name__ == "__main__":
    CinemaAfishaApp().mainloop()
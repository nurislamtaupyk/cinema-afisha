import tkinter as tk
from tkinter import ttk, messagebox
from config import HALL_SEATS
from models import Movie


def check_popular(movie):
    if hasattr(movie, "is_popular"):
        return movie.is_popular()
    return movie._rating > 7.5


class CinemaAfishaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Кинотеатр афишасы — №17 нұсқа")
        self.geometry("860x580")
        self.minsize(780, 500)
        self.configure(bg="#0f172a")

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

        style.configure(
            "Treeview",
            background="#1e293b",
            foreground="#f8fafc",
            fieldbackground="#1e293b",
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#991b1b",
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(0, 6),
        )
        style.map(
            "Treeview",
            background=[("selected", "#dc2626")],
            foreground=[("selected", "#ffffff")],
        )
        style.configure(
            "TCheckbutton",
            background="#1e293b",
            foreground="#e2e8f0",
            font=("Segoe UI", 10),
        )
        style.map(
            "TCheckbutton",
            background=[("active", "#1e293b")],
            foreground=[("active", "#ffffff")],
        )

    def _build_ui(self):
        # Шапка
        header = tk.Frame(self, bg="#991b1b", padx=24, pady=16)
        header.pack(fill="x")

        title_box = tk.Frame(header, bg="#991b1b")
        title_box.pack(side="left")

        tk.Label(
            title_box,
            text="КИНОТЕАТР АФИШАСЫ",
            bg="#991b1b",
            fg="#ffffff",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w")

        tk.Label(
            title_box,
            text="№17 нұсқа  •  cinema-afisha  •  v1.17.0",
            bg="#991b1b",
            fg="#fecaca",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        badge = tk.Frame(header, bg="#7f1d1d", padx=14, pady=8)
        badge.pack(side="right")

        tk.Label(
            badge,
            text=f"Залдағы орындар: {HALL_SEATS}",
            bg="#7f1d1d",
            fg="#fef2f2",
            font=("Segoe UI", 11, "bold"),
        ).pack()

        stats_frame = tk.Frame(self, bg="#0f172a")
        stats_frame.pack(fill="x", padx=20, pady=(14, 6))

        self.stat_total = self._create_stat_card(stats_frame, "Барлық фильмдер", "0", "#38bdf8")
        self.stat_popular = self._create_stat_card(stats_frame, "Танымал (> 7.5)", "0", "#4ade80")
        self.stat_avg = self._create_stat_card(stats_frame, "Орташа рейтинг", "0.0", "#fbbf24")

        filter_bar = tk.Frame(self, bg="#1e293b", padx=16, pady=10)
        filter_bar.pack(fill="x", padx=20, pady=(8, 8))

        tk.Label(
            filter_bar,
            text="Іздеу:",
            bg="#1e293b",
            fg="#cbd5e1",
            font=("Segoe UI", 10),
        ).pack(side="left", padx=(0, 8))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_table())
        tk.Entry(
            filter_bar,
            textvariable=self.search_var,
            bg="#0f172a",
            fg="#f8fafc",
            insertbackground="#ffffff",
            relief="flat",
            width=26,
            font=("Segoe UI", 10),
        ).pack(side="left", ipady=5, padx=(0, 18))

        self.only_popular_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            filter_bar,
            text="Тек танымал фильмдер (> 7.5)",
            variable=self.only_popular_var,
            command=self._refresh_table,
        ).pack(side="left")

        tk.Button(
            filter_bar,
            text="Жою",
            bg="#334155",
            fg="#f8fafc",
            activebackground="#475569",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=4,
            cursor="hand2",
            command=self._delete_selected,
        ).pack(side="right")

        table_frame = tk.Frame(self, bg="#0f172a")
        table_frame.pack(fill="both", expand=True, padx=20, pady=4)

        cols = ("title", "genre", "rating", "status")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")
        self.tree.heading("title", text="Фильм атауы")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("rating", text="Рейтинг")
        self.tree.heading("status", text="Танымалдығы")

        self.tree.column("title", width=320)
        self.tree.column("genre", width=160, anchor="center")
        self.tree.column("rating", width=100, anchor="center")
        self.tree.column("status", width=180, anchor="center")

        self.tree.tag_configure("popular", foreground="#4ade80")
        self.tree.tag_configure("regular", foreground="#cbd5e1")

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        add_frame = tk.Frame(self, bg="#1e293b", padx=16, pady=14)
        add_frame.pack(fill="x", padx=20, pady=(8, 18))

        tk.Label(add_frame, text="Атауы:", bg="#1e293b", fg="#cbd5e1", font=("Segoe UI", 9)).grid(
            row=0, column=0, padx=(0, 6)
        )
        self.title_entry = tk.Entry(
            add_frame, bg="#0f172a", fg="#f8fafc", insertbackground="#fff", relief="flat", width=24, font=("Segoe UI", 10)
        )
        self.title_entry.grid(row=0, column=1, ipady=5, padx=(0, 14))

        tk.Label(add_frame, text="Жанр:", bg="#1e293b", fg="#cbd5e1", font=("Segoe UI", 9)).grid(
            row=0, column=2, padx=(0, 6)
        )
        self.genre_entry = tk.Entry(
            add_frame, bg="#0f172a", fg="#f8fafc", insertbackground="#fff", relief="flat", width=16, font=("Segoe UI", 10)
        )
        self.genre_entry.grid(row=0, column=3, ipady=5, padx=(0, 14))

        tk.Label(add_frame, text="Рейтинг:", bg="#1e293b", fg="#cbd5e1", font=("Segoe UI", 9)).grid(
            row=0, column=4, padx=(0, 6)
        )
        self.rating_entry = tk.Entry(
            add_frame, bg="#0f172a", fg="#f8fafc", insertbackground="#fff", relief="flat", width=8, font=("Segoe UI", 10)
        )
        self.rating_entry.grid(row=0, column=5, ipady=5, padx=(0, 16))

        tk.Button(
            add_frame,
            text="+ Фильм қосу",
            bg="#dc2626",
            fg="#ffffff",
            activebackground="#b91c1c",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=4,
            cursor="hand2",
            command=self._add_movie,
        ).grid(row=0, column=6)

    def _create_stat_card(self, parent, label, value, color):
        card = tk.Frame(parent, bg="#1e293b", padx=16, pady=10)
        card.pack(side="left", fill="x", expand=True, padx=4)

        tk.Label(card, text=label, bg="#1e293b", fg="#94a3b8", font=("Segoe UI", 9)).pack(anchor="w")
        val_label = tk.Label(card, text=value, bg="#1e293b", fg=color, font=("Segoe UI", 16, "bold"))
        val_label.pack(anchor="w", pady=(2, 0))
        return val_label

    def _refresh_table(self):
        query = self.search_var.get().strip().lower()
        only_pop = self.only_popular_var.get()

        for row in self.tree.get_children():
            self.tree.delete(row)

        for idx, m in enumerate(self.movies):
            if query and query not in m._title.lower() and query not in m._genre.lower():
                continue
            is_pop = check_popular(m)
            if only_pop and not is_pop:
                continue
            status = "★ Танымал" if is_pop else "Қалыпты"
            tag = "popular" if is_pop else "regular"
            self.tree.insert("", "end", iid=str(idx), values=(m._title, m._genre, f"{m._rating:.1f}", status), tags=(tag,))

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
        self.title_entry.delete(0, "end")
        self.genre_entry.delete(0, "end")
        self.rating_entry.delete(0, "end")
        self._refresh_table()

    def _delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Ақпарат", "Жоятын фильмді таңдаңыз.")
            return
        for item_id in sorted((int(i) for i in selected), reverse=True):
            del self.movies[item_id]
        self._refresh_table()


if __name__ == "__main__":
    CinemaAfishaApp().mainloop()
EOFcat << 'EOF' > app.py
import tkinter as tk
from tkinter import ttk, messagebox
from config import HALL_SEATS
from models import Movie


def check_popular(movie):
    if hasattr(movie, "is_popular"):
        return movie.is_popular()
    return movie._rating > 7.5


class CinemaAfishaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Кинотеатр афишасы — №17 нұсқа")
        self.geometry("860x580")
        self.minsize(780, 500)
        self.configure(bg="#0f172a")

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

        style.configure(
            "Treeview",
            background="#1e293b",
            foreground="#f8fafc",
            fieldbackground="#1e293b",
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Treeview.Heading",
            background="#991b1b",
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(0, 6),
        )
        style.map(
            "Treeview",
            background=[("selected", "#dc2626")],
            foreground=[("selected", "#ffffff")],
        )
        style.configure(
            "TCheckbutton",
            background="#1e293b",
            foreground="#e2e8f0",
            font=("Segoe UI", 10),
        )
        style.map(
            "TCheckbutton",
            background=[("active", "#1e293b")],
            foreground=[("active", "#ffffff")],
        )

    def _build_ui(self):
        header = tk.Frame(self, bg="#991b1b", padx=24, pady=16)
        header.pack(fill="x")

        title_box = tk.Frame(header, bg="#991b1b")
        title_box.pack(side="left")

        tk.Label(
            title_box,
            text="КИНОТЕАТР АФИШАСЫ",
            bg="#991b1b",
            fg="#ffffff",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w")

        tk.Label(
            title_box,
            text="№17 нұсқа  •  cinema-afisha  •  v1.17.0",
            bg="#991b1b",
            fg="#fecaca",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        badge = tk.Frame(header, bg="#7f1d1d", padx=14, pady=8)
        badge.pack(side="right")

        tk.Label(
            badge,
            text=f"Залдағы орындар: {HALL_SEATS}",
            bg="#7f1d1d",
            fg="#fef2f2",
            font=("Segoe UI", 11, "bold"),
        ).pack()

        stats_frame = tk.Frame(self, bg="#0f172a")
        stats_frame.pack(fill="x", padx=20, pady=(14, 6))

        self.stat_total = self._create_stat_card(stats_frame, "Барлық фильмдер", "0", "#38bdf8")
        self.stat_popular = self._create_stat_card(stats_frame, "Танымал (> 7.5)", "0", "#4ade80")
        self.stat_avg = self._create_stat_card(stats_frame, "Орташа рейтинг", "0.0", "#fbbf24")

        filter_bar = tk.Frame(self, bg="#1e293b", padx=16, pady=10)
        filter_bar.pack(fill="x", padx=20, pady=(8, 8))

        tk.Label(
            filter_bar,
            text="Іздеу:",
            bg="#1e293b",
            fg="#cbd5e1",
            font=("Segoe UI", 10),
        ).pack(side="left", padx=(0, 8))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_table())
        tk.Entry(
            filter_bar,
            textvariable=self.search_var,
            bg="#0f172a",
            fg="#f8fafc",
            insertbackground="#ffffff",
            relief="flat",
            width=26,
            font=("Segoe UI", 10),
        ).pack(side="left", ipady=5, padx=(0, 18))

        self.only_popular_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            filter_bar,
            text="Тек танымал фильмдер (> 7.5)",
            variable=self.only_popular_var,
            command=self._refresh_table,
        ).pack(side="left")

        tk.Button(
            filter_bar,
            text="Жою",
            bg="#334155",
            fg="#f8fafc",
            activebackground="#475569",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=4,
            cursor="hand2",
            command=self._delete_selected,
        ).pack(side="right")

        table_frame = tk.Frame(self, bg="#0f172a")
        table_frame.pack(fill="both", expand=True, padx=20, pady=4)

        cols = ("title", "genre", "rating", "status")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")
        self.tree.heading("title", text="Фильм атауы")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("rating", text="Рейтинг")
        self.tree.heading("status", text="Танымалдығы")

        self.tree.column("title", width=320)
        self.tree.column("genre", width=160, anchor="center")
        self.tree.column("rating", width=100, anchor="center")
        self.tree.column("status", width=180, anchor="center")

        self.tree.tag_configure("popular", foreground="#4ade80")
        self.tree.tag_configure("regular", foreground="#cbd5e1")

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        add_frame = tk.Frame(self, bg="#1e293b", padx=16, pady=14)
        add_frame.pack(fill="x", padx=20, pady=(8, 18))

        tk.Label(add_frame, text="Атауы:", bg="#1e293b", fg="#cbd5e1", font=("Segoe UI", 9)).grid(
            row=0, column=0, padx=(0, 6)
        )
        self.title_entry = tk.Entry(
            add_frame, bg="#0f172a", fg="#f8fafc", insertbackground="#fff", relief="flat", width=24, font=("Segoe UI", 10)
        )
        self.title_entry.grid(row=0, column=1, ipady=5, padx=(0, 14))

        tk.Label(add_frame, text="Жанр:", bg="#1e293b", fg="#cbd5e1", font=("Segoe UI", 9)).grid(
            row=0, column=2, padx=(0, 6)
        )
        self.genre_entry = tk.Entry(
            add_frame, bg="#0f172a", fg="#f8fafc", insertbackground="#fff", relief="flat", width=16, font=("Segoe UI", 10)
        )
        self.genre_entry.grid(row=0, column=3, ipady=5, padx=(0, 14))

        tk.Label(add_frame, text="Рейтинг:", bg="#1e293b", fg="#cbd5e1", font=("Segoe UI", 9)).grid(
            row=0, column=4, padx=(0, 6)
        )
        self.rating_entry = tk.Entry(
            add_frame, bg="#0f172a", fg="#f8fafc", insertbackground="#fff", relief="flat", width=8, font=("Segoe UI", 10)
        )
        self.rating_entry.grid(row=0, column=5, ipady=5, padx=(0, 16))

        tk.Button(
            add_frame,
            text="+ Фильм қосу",
            bg="#dc2626",
            fg="#ffffff",
            activebackground="#b91c1c",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=4,
            cursor="hand2",
            command=self._add_movie,
        ).grid(row=0, column=6)

    def _create_stat_card(self, parent, label, value, color):
        card = tk.Frame(parent, bg="#1e293b", padx=16, pady=10)
        card.pack(side="left", fill="x", expand=True, padx=4)

        tk.Label(card, text=label, bg="#1e293b", fg="#94a3b8", font=("Segoe UI", 9)).pack(anchor="w")
        val_label = tk.Label(card, text=value, bg="#1e293b", fg=color, font=("Segoe UI", 16, "bold"))
        val_label.pack(anchor="w", pady=(2, 0))
        return val_label

    def _refresh_table(self):
        query = self.search_var.get().strip().lower()
        only_pop = self.only_popular_var.get()

        for row in self.tree.get_children():
            self.tree.delete(row)

        for idx, m in enumerate(self.movies):
            if query and query not in m._title.lower() and query not in m._genre.lower():
                continue
            is_pop = check_popular(m)
            if only_pop and not is_pop:
                continue
            status = "★ Танымал" if is_pop else "Қалыпты"
            tag = "popular" if is_pop else "regular"
            self.tree.insert("", "end", iid=str(idx), values=(m._title, m._genre, f"{m._rating:.1f}", status), tags=(tag,))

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
        self.title_entry.delete(0, "end")
        self.genre_entry.delete(0, "end")
        self.rating_entry.delete(0, "end")
        self._refresh_table()

    def _delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Ақпарат", "Жоятын фильмді таңдаңыз.")
            return
        for item_id in sorted((int(i) for i in selected), reverse=True):
            del self.movies[item_id]
        self._refresh_table()


if __name__ == "__main__":
    CinemaAfishaApp().mainloop()

import tkinter as tk
from tkinter import messagebox, ttk

from app.db import TravelMatchRepository


class TravelMatchApp:
    def __init__(self, root, repo: TravelMatchRepository | None = None):
        self.root = root
        self.root.title("TravelMatch - АРМ корпоративного турменеджера")
        self.root.geometry("1180x700")

        self.repo = repo or self._init_repo()
        self.setup_menu()
        self.setup_ui()

    def _init_repo(self) -> TravelMatchRepository | None:
        try:
            return TravelMatchRepository.connect()
        except Exception as exc:
            messagebox.showwarning(
                "Подключение к БД",
                f"Не удалось подключиться к PostgreSQL: {exc}\n"
                "Проверьте переменные окружения DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT.",
            )
            return None

    def setup_menu(self):
        menubar = tk.Menu(self.root)

        menu_file = tk.Menu(menubar, tearoff=0)
        menu_file.add_command(label="Обновить список", command=self.search_offers)
        menu_file.add_separator()
        menu_file.add_command(label="Выход", command=self.on_close)
        menubar.add_cascade(label="Файл", menu=menu_file)

        menu_requests = tk.Menu(menubar, tearoff=0)
        menu_requests.add_command(label="Утвердить выбранный", command=self.approve_offer)
        menu_requests.add_command(label="Расчёт по заявке", command=self.show_budget_calc)
        menubar.add_cascade(label="Заявки на поездки", menu=menu_requests)

        menu_compare = tk.Menu(menubar, tearoff=0)
        menu_compare.add_command(label="Подбор и сравнение", command=self.search_offers)
        menubar.add_cascade(label="Подбор и сравнение", menu=menu_compare)

        menu_reports = tk.Menu(menubar, tearoff=0)
        menu_reports.add_command(label="История изменений", command=self.open_history_window)
        menu_reports.add_command(label="Отчёт по отделам", command=self.open_departments_report)
        menu_reports.add_command(label="Популярность направлений", command=self.open_destinations_report)
        menubar.add_cascade(label="Отчеты и аналитика", menu=menu_reports)

        menu_help = tk.Menu(menubar, tearoff=0)
        menu_help.add_command(label="О программе", command=self.show_about)
        menubar.add_cascade(label="Справка", menu=menu_help)

        self.root.config(menu=menubar)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def setup_ui(self):
        frame_filter = ttk.LabelFrame(self.root, text="Параметры подбора вариантов поездки")
        frame_filter.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame_filter, text="ID заявки:").grid(row=0, column=0, padx=5, pady=5)
        self.ent_req_id = ttk.Entry(frame_filter, width=10)
        self.ent_req_id.grid(row=0, column=1, padx=5)

        ttk.Label(frame_filter, text="Макс. цена (руб.):").grid(row=0, column=2, padx=5)
        self.ent_max_price = ttk.Entry(frame_filter, width=14)
        self.ent_max_price.grid(row=0, column=3, padx=5)

        ttk.Label(frame_filter, text="Трансфер:").grid(row=0, column=4, padx=5)
        self.cmb_transfer = ttk.Combobox(
            frame_filter,
            width=14,
            state="readonly",
            values=["Все", "Авиа", "Ж/Д", "Поезд", "Автобус"],
        )
        self.cmb_transfer.current(0)
        self.cmb_transfer.grid(row=0, column=5, padx=5)

        self.var_hide_over = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            frame_filter,
            text="Скрывать превышающие бюджет",
            variable=self.var_hide_over,
        ).grid(row=0, column=6, padx=10)

        ttk.Button(frame_filter, text="Найти варианты", command=self.search_offers).grid(row=0, column=7, padx=6)
        ttk.Button(frame_filter, text="Утвердить выбранный", command=self.approve_offer).grid(row=0, column=8, padx=5)

        cols = (
            "offer_id",
            "provider",
            "transfer",
            "hotel",
            "meal",
            "excursions",
            "cost",
            "budget_status",
            "selected",
        )
        self.tree = ttk.Treeview(self.root, columns=cols, show="headings", height=16)
        headers = [
            ("offer_id", "ID", 65),
            ("provider", "Поставщик", 150),
            ("transfer", "Трансфер", 125),
            ("hotel", "Отель", 145),
            ("meal", "Питание", 95),
            ("excursions", "Экскурсии", 160),
            ("cost", "Стоимость", 110),
            ("budget_status", "Статус бюджета", 130),
            ("selected", "Выбран", 80),
        ]
        for col_id, title, width in headers:
            self.tree.heading(col_id, text=title)
            self.tree.column(col_id, width=width, anchor="center")

        self.tree.tag_configure("selected_row", background="#d9f2df")
        self.tree.tag_configure("over_budget_row", background="#fde2e1")
        self.tree.tag_configure("normal_row", background="#ffffff")

        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=5)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=5)

        frame_actions = ttk.Frame(self.root)
        frame_actions.pack(fill="x", padx=10, pady=(0, 8))

        ttk.Button(frame_actions, text="Расчёт по заявке", command=self.show_budget_calc).pack(side="left", padx=4)
        ttk.Button(frame_actions, text="История изменений", command=self.open_history_window).pack(side="left", padx=4)
        ttk.Button(frame_actions, text="Отчёт по отделам", command=self.open_departments_report).pack(side="left", padx=4)
        ttk.Button(frame_actions, text="Направления", command=self.open_destinations_report).pack(side="left", padx=4)

    def search_offers(self):
        if self.repo is None:
            messagebox.showwarning("Нет подключения", "Соединение с БД PostgreSQL не установлено.")
            return

        req_id_raw = self.ent_req_id.get().strip()
        if not req_id_raw.isdigit():
            messagebox.showerror("Ошибка ввода", "Введите корректный числовой ID заявки.")
            return

        max_price_raw = self.ent_max_price.get().strip()
        try:
            max_price_val = float(max_price_raw) if max_price_raw else None
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Введите корректное числовое значение максимальной цены.")
            return

        try:
            rows = self.repo.fetch_offers(
                req_id=int(req_id_raw),
                max_price=max_price_val,
                transfer_type=self.cmb_transfer.get(),
                hide_over_budget=self.var_hide_over.get(),
            )
        except Exception as exc:
            messagebox.showerror("Ошибка запроса", f"Не удалось выполнить запрос: {exc}")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            values = row[:9]
            over_budget, is_selected = row[9], row[10]
            if is_selected:
                tag = "selected_row"
            elif over_budget:
                tag = "over_budget_row"
            else:
                tag = "normal_row"
            self.tree.insert("", "end", values=values, tags=(tag,))

    def approve_offer(self):
        if self.repo is None:
            messagebox.showwarning("Нет подключения", "Соединение с БД PostgreSQL не установлено.")
            return

        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Внимание", "Выберите вариант поездки в таблице.")
            return

        offer_id = self.tree.item(selected_item[0])["values"][0]
        try:
            self.repo.approve_offer(offer_id)
        except Exception as exc:
            messagebox.showerror("Ошибка утверждения", f"Не удалось утвердить вариант: {exc}")
            return

        messagebox.showinfo("Успех", f"Вариант №{offer_id} утвержден! Запись добавлена в историю изменений.")
        self.search_offers()

    def show_budget_calc(self):
        if self.repo is None:
            return
        req_id_raw = self.ent_req_id.get().strip()
        if not req_id_raw.isdigit():
            messagebox.showerror("Ошибка ввода", "Введите корректный числовой ID заявки.")
            return

        try:
            rows = self.repo.fetch_budget_calc(int(req_id_raw))
        except Exception as exc:
            messagebox.showerror("Ошибка запроса", str(exc))
            return

        if not rows:
            messagebox.showinfo("Расчёт", "По указанной заявке вариантов не найдено.")
            return

        lines = [
            f"{r[1]}: итого {r[2]} руб., на 1 чел. {r[3]} руб., остаток/перерасход {r[4]} руб."
            for r in rows
        ]
        messagebox.showinfo(f"Расчёт по заявке №{req_id_raw}", "\n".join(lines))

    def open_history_window(self):
        if self.repo is None:
            return
        try:
            rows = self.repo.fetch_history()
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))
            return

        win = tk.Toplevel(self.root)
        win.title("История изменений заявки (RequestHistory)")
        win.geometry("820x360")
        tree = self._build_table(
            win,
            [
                ("hist_id", "ID", 60),
                ("req_id", "Заявка", 80),
                ("changed_at", "Дата и время", 160),
                ("old_status", "Было", 120),
                ("new_status", "Стало", 130),
                ("comment", "Комментарий", 250),
            ],
        )
        for row in rows:
            tree.insert("", "end", values=row)

    def open_departments_report(self):
        if self.repo is None:
            return
        try:
            rows = self.repo.fetch_departments_report()
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))
            return

        win = tk.Toplevel(self.root)
        win.title("Сводный отчёт по затратам в разрезе отделов")
        win.geometry("760x320")
        tree = self._build_table(
            win,
            [
                ("dept", "Подразделение", 220),
                ("trips", "Поездок", 100),
                ("man_trips", "Человеко-поездок", 140),
                ("total", "Затраты (руб.)", 150),
                ("avg", "Средний чек", 130),
            ],
        )
        for row in rows:
            tree.insert("", "end", values=row)

    def open_destinations_report(self):
        if self.repo is None:
            return
        try:
            rows = self.repo.fetch_destinations_report()
        except Exception as exc:
            messagebox.showerror("Ошибка БД", str(exc))
            return

        win = tk.Toplevel(self.root)
        win.title("Популярность направлений")
        win.geometry("720x320")
        tree = self._build_table(
            win,
            [
                ("city", "Город назначения", 200),
                ("cnt", "Туров", 90),
                ("min_c", "Мин.", 130),
                ("max_c", "Макс.", 130),
                ("avg_c", "Средняя", 140),
            ],
        )
        for row in rows:
            tree.insert("", "end", values=row)

    @staticmethod
    def _build_table(parent, columns_spec):
        cols = [c[0] for c in columns_spec]
        tree = ttk.Treeview(parent, columns=cols, show="headings")
        for col, title, width in columns_spec:
            tree.heading(col, text=title)
            tree.column(col, width=width, anchor="center")
        tree.pack(fill="both", expand=True, padx=8, pady=8)
        return tree

    def show_about(self):
        messagebox.showinfo(
            "О программе",
            "TravelMatch — АРМ корпоративного тревел-менеджера (вариант 13, PostgreSQL 16 + Tkinter).",
        )

    def on_close(self):
        if self.repo is not None:
            self.repo.close()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = TravelMatchApp(root)
    root.mainloop()

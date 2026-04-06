import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

from book import Book
from data_manager import (
    load_books,
    add_book,
    delete_book,
    search_books,
    get_next_number
)


class BookApp:

    #ウィンドウ
    def __init__(self, root):

        self.root = root
        self.root.title("BookShelf Manager")

        self.rating = 0
        self.editing_number = None

        self.create_widgets()
        self.show_books(load_books())
        self.root.bind("<Return>", self.on_enter)
        self.root.bind("<Button-1>", self.clear_selection)

    # GUI作成
    def create_widgets(self):

        # 検索エリア
        search_frame = tk.Frame(self.root)
        search_frame.pack(pady=5)

        tk.Label(search_frame, text="タイトル検索").pack(side=tk.LEFT)

        self.search_entry = tk.Entry(search_frame, width=20)
        self.search_entry.pack(side=tk.LEFT)

        # ソート・フィルタ用フレーム
        sort_frame = tk.Frame(self.root)
        sort_frame.pack(pady=5)

        tk.Label(sort_frame, text="種類").grid(row=0, column=0)
        self.sort_genre = ttk.Combobox(sort_frame, values=["なし", "漫画", "小説", "その他"], width=10)
        self.sort_genre.set("なし")
        self.sort_genre.grid(row=0, column=1)

        tk.Label(sort_frame, text="完結").grid(row=0, column=2)
        self.sort_status = ttk.Combobox(sort_frame, values=["なし", "未完", "完結"], width=10)
        self.sort_status.set("なし")
        self.sort_status.grid(row=0, column=3)

        tk.Label(sort_frame, text="評価").grid(row=0, column=4)
        self.sort_rating = ttk.Combobox(sort_frame, values=["なし", "★1以上", "★2以上", "★3以上", "★4以上", "★5"], width=10)
        self.sort_rating.set("なし")
        self.sort_rating.grid(row=0, column=5)

        tk.Button(sort_frame, text="適用", command=self.apply_sort).grid(row=0, column=6, padx=5)
        tk.Button(sort_frame, text="リセット", command=self.reset_sort).grid(row=0, column=7)

        tk.Button(search_frame, text="検索", command=self.search).pack(side=tk.LEFT)
        tk.Button(search_frame, text="全表示", command=self.reload).pack(side=tk.LEFT)

        # 表
        columns = (
            "番号",
            "タイトル",
            "著者",
            "種類",
            "巻数",
            "読書状況",
            "完結",
            "評価"
        )
        

        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=10)

        # 列の幅設定
        self.tree.column("番号", width=30, anchor="center")
        self.tree.column("タイトル", width=250)
        self.tree.column("著者", width=150)
        self.tree.column("種類", width=50, anchor="center")
        self.tree.column("巻数", width=50, anchor="center")
        self.tree.column("読書状況", width=100, anchor="center")
        self.tree.column("完結", width=80, anchor="center")
        self.tree.column("評価", width=80, anchor="center")

        for col in columns:
            self.tree.heading(col, text=col)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # 種類ごとの色
        self.tree.tag_configure("manga", background="#ffe9e9")   # 漫画
        self.tree.tag_configure("novel", background="#eff5ff")   # 小説
        self.tree.tag_configure("other", background="#e5ffe5")   # その他

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # 入力フォーム
        form = tk.Frame(self.root)
        form.pack(pady=10)

        # タイトル
        tk.Label(form, text="タイトル").grid(row=0, column=0)
        self.title_entry = tk.Entry(form, width=25)
        self.title_entry.grid(row=0, column=1)

        # 著者
        tk.Label(form, text="著者").grid(row=1, column=0)
        self.author_entry = tk.Entry(form)
        self.author_entry.grid(row=1, column=1)

        # 種類
        tk.Label(form, text="種類").grid(row=2, column=0)

        self.genre = ttk.Combobox(
            form,
            values=["漫画", "小説", "その他"],
            state="readonly",
            width=10
        )

        self.genre.current(0)
        self.genre.grid(row=2, column=1)

        # 巻数
        tk.Label(form, text="所持巻数").grid(row=3, column=0)
        self.volume_entry = tk.Entry(form, width=10)
        self.volume_entry.grid(row=3, column=1)

        # 読書状況
        tk.Label(form, text="読書状況").grid(row=4, column=0)

        self.status = ttk.Combobox(
            form,
            values=["未読", "読書中", "読了"],
            state="readonly"
        )

        self.status.current(0)
        self.status.grid(row=4, column=1)

        # 完結
        tk.Label(form, text="完結").grid(row=5, column=0)

        self.finished = ttk.Combobox(
            form,
            values=["未完", "完結"],
            state="readonly"
        )

        self.finished.current(0)
        self.finished.grid(row=5, column=1)

        # 星評価
        tk.Label(form, text="評価").grid(row=6, column=0)

        star_frame = tk.Frame(form)
        star_frame.grid(row=6, column=1)

        self.star_buttons = []

        for i in range(5):

            btn = tk.Button(
                star_frame,
                text="☆",
                font=("Arial", 16),
                command=lambda i=i: self.set_rating(i + 1)
            )

            btn.pack(side=tk.LEFT)

            self.star_buttons.append(btn)

        # ボタン
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=5)

        self.save_button = tk.Button(button_frame, text="保存", command=self.add)
        self.save_button.pack(side=tk.LEFT)

        tk.Button(button_frame, text="削除", command=self.delete).pack(side=tk.LEFT)
        
        self.search_entry.bind("<Return>", lambda e: self.search())

    # 星評価
    def set_rating(self, value):

        self.rating = value

        for i, btn in enumerate(self.star_buttons):

            if i < value:
                btn.config(text="★")
            else:
                btn.config(text="☆")

    # 表表示
    def show_books(self, books):

        self.tree.delete(*self.tree.get_children())

        books = sorted(books, key=lambda b: b.number)

        for book in books:
            if book.genre == "漫画":
                tag = "manga"
            elif book.genre == "小説":
                tag = "novel"
            else:
                tag = "other"
            self.tree.insert("", tk.END, values=book.to_list(), tags=(tag,))

    #リロード
    def reload(self):
        books = load_books()
        self.show_books(books)

    # 行選択
    def on_select(self, event):

        selected = self.tree.selection()

        if not selected:
            return

        item = self.tree.item(selected[0])
        values = item["values"]

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, values[1])

        self.author_entry.delete(0, tk.END)
        self.author_entry.insert(0, values[2])

        self.genre.set(values[3])

        self.volume_entry.delete(0, tk.END)
        self.volume_entry.insert(0, values[4])

        self.status.set(values[5])

        self.finished.set(values[6])

        self.set_rating(int(values[7]))

        self.editing_number = int(values[0])

        self.save_button.config(text="更新")

    # 入力リセット
    def clear_inputs(self):

        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.volume_entry.delete(0, tk.END)

        self.genre.current(0)
        self.status.current(0)
        self.finished.current(0)

        self.rating = 0

        for btn in self.star_buttons:
            btn.config(text="☆")

        self.title_entry.focus()

    # 本追加
    def add(self):

        if self.title_entry.get().strip() == "":
            messagebox.showwarning("入力エラー", "タイトルを入力してください")
            return

        title = self.title_entry.get()
        author = self.author_entry.get()
        genre = self.genre.get()
        volume = self.volume_entry.get()
        status = self.status.get()
        finished = self.finished.get()
        rating = self.rating

        if self.editing_number is None:

            number = get_next_number()

        else:

            number = self.editing_number

            delete_book(number)

            self.editing_number = None

        book = Book(
            number,
            title,
            author,
            genre,
            volume,
            status,
            finished,
            rating
        )

        add_book(book)

        self.reload()

        self.clear_inputs()

        self.save_button.config(text="保存")

    # 編集
    def edit(self):

        selected = self.tree.selection()

        if not selected:
            return

        item = self.tree.item(selected[0])

        values = item["values"]

        self.editing_number = int(values[0])

        self.on_select(None)

    # 削除
    def delete(self):

        if not messagebox.askyesno("確認", "この本を削除しますか？"):
            return

        selected = self.tree.selection()

        if not selected:
            return

        item = self.tree.item(selected[0])

        number = item["values"][0]

        delete_book(number)

        self.reload()

        self.clear_inputs()

    #種類ソートキー
    def genre_key(self, book):
        order = {"漫画": 0, "小説": 1, "その他": 2}
        return order.get(book.genre, 99)

    #完結の有無ソートキー
    def status_key(self, book):
        order = {"未完": 0, "完結": 1}
        return order.get(book.finished, 99)

    #評価ソートキー
    def rating_key(self, book):
        return int(book.rating)
        
    #ソート
    def apply_sort(self):

        books = load_books()

        # フィルタ（絞り込み）
        # 種類
        if self.sort_genre.get() != "なし":
            books = [b for b in books if b.genre == self.sort_genre.get()]

        # 完結
        if self.sort_status.get() != "なし":
            books = [b for b in books if b.finished == self.sort_status.get()]

        # 評価
        rating_filter = self.sort_rating.get()

        if "以上" in rating_filter:
            min_rating = int(rating_filter[1])
            books = [b for b in books if int(b.rating) >= min_rating]

        elif rating_filter.startswith("★"):
            exact = int(rating_filter[1])
            books = [b for b in books if int(b.rating) == exact]

        # ソート（複合）
        keys = []

        if self.sort_genre.get() != "なし":
            keys.append(self.genre_key)

        if self.sort_status.get() != "なし":
            keys.append(self.status_key)

        if self.sort_rating.get() != "なし":
            keys.append(self.rating_key)

        if keys:
            books = sorted(books, key=lambda b: tuple(k(b) for k in keys))

        self.show_books(books)

    #ソートの初期表示
    def reset_sort(self):
        self.sort_genre.set("なし")
        self.sort_status.set("なし")
        self.sort_rating.set("なし")
        self.reload()

    # 検索
    def search(self):

        keyword = self.search_entry.get()

        books = search_books(keyword)

        self.show_books(books)

    #選択解除
    def clear_selection(self, event):
        widget = event.widget

        # ボタンは全部無視（超重要）
        if isinstance(widget, tk.Button):
            return

        while widget is not None:

            if widget in (
                self.tree,
                self.title_entry,
                self.author_entry,
                self.volume_entry,
                self.genre,
                self.status,
                self.finished,
                *self.star_buttons
            ):
                return

            widget = widget.master

        # ここに来たら解除
        self.tree.selection_remove(self.tree.selection())
        self.editing_number = None
        self.save_button.config(text="保存")
        self.clear_inputs()

    #エンター保存
    def on_enter(self, event):
        widget = event.widget

        # EntryやComboboxのときだけ保存
        if isinstance(widget, (tk.Entry, ttk.Combobox)):
            self.add()





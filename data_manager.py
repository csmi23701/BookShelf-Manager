import csv
import os
from book import Book


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_NAME = os.path.join(BASE_DIR, "books.csv")

HEADER = [
    "番号",
    "タイトル",
    "著者",
    "種類",
    "所持巻数",
    "読書状況",
    "完結",
    "評価"
]

def load_books():

    books = []

    if not os.path.exists(FILE_NAME):

        with open(FILE_NAME,"w",newline="",encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(HEADER)

        return books

    with open(FILE_NAME,newline="",encoding="utf-8") as f:

        reader = csv.reader(f)
        next(reader)

        for row in reader:
            books.append(Book(*row))
    
    return books


def save_books(books):

    with open(FILE_NAME,"w",newline="",encoding="utf-8") as f:

        writer = csv.writer(f)
        writer.writerow(HEADER)

        for book in books:
            writer.writerow(book.to_list())


def add_book(book):

    books = load_books()
    books.append(book)
    save_books(books)


def delete_book(number):

    books = load_books()

    number = int(number)

    books = [b for b in books if b.number != number]

    save_books(books)


def search_books(keyword):

    books = load_books()

    result = []

    for book in books:

        if keyword.lower() in book.title.lower():
            result.append(book)

    return result


def get_next_number():

    books = load_books()

    numbers = sorted([b.number for b in books])

    n = 1

    for num in numbers:

        if num != n:
            return n

        n += 1

    return n


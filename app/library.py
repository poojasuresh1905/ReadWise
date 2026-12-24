
class Library:

    def __init__(self):
        self.books = []
        self.next_id = 1

    def add_book(self, book):
        book.id = self.next_id
        self.next_id += 1
        self.books.append(book)

    def display_books(self):
        for book in self.books:
            book.display_info()

    def search_book(self, title):
        results = []

        for book in self.books:
            if title.lower() in book.title.lower():
                results.append(book)

        return results

    def find_book_by_id(self, book_id):
        for book in self.books:
            if book.id == book_id:
                return book

        return None

    def delete_book(self, book_id):
        book = self.find_book_by_id(book_id)

        if book is None:
            return False

        self.books.remove(book)
        return True
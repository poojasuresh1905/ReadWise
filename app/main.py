from app.book import Book
from app.library import Library

book1 = Book("Atomic Habits", "James Clear")
book2 = Book("Deep Work", "Cal Newport")

my_library = Library()

my_library.add_book(book1)
my_library.add_book(book2)

# Update reading status
book1.update_status("Currently Reading")

# Display all books
print("My Reading List:")
my_library.display_books()

# Search for a book
print("\nSearching for a book:")
my_library.search_book("Deep Work")
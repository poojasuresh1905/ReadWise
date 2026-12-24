class Book:

    def __init__(self, title, author):
        self.id = None
        self.title = title
        self.author = author
        self.status = "Want to Read"

    def display_info(self):
        print("Book:", self.title)
        print("Author:", self.author)
        print("Status:", self.status)

    def update_status(self, new_status):
        self.status = new_status
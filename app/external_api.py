import httpx
import requests

def search_external_books(title: str):
    url = "https://openlibrary.org/search.json"

    params = {"title": title, "limit": 10}

    response = httpx.get(url, params=params)
    data = response.json()

    books = []

    for book in data["docs"]:
        books.append({
            "external_id": book.get("key"),
            "title": book.get("title"),
            "author": book.get("author_name", ["Unknown"])[0],
            "first_publish_year": book.get("first_publish_year"),
            "cover_url": f"https://covers.openlibrary.org/b/id/{book.get('cover_i')}-M.jpg" if book.get("cover_i") else None
        })

    return books

def get_external_book(external_id: str):
    url = f"https://openlibrary.org{external_id}.json"

    response = httpx.get(url)
    data = response.json()

    return data

def get_author_name(author_id: str):
    url = f"https://openlibrary.org{author_id}.json"

    response = httpx.get(url)
    data = response.json()

    return data.get("name", "Unknown")

def prepare_book_for_import(external_id: str):

    book = get_external_book(external_id)

    authors = book.get("authors", [])

    author_name = "Unknown"

    if authors:
        author_id = authors[0]["author"]["key"]
        author_name = get_author_name(author_id)

    covers = book.get("covers", [])

    cover_url = None

    if covers:
        cover_url = f"https://covers.openlibrary.org/b/id/{covers[0]}-M.jpg"

    return {
    "title": book.get("title"),
    "author": author_name,
    "cover_url": cover_url,
    "first_publish_year": get_publish_year(external_id)
    }

def get_publish_year(external_id):
    url = "https://openlibrary.org/search.json"

    params = {
        "q": f"key:{external_id}",
        "limit": 1
    }

    response = requests.get(url, params=params)
    data = response.json()

    docs = data.get("docs", [])

    if docs:
        return docs[0].get("first_publish_year")

    return None
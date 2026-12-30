import httpx
import requests

from app import book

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

def recommend_books(external_id: str):
    book = get_external_book(external_id)
    authors = book.get("authors", [])
    original_author = "Unknown"

    if authors:
        author_id = authors[0]["author"]["key"]
        original_author = get_author_name(author_id)
        print("Original author:", original_author)
    subjects = book.get("subjects", [])

    if not subjects:
        return []

    ignored_subjects = [
    "Fiction",
    "Nonfiction",
    "Open Library Staff Picks",
    "Interviews",
    "English Authors",
    "Animals",
    "Literature",
    "Accessible book",
    "Protected DAISY",
    "In library"
    ]

    filtered_subjects = []

    for subject in subjects:
        if subject.lower() not in [s.lower() for s in ignored_subjects]:
            filtered_subjects.append(subject)

    if not filtered_subjects:
        return []

    broad_subjects = {
    "juvenile fiction",
    "children's fiction",
    "children's stories",
    "children's literature",
    "fantasy fiction"
    }

    selected_subjects = sorted(
        filtered_subjects,
        key=lambda subject: subject.lower() in broad_subjects
    )[:10]

    url = "https://openlibrary.org/search.json"

    recommendations = {}

    for subject in selected_subjects:

        params = {
            "subject": subject,
            "limit": 50,
            "fields": "key,title,author_name,first_publish_year,subject"
        }

        try:
            response = httpx.get(url, params=params, timeout=15)
            response.raise_for_status()

        except httpx.HTTPError:
            continue
        data = response.json()

        for book in data.get("docs", []):
            original_subjects = {s.lower() for s in selected_subjects}

            book_subjects = {
            s.lower() for s in book.get("subject", [])
        }

            common_subjects = original_subjects & book_subjects

            book_id = book.get("key")

            if book_id == external_id:
                continue

            if book_id in recommendations:
                continue
            
            author = book.get("author_name", ["Unknown"])[0]

            score = len(common_subjects)

            if original_author != "Unknown" and author.lower() == original_author.lower():
                score += 3
            recommendations[book_id] = {
                "external_id": book_id,
                "title": book.get("title"),
                "author": book.get("author_name", ["Unknown"])[0],
                "first_publish_year": book.get("first_publish_year"),
                "score": score
}

    sorted_recommendations = sorted(
    recommendations.values(),
    key=lambda book: book["score"],
    reverse=True
    )

    final_recommendations = []
    author_counts = {}

    for book in sorted_recommendations:
        author = book["author"].lower()

        if author_counts.get(author, 0) >= 5:
            continue

        final_recommendations.append(book)

        author_counts[author] = author_counts.get(author, 0) + 1

        if len(final_recommendations) == 10:
            break

    return final_recommendations
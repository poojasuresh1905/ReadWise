# ReadWise

ReadWise is a book tracking backend built using FastAPI,
PostgreSQL, and SQLAlchemy.

## Features

- Add new books
- Retrieve all books
- Search for books
- Update reading status
- Delete books
- Store book information in PostgreSQL

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Git and GitHub

## Reading Status

- Want to Read
- Currently Reading
- Completed

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Check backend status |
| GET | /books | Retrieve all books |
| GET | /books/search?title= | Search books by title |
| POST | /books | Add a new book |
| PATCH | /books/{book_id} | Update reading status |
| DELETE | /books/{book_id} | Delete a book |

## Example Requests

### Add a Book
POST /books

{
    "title": "Atomic Habits",
    "author": "James Clear"
}

### Update Reading Status
PATCH /books/1

{
    "status": "Completed"
}

### Search for a Book
GET /books/search?title=Atomic

## Running the Project

### 1. Clone the repository

```bash
git clone https://github.com/poojasuresuresh1905/ReadWise.git
cd ReadWise
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment (Windows)

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure PostgreSQL

Create a `.env` file in the root directory and configure your database connection.

### 6. Start the server

```bash
uvicorn app.api:app --reload
```

### 7. Open Swagger UI

http://127.0.0.1:8000/docs
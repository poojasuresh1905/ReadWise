# ReadWise

ReadWise is a book tracking backend built using FastAPI,
PostgreSQL, and SQLAlchemy.


## Features

- User registration and login
- JWT-based authentication
- Protected book management endpoints
- Separate book libraries for each user
- Add new books manually
- Retrieve all books or a specific book by ID
- Search for books by title
- Update reading status
- Delete books
- Search for books using the Open Library API
- Retrieve external book details
- Import books from Open Library
- Prevent duplicate imports within each user's library
- Store book and user information in PostgreSQL



## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- JWT Authentication
- Pydantic
- Open Library API
- Git and GitHub


## Reading Status

- Want to Read
- Currently Reading
- Completed


## API Endpoints

### User Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /register | Register a new user |
| POST | /login | Login and obtain an access token |

### Book Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Check backend status |
| GET | /books | Retrieve the user's books |
| GET | /books/{book_id} | Retrieve a specific book |
| GET | /books/search?title= | Search books by title |
| POST | /books | Add a new book |
| PATCH | /books/{book_id} | Update reading status |
| DELETE | /books/{book_id} | Delete a book |
| GET | /external-books | Search Open Library |
| GET | /external-books/details | Retrieve external book details |
| POST | /books/import | Import a book into ReadWise |


## Example Requests

### Register a User

POST /register

```json
{
    "username": "testuser",
    "email": "test@example.com",
    "password": "ExamplePassword123"
}
```

### Login

POST /login

```json
{
    "email": "test@example.com",
    "password": "ExamplePassword123"
}
```
### Expected Login Response

```json
{
    "access_token": "your_jwt_token",
    "token_type": "bearer"
}
```
### Authentication

After logging in, use the returned JWT access token to access protected book endpoints.

- Each user has a separate book library.
- Users can only retrieve, update, and delete their own books.
- Protected endpoints require a valid access token.
- Missing or invalid tokens return a 401 Unauthorized error.

### Using Swagger UI

1. Register a new user.
2. Log in using the `/login` endpoint.
3. Copy the returned access token.
4. Click the **Authorize** button in Swagger UI.
5. Provide the access token and access the protected endpoints.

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

### Import a Book from Open Library

POST /books/import

```json
{
    "external_id": "/works/OL45804W"
}
```

### Duplicate Import Prevention

If the book already exists, the API returns:

```json
{
    "detail": "Book already exists in the library"
}
```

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
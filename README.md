# Blog / Content Management API

A comprehensive Blog API built with FastAPI, SQLAlchemy, and Alembic. Features user management, posts, comments, role-based permissions, draft/published posts, and full-text search.

## Features

- **User Management**: Registration, authentication, and role-based access control
- **Posts**: Create, read, update, delete posts with draft/published status
- **Comments**: Comment on published posts
- **Permissions**: Role-based permissions (Reader vs Author)
- **Full-text Search**: Search posts by title, content, and summary
- **Database Migrations**: Alembic for database schema management
- **Response Models**: Separate Pydantic schemas for request/response vs DB models

## Tech Stack

- **FastAPI**: Modern, fast web framework
- **SQLAlchemy**: SQL toolkit and ORM
- **Alembic**: Database migration tool
- **Pydantic**: Data validation using Python type annotations
- **PostgreSQL**: Database (configurable)
- **JWT**: Authentication tokens
- **bcrypt**: Password hashing

## Project Structure

```
blog/
├── app/
│   ├── api/              # API routes and endpoints
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── users.py      # User management
│   │   ├── posts.py      # Post management
│   │   └── comments.py   # Comment management
│   ├── core/             # Core configuration
│   │   ├── config.py     # Application settings
│   │   └── security.py   # Security utilities
│   ├── db/               # Database configuration
│   │   └── base.py       # Database session and base
│   ├── models/           # SQLAlchemy models
│   │   ├── user.py       # User model
│   │   ├── post.py       # Post model
│   │   └── comment.py   # Comment model
│   └── schemas/          # Pydantic schemas
│       ├── user.py       # User schemas
│       ├── post.py       # Post schemas
│       └── comment.py    # Comment schemas
├── alembic/              # Database migrations
├── main.py              # Application entry point
└── pyproject.toml       # Project dependencies
```

## Installation

1. **Install dependencies**:
   ```bash
   uv sync
   # or
   pip install -e .
   ```

2. **Set up environment variables**:
   Create a `.env` file in the root directory:
   ```env
   DATABASE_URL=postgresql://user:password@localhost/blogdb
   SECRET_KEY=your-secret-key-change-in-production
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   ```

3. **Set up the database**:
   ```bash
   # Create database (PostgreSQL)
   createdb blogdb
   
   # Run migrations
   alembic upgrade head
   ```

4. **Run the application**:
   ```bash
   python main.py
   # or
   uvicorn main:app --reload
   ```

## API Endpoints

### Authentication

- `POST /api/v1/auth/register` - Register a new user
- `POST /api/v1/auth/login` - Login and get access token
- `GET /api/v1/auth/me` - Get current user info

### Users

- `GET /api/v1/users/` - List users
- `GET /api/v1/users/{user_id}` - Get user by ID
- `PUT /api/v1/users/{user_id}` - Update user

### Posts

- `GET /api/v1/posts/` - List posts (with search and filters)
- `GET /api/v1/posts/{post_id}` - Get post with comments
- `POST /api/v1/posts/` - Create post (Author only)
- `PUT /api/v1/posts/{post_id}` - Update post (Author, own posts only)
- `DELETE /api/v1/posts/{post_id}` - Delete post (Author, own posts only)
- `POST /api/v1/posts/{post_id}/comments` - Create comment on post

### Comments

- `GET /api/v1/comments/` - List comments (optional post_id filter)
- `GET /api/v1/comments/{comment_id}` - Get comment by ID
- `PUT /api/v1/comments/{comment_id}` - Update comment (own comments only)
- `DELETE /api/v1/comments/{comment_id}` - Delete comment (own comments only)

## User Roles

- **Reader**: Can read published posts and create comments
- **Author**: Can create, update, and delete their own posts, plus all reader permissions

## Database Models

### User
- `id`, `email`, `username`, `hashed_password`
- `full_name`, `role` (reader/author), `is_active`
- `created_at`, `updated_at`
- Relationships: `posts`, `comments`

### Post
- `id`, `title`, `content`, `summary`
- `status` (draft/published), `author_id`
- `created_at`, `updated_at`, `published_at`
- Relationships: `author`, `comments`

### Comment
- `id`, `content`, `author_id`, `post_id`
- `created_at`, `updated_at`
- Relationships: `author`, `post`

## Features Explained

### SQLAlchemy Relationships
- One-to-Many: User → Posts, User → Comments, Post → Comments
- Back references for easy navigation

### Alembic Migrations
- Version control for database schema
- Automatic migration generation
- Rollback support

### Advanced Querying
- Filtering by status, author, date
- Full-text search across title, content, summary
- Pagination support
- Ordering by published date

### Response Models vs DB Models
- Separate Pydantic schemas for API requests/responses
- DB models contain sensitive data (passwords, etc.)
- Response models expose only necessary fields

### Draft vs Published Posts
- Posts can be in `draft` or `published` status
- Only published posts visible to readers
- Authors can see all posts
- `published_at` timestamp set automatically

### Full-text Search
- Search parameter in GET `/api/v1/posts/`
- Searches across title, content, and summary
- Case-insensitive matching

## Development

### Creating Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Testing

Access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## License

MIT


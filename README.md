# Kanmind Backend 2027

This is the backend for the Kanmind project, providing a REST API for boards, tasks, comments, and user management.

## Project Structure
- `core` (named `kanmind` in this repository as per initial setup): Contains core settings, WSGI, and URL routing.
- `auth_app`: Handles user registration, login, and email checks.
- `board_app`: Handles boards and board members.
- `task_app`: Handles tasks, assignments, and statuses.
- `comment_app`: Handles task comments.

## Features
- **Token Authentication:** Secure your requests using `Token <your_token>`.
- **Boards Management:** Create boards, manage members, and track task statistics.
- **Task Management:** Assign tasks, set reviewers, update statuses (`to-do`, `in-progress`, `review`, `done`), and priorities (`low`, `medium`, `high`).
- **Comments:** Discuss tasks by adding comments.

## Prerequisites
- Python 3.9+
- pip (Python package manager)

## Setup & Installation

1. **Clone the repository (or download the source):**
   ```bash
   git clone <repository_url>
   cd kanmindBackend_2027
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv env
   source env/bin/activate  # On Windows use `env\Scripts\activate`
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://127.0.0.1:8000/`.

## Important Notes
- The database (`db.sqlite3`) is excluded from version control for security.
- All requests to `/api/boards/` and `/api/tasks/` endpoints require an authenticated user with a valid token.
- Please refer to the specific API documentation to construct payloads.

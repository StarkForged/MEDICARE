# ShiftConnect — Django Project

Healthcare staffing dashboard converted from React JSX to a full Django project.

---

## Project Structure

```
shiftconnect/
├── manage.py
├── requirements.txt
├── db.sqlite3                  ← created after migrations
├── shiftconnect/               ← Django project package
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── dashboard/                  ← Django app
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py               ← Hospital, Client, Worker, Shift
    ├── views.py                ← SPA entry point + JSON API endpoints
    ├── urls.py
    ├── management/
    │   └── commands/
    │       └── seed_data.py    ← loads mock data from the original JSX
    └── templates/
        └── dashboard/
            └── index.html      ← serves the React app via CDN + Babel
```

---

## Setup Steps

### 1. Create and activate a virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run database migrations

```bash
python manage.py migrate
```

### 4. Seed the database with mock data

This loads the exact same mock data that was hard-coded in the original JSX file.

```bash
python manage.py seed_data
```

### 5. (Optional) Create a superuser for the Django admin panel

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

### 7. Open in browser

- Dashboard → http://127.0.0.1:8000/
- Admin panel → http://127.0.0.1:8000/admin/

---

## API Endpoints

All endpoints return or accept JSON.

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/shifts/` | List all shifts (optional `?hospital=Name` filter) |
| POST | `/api/shifts/post/` | Post a new shift |
| POST | `/api/shifts/<shift_id>/assign/` | Assign a worker to a shift |
| GET | `/api/workers/` | List all workers |
| POST | `/api/workers/<worker_id>/action/` | Approve or reject a worker |
| GET | `/api/clients/` | List all clients |
| GET | `/api/hospitals/` | List all hospitals |

---

## How It Works

- Django serves a single HTML page (`index.html`) at `/`.
- The HTML page loads React and Babel from CDN, then runs the dashboard JSX inline — no build step required.
- All data operations (assign worker, post shift, approve/reject worker) call the Django JSON API instead of mutating local mock state.
- The database starts empty; run `seed_data` to populate it with the original mock data.

---

## Production Notes

Before deploying to production:

1. Change `SECRET_KEY` in `settings.py` to a strong random value.
2. Set `DEBUG = False`.
3. Add your domain to `ALLOWED_HOSTS`.
4. Replace the CDN React/Babel setup with a proper build tool (Vite or Create React App).
5. Configure a production database (PostgreSQL recommended).
6. Run `python manage.py collectstatic` and serve static files via a web server (Nginx, etc.).

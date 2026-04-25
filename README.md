# Attendance Management System

A clean, modern Django web app for tracking student attendance.

---

## Features

- **Dashboard** — today's stats, per-student attendance overview
- **Student Management** — add, edit, delete students with search
- **Mark Attendance** — per-subject, per-date with bulk Present/Absent toggle
- **View Records** — filterable by subject and date
- **Reports** — attendance percentage with colour-coded progress bars
- **Secure Login** — uses Django's built-in authentication system

---

## Setup

### 1. Install dependencies

```bash
pip install django
```

### 2. Apply migrations

```bash
python manage.py migrate
```

### 3. Create a superuser (your login)

```bash
python manage.py createsuperuser
```

Follow the prompts to set a username and password. Use these credentials to log in.

### 4. Add subjects via Admin

Go to `http://127.0.0.1:8000/admin/` → Subjects → Add Subject.  
Subjects must exist before you can mark attendance.

### 5. Run the development server

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

---

## Project Structure

```
AttendanceProject/
├── AttendanceProject/        # Project settings & URLs
│   ├── settings.py
│   └── urls.py
└── attendance/               # Main app
    ├── models.py             # Student, Subject, Attendance
    ├── views.py              # All view logic
    ├── urls.py               # URL routes
    ├── admin.py              # Admin configuration
    ├── migrations/           # Database migrations
    └── templates/            # HTML templates
        ├── base.html         # Sidebar layout
        ├── login.html        # Standalone login page
        ├── index.html        # Dashboard
        ├── add_student.html
        ├── edit_student.html
        ├── view_students.html
        ├── confirm_delete.html
        ├── mark_attendance.html
        ├── view_attendance.html
        └── report.html
```

---

## Bugs Fixed

| # | Issue | Fix |
|---|-------|-----|
| 1 | Missing URL for `edit_student` → 404 on click | Added URL pattern |
| 2 | `edit_student.html` template missing entirely | Created template |
| 3 | `add_student.html` used `{{ form.as_p }}` but no form was passed | Rewrote with manual fields |
| 4 | `login.html` used `{{ form.as_p }}` but no form was passed | Rewrote with manual fields |
| 5 | No auth protection on views — all pages accessible without login | Added `@login_required` to every view |
| 6 | Hardcoded credentials (`teacher`/`pass123`) in views.py | Replaced with Django's `authenticate()` |
| 7 | `logout` showed a page instead of redirecting | Now redirects to login |
| 8 | Mark attendance didn't pre-select existing status | JS pre-fills from `existing_status_json` |
| 9 | Delete used GET link — no real confirmation | Added POST-based confirm_delete page |
| 10 | Edit student allowed duplicate IDs | Added `exclude(pk=pk)` check |
| 11 | No `unique_together` on Attendance model | Added `('student', 'subject', 'date')` constraint |
| 12 | `DEFAULT_AUTO_FIELD` missing → warnings on startup | Added to settings |
| 13 | Bootstrap 3 `label label-success` — broken badges | Upgraded to Bootstrap 5 + custom badges |
| 14 | CSS variables (`var(--muted)`) used but never defined | Defined all variables in base.html |
| 15 | Hardcoded URLs in templates | Replaced with `{% url %}` tags |
| 16 | `Subject.code` not unique — duplicates allowed | Added `unique=True` |
| 17 | `email` field had no `blank=True` — required in admin | Added `blank=True` |

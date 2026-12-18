# Smart Internship Management System

DTI412 Lab 05–06 · Django 5.2 · Django REST Framework · SQLite · Windows

The campus placement portal connects student applications, faculty reviews and university account administration.

## Local launch

On Windows with Python 3.10 or newer, open `setup.bat` to create the virtual environment, install dependencies, initialize local settings, apply migrations, populate demonstration records and run the Django tests. Open `start.bat` to launch the loopback development server and browser. The server terminal stays open for Screenshot 01. Close it with Ctrl+C.

The local login page is http://127.0.0.1:8000/login/. Setup generates unique demonstration passwords in `.local/demo-logins.json`. Subsequent setup runs retain passwords and existing review decisions. On offline machines setup accepts a complete Windows-compatible wheel set in `.local/wheels/`.

## Core lab

| Part | Implementation |
| --- | --- |
| 1–2 | Isolated `venv`, pip, Django 5.2, python-dotenv, project package `config`. Setup records installed versions after a successful dependency install. |
| 3 | `accounts.CustomUser` extends AbstractUser with student ID and faculty. Settings select it before the initial schema migration. |
| 4 | Session-based login, CSRF-protected POST logout, protected dashboard and login redirects. |
| 5 | A data migration creates Student, Lecturer and Admin groups. Unauthorized authenticated access to the lecturer view raises PermissionDenied. |
| 6 | Local setup generates the Django secret in the ignored `.env`. DEBUG defaults to false. |
| 7 | Git exclusions cover secrets, local credentials, virtual environments, SQLite and bytecode. |

## Challenges

- **A · Profile** displays username, email, student ID, faculty and role. Users can update their names and email. Administrators maintain faculty and role assignments.
- **B · Registration** uses a UserCreationForm subclass and assigns Student membership in the same transaction.
- **C · Dashboard** switches between My Requests, Review Queue and User Controls.
- **D · Internships** binds submissions to the signed-in student, filters lecturer access by faculty and accepts one decision per pending application. Administrators manage all records through Django Admin.

The PDF specifies teams of two or three for Challenges A–D. Team membership and course submission are external to this repository.

## Verification

`venv\Scripts\python.exe manage.py test` runs the Django suite against a temporary database. Tests cover authentication, registration, profile editing, role boundaries, record visibility, decisions and CSRF. The local demo database is separate.

## Implementation notes

Setup automates superuser and group creation for repeatable installations. Logout and review controls use POST. Debug output is disabled locally and the loopback launcher serves development static files explicitly.

## Lab 06: RESTful API with Django REST Framework

The `internships` app exposes the InternshipRequest resource as JSON. Every endpoint requires a signed-in user: the Browsable API uses session login at `/api-auth/login/`, and Postman uses HTTP Basic auth with a local demo account from `.local/demo-logins.json`.

| Part | Implementation |
| --- | --- |
| 1 | `djangorestframework` installed and frozen into `requirements.txt`. `rest_framework` and `internships` are registered in `config/settings.py` with session and basic authentication. |
| 2 | `internships/models.py` holds the InternshipRequest model (company, position, start and end dates, PENDING/APPROVED/REJECTED status). `internships/serializers.py` holds `InternshipRequestSerializer`. |
| 3 | `internships/views_apiview.py` has the explicit `get()` and `post()` handlers, served at `/api/v1/apiview/internships/`. |
| 4 | `internships/views.py` has `ListCreateAPIView` and `RetrieveUpdateDestroyAPIView`. |
| 5 | `/api/v1/internships/` and `/api/v1/internships/<pk>/` in `internships/urls.py`, plus the DRF login routes. Import `postman/DTI412-Lab06.postman_collection.json` into Postman and set the `password` variable. |

The `student` field is read-only and is set from the signed-in user in `perform_create()`, so clients cannot file a request for someone else. `status` is read-only, and reviewers change it in Django Admin.

### Advanced Challenges

- **A · Nested serializer:** `StudentSerializer` renders `student` as `{id, username, email, role}` instead of the raw ID.
- **B · Query filtering:** `get_queryset()` handles `?status=APPROVED`. The match ignores case, and an unknown status returns 400.
- **C · Field validation:** `validate()` rejects a `start_date` that is on or after `end_date` with 400 Bad Request. On PATCH, a missing date is read from the stored record.

### Try it

```powershell
venv\Scripts\python.exe manage.py migrate
venv\Scripts\python.exe manage.py seed_demo
venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000 --insecure
```

Then open http://127.0.0.1:8000/api/v1/internships/. `manage.py seed_api_demo` adds four sample requests with mixed statuses for the filter. With the server running on a freshly seeded database, `venv\Scripts\python.exe tools\api_smoke.py` replays the Postman requests over HTTP and prints a transcript. `manage.py test` runs 23 tests, 14 of them for the API.

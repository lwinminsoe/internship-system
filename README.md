# Smart Internship Management System

DTI412 Lab 05 · Django 5.2 · SQLite · Windows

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

Setup automates superuser and group creation for repeatable installations. Logout and review controls use POST. Debug output is disabled locally and the loopback launcher serves development static files explicitly. See [the screenshot and challenge guide](SCREENSHOT_GUIDE.md).

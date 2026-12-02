# DTI412 screenshot guide

Use these steps after setup and server launch. Demo passwords are stored on this computer in `.local/demo-logins.json`. Keep that file and password fields outside every capture.

| Screenshot | Account | Capture |
| --- | --- | --- |
| 01 · Server running | None | Visit http://127.0.0.1:8000/login/ and refresh. Capture the server terminal with the Django version, listening address, system-check output and successful GET request visible. |
| 02 · CustomUser table | campus_admin | In a separate browser profile or private window, sign in at http://127.0.0.1:8000/admin/ and open http://127.0.0.1:8000/admin/accounts/customuser/. Capture the account table with username, student ID, faculty and role columns. |
| 03 · Successful login | mali_student | In the normal browser window sign in at http://127.0.0.1:8000/login/. Capture http://127.0.0.1:8000/dashboard/ with the student name, Student dashboard and My Requests visible. |
| 04 · RBAC 403 | mali_student | Keep Screenshot 03's session. Open Developer Tools → Network, navigate to http://127.0.0.1:8000/lecturer/ and select the lecturer document request. Capture the access-denied page and HTTP status 403 together. |
| 05 · Repository and history | GitHub owner, or signed out for a public repo | After publication under the configured account, open https://github.com/lwinminsoe/internship-system and https://github.com/lwinminsoe/internship-system/commits/main/ side by side. Capture the repository name, root files and matching latest commit in one image. |

## Challenge demonstrations

1. **Profile.** Visit http://127.0.0.1:8000/profile/ in a signed-out window to show the login redirect. Sign in as mali_student, edit a contact detail, save and refresh.
2. **Registration.** In a signed-out window open http://127.0.0.1:8000/register/. Register a new student with a unique username and student ID, select Digital Technology, then sign in. Open Profile to show the saved ID, faculty and Student role.
3. **Dynamic dashboard.** Compare http://127.0.0.1:8000/dashboard/ in separate sessions for mali_student, arun_lecturer and campus_admin. Capture My Requests, Review Queue and User Controls.
4. **Request lifecycle.** As mali_student open http://127.0.0.1:8000/requests/new/, enter a company and position, then submit. As arun_lecturer open http://127.0.0.1:8000/lecturer/ and approve that row. Refresh the student's dashboard to show Approved. To demonstrate rejection, submit a second request. As campus_admin open http://127.0.0.1:8000/admin/accounts/internshiprequest/ to manage the records.

from django.contrib.auth.models import Group
from django.test import Client, TestCase
from .models import CustomUser, InternshipRequest


class PortalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        for name, role, faculty in [
            ("student", "Student", "Engineering"), ("peer", "Student", "Design"),
            ("lecturer", "Lecturer", "Engineering"), ("manager", "Admin", "Design"),
        ]:
            account = CustomUser.objects.create_user(name, faculty=faculty)
            account.groups.add(Group.objects.get(name=role))
            setattr(cls, name, account)
        cls.record = InternshipRequest.objects.create(student=cls.student, company_name="Rail Lab", position="Analyst")
        cls.other = InternshipRequest.objects.create(student=cls.peer, company_name="Print Studio", position="Designer")

    def test_guest_redirects(self):
        for path in ("/dashboard/", "/profile/", "/lecturer/", "/requests/new/"):
            self.assertRedirects(self.client.get(path), "/login/?next=" + path)

    def test_registration_login_logout(self):
        from django.utils.crypto import get_random_string
        password = get_random_string(30)
        data = dict(username="newstudent", password1=password, password2=password, email="s@example.org",
                    student_id="DT123", faculty="Design", is_superuser=True, role="Admin")
        self.assertRedirects(self.client.post("/register/", data), "/login/")
        account = CustomUser.objects.get(username="newstudent")
        self.assertEqual((account.role, account.is_superuser, account.student_id), ("Student", False, "DT123"))
        self.assertContains(self.client.post("/login/", {"username": account.username, "password": "invalid"}), "errorlist")
        response = self.client.post("/login/", {"username": account.username, "password": password}, follow=True)
        self.assertContains(response, "My Requests")
        self.assertEqual(self.client.get("/logout/").status_code, 405)
        self.assertRedirects(self.client.post("/logout/"), "/login/")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_profile_updates(self):
        self.client.force_login(self.student)
        self.assertContains(self.client.get("/profile/"), "Engineering")
        self.client.post("/profile/", {"email": "updated@example.org", "faculty": "Design"})
        self.student.refresh_from_db()
        self.assertEqual((self.student.email, self.student.faculty), ("updated@example.org", "Engineering"))

    def test_student_scope_and_forbidden(self):
        self.client.force_login(self.student)
        response = self.client.get("/dashboard/")
        self.assertContains(response, "Rail Lab")
        self.assertNotContains(response, "Print Studio")
        self.assertContains(self.client.get("/lecturer/"), "Access denied", status_code=403)
        self.assertEqual(self.client.post(f"/requests/{self.record.pk}/review/", {"status": "Approved"}).status_code, 403)

    def test_create_request(self):
        self.client.force_login(self.student)
        self.assertContains(self.client.post("/requests/new/", {}), "required")
        self.assertRedirects(self.client.post("/requests/new/", {"company_name": "City Lab", "position": "Intern",
            "student": self.peer.pk, "status": "Approved"}), "/dashboard/")
        record = InternshipRequest.objects.get(company_name="City Lab")
        self.assertEqual((record.status, record.student), ("Pending", self.student))

    def test_lecturer_decisions_and_scope(self):
        self.client.force_login(self.lecturer)
        self.assertContains(self.client.get("/dashboard/"), "Review Queue")
        self.assertNotContains(self.client.get("/lecturer/"), "Print Studio")
        self.assertEqual(self.client.get("/requests/new/").status_code, 403)
        self.assertEqual(self.client.post(f"/requests/{self.other.pk}/review/", {"status": "Approved"}).status_code, 404)
        url = f"/requests/{self.record.pk}/review/"
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(url, {"status": "Unknown"}).status_code, 400)
        self.assertRedirects(self.client.post(url, {"status": "Rejected"}), "/lecturer/")
        self.client.post(url, {"status": "Approved"})
        self.record.refresh_from_db()
        self.assertEqual(self.record.status, "Rejected")

    def test_approval(self):
        self.client.force_login(self.lecturer)
        self.client.post(f"/requests/{self.record.pk}/review/", {"status": "Approved"})
        self.record.refresh_from_db()
        self.assertEqual(self.record.status, "Approved")

    def test_admin_controls(self):
        self.client.force_login(self.manager)
        self.assertContains(self.client.get("/dashboard/"), "User Controls")
        self.assertContains(self.client.get("/admin/accounts/customuser/"), self.student.username)
        self.assertContains(self.client.get("/admin/accounts/internshiprequest/"), "Print Studio")
        self.manager.is_superuser = True
        self.manager.save()
        self.assertContains(self.client.get("/lecturer/"), "Print Studio")

    def test_csrf(self):
        browser = Client(enforce_csrf_checks=True)
        browser.force_login(self.student)
        self.assertEqual(browser.post("/requests/new/", {"company_name": "City", "position": "Intern"}).status_code, 403)
        browser.get("/requests/new/")
        response = browser.post("/requests/new/", {"company_name": "City", "position": "Intern"},
                                HTTP_X_CSRFTOKEN=browser.cookies["csrftoken"].value)
        self.assertEqual(response.status_code, 302)

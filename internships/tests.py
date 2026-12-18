from django.contrib.auth.models import Group
from rest_framework import status
from rest_framework.test import APITestCase
from accounts.models import CustomUser
from .models import InternshipRequest

LIST_URL = "/api/v1/internships/"
PAYLOAD = {"company_name": "Siam Robotics", "position": "Backend intern",
           "start_date": "2027-01-10", "end_date": "2027-04-30"}


class InternshipApiCrudTests(APITestCase):
    """Part 5: the Postman CRUD activity, run as automated tests."""

    @classmethod
    def setUpTestData(cls):
        cls.student = CustomUser.objects.create_user("mali", email="mali@campus.example")
        cls.student.groups.add(Group.objects.get(name="Student"))

    def setUp(self):
        self.client.force_authenticate(self.student)

    def test_requires_authentication(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(LIST_URL).status_code, status.HTTP_403_FORBIDDEN)

    def test_full_crud_cycle(self):
        response = self.client.get(LIST_URL)
        self.assertEqual((response.status_code, response.json()), (200, []))

        response = self.client.post(LIST_URL, PAYLOAD, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        item = response.json()
        self.assertEqual((item["status"], item["company_name"]), ("PENDING", "Siam Robotics"))
        detail = f"{LIST_URL}{item['id']}/"

        response = self.client.get(detail)
        self.assertEqual((response.status_code, response.json()["position"]), (200, "Backend intern"))

        response = self.client.put(detail, {**PAYLOAD, "company_name": "Chiang Mai Cloud", "position": "API intern"},
                                   format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["company_name"], "Chiang Mai Cloud")

        response = self.client.patch(detail, {"position": "Platform intern"}, format="json")
        self.assertEqual((response.status_code, response.json()["position"]), (200, "Platform intern"))

        self.assertEqual(self.client.delete(detail).status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(self.client.get(detail).status_code, status.HTTP_404_NOT_FOUND)

    def test_post_binds_signed_in_student_and_ignores_status(self):
        other = CustomUser.objects.create_user("other")
        response = self.client.post(LIST_URL, {**PAYLOAD, "student": other.pk, "status": "APPROVED"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        record = InternshipRequest.objects.get(pk=response.json()["id"])
        self.assertEqual((record.student, record.status), (self.student, "PENDING"))

    def test_missing_fields_return_400(self):
        response = self.client.post(LIST_URL, {"company_name": "Only a name"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("start_date", response.json())

    def test_apiview_endpoint_lists_and_creates(self):
        url = "/api/v1/apiview/internships/"
        self.assertEqual(self.client.post(url, PAYLOAD, format="json").status_code, status.HTTP_201_CREATED)
        response = self.client.get(url)
        self.assertEqual((response.status_code, len(response.json())), (200, 1))


class NestedStudentTests(APITestCase):
    """Challenge A: student renders as a nested object, not a raw ID."""

    def test_student_is_nested_with_username_email_and_role(self):
        student = CustomUser.objects.create_user("mali", email="mali@campus.example")
        student.groups.add(Group.objects.get(name="Student"))
        self.client.force_authenticate(student)
        response = self.client.post(LIST_URL, PAYLOAD, format="json")
        expected = {"id": student.pk, "username": "mali", "email": "mali@campus.example", "role": "Student"}
        self.assertEqual(response.json()["student"], expected)
        self.assertEqual(self.client.get(LIST_URL).json()[0]["student"], expected)


class StatusFilterTests(APITestCase):
    """Challenge B: ?status= query parameter filtering in get_queryset()."""

    @classmethod
    def setUpTestData(cls):
        cls.student = CustomUser.objects.create_user("mali")
        for company, state in [("Pending Co", "PENDING"), ("Approved One", "APPROVED"),
                               ("Approved Two", "APPROVED"), ("Rejected Co", "REJECTED")]:
            InternshipRequest.objects.create(student=cls.student, company_name=company, position="Intern",
                                             start_date="2027-01-01", end_date="2027-03-01", status=state)

    def setUp(self):
        self.client.force_authenticate(self.student)

    def companies(self, query):
        response = self.client.get(LIST_URL + query)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return [item["company_name"] for item in response.json()]

    def test_filters_by_status(self):
        self.assertEqual(self.companies("?status=APPROVED"), ["Approved One", "Approved Two"])
        self.assertEqual(self.companies("?status=REJECTED"), ["Rejected Co"])

    def test_filter_is_case_insensitive(self):
        self.assertEqual(self.companies("?status=pending"), ["Pending Co"])

    def test_no_filter_returns_everything(self):
        self.assertEqual(len(self.companies("")), 4)

    def test_unknown_status_returns_400(self):
        response = self.client.get(LIST_URL + "?status=LOST")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("status", response.json())


class DateValidationTests(APITestCase):
    """Challenge C: validate() rejects a start_date that is not before end_date."""

    def setUp(self):
        self.student = CustomUser.objects.create_user("mali")
        self.client.force_authenticate(self.student)

    def test_end_before_start_is_rejected(self):
        response = self.client.post(LIST_URL, {**PAYLOAD, "start_date": "2027-05-01", "end_date": "2027-04-30"},
                                    format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.json(), {"end_date": ["end_date must be later than start_date."]})
        self.assertFalse(InternshipRequest.objects.exists())

    def test_same_day_is_rejected(self):
        response = self.client.post(LIST_URL, {**PAYLOAD, "start_date": "2027-04-30", "end_date": "2027-04-30"},
                                    format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_valid_range_is_accepted(self):
        self.assertEqual(self.client.post(LIST_URL, PAYLOAD, format="json").status_code, status.HTTP_201_CREATED)

    def test_put_and_patch_are_validated(self):
        detail = f"{LIST_URL}{self.client.post(LIST_URL, PAYLOAD, format='json').json()['id']}/"
        bad_put = {**PAYLOAD, "start_date": "2027-06-01", "end_date": "2027-02-01"}
        self.assertEqual(self.client.put(detail, bad_put, format="json").status_code, 400)
        # PATCH sends only start_date; it is compared with the stored end_date (2027-04-30).
        self.assertEqual(self.client.patch(detail, {"start_date": "2027-05-15"}, format="json").status_code, 400)
        self.assertEqual(self.client.patch(detail, {"start_date": "2027-02-01"}, format="json").status_code, 200)

from django.core.management.base import BaseCommand, CommandError
from accounts.models import CustomUser
from internships.models import InternshipRequest

RECORDS = [
    ("Siam Transit Analytics", "Data engineering intern", "2027-01-11", "2027-04-30", "PENDING"),
    ("Chao Phraya Design Studio", "UX research intern", "2027-01-18", "2027-05-07", "APPROVED"),
    ("Andaman Digital", "Software quality intern", "2027-02-01", "2027-05-29", "REJECTED"),
    ("Lanna Cloud Services", "Backend API intern", "2027-02-08", "2027-06-04", "APPROVED"),
]


class Command(BaseCommand):
    help = "Add internship API records with mixed statuses (run seed_demo first)."

    def handle(self, **options):
        student = CustomUser.objects.filter(username="mali_student").first()
        if student is None:
            raise CommandError("Run `manage.py seed_demo` first to create mali_student.")
        for company, position, start, end, status in RECORDS:
            InternshipRequest.objects.get_or_create(student=student, company_name=company, position=position,
                                                    defaults={"start_date": start, "end_date": end, "status": status})
        self.stdout.write(self.style.SUCCESS("Internship API demo records ready."))

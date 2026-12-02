import json
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import Group
from django.db import transaction
from accounts.models import CustomUser, InternshipRequest


class Command(BaseCommand):
    help = "Install local campus demonstration records."

    @transaction.atomic
    def handle(self, **options):
        credentials = json.loads((settings.BASE_DIR / ".local/demo-logins.json").read_text())
        users = {}
        for username, role, first, last in [
            ("campus_admin", "Admin", "Narin", "Sukjai"),
            ("mali_student", "Student", "Mali", "Saetang"),
            ("arun_lecturer", "Lecturer", "Arun", "Wongchai"),
        ]:
            user, created = CustomUser.objects.get_or_create(username=username, defaults={
                "first_name": first, "last_name": last, "email": f"{username}@campus.example",
                "faculty": "Digital Technology", "student_id": "DT260041" if role == "Student" else None,
                "is_staff": role == "Admin", "is_superuser": role == "Admin",
            })
            if created:
                user.set_password(credentials[username])
                user.save()
                user.groups.add(Group.objects.get(name=role))
            elif not user.check_password(credentials[username]):
                raise CommandError(f"Local credentials do not match existing account {username}.")
            users[role] = user
        for company, position, status in [
            ("Siam Transit Analytics", "Data engineering intern", "Pending"),
            ("Chao Phraya Design Studio", "UX research intern", "Approved"),
            ("Andaman Digital", "Software quality intern", "Rejected"),
        ]:
            InternshipRequest.objects.get_or_create(student=users["Student"], company_name=company,
                position=position, defaults={"status": status})
        self.stdout.write(self.style.SUCCESS("Campus demo records ready."))

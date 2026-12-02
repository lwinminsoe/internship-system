from django.apps import AppConfig
from django.db.models.signals import post_migrate


def configure_admin_group(sender, using, apps, **kwargs):
    group = apps.get_model("auth", "Group").objects.using(using).filter(name="Admin").first()
    if group:
        permissions = apps.get_model("auth", "Permission").objects.using(using)
        group.permissions.add(*permissions.filter(content_type__app_label__in=["accounts", "auth"]))


class AccountsConfig(AppConfig):
    name = "accounts"

    def ready(self):
        post_migrate.connect(configure_admin_group, sender=self)

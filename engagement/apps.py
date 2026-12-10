from django.apps import AppConfig


class EngagementConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'engagement'
    verbose_name = 'Rewards & Notifications'

    def ready(self):
        import engagement.signals  # noqa: F401

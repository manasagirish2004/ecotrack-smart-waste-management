from django.conf import settings


def site_meta(request):
    return {
        'SITE_NAME': settings.SITE_NAME,
        'SITE_DESCRIPTION': settings.SITE_DESCRIPTION,
    }


def notifications_context(request):
    if request.user.is_authenticated:
        unread = request.user.notifications.filter(is_read=False).count()
        return {'unread_notification_count': unread}
    return {'unread_notification_count': 0}

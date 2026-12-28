from django.utils import timezone

from .models import Profile


class LastActivityMiddleware:
    """Record the last activity of the logged-in user, at most once a minute."""

    session_key = 'last_activity'
    interval_seconds = 60

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            now = timezone.now()
            last = request.session.get(self.session_key, 0)
            if now.timestamp() - last >= self.interval_seconds:
                request.session[self.session_key] = now.timestamp()
                Profile.objects.filter(user=request.user).update(last_activity=now)
        return self.get_response(request)

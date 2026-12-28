from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def rating_stars(value):
    """Turn a rating from 0 to 5 into star icons."""
    if value is None:
        return 'No ratings yet'
    filled = int(float(value) + 0.5)
    filled = max(0, min(filled, 5))
    stars = '<i class="bi bi-star-fill"></i>' * filled + '<i class="bi bi-star"></i>' * (5 - filled)
    return mark_safe(f'<span class="stars" title="{float(value):.1f} out of 5">{stars}</span>')

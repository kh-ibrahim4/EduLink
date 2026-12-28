"""Favorite courses are stored in the session as a list of course ids."""

SESSION_KEY = 'favorite_courses'


def get_ids(request):
    return request.session.get(SESSION_KEY, [])


def toggle(request, course_id):
    """Add or remove a course. Return True if it is now a favorite."""
    ids = list(get_ids(request))
    if course_id in ids:
        ids.remove(course_id)
    else:
        ids.append(course_id)
    request.session[SESSION_KEY] = ids
    return course_id in ids

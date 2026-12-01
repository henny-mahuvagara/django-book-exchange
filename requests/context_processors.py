"""Template context processor exposing pending incoming request count."""

from .models import BorrowRequest


def pending_requests_count(request):
    """Return count of pending incoming requests for authenticated user's navbar badge."""
    if request.user.is_authenticated:
        count = BorrowRequest.objects.filter(
            book__owner=request.user,
            status=BorrowRequest.Status.PENDING,
        ).count()
        return {"pending_incoming_requests_count": count}
    return {"pending_incoming_requests_count": 0}

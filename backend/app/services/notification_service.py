import logging
from app.services.supabase_client import get_supabase_admin

logger = logging.getLogger(__name__)


def create_notification(user_id: str, actor_id: str | None, notif_type: str, message: str, reference_id: str | None = None):
    """Create a notification for a Viber unless actor is the recipient."""
    if not user_id or (actor_id and user_id == actor_id):
        return
    try:
        sb = get_supabase_admin()
        sb.table("notifications").insert({
            "user_id": user_id,
            "actor_id": actor_id,
            "type": notif_type,
            "reference_id": reference_id,
            "message": message,
        }).execute()
    except Exception as exc:
        logger.warning("Failed to create notification: %s", exc)

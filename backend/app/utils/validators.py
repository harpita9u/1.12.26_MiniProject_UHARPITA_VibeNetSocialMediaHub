import re
from app.utils.error_handlers import AppError

ALLOWED_EMOTION_TAGS = {"Joy", "Curiosity", "Nostalgia", "Rage"}
ALLOWED_REACTION_TYPES = {"like", "love", "fire", "mindblown", "support"}
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
HASHTAG_RE = re.compile(r"#([A-Za-z0-9_]{2,40})")


def require_uuid(value: str, field_name: str = "id") -> str:
    if not value or not UUID_RE.match(str(value)):
        raise AppError(f"Invalid UUID for {field_name}", 400, "INVALID_UUID")
    return str(value)


def validate_non_empty_text(value: str, field_name: str, max_length: int = 5000) -> str:
    if not isinstance(value, str) or not value.strip():
        raise AppError(f"{field_name} is required and cannot be empty", 400, "VALIDATION_ERROR")
    cleaned = value.strip()
    if len(cleaned) > max_length:
        raise AppError(f"{field_name} must be at most {max_length} characters", 400, "VALIDATION_ERROR")
    return cleaned


def validate_emotion_tag(tag: str) -> str:
    if not tag:
        return "Curiosity"
    if tag not in ALLOWED_EMOTION_TAGS:
        raise AppError(
            f"emotion_tag must be one of {sorted(ALLOWED_EMOTION_TAGS)}",
            400,
            "VALIDATION_ERROR",
        )
    return tag


def validate_reaction_type(reaction_type: str) -> str:
    if reaction_type not in ALLOWED_REACTION_TYPES:
        raise AppError(
            f"reaction_type must be one of {sorted(ALLOWED_REACTION_TYPES)}",
            400,
            "VALIDATION_ERROR",
        )
    return reaction_type


def extract_hashtags(text: str, explicit_tags=None) -> list[str]:
    tags = set()
    if text:
        for match in HASHTAG_RE.findall(text):
            tags.add(match.lower())
    if explicit_tags and isinstance(explicit_tags, list):
        for raw in explicit_tags:
            if isinstance(raw, str):
                cleaned = raw.strip().lstrip("#").lower()
                if re.match(r"^[a-z0-9_]{2,40}$", cleaned):
                    tags.add(cleaned)
    return sorted(tags)


def validate_image_filename(filename: str) -> str:
    if not filename or "." not in filename:
        raise AppError("Invalid image filename", 400, "INVALID_FILE")
    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise AppError(
            f"Unsupported image type '{ext}'. Allowed: {sorted(ALLOWED_IMAGE_EXTENSIONS)}",
            400,
            "INVALID_FILE_TYPE",
        )
    return ext

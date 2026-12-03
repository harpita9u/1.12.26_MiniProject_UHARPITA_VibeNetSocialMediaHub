import logging
from flask import jsonify

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Structured application exception."""

    def __init__(self, message: str, status_code: int = 400, code: str = "BAD_REQUEST", details=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err: AppError):
        payload = {"error": err.message, "code": err.code}
        if err.details is not None:
            payload["details"] = err.details
        return jsonify(payload), err.status_code

    @app.errorhandler(404)
    def handle_not_found(_err):
        return jsonify({"error": "Resource not found", "code": "NOT_FOUND"}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_err):
        return jsonify({"error": "Method not allowed", "code": "METHOD_NOT_ALLOWED"}), 405

    @app.errorhandler(413)
    def handle_payload_too_large(_err):
        return jsonify({"error": "Uploaded file exceeds 10 MB limit", "code": "PAYLOAD_TOO_LARGE"}), 413

    @app.errorhandler(429)
    def handle_rate_limit(_err):
        return jsonify({"error": "Rate limit exceeded. Please wait before trying again.", "code": "RATE_LIMITED"}), 429

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        logger.exception("Unhandled server exception: %s", err)
        return jsonify({"error": "An unexpected internal error occurred", "code": "INTERNAL_ERROR"}), 500

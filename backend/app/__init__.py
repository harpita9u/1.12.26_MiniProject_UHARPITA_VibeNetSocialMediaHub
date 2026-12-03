import logging
from flask import Flask, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from app.config import Config
from app.utils.error_handlers import register_error_handlers

limiter = Limiter(key_func=get_remote_address, default_limits=["200 per minute"])


def create_app(config_class=Config) -> Flask:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(
    app,
    resources={
        r"/*": {
            "origins": [
                app.config["FRONTEND_URL"],
                "http://localhost:5173",
                "http://127.0.0.1:5173"
            ]
        }
    },
    supports_credentials=True,
)

    limiter.init_app(app)
    register_error_handlers(app)

    # Register blueprints
    from app.routes.auth_routes import auth_bp
    from app.routes.profile_routes import profile_bp
    from app.routes.post_routes import post_bp
    from app.routes.comment_routes import comment_bp
    from app.routes.reaction_routes import reaction_bp
    from app.routes.connection_routes import connection_bp
    from app.routes.tribe_routes import tribe_bp
    from app.routes.notification_routes import notification_bp
    from app.routes.search_routes import search_bp
    from app.routes.ai_routes import ai_bp
    from app.routes.moderation_routes import moderation_bp

    # Apply stricter rate limit on generative AI endpoints
    limiter.limit("30 per minute")(ai_bp)

    for bp in (
        auth_bp,
        profile_bp,
        post_bp,
        comment_bp,
        reaction_bp,
        connection_bp,
        tribe_bp,
        notification_bp,
        search_bp,
        ai_bp,
        moderation_bp,
    ):
        app.register_blueprint(bp)

    @app.get("/api/health")
    def health_check():
        return jsonify({
            "status": "ok",
            "service": "VibeNet Social Media Hub API",
            "tagline": "WHERE EVERY VIBE FINDS ITS TRIBE",
        }), 200

    return app

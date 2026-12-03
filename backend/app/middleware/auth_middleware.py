from functools import wraps
import jwt
from jwt import PyJWKClient
from flask import request, g, current_app
from app.utils.error_handlers import AppError
from app.services.supabase_client import get_supabase_admin

_jwks_client_cache = {}


def _get_jwks_client(supabase_url: str) -> PyJWKClient:
    jwks_url = f"{supabase_url}/auth/v1/.well-known/jwks.json"
    if jwks_url not in _jwks_client_cache:
        _jwks_client_cache[jwks_url] = PyJWKClient(jwks_url)
    return _jwks_client_cache[jwks_url]


def verify_supabase_token(token: str) -> dict:
    """Verify a Supabase-issued JWT access token using HS256 secret or JWKS, with Supabase Auth fallback."""
    jwt_secret = current_app.config.get("SUPABASE_JWT_SECRET")
    supabase_url = current_app.config.get("SUPABASE_URL")

    # 1. Try symmetric HS256 verification if SUPABASE_JWT_SECRET is configured
    if jwt_secret:
        try:
            payload = jwt.decode(
                token,
                jwt_secret,
                algorithms=["HS256"],
                audience="authenticated",
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise AppError("Authentication token has expired. Please sign in again.", 401, "TOKEN_EXPIRED")
        except jwt.InvalidTokenError:
            pass

    # 2. Try asymmetric JWKS verification (ES256/RS256) if SUPABASE_URL is configured
    if supabase_url:
        try:
            jwks_client = _get_jwks_client(supabase_url)
            signing_key = jwks_client.get_signing_key_from_jwt(token)
            payload = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256", "ES256"],
                audience="authenticated",
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise AppError("Authentication token has expired. Please sign in again.", 401, "TOKEN_EXPIRED")
        except Exception:
            pass

    # 3. Fallback: verify token directly against Supabase Auth API
    try:
        sb = get_supabase_admin()
        user_resp = sb.auth.get_user(token)
        if user_resp and user_resp.user:
            return {
                "sub": user_resp.user.id,
                "email": user_resp.user.email,
                "role": "authenticated",
            }
    except AppError:
        raise
    except Exception:
        pass

    raise AppError("Invalid or expired authentication token", 401, "INVALID_TOKEN")


def _extract_bearer_token() -> str | None:
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header[7:].strip()
    return None


def require_auth(fn):
    """Protect routes by requiring a valid Supabase JWT. Sets g.user_id and g.user_claims."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = _extract_bearer_token()
        if not token:
            raise AppError("Missing Bearer authentication token", 401, "UNAUTHORIZED")
        claims = verify_supabase_token(token)
        user_id = claims.get("sub")
        if not user_id:
            raise AppError("Token missing subject claim", 401, "INVALID_TOKEN")
        g.user_id = user_id
        g.user_claims = claims
        return fn(*args, **kwargs)

    return wrapper


def optional_auth(fn):
    """Attach g.user_id if a valid token is present; otherwise set g.user_id = None."""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = _extract_bearer_token()
        g.user_id = None
        g.user_claims = None
        if token:
            try:
                claims = verify_supabase_token(token)
                g.user_id = claims.get("sub")
                g.user_claims = claims
            except AppError:
                pass
        return fn(*args, **kwargs)

    return wrapper


def require_moderator(fn):
    """Require the authenticated Viber to have moderator or admin role."""
    @wraps(fn)
    @require_auth
    def wrapper(*args, **kwargs):
        sb = get_supabase_admin()
        res = sb.table("profiles").select("role").eq("id", g.user_id).limit(1).execute()
        role = res.data[0]["role"] if res.data else "viber"
        if role not in ("moderator", "admin"):
            raise AppError("Moderator or admin privileges required", 403, "FORBIDDEN")
        g.user_role = role
        return fn(*args, **kwargs)

    return wrapper

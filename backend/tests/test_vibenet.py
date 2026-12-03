import json
from unittest.mock import MagicMock, patch
import jwt
import pytest

from app import create_app
from app.config import TestConfig
from app.services.gamification_service import compute_aura_tier
from app.services.sentiment_service import analyze_sentiment
from app.services.moderation_service import moderate_content
from app.utils.validators import extract_hashtags, validate_emotion_tag, validate_reaction_type
from app.utils.error_handlers import AppError


@pytest.fixture
def app():
    TestConfig.SUPABASE_JWT_SECRET = "test-jwt-secret-for-unit-tests"
    TestConfig.SUPABASE_URL = "https://mock.supabase.co"
    TestConfig.SUPABASE_SERVICE_ROLE_KEY = "mock-service-key"
    TestConfig.SUPABASE_ANON_KEY = "mock-anon-key"
    flask_app = create_app(TestConfig)
    return flask_app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def auth_header():
    token = jwt.encode(
        {"sub": "11111111-1111-1111-1111-111111111111", "aud": "authenticated", "email": "viber@test.dev"},
        "test-jwt-secret-for-unit-tests",
        algorithm="HS256",
    )
    return {"Authorization": f"Bearer {token}"}


def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "ok"
    assert "VibeNet" in data["service"]


def test_protected_route_requires_auth(client):
    res = client.get("/api/auth/me")
    assert res.status_code == 401
    assert res.get_json()["code"] == "UNAUTHORIZED"


def test_invalid_jwt_rejected(client):
    res = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.jwt.token"})
    assert res.status_code == 401


def test_validators():
    assert validate_emotion_tag("Joy") == "Joy"
    assert validate_emotion_tag("") == "Curiosity"
    with pytest.raises(AppError):
        validate_emotion_tag("InvalidEmotion")

    assert validate_reaction_type("fire") == "fire"
    with pytest.raises(AppError):
        validate_reaction_type("dislike")

    tags = extract_hashtags("Learning #Python and #MachineLearning!", ["AI", "#WebDev"])
    assert tags == ["ai", "machinelearning", "python", "webdev"]


def test_aura_tier_progression():
    assert compute_aura_tier(0) == (1, "#6366f1", "Indigo Spark")
    assert compute_aura_tier(60)[0] == 2
    assert compute_aura_tier(400)[0] == 4
    assert compute_aura_tier(1500)[0] == 6


def test_sentiment_analysis_ai_estimate():
    pos = analyze_sentiment("I love building amazing AI projects with VibeNet!")
    assert pos["label"] == "Positive"
    assert pos["is_ai_estimate"] is True

    neg = analyze_sentiment("This is terrible, broken, and frustrating.")
    assert neg["label"] == "Negative"
    assert neg["is_ai_estimate"] is True

    neu = analyze_sentiment("Python 3.11 is installed.")
    assert neu["label"] == "Neutral"


def test_moderation_policy_and_flagging(app):
    with app.app_context():
        safe = moderate_content("Excited to share my new React and Flask project!")
        assert safe["status"] == "approved"

        blocked = moderate_content("kill yourself right now")
        assert blocked["status"] == "blocked"

        with patch("app.services.moderation_service.run_llm_task", side_effect=AppError("offline", 503)):
            flagged = moderate_content("You are such an idiot and trash")
            assert flagged["status"] == "flagged"


def test_ai_post_generator_endpoint(client, auth_header):
    mock_llm_output = {
        "text": json.dumps({
            "title": "My First ML Milestone",
            "caption": "Just shipped my first machine learning model in Python!",
            "hashtags": ["machinelearning", "python", "ai"],
            "emotion_tag": "Joy",
        }),
        "provider": "gemini",
        "model": "gemini-2.5-flash",
    }
    with patch("app.routes.ai_routes.run_llm_task", return_value=mock_llm_output):
        res = client.post(
            "/api/ai/generate-post",
            json={"idea": "I completed my first machine learning project", "tone": "Inspirational"},
            headers=auth_header,
        )
    assert res.status_code == 200
    data = res.get_json()
    assert data["provider"] == "gemini"
    assert data["generated"]["emotion_tag"] == "Joy"
    assert "python" in data["generated"]["hashtags"]


def test_vibe_ai_assistant_endpoint(client, auth_header):
    with patch(
        "app.routes.ai_routes.run_llm_task",
        return_value={"text": "Here are 3 Thought ideas for your Tribe!", "provider": "groq", "model": "llama-3.3-70b-versatile"},
    ):
        res = client.post(
            "/api/ai/assistant",
            json={"message": "Give me 3 Thought ideas", "provider": "groq"},
            headers=auth_header,
        )
    assert res.status_code == 200
    data = res.get_json()
    assert data["provider"] == "groq"
    assert "Thought ideas" in data["reply"]


def test_ai_sentiment_endpoint(client, auth_header):
    res = client.post(
        "/api/ai/sentiment",
        json={"text": "VibeNet makes collaborating with developers so joyful!"},
        headers=auth_header,
    )
    assert res.status_code == 200
    sentiment = res.get_json()["sentiment"]
    assert sentiment["label"] == "Positive"
    assert sentiment["is_ai_estimate"] is True


def test_smart_search_endpoint_mocked_db(client, auth_header):
    mock_sb = MagicMock()
    mock_table = MagicMock()
    mock_sb.table.return_value = mock_table
    mock_table.select.return_value = mock_table
    mock_table.eq.return_value = mock_table
    mock_table.in_.return_value = mock_table
    mock_table.order.return_value = mock_table
    mock_table.limit.return_value = mock_table
    mock_table.insert.return_value = mock_table
    mock_table.execute.return_value = MagicMock(data=[])
    mock_sb.rpc.return_value = MagicMock(execute=MagicMock(return_value=MagicMock(data=[])))

    with patch("app.services.search_service.get_supabase_admin", return_value=mock_sb), \
         patch("app.services.search_service.generate_embedding", return_value=None):
        res = client.get("/api/search?q=machine+learning&tab=all", headers=auth_header)
    assert res.status_code == 200
    data = res.get_json()
    assert "posts" in data and "people" in data and "tribes" in data and "hashtags" in data


def test_personalized_feed_and_vibematch_and_insights_mocked_db(client, auth_header):
    mock_sb = MagicMock()
    mock_table = MagicMock()
    mock_sb.table.return_value = mock_table
    for method in ("select", "eq", "neq", "in_", "gte", "order", "limit", "insert", "update", "delete"):
        getattr(mock_table, method).return_value = mock_table
    mock_table.execute.return_value = MagicMock(data=[], count=0)

    with patch("app.services.feed_service.get_supabase_admin", return_value=mock_sb), \
         patch("app.services.post_service.get_supabase_admin", return_value=mock_sb):
        feed_res = client.get("/api/feed", headers=auth_header)
    assert feed_res.status_code == 200
    assert "thoughts" in feed_res.get_json()

    with patch("app.services.recommendation_service.get_supabase_admin", return_value=mock_sb):
        vm_res = client.get("/api/ai/vibematch", headers=auth_header)
    assert vm_res.status_code == 200
    assert "matches" in vm_res.get_json()

    with patch("app.services.analytics_service.get_supabase_admin", return_value=mock_sb):
        ins_res = client.get("/api/ai/insights?include_ai=false", headers=auth_header)
    assert ins_res.status_code == 200
    ins_data = ins_res.get_json()
    assert ins_data["summary"]["total_thoughts"] == 0
    assert ins_data["sentiment_distribution"]["is_ai_estimate"] is True


"""Short-lived, request-bound offers; no server session or extra paid request."""

import base64
import hashlib
import hmac
import json
import time

from models import GenerationRequest, Quiz
from provider import PipelineFailure


def request_identity(request: GenerationRequest) -> dict[str, object]:
    return request.model_dump(exclude={"accept_five_token"})


def sign_offer(quiz: Quiz, request: GenerationRequest, secret: str) -> str:
    payload = json.dumps(
        {
            "expires": time.time() + 600,
            "request": request_identity(request),
            "quiz": quiz.model_dump(mode="json"),
        },
        separators=(",", ":"),
    ).encode()
    encoded = base64.urlsafe_b64encode(payload).decode()
    signature = hmac.new(secret.encode(), encoded.encode(), hashlib.sha256).hexdigest()
    return encoded + "." + signature


def accept_offer(request: GenerationRequest, secret: str) -> Quiz:
    try:
        encoded, signature = request.accept_five_token.rsplit(".", 1)
        expected = hmac.new(
            secret.encode(), encoded.encode(), hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(signature, expected):
            raise ValueError("Invalid signature")
        data = json.loads(base64.urlsafe_b64decode(encoded))
        if data["expires"] < time.time() or data["request"] != request_identity(
            request
        ):
            raise ValueError("Expired or changed request")
        quiz = Quiz.model_validate_json(json.dumps(data["quiz"]))
        if quiz.count != 5 or quiz.requested_count != 10 or len(quiz.questions) != 5:
            raise ValueError("Invalid offer")
        return quiz
    except (ValueError, TypeError, KeyError) as exc:
        raise PipelineFailure(
            "invalid_candidate",
            "This five-Question offer expired or the settings changed. Generate again with your chosen count.",
            422,
        ) from exc

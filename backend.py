"""Reusable application workflows for the Streamlit UI and FastAPI."""

from typing import TypedDict

from ai import chat_with_phishshield_with_sources
import db

MAX_TEXT_LENGTH = 10_000


class AnalysisResult(TypedDict):
    risk_level: str
    summary: str
    indicators: list[str]
    recommendations: list[str]


WARNING_CUES = (
    (
        "Urgent or threatening language",
        ("act now", "immediately", "urgent", "today", "expires", "will be closed"),
    ),
    (
        "Unexpected prize or reward claim",
        ("you won", "winner", "prize", "reward", "free gift", "claim your prize"),
    ),
    (
        "Request for a password or verification code",
        (
            "enter your password",
            "send your password",
            "share your password",
            "one-time code",
            "verification code",
            "security code",
            "otp",
        ),
    ),
    (
        "Request for payment or financial information",
        (
            "payment details",
            "bank transfer",
            "gift card",
            "credit card",
            "debit card",
            "pay a fee",
            "send money",
        ),
    ),
    (
        "Instruction to click or open a link",
        ("click here", "click now", "open this link", "use this link", "link below"),
    ),
    (
        "Claim to represent a support or security team",
        ("it support", "security team", "help desk", "official support"),
    ),
)


def _validate_text(value: object, field_name: str) -> str:
    """Return trimmed text or raise a clear validation error."""
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be text.")

    text = value.strip()
    if not text:
        raise ValueError(f"{field_name} cannot be blank.")
    if len(text) > MAX_TEXT_LENGTH:
        raise ValueError(f"{field_name} cannot exceed {MAX_TEXT_LENGTH} characters.")

    return text


def start_conversation() -> str:
    """Create and return a conversation ID."""
    return db.create_conversation(db_path=db.DB_PATH)


def get_recent_conversations() -> list[dict[str, object]]:
    """Return saved conversations for the History screen."""
    return db.list_conversations(db_path=db.DB_PATH)


def get_conversation_messages(
    conversation_id: str,
) -> list[dict[str, object]]:
    """Return saved messages for one conversation."""
    return db.get_messages(conversation_id, db_path=db.DB_PATH)


def ask_phishshield_with_sources(
    message: str,
    conversation_id: str,
) -> tuple[str, list[str]]:
    """Save a user message and return its answer with source names."""
    validated_message = _validate_text(message, "Message")
    conversation_id = _validate_text(conversation_id, "Conversation ID")

    db.add_message(
        conversation_id,
        "user",
        validated_message,
        db_path=db.DB_PATH,
    )
    answer, sources = chat_with_phishshield_with_sources(validated_message)
    db.add_message(
        conversation_id,
        "assistant",
        answer,
        sources=sources,
        db_path=db.DB_PATH,
    )
    return answer, sources


def ask_phishshield(message: str, conversation_id: str) -> str:
    """Save a chat exchange and return its assistant answer."""
    answer, _ = ask_phishshield_with_sources(message, conversation_id)
    return answer


def analyze_suspicious_content(text: str) -> AnalysisResult:
    """Review message text for simple warning cues without opening links."""
    content = _validate_text(text, "Text")
    normalized_content = content.casefold()
    indicators = [
        label
        for label, phrases in WARNING_CUES
        if any(phrase in normalized_content for phrase in phrases)
    ]

    if len(indicators) >= 2:
        risk_level = "High"
        summary = (
            "Several wording patterns deserve caution. They are warning signs, "
            "not proof that the message is malicious."
        )
    elif indicators:
        risk_level = "Medium"
        summary = (
            "One wording pattern deserves caution. A single pattern does not "
            "prove that the message is malicious."
        )
    else:
        risk_level = "Low"
        summary = (
            "No configured warning phrases were detected. This limited text "
            "review cannot establish that the message is safe."
        )

    if any(marker in normalized_content for marker in ("http://", "https://", "www.")):
        summary += " A URL-like string is present; its destination was not opened or checked."

    recommendations = ["Verify important requests through a known official channel."]
    if indicators:
        recommendations.insert(0, "Do not follow unexpected instructions in the message.")
    if any(
        phrase in normalized_content
        for phrase in ("password", "one-time code", "verification code", "security code", "otp")
    ):
        recommendations.append("Do not share passwords or one-time codes.")
    if any(marker in normalized_content for marker in ("http://", "https://", "www.")):
        recommendations.append("Do not click an unexpected link.")

    result: AnalysisResult = {
        "risk_level": risk_level,
        "summary": summary,
        "indicators": indicators,
        "recommendations": recommendations,
    }
    return result


def analyze_with_history(
    text: str,
    conversation_id: str | None = None,
) -> tuple[str, AnalysisResult]:
    """Save submitted analysis text and its result in a conversation."""
    validated_text = _validate_text(text, "Text")
    if conversation_id is None:
        conversation_id = start_conversation()
    else:
        conversation_id = _validate_text(conversation_id, "Conversation ID")

    message_id = db.add_message(
        conversation_id,
        "user",
        validated_text,
        db_path=db.DB_PATH,
    )
    result = analyze_suspicious_content(validated_text)
    db.save_analysis(
        message_id,
        result["risk_level"],
        result["summary"],
        indicators=result["indicators"],
        recommendations=result["recommendations"],
        db_path=db.DB_PATH,
    )
    return conversation_id, result

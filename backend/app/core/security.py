import hmac
import hashlib
from app.core.config import settings
from app.core.logging import logger


def verify_razorpay_signature(
    order_id: str,
    payment_id: str,
    signature: str,
    secret: str | None = None,
) -> bool:
    """
    Validates Razorpay payment signature using HMAC-SHA256:
    Expected = HMAC_SHA256(order_id + "|" + payment_id, secret)
    """
    signing_secret = secret or settings.RAZORPAY_KEY_SECRET
    if not signing_secret:
        logger.error("Razorpay key secret is not configured")
        return False

    message = f"{order_id}|{payment_id}".encode("utf-8")
    generated_signature = hmac.new(
        signing_secret.encode("utf-8"),
        message,
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(generated_signature, signature)


def verify_razorpay_webhook_signature(
    raw_body: bytes,
    signature: str,
    secret: str | None = None,
) -> bool:
    """
    Validates Razorpay webhook body signature using HMAC-SHA256.
    """
    signing_secret = secret or settings.RAZORPAY_WEBHOOK_SECRET
    if not signing_secret:
        logger.error("Razorpay webhook secret is not configured")
        return False

    generated_signature = hmac.new(
        signing_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(generated_signature, signature)

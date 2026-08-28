import uuid
import time
from typing import Dict, Any, Optional
import httpx
from app.core.config import settings
from app.core.logging import logger
from app.razorpay.models import RazorpayOrderCreatePayload, RazorpayOrderResponse, RazorpayPaymentDetails


class RazorpayClient:
    """Official REST Adapter for Razorpay Test Mode."""

    def __init__(
        self,
        key_id: Optional[str] = None,
        key_secret: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        self.key_id = key_id or settings.RAZORPAY_KEY_ID
        self.key_secret = key_secret or settings.RAZORPAY_KEY_SECRET
        self.base_url = (base_url or settings.RAZORPAY_BASE_URL).rstrip("/")
        self.is_mock = (
            settings.SYSTEM_MODE in ["DEMO", "BENCHMARK"]
            or not self.key_id
            or "placeholder" in self.key_id
        )

    async def create_order(self, payload: RazorpayOrderCreatePayload) -> RazorpayOrderResponse:
        """Creates a gated order in Razorpay Test Mode."""
        if self.is_mock:
            mock_id = f"order_mock_{uuid.uuid4().hex[:14]}"
            logger.info(f"[MOCK RAZORPAY] Created order {mock_id} for amount {payload.amount} paise")
            return RazorpayOrderResponse(
                id=mock_id,
                amount=payload.amount,
                amount_due=payload.amount,
                currency=payload.currency,
                receipt=payload.receipt,
                status="created",
                notes=payload.notes,
                created_at=int(time.time()),
            )

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/orders",
                    auth=(self.key_id, self.key_secret),
                    json=payload.model_dump(),
                )
                response.raise_for_status()
                data = response.json()
                return RazorpayOrderResponse.model_validate(data)
            except httpx.HTTPStatusError as e:
                logger.error(f"Razorpay Order Creation Failed: {e.response.text}")
                raise RuntimeError(f"Razorpay order creation failed: {e.response.status_code}")
            except Exception as e:
                logger.error(f"Razorpay network error: {e}")
                raise RuntimeError(f"Razorpay network communication error: {str(e)}")

    async def fetch_order(self, order_id: str) -> RazorpayOrderResponse:
        """Fetches order details by ID."""
        if self.is_mock or order_id.startswith("order_mock_"):
            return RazorpayOrderResponse(
                id=order_id,
                amount=500000,
                amount_due=0,
                amount_paid=500000,
                currency="INR",
                receipt="rcpt_mock",
                status="paid",
                created_at=int(time.time()),
            )

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{self.base_url}/orders/{order_id}",
                auth=(self.key_id, self.key_secret),
            )
            response.raise_for_status()
            return RazorpayOrderResponse.model_validate(response.json())

    async def fetch_payment(self, payment_id: str) -> RazorpayPaymentDetails:
        """Fetches payment details by payment ID."""
        if self.is_mock or payment_id.startswith("pay_mock_"):
            return RazorpayPaymentDetails(
                id=payment_id,
                amount=500000,
                currency="INR",
                status="captured",
                order_id="order_mock_demo",
                captured=True,
                created_at=int(time.time()),
            )

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{self.base_url}/payments/{payment_id}",
                auth=(self.key_id, self.key_secret),
            )
            response.raise_for_status()
            return RazorpayPaymentDetails.model_validate(response.json())

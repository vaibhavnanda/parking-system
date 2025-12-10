"""Payment API routes."""

import stripe
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import select
from loguru import logger

from api.core.config import get_settings
from api.core.db import AsyncPostgresTransactionSessionManager
from api.core.models import User, Payment
from api.payment.schemas import CreatePaymentLinkRequest, CreatePaymentLinkResponse

settings = get_settings()
router = APIRouter(prefix="/payment", tags=["payment"])


@router.post("/create-payment-link", response_model=CreatePaymentLinkResponse, status_code=201)
async def create_payment_link(request: CreatePaymentLinkRequest):
    """
    Create a Stripe Payment Link for a user.

    - Looks up user by phone number
    - Creates a Stripe Payment Link
    - Stores payment record in database
    - Returns payment URL and details
    """
    async with AsyncPostgresTransactionSessionManager() as session:
        # 1. Find user by phone number
        result = await session.execute(
            select(User).where(User.phone == request.phone)
        )
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=404,
                detail=f"User with phone number '{request.phone}' not found"
            )

        # 2. Create payment record in database first (to get payment_id)
        payment_id = uuid4()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)

        # 3. Create Stripe Payment Link
        try:
            payment_link = stripe.PaymentLink.create(
                line_items=[{
                    "price_data": {
                        "currency": request.currency,
                        "product_data": {
                            "name": request.description or "Parking System Payment",
                        },
                        "unit_amount": request.amount,
                    },
                    "quantity": 1,
                }],
                metadata={
                    "payment_id": str(payment_id),
                    "user_id": str(user.id),
                    "phone": request.phone,
                },
                after_completion={
                    "type": "redirect",
                    "redirect": {
                        "url": "https://example.com/payment/success"  # TODO: Update with actual success URL
                    },
                },
            )
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error creating payment link: {e}")
            raise HTTPException(
                status_code=502,
                detail=f"Failed to create payment link: {str(e)}"
            )

        # 4. Store payment in database
        payment = Payment(
            id=payment_id,
            user_id=user.id,
            stripe_payment_link_id=payment_link.id,
            amount=request.amount,
            currency=request.currency,
            expires_at=expires_at,
            description=request.description,
            status="pending",
        )
        session.add(payment)
        await session.flush()

        logger.info(f"Payment link created: {payment_id} for user {user.id} (phone: {request.phone})")

        return CreatePaymentLinkResponse(
            payment_id=payment.id,
            payment_url=payment_link.url,
            expires_at=payment.expires_at,
            status=payment.status,
        )


@router.post("/webhook")
async def stripe_webhook(request: Request):
    """
    Handle Stripe webhook events.

    This endpoint receives notifications from Stripe about payment status changes.
    IMPORTANT: Webhook signature verification is critical for security.
    """
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")

    if not sig_header:
        logger.warning("Webhook received without signature header")
        raise HTTPException(status_code=400, detail="Missing stripe-signature header")

    # Verify webhook signature
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        logger.error(f"Invalid webhook payload: {e}")
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        logger.error(f"Invalid webhook signature: {e}")
        raise HTTPException(status_code=400, detail="Invalid signature")

    # Handle different event types
    event_type = event["type"]
    data_object = event["data"]["object"]

    logger.info(f"Received webhook event: {event_type}")

    async with AsyncPostgresTransactionSessionManager() as session:
        if event_type == "checkout.session.completed":
            # Payment successful
            await handle_checkout_completed(session, data_object)

        elif event_type == "checkout.session.expired":
            # Payment session expired
            await handle_checkout_expired(session, data_object)

        elif event_type == "payment_intent.payment_failed":
            # Payment failed
            await handle_payment_failed(session, data_object)

        else:
            logger.info(f"Unhandled event type: {event_type}")

    return {"status": "success"}


async def handle_checkout_completed(session, checkout_session):
    """Handle successful payment completion."""
    metadata = checkout_session.get("metadata", {})
    payment_id = metadata.get("payment_id")

    if not payment_id:
        logger.error("No payment_id in checkout session metadata")
        return

    # Find payment record
    result = await session.execute(
        select(Payment).where(Payment.id == payment_id)
    )
    payment = result.scalar_one_or_none()

    if not payment:
        logger.error(f"Payment not found: {payment_id}")
        return

    # Update payment status
    payment.status = "completed"
    payment.completed_at = datetime.now(timezone.utc)
    payment.stripe_payment_intent_id = checkout_session.get("payment_intent")
    payment.payment_method = checkout_session.get("payment_method_types", [None])[0]

    await session.flush()
    logger.info(f"Payment completed: {payment_id}")


async def handle_checkout_expired(session, checkout_session):
    """Handle expired payment session."""
    metadata = checkout_session.get("metadata", {})
    payment_id = metadata.get("payment_id")

    if not payment_id:
        logger.error("No payment_id in expired checkout session metadata")
        return

    result = await session.execute(
        select(Payment).where(Payment.id == payment_id)
    )
    payment = result.scalar_one_or_none()

    if not payment:
        logger.error(f"Payment not found: {payment_id}")
        return

    payment.status = "expired"
    await session.flush()
    logger.info(f"Payment expired: {payment_id}")


async def handle_payment_failed(session, payment_intent):
    """Handle failed payment."""
    stripe_payment_intent_id = payment_intent.get("id")

    # The payment_intent object from the webhook doesn't have the metadata
    # from the checkout session. We need to retrieve the checkout session
    # associated with this payment intent.
    try:
        checkout_sessions = stripe.checkout.Session.list(payment_intent=stripe_payment_intent_id)
        if not checkout_sessions.data:
            logger.error(f"No checkout session found for payment_intent: {stripe_payment_intent_id}")
            return

        # Typically, there's only one checkout session per payment intent
        checkout_session = checkout_sessions.data[0]
        metadata = checkout_session.get("metadata", {})
        payment_id = metadata.get("payment_id")

        if not payment_id:
            logger.error(f"No payment_id in metadata for payment_intent: {stripe_payment_intent_id}")
            return

        result = await session.execute(
            select(Payment).where(Payment.id == payment_id)
        )
        payment = result.scalar_one_or_none()

        if not payment:
            logger.error(f"Payment not found: {payment_id} for payment_intent: {stripe_payment_intent_id}")
            return

        payment.status = "failed"
        await session.flush()
        logger.info(f"Payment failed: {payment.id}")

    except stripe.error.StripeError as e:
        logger.error(f"Stripe error when handling failed payment: {e}")

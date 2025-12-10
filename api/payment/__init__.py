"""
Application bootstrap module.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import stripe

from api.core.config import get_settings
from api.payment.routes import router as payment_router

settings = get_settings()

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY

app = FastAPI(title="Parking System Payment API", version="0.1.0")

# CORS middleware for frontend integration (if needed later)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include payment routes
app.include_router(payment_router)


@app.get("/")
async def read_root():
    return {"message": "Welcome to the Parking System Payment API!"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "stripe_configured": bool(stripe.api_key)}

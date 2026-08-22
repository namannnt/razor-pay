from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from app.database import engine, Base
from app.routers import dashboard, payments, disputes, webhooks

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ReviveAI - Revenue Recovery Platform",
    description="AI-powered revenue recovery platform for Razorpay payments",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "name": "ReviveAI API",
        "version": "1.0.0",
        "description": "AI-powered revenue recovery platform for Razorpay payments",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "reviveai-api"}


# Include routers
app.include_router(dashboard.router)
app.include_router(payments.router)
app.include_router(disputes.router)
app.include_router(webhooks.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
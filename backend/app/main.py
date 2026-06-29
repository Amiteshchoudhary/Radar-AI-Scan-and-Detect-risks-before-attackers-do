import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import router as api_router

app = FastAPI(title="AI-Powered Cyber Security Scanner API")


# Deployment-friendly CORS.
# For Netlify, the domain is static; we also allow localhost for local development.
# Production: set NETLIFY_DOMAIN (e.g. https://your-app.netlify.app)
NETLIFY_DOMAIN = os.getenv("NETLIFY_DOMAIN", "")

ALLOWED_ORIGINS = [
    NETLIFY_DOMAIN if NETLIFY_DOMAIN else "*"
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="")


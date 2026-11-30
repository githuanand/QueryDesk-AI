
from fastapi import FastAPI

app = FastAPI(
    title="QueryDesk AI",
    description="AI-powered Customer Support System",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to QueryDesk AI",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "service": "AI Service",
        "status": "healthy"
    }

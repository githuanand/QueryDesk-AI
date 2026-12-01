
import logging

from fastapi import FastAPI, HTTPException

from .schemas import (
    TicketAnalysisRequest,
    TicketAnalysisResponse,
)

from .ai_service import analyze_ticket


# Configure application logging.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)


# Initialize FastAPI application.
app = FastAPI(
    title="QueryDesk AI Service",
    description="AI-powered customer support ticket analysis.",
    version="1.0.0",
)


# Home endpoint.
@app.get("/")
async def home():
    return {
        "message": "Welcome to QueryDesk AI",
        "status": "running",
    }


# Health check endpoint.
@app.get("/health")
async def health_check():
    return {
        "service": "QueryDesk AI",
        "status": "healthy",
    }


# AI ticket analysis endpoint.
@app.post(
    "/api/v1/analyze-ticket",
    response_model=TicketAnalysisResponse,
)
async def analyze_ticket_endpoint(
    ticket: TicketAnalysisRequest,
):
    try:
        logger.info("Received ticket analysis request.")

        result = await analyze_ticket(ticket)

        logger.info("Ticket analysis completed successfully.")

        return result

    except RuntimeError as error:
        logger.exception("AI service configuration error.")

        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error

    except Exception as error:
        logger.exception("Groq ticket analysis failed.")

        raise HTTPException(
            status_code=502,
            detail="AI ticket analysis failed. Check server logs.",
        ) from error

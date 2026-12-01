
# ============================================================
# IMPORTS
# ============================================================

from typing import Literal

from pydantic import BaseModel, Field


# ============================================================
# 1. TICKET ANALYSIS REQUEST
# ============================================================

class TicketAnalysisRequest(BaseModel):
    """
    Receives ticket information from Django
    for AI-powered analysis.
    """

    subject: str = Field(
        min_length=3,
        max_length=255
    )

    description: str = Field(
        min_length=10,
        max_length=10000
    )


# ============================================================
# 2. AI ANALYSIS RESPONSE
# ============================================================

class TicketAnalysisResponse(BaseModel):
    """
    Structured AI-generated ticket analysis.
    """

    category: Literal[
        "HARDWARE",
        "SOFTWARE",
        "NETWORK",
        "ACCESS",
        "EMAIL",
        "OTHER",
    ]

    priority: Literal[
        "LOW",
        "MEDIUM",
        "HIGH",
        "CRITICAL",
    ]

    department: str = Field(
        min_length=2,
        max_length=100
    )

    summary: str = Field(
        min_length=10,
        max_length=1000
    )

    suggested_resolution: str = Field(
        min_length=10,
        max_length=3000
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

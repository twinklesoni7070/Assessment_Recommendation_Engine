from __future__ import annotations
from typing import List
from pydantic import BaseModel, Field, HttpUrl

class RecommendRequest(BaseModel):
    query: str = Field(..., description="Natural language query, job description text, or a URL containing a JD.")

class RecommendedAssessment(BaseModel):
    url: HttpUrl
    name: str
    adaptive_support: str = Field(..., description='Either "Yes" or "No"')
    description: str
    duration: int = Field(..., description="Duration in minutes")
    remote_support: str = Field(..., description='Either "Yes" or "No"')
    test_type: List[str] = Field(..., description="List of assessment categories/types from catalogue")

class RecommendResponse(BaseModel):
    recommended_assessments: List[RecommendedAssessment]

"""
Vision and Vitals API endpoints for real-time AI doctor multimodal capabilities.
Hardened with input bounds and safe error isolation.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from agents.vision_agent import VisionAgent
from agents.vitals_agent import VitalsAgent

router = APIRouter(prefix="/api", tags=["Multimodal & Vitals"])

vision_agent = VisionAgent()
vitals_agent = VitalsAgent()


class VisionRequest(BaseModel):
    image_data: str = Field(..., min_length=10, max_length=15000000)
    context: Optional[str] = Field(default="", max_length=1000)
    image_type: Optional[str] = Field(default="general", max_length=50)


class VitalsRequest(BaseModel):
    vitals: Dict[str, Any]


@router.post("/vision/analyze")
async def analyze_medical_image(req: VisionRequest):
    try:
        result = vision_agent.analyze_image(
            image_data_url=req.image_data,
            context=req.context or "",
            image_type=req.image_type or "general"
        )
        return {"status": "success", "analysis": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail="Vision analysis service encountered an error.")


@router.post("/vitals/evaluate")
async def evaluate_patient_vitals(req: VitalsRequest):
    try:
        evaluation = vitals_agent.evaluate_vitals(req.vitals)
        return {"status": "success", "evaluation": evaluation}
    except Exception as e:
        raise HTTPException(status_code=500, detail="Vitals evaluation service encountered an error.")

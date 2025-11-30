"""Feedback endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from backend.app.db.session import get_db
from backend.app.core.dependencies import get_current_user
from backend.app.models.user import User
from backend.app.models.analysis import Analysis
from backend.app.models.feedback import Feedback

router = APIRouter()


class FeedbackCreate(BaseModel):
    """Feedback creation schema."""
    analysis_id: str
    feedback_type: str  # false_positive, false_negative, correct, other
    is_correct: bool
    comment: Optional[str] = None


class FeedbackResponse(BaseModel):
    """Feedback response schema."""
    id: str
    analysis_id: str
    feedback_type: str
    is_correct: bool
    comment: Optional[str]
    created_at: str
    
    class Config:
        from_attributes = True


@router.post("", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
async def create_feedback(
    feedback_data: FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit feedback on an analysis result."""
    # Verify analysis exists
    analysis = db.query(Analysis).filter(Analysis.id == feedback_data.analysis_id).first()
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found"
        )
    
    # Verify feedback_type is valid
    valid_types = ["false_positive", "false_negative", "correct", "other"]
    if feedback_data.feedback_type not in valid_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid feedback_type. Must be one of: {', '.join(valid_types)}"
        )
    
    # Create feedback
    feedback = Feedback(
        analysis_id=feedback_data.analysis_id,
        user_id=str(current_user.id),
        feedback_type=feedback_data.feedback_type,
        is_correct=feedback_data.is_correct,
        comment=feedback_data.comment,
    )
    
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    
    return FeedbackResponse(
        id=str(feedback.id),
        analysis_id=str(feedback.analysis_id),
        feedback_type=feedback.feedback_type,
        is_correct=feedback.is_correct,
        comment=feedback.comment,
        created_at=feedback.created_at.isoformat(),
    )


@router.get("", response_model=list[FeedbackResponse])
async def get_feedback(
    analysis_id: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get feedback submitted by the current user."""
    query = db.query(Feedback).filter(Feedback.user_id == current_user.id)
    
    if analysis_id:
        query = query.filter(Feedback.analysis_id == analysis_id)
    
    feedbacks = query.order_by(Feedback.created_at.desc()).all()
    
    return [
        FeedbackResponse(
            id=str(f.id),
            analysis_id=str(f.analysis_id),
            feedback_type=f.feedback_type,
            is_correct=f.is_correct,
            comment=f.comment,
            created_at=f.created_at.isoformat(),
        )
        for f in feedbacks
    ]


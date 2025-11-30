"""URL analysis endpoints."""
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

from backend.app.db.session import get_db
from backend.app.core.dependencies import get_current_active_user, get_current_user
from backend.app.models.user import User
from backend.app.models.url import URL
from backend.app.models.analysis import Analysis
from backend.app.services.url_service import URLService
from backend.app.services.ml_service import MLService
from backend.app.api.v1.schemas.url import URLSubmit, URLAnalysis, AnalysisResult
import time
import csv
import json
from io import StringIO


def convert_decimals_to_float(obj: Any) -> Any:
    """Recursively convert Decimal objects to float for JSON serialization."""
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, dict):
        return {key: convert_decimals_to_float(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_decimals_to_float(item) for item in obj]
    elif isinstance(obj, tuple):
        return tuple(convert_decimals_to_float(item) for item in obj)
    else:
        return obj

router = APIRouter()
ml_service = MLService()  # Singleton instance


@router.post("/analyze", response_model=URLAnalysis, status_code=status.HTTP_200_OK)
async def analyze_url(
    url_data: URLSubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Analyze a URL for phishing using ML models.
    
    This endpoint uses:
    - BERT and RoBERTa for text analysis
    - Evasion detection (homoglyphs, encoding manipulation, invisible chars)
    - Ensemble decision engine
    - SHAP-based explainability
    """
    start_time = time.time()
    url_string = str(url_data.url)
    
    # Get or create URL record
    url_record = URLService.get_or_create_url(
        db=db,
        url_string=url_string,
        submitted_by=str(current_user.id) if current_user else None,
        submission_method=url_data.submission_method or "api",
    )
    
    # Perform ML-based analysis
    ml_result = ml_service.analyze_url(url=url_string)
    
    risk_score = ml_result["risk_score"]
    is_phishing = ml_result["is_phishing"]
    confidence = ml_result.get("confidence")
    evasion_score = ml_result.get("evasion_score")
    
    processing_time_ms = int((time.time() - start_time) * 1000)
    
    # Prepare metadata and shap_values, converting Decimal to float for JSON serialization
    prediction_metadata = {
        "method": "ml_ensemble",
        "explanation": ml_result.get("explanation", {}).get("explanation", ""),
        "key_factors": ml_result.get("explanation", {}).get("key_factors", []),
        "model_predictions": ml_result.get("model_predictions", {}),
        "evasion_details": ml_result.get("evasion_details", {}),
    }
    shap_values = ml_result.get("explanation", {})
    
    # Convert Decimal objects to float for JSON serialization
    prediction_metadata = convert_decimals_to_float(prediction_metadata)
    shap_values = convert_decimals_to_float(shap_values)
    
    # Create analysis record
    analysis = URLService.create_analysis(
        db=db,
        url_id=str(url_record.id),
        analysis_type="ensemble",  # Combined ML analysis
        risk_score=risk_score,
        is_phishing=is_phishing,
        confidence=confidence,
        evasion_score=evasion_score,
        prediction_metadata=prediction_metadata,
        shap_values=shap_values,
        processing_time_ms=processing_time_ms,
    )
    
    # Get all analyses for this URL
    all_analyses = db.query(Analysis).filter(Analysis.url_id == url_record.id).all()
    
    # Extract explanation from ml_result
    explanation = ml_result.get("explanation", {})
    
    # Build response
    return URLAnalysis(
        url_id=url_record.id,
        url=url_record.url,
        domain=url_record.domain.domain if url_record.domain else None,
        risk_score=risk_score,
        confidence=confidence,
        is_phishing=is_phishing,
        evasion_score=evasion_score,
        explanation=explanation,
        analyses=[
            AnalysisResult(
                id=a.id,
                url_id=a.url_id,
                analysis_type=a.analysis_type,
                risk_score=a.risk_score,
                confidence=a.confidence,
                is_phishing=a.is_phishing,
                evasion_score=a.evasion_score,
                status=a.status,
                created_at=a.created_at,
            )
            for a in all_analyses
        ],
        created_at=url_record.created_at,
    )


@router.get("/history", response_model=List[URLAnalysis])
async def get_analysis_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    is_phishing: Optional[bool] = Query(None),
    min_risk_score: Optional[float] = Query(None, ge=0, le=1),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get analysis history for the current user."""
    # Get all URLs submitted by the user
    query = db.query(URL).filter(URL.submitted_by == current_user.id)
    
    # Apply search filter
    if search:
        query = query.filter(URL.url.ilike(f"%{search}%"))
    
    urls = query.order_by(URL.created_at.desc()).offset(skip).limit(limit).all()
    
    # Get analyses for these URLs
    url_ids = [url.id for url in urls]
    if not url_ids:
        return []
    
    analyses_query = db.query(Analysis).filter(Analysis.url_id.in_(url_ids))
    
    # Apply filters
    if is_phishing is not None:
        analyses_query = analyses_query.filter(Analysis.is_phishing == is_phishing)
    if min_risk_score is not None:
        analyses_query = analyses_query.filter(Analysis.risk_score >= min_risk_score)
    
    analyses = analyses_query.order_by(Analysis.created_at.desc()).all()
    
    # Group analyses by URL and get latest for each
    url_analyses = {}
    for analysis in analyses:
        url_id = str(analysis.url_id)
        if url_id not in url_analyses:
            url_analyses[url_id] = analysis
        elif analysis.created_at > url_analyses[url_id].created_at:
            url_analyses[url_id] = analysis
    
    # Build response
    results = []
    for url in urls:
        url_id_str = str(url.id)
        if url_id_str in url_analyses:
            analysis = url_analyses[url_id_str]
            # Get all analyses for this URL
            all_analyses = db.query(Analysis).filter(Analysis.url_id == url.id).all()
            
            explanation = None
            if analysis.prediction_metadata:
                if isinstance(analysis.prediction_metadata, dict):
                    explanation_str = analysis.prediction_metadata.get("explanation", "")
                    key_factors = analysis.prediction_metadata.get("key_factors", [])
                    if explanation_str or key_factors:
                        explanation = {
                            "explanation": explanation_str,
                            "key_factors": key_factors
                        }
            
            if not explanation and analysis.shap_values:
                if isinstance(analysis.shap_values, dict):
                    explanation = analysis.shap_values
            
            results.append(URLAnalysis(
                url_id=url.id,
                url=url.url,
                domain=url.domain.domain if url.domain else None,
                risk_score=analysis.risk_score,
                confidence=analysis.confidence,
                is_phishing=analysis.is_phishing,
                evasion_score=analysis.evasion_score,
                explanation=explanation,
                analyses=[
                    AnalysisResult(
                        id=a.id,
                        url_id=a.url_id,
                        analysis_type=a.analysis_type,
                        risk_score=a.risk_score,
                        confidence=a.confidence,
                        is_phishing=a.is_phishing,
                        evasion_score=a.evasion_score,
                        status=a.status,
                        created_at=a.created_at,
                    )
                    for a in all_analyses
                ],
                created_at=url.created_at,
            ))
    
    return results


@router.get("/export")
async def export_analyses(
    format: str = Query("csv", regex="^(csv|json)$"),
    is_phishing: Optional[bool] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export analysis history in CSV or JSON format."""
    from fastapi.responses import Response
    
    # Get all URLs submitted by the user
    query = db.query(URL).filter(URL.submitted_by == current_user.id)
    
    if start_date:
        query = query.filter(URL.created_at >= start_date)
    if end_date:
        query = query.filter(URL.created_at <= end_date)
    
    urls = query.order_by(URL.created_at.desc()).all()
    url_ids = [url.id for url in urls]
    
    if not url_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No analyses found to export"
        )
    
    # Get latest analysis for each URL
    analyses_query = db.query(Analysis).filter(Analysis.url_id.in_(url_ids))
    if is_phishing is not None:
        analyses_query = analyses_query.filter(Analysis.is_phishing == is_phishing)
    
    analyses = analyses_query.all()
    
    # Group by URL
    url_analyses = {}
    for analysis in analyses:
        url_id = str(analysis.url_id)
        if url_id not in url_analyses or analysis.created_at > url_analyses[url_id].created_at:
            url_analyses[url_id] = analysis
    
    # Build export data
    export_data = []
    for url in urls:
        url_id_str = str(url.id)
        if url_id_str in url_analyses:
            analysis = url_analyses[url_id_str]
            export_data.append({
                "url": url.url,
                "domain": url.domain.domain if url.domain else None,
                "risk_score": float(analysis.risk_score),
                "confidence": float(analysis.confidence) if analysis.confidence else None,
                "is_phishing": analysis.is_phishing,
                "evasion_score": float(analysis.evasion_score) if analysis.evasion_score else None,
                "analysis_type": analysis.analysis_type,
                "created_at": analysis.created_at.isoformat(),
            })
    
    if format == "csv":
        output = StringIO()
        if export_data:
            writer = csv.DictWriter(output, fieldnames=export_data[0].keys())
            writer.writeheader()
            writer.writerows(export_data)
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=analyses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"}
        )
    else:  # JSON
        return Response(
            content=json.dumps(export_data, indent=2, default=str),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=analyses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"}
        )


@router.get("/{url_id}", response_model=URLAnalysis)
async def get_url_analysis(
    url_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    """Get analysis results for a specific URL."""
    url_record = db.query(URL).filter(URL.id == url_id).first()
    
    if not url_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="URL not found",
        )
    
    # Get all analyses
    analyses = db.query(Analysis).filter(Analysis.url_id == url_id).all()
    
    if not analyses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No analysis found for this URL",
        )
    
    # Use the latest analysis for risk score
    latest_analysis = max(analyses, key=lambda a: a.created_at)
    
    # Extract explanation from prediction_metadata if available
    explanation = None
    if latest_analysis.prediction_metadata:
        if isinstance(latest_analysis.prediction_metadata, dict):
            explanation_str = latest_analysis.prediction_metadata.get("explanation", "")
            key_factors = latest_analysis.prediction_metadata.get("key_factors", [])
            if explanation_str or key_factors:
                explanation = {
                    "explanation": explanation_str,
                    "key_factors": key_factors
                }
    
    # Try to get explanation from shap_values if available
    if not explanation and latest_analysis.shap_values:
        if isinstance(latest_analysis.shap_values, dict):
            explanation = latest_analysis.shap_values
    
    return URLAnalysis(
        url_id=url_record.id,
        url=url_record.url,
        domain=url_record.domain.domain if url_record.domain else None,
        risk_score=latest_analysis.risk_score,
        confidence=latest_analysis.confidence,
        is_phishing=latest_analysis.is_phishing,
        evasion_score=latest_analysis.evasion_score,
        explanation=explanation,
        analyses=[
            AnalysisResult(
                id=a.id,
                url_id=a.url_id,
                analysis_type=a.analysis_type,
                risk_score=a.risk_score,
                confidence=a.confidence,
                is_phishing=a.is_phishing,
                evasion_score=a.evasion_score,
                status=a.status,
                created_at=a.created_at,
            )
            for a in analyses
        ],
        created_at=url_record.created_at,
    )


@router.get("/history", response_model=List[URLAnalysis])
async def get_analysis_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    is_phishing: Optional[bool] = Query(None),
    min_risk_score: Optional[float] = Query(None, ge=0, le=1),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get analysis history for the current user."""
    # Get all URLs submitted by the user
    query = db.query(URL).filter(URL.submitted_by == current_user.id)
    
    # Apply search filter
    if search:
        query = query.filter(URL.url.ilike(f"%{search}%"))
    
    urls = query.order_by(URL.created_at.desc()).offset(skip).limit(limit).all()
    
    # Get analyses for these URLs
    url_ids = [url.id for url in urls]
    if not url_ids:
        return []
    
    analyses_query = db.query(Analysis).filter(Analysis.url_id.in_(url_ids))
    
    # Apply filters
    if is_phishing is not None:
        analyses_query = analyses_query.filter(Analysis.is_phishing == is_phishing)
    if min_risk_score is not None:
        analyses_query = analyses_query.filter(Analysis.risk_score >= min_risk_score)
    
    analyses = analyses_query.order_by(Analysis.created_at.desc()).all()
    
    # Group analyses by URL and get latest for each
    url_analyses = {}
    for analysis in analyses:
        url_id = str(analysis.url_id)
        if url_id not in url_analyses:
            url_analyses[url_id] = analysis
        elif analysis.created_at > url_analyses[url_id].created_at:
            url_analyses[url_id] = analysis
    
    # Build response
    results = []
    for url in urls:
        url_id_str = str(url.id)
        if url_id_str in url_analyses:
            analysis = url_analyses[url_id_str]
            # Get all analyses for this URL
            all_analyses = db.query(Analysis).filter(Analysis.url_id == url.id).all()
            
            explanation = None
            if analysis.prediction_metadata:
                if isinstance(analysis.prediction_metadata, dict):
                    explanation_str = analysis.prediction_metadata.get("explanation", "")
                    key_factors = analysis.prediction_metadata.get("key_factors", [])
                    if explanation_str or key_factors:
                        explanation = {
                            "explanation": explanation_str,
                            "key_factors": key_factors
                        }
            
            if not explanation and analysis.shap_values:
                if isinstance(analysis.shap_values, dict):
                    explanation = analysis.shap_values
            
            results.append(URLAnalysis(
                url_id=url.id,
                url=url.url,
                domain=url.domain.domain if url.domain else None,
                risk_score=analysis.risk_score,
                confidence=analysis.confidence,
                is_phishing=analysis.is_phishing,
                evasion_score=analysis.evasion_score,
                explanation=explanation,
                analyses=[
                    AnalysisResult(
                        id=a.id,
                        url_id=a.url_id,
                        analysis_type=a.analysis_type,
                        risk_score=a.risk_score,
                        confidence=a.confidence,
                        is_phishing=a.is_phishing,
                        evasion_score=a.evasion_score,
                        status=a.status,
                        created_at=a.created_at,
                    )
                    for a in all_analyses
                ],
                created_at=url.created_at,
            ))
    
    return results


@router.get("/export")
async def export_analyses(
    format: str = Query("csv", regex="^(csv|json)$"),
    is_phishing: Optional[bool] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export analysis history in CSV or JSON format."""
    from fastapi.responses import Response
    
    # Get all URLs submitted by the user
    query = db.query(URL).filter(URL.submitted_by == current_user.id)
    
    if start_date:
        query = query.filter(URL.created_at >= start_date)
    if end_date:
        query = query.filter(URL.created_at <= end_date)
    
    urls = query.order_by(URL.created_at.desc()).all()
    url_ids = [url.id for url in urls]
    
    if not url_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No analyses found to export"
        )
    
    # Get latest analysis for each URL
    analyses_query = db.query(Analysis).filter(Analysis.url_id.in_(url_ids))
    if is_phishing is not None:
        analyses_query = analyses_query.filter(Analysis.is_phishing == is_phishing)
    
    analyses = analyses_query.all()
    
    # Group by URL
    url_analyses = {}
    for analysis in analyses:
        url_id = str(analysis.url_id)
        if url_id not in url_analyses or analysis.created_at > url_analyses[url_id].created_at:
            url_analyses[url_id] = analysis
    
    # Build export data
    export_data = []
    for url in urls:
        url_id_str = str(url.id)
        if url_id_str in url_analyses:
            analysis = url_analyses[url_id_str]
            export_data.append({
                "url": url.url,
                "domain": url.domain.domain if url.domain else None,
                "risk_score": float(analysis.risk_score),
                "confidence": float(analysis.confidence) if analysis.confidence else None,
                "is_phishing": analysis.is_phishing,
                "evasion_score": float(analysis.evasion_score) if analysis.evasion_score else None,
                "analysis_type": analysis.analysis_type,
                "created_at": analysis.created_at.isoformat(),
            })
    
    if format == "csv":
        output = StringIO()
        if export_data:
            writer = csv.DictWriter(output, fieldnames=export_data[0].keys())
            writer.writeheader()
            writer.writerows(export_data)
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=analyses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"}
        )
    else:  # JSON
        return Response(
            content=json.dumps(export_data, indent=2, default=str),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=analyses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"}
        )


"""Analytics endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import Dict, Any
from datetime import datetime, timedelta

from backend.app.db.session import get_db
from backend.app.core.dependencies import get_current_user
from backend.app.models.user import User
from backend.app.models.url import URL
from backend.app.models.analysis import Analysis

router = APIRouter()


@router.get("/stats")
async def get_statistics(
    days: int = 30,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get statistics for the current user's analyses."""
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Get user's URLs
    user_urls = db.query(URL).filter(
        URL.submitted_by == current_user.id,
        URL.created_at >= start_date
    ).all()
    
    url_ids = [url.id for url in user_urls]
    
    if not url_ids:
        return {
            "total_analyses": 0,
            "phishing_count": 0,
            "legitimate_count": 0,
            "phishing_rate": 0.0,
            "average_risk_score": 0.0,
            "high_risk_count": 0,
            "medium_risk_count": 0,
            "low_risk_count": 0,
            "analyses_by_day": [],
            "top_domains": [],
        }
    
    # Get analyses
    analyses = db.query(Analysis).filter(Analysis.url_id.in_(url_ids)).all()
    
    # Get latest analysis for each URL
    url_analyses = {}
    for analysis in analyses:
        url_id = str(analysis.url_id)
        if url_id not in url_analyses or analysis.created_at > url_analyses[url_id].created_at:
            url_analyses[url_id] = analysis
    
    latest_analyses = list(url_analyses.values())
    
    # Calculate statistics
    total_analyses = len(latest_analyses)
    phishing_count = sum(1 for a in latest_analyses if a.is_phishing)
    legitimate_count = total_analyses - phishing_count
    phishing_rate = (phishing_count / total_analyses * 100) if total_analyses > 0 else 0.0
    
    risk_scores = [float(a.risk_score) for a in latest_analyses]
    average_risk_score = sum(risk_scores) / len(risk_scores) if risk_scores else 0.0
    
    high_risk_count = sum(1 for score in risk_scores if score >= 0.7)
    medium_risk_count = sum(1 for score in risk_scores if 0.4 <= score < 0.7)
    low_risk_count = sum(1 for score in risk_scores if score < 0.4)
    
    # Analyses by day
    analyses_by_day = {}
    for analysis in latest_analyses:
        day = analysis.created_at.date().isoformat()
        analyses_by_day[day] = analyses_by_day.get(day, 0) + 1
    
    analyses_by_day_list = [
        {"date": date, "count": count}
        for date, count in sorted(analyses_by_day.items())
    ]
    
    # Top domains
    domain_counts = {}
    for url in user_urls:
        if url.domain:
            domain = url.domain.domain
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
    
    top_domains = [
        {"domain": domain, "count": count}
        for domain, count in sorted(domain_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    ]
    
    return {
        "total_analyses": total_analyses,
        "phishing_count": phishing_count,
        "legitimate_count": legitimate_count,
        "phishing_rate": round(phishing_rate, 2),
        "average_risk_score": round(average_risk_score, 4),
        "high_risk_count": high_risk_count,
        "medium_risk_count": medium_risk_count,
        "low_risk_count": low_risk_count,
        "analyses_by_day": analyses_by_day_list,
        "top_domains": top_domains,
        "period_days": days,
    }


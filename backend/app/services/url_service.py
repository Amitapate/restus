"""URL analysis service."""
import hashlib
from urllib.parse import urlparse
from typing import Optional
from sqlalchemy.orm import Session
from decimal import Decimal

from backend.app.models.url import URL
from backend.app.models.domain import Domain
from backend.app.models.analysis import Analysis
from backend.app.models.model_version import ModelVersion


class URLService:
    """Service for URL analysis operations."""

    @staticmethod
    def hash_url(url: str) -> str:
        """Generate SHA-256 hash of URL."""
        return hashlib.sha256(url.encode()).hexdigest()

    @staticmethod
    def extract_domain(url: str) -> str:
        """Extract domain from URL."""
        parsed = urlparse(str(url))
        return parsed.netloc.lower()

    @staticmethod
    def get_or_create_domain(db: Session, domain_name: str) -> Domain:
        """Get or create a domain record."""
        domain = db.query(Domain).filter(Domain.domain == domain_name).first()
        if not domain:
            # Extract TLD (simplified - can be improved)
            parts = domain_name.split(".")
            tld = parts[-1] if len(parts) > 1 else None
            
            domain = Domain(
                domain=domain_name,
                tld=tld,
            )
            db.add(domain)
            db.commit()
            db.refresh(domain)
        return domain

    @staticmethod
    def get_or_create_url(
        db: Session,
        url_string: str,
        submitted_by: Optional[str] = None,
        submission_method: str = "api",
    ) -> URL:
        """Get or create a URL record."""
        url_hash = URLService.hash_url(url_string)
        url_record = db.query(URL).filter(URL.url_hash == url_hash).first()
        
        if url_record:
            # Update last_seen_at and increment access_count
            from datetime import datetime
            url_record.last_seen_at = datetime.utcnow()
            url_record.access_count += 1
            db.commit()
            db.refresh(url_record)
            return url_record
        
        # Parse URL
        parsed = urlparse(str(url_string))
        domain_name = URLService.extract_domain(url_string)
        domain = URLService.get_or_create_domain(db, domain_name)
        
        # Extract query params (simplified)
        query_params = {}
        if parsed.query:
            # Simple parsing - can be improved
            for param in parsed.query.split("&"):
                if "=" in param:
                    key, value = param.split("=", 1)
                    query_params[key] = value
        
        # Create new URL record
        from datetime import datetime
        url_record = URL(
            url=url_string,
            url_hash=url_hash,
            domain_id=domain.id,
            scheme=parsed.scheme,
            path=parsed.path,
            query_params=query_params if query_params else None,
            fragment=parsed.fragment if parsed.fragment else None,
            submission_method=submission_method,
            submitted_by=submitted_by,
            first_seen_at=datetime.utcnow(),
            last_seen_at=datetime.utcnow(),
            access_count=1,
        )
        
        db.add(url_record)
        db.commit()
        db.refresh(url_record)
        
        return url_record

    @staticmethod
    def create_analysis(
        db: Session,
        url_id: str,
        analysis_type: str,
        risk_score: Decimal,
        is_phishing: bool,
        model_version_id: Optional[str] = None,
        confidence: Optional[Decimal] = None,
        evasion_score: Optional[Decimal] = None,
        prediction_metadata: Optional[dict] = None,
        shap_values: Optional[dict] = None,
        processing_time_ms: Optional[int] = None,
    ) -> Analysis:
        """Create an analysis record."""
        analysis = Analysis(
            url_id=url_id,
            model_version_id=model_version_id,
            analysis_type=analysis_type,
            risk_score=risk_score,
            confidence=confidence,
            is_phishing=is_phishing,
            evasion_score=evasion_score,
            prediction_metadata=prediction_metadata,
            shap_values=shap_values,
            processing_time_ms=processing_time_ms,
            status="completed",
        )
        
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        
        return analysis


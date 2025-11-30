"""Advanced URL analysis utilities."""
from typing import Dict, Any, Optional
from urllib.parse import urlparse, parse_qs
import re
from decimal import Decimal


class AdvancedURLAnalyzer:
    """Advanced URL analysis features."""

    @staticmethod
    def analyze_domain(domain: str) -> Dict[str, Any]:
        """
        Perform deep domain analysis.
        
        Args:
            domain: Domain name to analyze
            
        Returns:
            Analysis results
        """
        domain_lower = domain.lower()
        
        # Typosquatting detection (simplified)
        popular_domains = [
            "google", "facebook", "amazon", "microsoft", "apple",
            "paypal", "bank", "walmart", "ebay", "netflix"
        ]
        
        typosquatting_score = Decimal("0.0")
        suspicious_parts = []
        
        for popular in popular_domains:
            if popular in domain_lower:
                # Check for common typosquatting patterns
                if domain_lower != popular and len(domain_lower) <= len(popular) + 3:
                    typosquatting_score = Decimal("0.7")
                    suspicious_parts.append(f"similar_to_{popular}")
        
        # Subdomain analysis
        parts = domain_lower.split(".")
        num_subdomains = len(parts) - 2  # Subtract domain and TLD
        suspicious_subdomains = num_subdomains > 3
        
        # Domain age heuristic (would need whois data)
        # For now, check for new domain patterns
        suspicious_tlds = ["tk", "ml", "ga", "cf"]  # Free TLDs often used for phishing
        
        tld = parts[-1] if len(parts) > 1 else ""
        has_suspicious_tld = tld in suspicious_tlds
        
        # Domain length
        domain_length = len(domain)
        suspicious_length = domain_length > 50  # Very long domains
        
        return {
            "domain": domain,
            "typosquatting_score": float(typosquatting_score),
            "suspicious_parts": suspicious_parts,
            "num_subdomains": num_subdomains,
            "suspicious_subdomains": suspicious_subdomains,
            "tld": tld,
            "has_suspicious_tld": has_suspicious_tld,
            "domain_length": domain_length,
            "suspicious_length": suspicious_length,
            "overall_risk": float(
                min(
                    typosquatting_score +
                    Decimal("0.2") if suspicious_subdomains else Decimal("0.0") +
                    Decimal("0.1") if has_suspicious_tld else Decimal("0.0") +
                    Decimal("0.1") if suspicious_length else Decimal("0.0"),
                    Decimal("1.0")
                )
            ),
        }

    @staticmethod
    def analyze_query_params(query_string: str) -> Dict[str, Any]:
        """
        Analyze URL query parameters for suspicious patterns.
        
        Args:
            query_string: URL query string
            
        Returns:
            Analysis results
        """
        if not query_string:
            return {
                "num_params": 0,
                "suspicious_params": [],
                "risk_score": float(Decimal("0.0")),
            }
        
        params = parse_qs(query_string)
        num_params = len(params)
        
        # Suspicious parameter names
        suspicious_param_names = [
            "token", "key", "auth", "session", "id", "email",
            "password", "login", "verify", "confirm"
        ]
        
        suspicious_params = []
        for param_name in params.keys():
            if any(suspicious in param_name.lower() for suspicious in suspicious_param_names):
                suspicious_params.append(param_name)
        
        # Risk based on suspicious params
        risk_score = Decimal("0.0")
        if len(suspicious_params) > 0:
            risk_score = min(
                Decimal(str(len(suspicious_params) * 0.15)),
                Decimal("0.6")
            )
        
        # Many parameters can be suspicious
        if num_params > 5:
            risk_score = max(risk_score, Decimal("0.2"))
        
        return {
            "num_params": num_params,
            "suspicious_params": suspicious_params,
            "risk_score": float(risk_score),
        }

    @staticmethod
    def analyze_path(path: str) -> Dict[str, Any]:
        """
        Analyze URL path for suspicious patterns.
        
        Args:
            path: URL path
            
        Returns:
            Analysis results
        """
        if not path:
            return {
                "num_segments": 0,
                "has_suspicious_segments": False,
                "risk_score": float(Decimal("0.0")),
            }
        
        segments = [s for s in path.split("/") if s]
        
        # Suspicious path patterns
        suspicious_patterns = [
            r"login", r"verify", r"account", r"secure", r"update",
            r"confirm", r"validate", r"payment", r"billing"
        ]
        
        has_suspicious = False
        for segment in segments:
            for pattern in suspicious_patterns:
                if re.search(pattern, segment, re.IGNORECASE):
                    has_suspicious = True
                    break
        
        # Deep nesting is suspicious
        deep_nesting = len(segments) > 4
        
        risk_score = Decimal("0.0")
        if has_suspicious:
            risk_score = Decimal("0.2")
        if deep_nesting:
            risk_score = max(risk_score, Decimal("0.15"))
        
        return {
            "num_segments": len(segments),
            "segments": segments,
            "has_suspicious_segments": has_suspicious,
            "deep_nesting": deep_nesting,
            "risk_score": float(risk_score),
        }

    @staticmethod
    def comprehensive_analysis(url: str) -> Dict[str, Any]:
        """
        Perform comprehensive URL analysis.
        
        Args:
            url: Complete URL to analyze
            
        Returns:
            Comprehensive analysis results
        """
        parsed = urlparse(url)
        
        domain_analysis = AdvancedURLAnalyzer.analyze_domain(parsed.netloc)
        query_analysis = AdvancedURLAnalyzer.analyze_query_params(parsed.query)
        path_analysis = AdvancedURLAnalyzer.analyze_path(parsed.path)
        
        # Combine risk scores
        combined_risk = (
            Decimal(str(domain_analysis["overall_risk"])) * Decimal("0.5") +
            Decimal(str(query_analysis["risk_score"])) * Decimal("0.3") +
            Decimal(str(path_analysis["risk_score"])) * Decimal("0.2")
        )
        
        return {
            "domain": domain_analysis,
            "query": query_analysis,
            "path": path_analysis,
            "combined_risk_score": float(min(combined_risk, Decimal("1.0"))),
            "url_structure": {
                "scheme": parsed.scheme,
                "netloc": parsed.netloc,
                "path": parsed.path,
                "query": parsed.query,
                "fragment": parsed.fragment,
            },
        }


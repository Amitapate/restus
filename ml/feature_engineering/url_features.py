"""URL-based feature extraction."""
from typing import Dict, Any
from urllib.parse import urlparse
import re
from decimal import Decimal


class URLFeatureExtractor:
    """Extract features from URLs."""

    @staticmethod
    def extract_url_features(url: str) -> Dict[str, Any]:
        """
        Extract comprehensive URL features.
        
        Returns:
            dict of feature names and values
        """
        parsed = urlparse(url)
        
        features = {
            # Basic URL structure
            "url_length": len(url),
            "domain_length": len(parsed.netloc),
            "path_length": len(parsed.path),
            "query_length": len(parsed.query),
            "num_subdomains": len(parsed.netloc.split(".")) - 2 if "." in parsed.netloc else 0,
            
            # Character analysis
            "num_digits": sum(1 for c in url if c.isdigit()),
            "num_letters": sum(1 for c in url if c.isalpha()),
            "num_special_chars": sum(1 for c in url if not c.isalnum() and c not in [":", "/", "?", "&", "=", ".", "-"]),
            "has_https": 1 if parsed.scheme == "https" else 0,
            "has_http": 1 if parsed.scheme == "http" else 0,
            
            # URL entropy (Shannon entropy)
            "entropy": URLFeatureExtractor._calculate_entropy(url),
            
            # Suspicious patterns
            "has_ip_address": 1 if URLFeatureExtractor._has_ip_address(parsed.netloc) else 0,
            "has_shortened_domain": 1 if URLFeatureExtractor._is_shortened_domain(parsed.netloc) else 0,
            "num_path_segments": len([s for s in parsed.path.split("/") if s]) if parsed.path else 0,
            "num_query_params": len(parsed.query.split("&")) if parsed.query else 0,
            
            # TLD analysis
            "tld": parsed.netloc.split(".")[-1] if "." in parsed.netloc else "",
            "tld_length": len(parsed.netloc.split(".")[-1]) if "." in parsed.netloc else 0,
            
            # Suspicious keywords
            "suspicious_keywords": URLFeatureExtractor._count_suspicious_keywords(url),
        }
        
        return features

    @staticmethod
    def _calculate_entropy(text: str) -> float:
        """Calculate Shannon entropy of a string."""
        if not text:
            return 0.0
        
        import math
        from collections import Counter
        
        char_counts = Counter(text.lower())
        text_length = len(text)
        entropy = 0.0
        
        for count in char_counts.values():
            probability = count / text_length
            if probability > 0:
                entropy -= probability * math.log2(probability)
        
        return float(entropy)

    @staticmethod
    def _has_ip_address(host: str) -> bool:
        """Check if host is an IP address."""
        ip_pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
        return bool(re.match(ip_pattern, host))

    @staticmethod
    def _is_shortened_domain(host: str) -> bool:
        """Check if domain is a known URL shortener."""
        shorteners = [
            "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly",
            "is.gd", "buff.ly", "rebrand.ly", "cutt.ly", "short.link"
        ]
        return any(shortener in host.lower() for shortener in shorteners)

    @staticmethod
    def _count_suspicious_keywords(url: str) -> int:
        """Count suspicious keywords in URL."""
        suspicious = [
            "login", "verify", "update", "account", "security",
            "suspended", "locked", "expired", "confirm", "validate",
            "payment", "billing", "paypal", "bank", "credit"
        ]
        url_lower = url.lower()
        return sum(1 for keyword in suspicious if keyword in url_lower)


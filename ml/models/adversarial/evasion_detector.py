"""Adversarial evasion detection for phishing URLs."""
from typing import Dict, Any, List
from decimal import Decimal
import unicodedata
import re
from urllib.parse import quote, unquote


class EvasionDetector:
    """Detects evasion techniques in URLs and text."""

    # Homoglyph mappings (characters that look similar)
    HOMOGLYPH_CHARS = {
        # Latin vs Cyrillic
        'a': ['а', 'α'],  # Latin 'a' vs Cyrillic 'а' vs Greek 'α'
        'e': ['е'],  # Latin 'e' vs Cyrillic 'е'
        'o': ['о'],  # Latin 'o' vs Cyrillic 'о'
        'p': ['р'],  # Latin 'p' vs Cyrillic 'р'
        'c': ['с'],  # Latin 'c' vs Cyrillic 'с'
        'x': ['х'],  # Latin 'x' vs Cyrillic 'х'
        'y': ['у'],  # Latin 'y' vs Cyrillic 'у'
    }

    # Invisible/zero-width characters
    INVISIBLE_CHARS = [
        '\u200B',  # Zero width space
        '\u200C',  # Zero width non-joiner
        '\u200D',  # Zero width joiner
        '\uFEFF',  # Zero width no-break space
        '\u2060',  # Word joiner
    ]

    def detect_homoglyphs(self, text: str) -> Dict[str, Any]:
        """
        Detect homoglyph characters in text.
        
        Returns:
            dict with homoglyph_count, homoglyph_positions, risk_score
        """
        homoglyph_count = 0
        homoglyph_positions = []
        
        for i, char in enumerate(text):
            for latin_char, similar_chars in self.HOMOGLYPH_CHARS.items():
                if char in similar_chars:
                    homoglyph_count += 1
                    homoglyph_positions.append({
                        "position": i,
                        "char": char,
                        "looks_like": latin_char,
                    })
        
        # Risk score based on homoglyph density
        if len(text) == 0:
            risk_score = Decimal("0.0")
        else:
            density = homoglyph_count / len(text)
            risk_score = min(Decimal(str(density * 2)), Decimal("1.0"))  # Scale to 0-1
        
        return {
            "homoglyph_count": homoglyph_count,
            "homoglyph_positions": homoglyph_positions,
            "homoglyph_density": float(density) if text else 0.0,
            "risk_score": risk_score,
        }

    def detect_invisible_chars(self, text: str) -> Dict[str, Any]:
        """
        Detect invisible/zero-width characters.
        
        Returns:
            dict with invisible_char_count, positions, risk_score
        """
        invisible_count = 0
        positions = []
        
        for i, char in enumerate(text):
            if char in self.INVISIBLE_CHARS:
                invisible_count += 1
                positions.append({
                    "position": i,
                    "char_code": ord(char),
                    "char_name": unicodedata.name(char, "UNKNOWN"),
                })
        
        # Presence of invisible chars is highly suspicious
        risk_score = Decimal("0.8") if invisible_count > 0 else Decimal("0.0")
        
        return {
            "invisible_char_count": invisible_count,
            "positions": positions,
            "risk_score": risk_score,
        }

    def detect_encoding_manipulation(self, url: str) -> Dict[str, Any]:
        """
        Detect encoding manipulation (double encoding, suspicious encoding).
        
        Returns:
            dict with encoding_issues, risk_score
        """
        issues = []
        risk_score = Decimal("0.0")
        
        try:
            # Check for double encoding
            decoded_once = unquote(url)
            decoded_twice = unquote(decoded_once)
            
            if decoded_twice != decoded_once:
                issues.append("double_encoding")
                risk_score = Decimal("0.6")
            
            # Check for excessive encoding
            encoded_count = url.count("%")
            if encoded_count > len(url) * 0.3:  # More than 30% encoded
                issues.append("excessive_encoding")
                risk_score = max(risk_score, Decimal("0.5"))
            
            # Check for suspicious encoded patterns
            suspicious_patterns = [
                r'%[0-9a-fA-F]{2}%[0-9a-fA-F]{2}%[0-9a-fA-F]{2}',  # Multiple consecutive encodings
            ]
            
            for pattern in suspicious_patterns:
                if re.search(pattern, url):
                    issues.append("suspicious_encoding_pattern")
                    risk_score = max(risk_score, Decimal("0.4"))
                    break
            
        except Exception:
            issues.append("encoding_error")
            risk_score = Decimal("0.3")
        
        return {
            "encoding_issues": issues,
            "issue_count": len(issues),
            "risk_score": risk_score,
        }

    def calculate_evasion_score(self, url: str, text: str = "") -> Dict[str, Any]:
        """
        Calculate comprehensive evasion score.
        
        Args:
            url: URL to analyze
            text: Optional text content to analyze
            
        Returns:
            dict with overall evasion_score and detailed breakdown
        """
        # Analyze URL
        homoglyph_result = self.detect_homoglyphs(url)
        invisible_result = self.detect_invisible_chars(url)
        encoding_result = self.detect_encoding_manipulation(url)
        
        # Analyze text if provided
        text_homoglyph = self.detect_homoglyphs(text) if text else {"risk_score": Decimal("0.0")}
        text_invisible = self.detect_invisible_chars(text) if text else {"risk_score": Decimal("0.0")}
        
        # Weighted average of all evasion signals
        weights = {
            "url_homoglyph": 0.3,
            "url_invisible": 0.4,  # Highest weight - most suspicious
            "url_encoding": 0.2,
            "text_homoglyph": 0.05,
            "text_invisible": 0.05,
        }
        
        evasion_score = (
            homoglyph_result["risk_score"] * Decimal(str(weights["url_homoglyph"])) +
            invisible_result["risk_score"] * Decimal(str(weights["url_invisible"])) +
            encoding_result["risk_score"] * Decimal(str(weights["url_encoding"])) +
            text_homoglyph["risk_score"] * Decimal(str(weights["text_homoglyph"])) +
            text_invisible["risk_score"] * Decimal(str(weights["text_invisible"]))
        )
        
        # Cap at 1.0
        evasion_score = min(evasion_score, Decimal("1.0"))
        
        return {
            "evasion_score": evasion_score,
            "breakdown": {
                "homoglyphs": homoglyph_result,
                "invisible_chars": invisible_result,
                "encoding_manipulation": encoding_result,
                "text_homoglyphs": text_homoglyph if text else None,
                "text_invisible": text_invisible if text else None,
            },
        }


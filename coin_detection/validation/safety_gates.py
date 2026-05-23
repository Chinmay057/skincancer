"""
Safety Gates - Validates all conditions before allowing measurement
"""

from config import VALIDATION


class SafetyGates:
    def __init__(self):
        self.min_coin_coverage = VALIDATION["min_coin_coverage"]
        self.blur_threshold = VALIDATION["blur_threshold"]
    
    def check_all_gates(self, coin_detection, quality_report, is_overlap):
        """
        Check all safety gates before allowing measurement
        
        Args:
            coin_detection: Coin detection result dict
            quality_report: Quality checker report dict
            is_overlap: Boolean indicating if lesion box overlaps coin circle
        
        Returns:
            dict: Gate check results
                {
                    "passed": bool,
                    "failures": list of failure messages,
                    "warnings": list of warning messages
                }
        """
        failures = []
        warnings = []
        
        # Gate 1: Coin must be detected
        if not coin_detection.get("detected", False):
            failures.append("No coin detected")
        else:
            # Gate 2: Coin coverage must be sufficient
            coverage = coin_detection.get("coverage", 0)
            if coverage < self.min_coin_coverage:
                failures.append(f"Coin coverage too low ({coverage*100:.0f}%)")
            elif coverage < 0.95:
                warnings.append("Coin slightly outside circle")
        
        # Gate 3: No overlap between coin and lesion box
        if is_overlap:
            failures.append("Lesion box overlaps with coin circle")
        
        
        # Gate 4: Lighting must be acceptable
        if not quality_report.get("lighting_good", True):
            failures.append(quality_report.get("lighting_status", "Poor lighting"))
        
        # Gate 5: Check for extreme exposure
        hist = quality_report.get("histogram", {})
        if hist.get("is_underexposed", False):
            warnings.append("Image underexposed")
        if hist.get("is_overexposed", False):
            warnings.append("Image overexposed")
        
        # Combine with existing warnings from coin detection and quality report
        warnings.extend(coin_detection.get("warnings", []))
        warnings.extend(quality_report.get("warnings", []))
        
        # Remove duplicates
        warnings = list(set(warnings))
        
        return {
            "passed": len(failures) == 0,
            "failures": failures,
            "warnings": warnings
        }
    
    def get_status_message(self, gate_results):
        """
        Get human-readable status message
        
        Args:
            gate_results: Results from check_all_gates
        
        Returns:
            str: Status message
        """
        if gate_results["passed"]:
            if gate_results["warnings"]:
                return "Ready (with warnings)"
            else:
                return "Ready to measure"
        else:
            return "Not ready - " + gate_results["failures"][0]
    
    def can_capture(self, gate_results):
        """
        Check if capture is allowed
        
        Args:
            gate_results: Results from check_all_gates
        
        Returns:
            bool: True if capture is allowed
        """
        return gate_results["passed"]

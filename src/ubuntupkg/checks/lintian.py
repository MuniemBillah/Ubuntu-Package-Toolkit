"""Lintian integration for package quality checks."""

import subprocess
import json
from pathlib import Path
from typing import Dict, List, Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class SeverityLevel(Enum):
    """Lintian severity levels."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    PEDANTIC = "pedantic"


class LintianCheck:
    """Represents a single lintian check result."""

    def __init__(
        self,
        tag: str,
        severity: SeverityLevel,
        message: str,
        file: Optional[str] = None,
        line: Optional[int] = None
    ):
        self.tag = tag
        self.severity = severity
        self.message = message
        self.file = file
        self.line = line

    def __str__(self) -> str:
        location = f" at {self.file}" if self.file else ""
        if self.line:
            location += f":{self.line}"
        return f"[{self.severity.value.upper()}] {self.tag}: {self.message}{location}"


class LintianRunner:
    """Run Lintian checks on Debian packages."""

    def __init__(self):
        """Initialize Lintian runner."""
        self.check_lintian_available()

    def check_lintian_available(self) -> bool:
        """Check if lintian is installed."""
        try:
            subprocess.run(
                ["lintian", "--version"],
                capture_output=True,
                check=True
            )
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.warning("Lintian not installed. Install with: apt-get install lintian")
            return False

    def check_package(
        self,
        package_path: Path,
        pedantic: bool = False,
        fail_on_warnings: bool = False
    ) -> Dict[str, any]:
        """Run lintian checks on a package.
        
        Args:
            package_path: Path to .deb or .dsc file
            pedantic: Enable pedantic checks
            fail_on_warnings: Treat warnings as errors
            
        Returns:
            Dictionary with check results
        """
        if not package_path.exists():
            return {
                "success": False,
                "error": f"Package not found: {package_path}"
            }

        cmd = ["lintian"]
        
        if pedantic:
            cmd.append("--pedantic")
        
        # Use EWI tags (Error, Warning, Info)
        cmd.extend(["--tag-display-limit", "0"])
        
        cmd.append(str(package_path))

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )
            
            checks = self._parse_lintian_output(result.stdout)
            
            # Count by severity
            counts = {
                "error": 0,
                "warning": 0,
                "info": 0,
                "pedantic": 0
            }
            
            for check in checks:
                counts[check.severity.value] += 1
            
            # Determine overall success
            has_errors = counts["error"] > 0
            has_warnings = counts["warning"] > 0
            
            success = not has_errors
            if fail_on_warnings:
                success = success and not has_warnings
            
            return {
                "success": success,
                "checks": checks,
                "counts": counts,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Lintian failed: {e.stderr}")
            return {
                "success": False,
                "error": e.stderr
            }

    def _parse_lintian_output(self, output: str) -> List[LintianCheck]:
        """Parse lintian output into structured checks.
        
        Args:
            output: Lintian output text
            
        Returns:
            List of LintianCheck objects
        """
        checks = []
        
        for line in output.split("\n"):
            line = line.strip()
            if not line:
                continue
            
            # Parse lintian output format
            # Example: E: package-name: tag-name details
            parts = line.split(":", 3)
            
            if len(parts) < 3:
                continue
            
            severity_char = parts[0].strip()
            tag = parts[2].strip() if len(parts) > 2 else ""
            message = parts[3].strip() if len(parts) > 3 else ""
            
            # Map severity character to level
            severity_map = {
                "E": SeverityLevel.ERROR,
                "W": SeverityLevel.WARNING,
                "I": SeverityLevel.INFO,
                "P": SeverityLevel.PEDANTIC
            }
            
            severity = severity_map.get(severity_char, SeverityLevel.INFO)
            
            check = LintianCheck(
                tag=tag,
                severity=severity,
                message=message
            )
            
            checks.append(check)
        
        return checks

    def check_source_directory(self, source_dir: Path) -> Dict[str, any]:
        """Run lintian on a source directory.
        
        Args:
            source_dir: Path to source directory with debian/
            
        Returns:
            Dictionary with check results
        """
        debian_dir = source_dir / "debian"
        
        if not debian_dir.exists():
            return {
                "success": False,
                "error": "No debian/ directory found"
            }

        # Check for common issues
        issues = []
        
        # Check required files
        required_files = ["control", "changelog", "rules", "copyright"]
        for req_file in required_files:
            if not (debian_dir / req_file).exists():
                issues.append(f"Missing required file: debian/{req_file}")
        
        # Check debian/rules is executable
        rules_file = debian_dir / "rules"
        if rules_file.exists() and not rules_file.stat().st_mode & 0o111:
            issues.append("debian/rules is not executable")
        
        return {
            "success": len(issues) == 0,
            "issues": issues
        }

    def get_tag_info(self, tag: str) -> Optional[str]:
        """Get detailed information about a lintian tag.
        
        Args:
            tag: Lintian tag name
            
        Returns:
            Tag description or None
        """
        try:
            result = subprocess.run(
                ["lintian-explain-tags", tag],
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout
        except (subprocess.CalledProcessError, FileNotFoundError):
            return None

    def format_results(self, results: Dict[str, any]) -> str:
        """Format check results as a readable string.
        
        Args:
            results: Results dictionary from check_package
            
        Returns:
            Formatted string
        """
        if not results.get("success"):
            return f"Checks failed: {results.get('error', 'Unknown error')}"
        
        lines = []
        counts = results.get("counts", {})
        
        lines.append("Lintian Check Results:")
        lines.append(f"  Errors:   {counts.get('error', 0)}")
        lines.append(f"  Warnings: {counts.get('warning', 0)}")
        lines.append(f"  Info:     {counts.get('info', 0)}")
        lines.append("")
        
        checks = results.get("checks", [])
        if checks:
            lines.append("Issues found:")
            for check in checks[:20]:  # Limit to first 20
                lines.append(f"  {check}")
        else:
            lines.append("No issues found!")
        
        return "\n".join(lines)

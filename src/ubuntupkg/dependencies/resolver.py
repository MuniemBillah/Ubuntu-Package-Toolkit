"""Dependency resolution for Debian packages."""

import subprocess
import re
from typing import List, Dict, Set, Optional
import logging

logger = logging.getLogger(__name__)


class DependencyResolver:
    """Resolve and manage package dependencies."""

    def __init__(self):
        """Initialize dependency resolver."""
        self.cache = {}

    def parse_dependencies(self, dep_string: str) -> List[str]:
        """Parse dependency string into list of packages.
        
        Args:
            dep_string: Debian dependency string (e.g., "pkg1, pkg2 (>= 1.0)")
            
        Returns:
            List of package names
        """
        if not dep_string:
            return []
        
        # Split by comma
        deps = dep_string.split(",")
        packages = []
        
        for dep in deps:
            dep = dep.strip()
            
            # Remove version constraints and alternatives
            dep = re.sub(r'\([^)]*\)', '', dep)  # Remove (>= version)
            dep = dep.split("|")[0].strip()  # Take first alternative
            
            if dep:
                packages.append(dep)
        
        return packages

    def get_package_dependencies(self, package: str) -> Dict[str, List[str]]:
        """Get dependencies for a package using apt-cache.
        
        Args:
            package: Package name
            
        Returns:
            Dictionary with 'depends', 'recommends', 'suggests' lists
        """
        if package in self.cache:
            return self.cache[package]
        
        try:
            result = subprocess.run(
                ["apt-cache", "depends", package],
                capture_output=True,
                text=True,
                check=True
            )
            
            deps = {
                "depends": [],
                "recommends": [],
                "suggests": []
            }
            
            current_type = None
            
            for line in result.stdout.split("\n"):
                line = line.strip()
                
                if line.startswith("Depends:"):
                    current_type = "depends"
                    pkg = line.split(":", 1)[1].strip()
                    deps["depends"].append(pkg)
                elif line.startswith("Recommends:"):
                    current_type = "recommends"
                    pkg = line.split(":", 1)[1].strip()
                    deps["recommends"].append(pkg)
                elif line.startswith("Suggests:"):
                    current_type = "suggests"
                    pkg = line.split(":", 1)[1].strip()
                    deps["suggests"].append(pkg)
                elif line.startswith("|") and current_type:
                    # Alternative dependency
                    pkg = line.lstrip("|").strip()
                    deps[current_type].append(pkg)
            
            self.cache[package] = deps
            return deps
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to get dependencies for {package}: {e.stderr}")
            return {"depends": [], "recommends": [], "suggests": []}

    def resolve_dependencies(
        self,
        packages: List[str],
        include_recommends: bool = False
    ) -> Set[str]:
        """Recursively resolve all dependencies.
        
        Args:
            packages: List of package names
            include_recommends: Whether to include recommended packages
            
        Returns:
            Set of all required packages including dependencies
        """
        resolved = set()
        to_process = set(packages)
        
        while to_process:
            package = to_process.pop()
            
            if package in resolved:
                continue
            
            resolved.add(package)
            
            deps = self.get_package_dependencies(package)
            
            # Add hard dependencies
            for dep in deps.get("depends", []):
                if dep not in resolved:
                    to_process.add(dep)
            
            # Optionally add recommended packages
            if include_recommends:
                for dep in deps.get("recommends", []):
                    if dep not in resolved:
                        to_process.add(dep)
        
        return resolved

    def check_dependency_availability(self, packages: List[str]) -> Dict[str, bool]:
        """Check if packages are available in repositories.
        
        Args:
            packages: List of package names
            
        Returns:
            Dictionary mapping package names to availability status
        """
        availability = {}
        
        for package in packages:
            try:
                result = subprocess.run(
                    ["apt-cache", "show", package],
                    capture_output=True,
                    text=True,
                    check=True
                )
                availability[package] = True
            except subprocess.CalledProcessError:
                availability[package] = False
        
        return availability

    def get_reverse_dependencies(self, package: str) -> List[str]:
        """Get packages that depend on the given package.
        
        Args:
            package: Package name
            
        Returns:
            List of packages that depend on this package
        """
        try:
            result = subprocess.run(
                ["apt-cache", "rdepends", package],
                capture_output=True,
                text=True,
                check=True
            )
            
            rdeps = []
            for line in result.stdout.split("\n")[2:]:  # Skip header
                line = line.strip()
                if line and not line.startswith("|"):
                    rdeps.append(line)
            
            return rdeps
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to get reverse dependencies for {package}: {e.stderr}")
            return []

    def format_dependency_tree(self, package: str, max_depth: int = 3) -> str:
        """Format dependency tree as a string.
        
        Args:
            package: Root package name
            max_depth: Maximum depth to display
            
        Returns:
            Formatted dependency tree
        """
        lines = []
        
        def _format_tree(pkg: str, depth: int = 0, visited: Set[str] = None):
            if visited is None:
                visited = set()
            
            if depth > max_depth or pkg in visited:
                return
            
            visited.add(pkg)
            indent = "  " * depth
            lines.append(f"{indent}{pkg}")
            
            deps = self.get_package_dependencies(pkg)
            for dep in deps.get("depends", [])[:5]:  # Limit to 5 per level
                _format_tree(dep, depth + 1, visited)
        
        _format_tree(package)
        return "\n".join(lines)

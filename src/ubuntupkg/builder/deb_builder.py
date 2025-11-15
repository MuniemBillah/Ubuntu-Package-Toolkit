"""Debian package builder module."""

import os
import subprocess
import tempfile
import shutil
from pathlib import Path
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class DebBuilder:
    """Build Debian packages from source."""

    def __init__(self, source_dir: Path, output_dir: Optional[Path] = None):
        """Initialize the Debian builder.
        
        Args:
            source_dir: Path to source directory
            output_dir: Path to output directory for built packages
        """
        self.source_dir = Path(source_dir)
        self.output_dir = Path(output_dir) if output_dir else Path.cwd() / "build"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def validate_debian_directory(self) -> bool:
        """Validate that debian/ directory exists and has required files."""
        debian_dir = self.source_dir / "debian"
        if not debian_dir.exists():
            logger.error(f"debian/ directory not found in {self.source_dir}")
            return False

        required_files = ["control", "changelog", "rules"]
        missing_files = []
        
        for file in required_files:
            if not (debian_dir / file).exists():
                missing_files.append(file)
        
        if missing_files:
            logger.error(f"Missing required files in debian/: {', '.join(missing_files)}")
            return False
        
        return True

    def build_binary(self, architecture: str = "amd64", sign: bool = False) -> Dict[str, any]:
        """Build binary .deb package.
        
        Args:
            architecture: Target architecture (amd64, arm64, i386, etc.)
            sign: Whether to sign the package
            
        Returns:
            Dictionary with build results
        """
        if not self.validate_debian_directory():
            raise ValueError("Invalid debian directory structure")

        logger.info(f"Building binary package for {architecture}")
        
        build_cmd = ["dpkg-buildpackage"]
        
        if not sign:
            build_cmd.extend(["-us", "-uc"])  # Unsigned source/changes
        
        build_cmd.extend(["-b", "-a" + architecture])

        try:
            result = subprocess.run(
                build_cmd,
                cwd=self.source_dir,
                capture_output=True,
                text=True,
                check=True
            )
            
            # Find built .deb files
            parent_dir = self.source_dir.parent
            deb_files = list(parent_dir.glob("*.deb"))
            
            # Move to output directory
            moved_files = []
            for deb_file in deb_files:
                dest = self.output_dir / deb_file.name
                shutil.move(str(deb_file), str(dest))
                moved_files.append(dest)
                logger.info(f"Built package: {dest}")
            
            return {
                "success": True,
                "packages": moved_files,
                "architecture": architecture,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Build failed: {e.stderr}")
            return {
                "success": False,
                "error": e.stderr,
                "stdout": e.stdout
            }

    def build_source(self, sign: bool = False) -> Dict[str, any]:
        """Build source package (.dsc, .tar.gz).
        
        Args:
            sign: Whether to sign the package
            
        Returns:
            Dictionary with build results
        """
        if not self.validate_debian_directory():
            raise ValueError("Invalid debian directory structure")

        logger.info("Building source package")
        
        build_cmd = ["dpkg-buildpackage", "-S"]
        
        if not sign:
            build_cmd.extend(["-us", "-uc"])

        try:
            result = subprocess.run(
                build_cmd,
                cwd=self.source_dir,
                capture_output=True,
                text=True,
                check=True
            )
            
            # Find built source files
            parent_dir = self.source_dir.parent
            source_files = list(parent_dir.glob("*.dsc")) + \
                          list(parent_dir.glob("*.tar.*")) + \
                          list(parent_dir.glob("*.debian.tar.*"))
            
            # Move to output directory
            moved_files = []
            for src_file in source_files:
                dest = self.output_dir / src_file.name
                shutil.move(str(src_file), str(dest))
                moved_files.append(dest)
                logger.info(f"Built source file: {dest}")
            
            return {
                "success": True,
                "files": moved_files,
                "stdout": result.stdout,
                "stderr": result.stderr
            }
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Source build failed: {e.stderr}")
            return {
                "success": False,
                "error": e.stderr,
                "stdout": e.stdout
            }

    def clean(self) -> bool:
        """Clean build artifacts."""
        try:
            result = subprocess.run(
                ["debian/rules", "clean"],
                cwd=self.source_dir,
                capture_output=True,
                text=True,
                check=True
            )
            logger.info("Cleaned build artifacts")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Clean failed: {e.stderr}")
            return False

    def get_package_info(self) -> Dict[str, str]:
        """Extract package information from debian/control."""
        control_file = self.source_dir / "debian" / "control"
        
        if not control_file.exists():
            return {}
        
        info = {}
        current_section = None
        
        with open(control_file, "r") as f:
            for line in f:
                line = line.strip()
                
                if not line:
                    continue
                
                if line.startswith("Source:"):
                    info["source"] = line.split(":", 1)[1].strip()
                elif line.startswith("Package:"):
                    info["package"] = line.split(":", 1)[1].strip()
                elif line.startswith("Version:"):
                    info["version"] = line.split(":", 1)[1].strip()
                elif line.startswith("Architecture:"):
                    info["architecture"] = line.split(":", 1)[1].strip()
                elif line.startswith("Maintainer:"):
                    info["maintainer"] = line.split(":", 1)[1].strip()
                elif line.startswith("Description:"):
                    info["description"] = line.split(":", 1)[1].strip()
        
        return info

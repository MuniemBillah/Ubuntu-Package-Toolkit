"""APT repository management."""

import os
import subprocess
import hashlib
from pathlib import Path
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class AptRepository:
    """Manage local APT repositories."""

    def __init__(self, repo_path: Path, name: str = "local"):
        """Initialize APT repository.
        
        Args:
            repo_path: Path to repository root
            name: Repository name
        """
        self.repo_path = Path(repo_path)
        self.name = name
        self.pool_path = self.repo_path / "pool" / name
        self.dists_path = self.repo_path / "dists"
        
        # Create directory structure
        self.pool_path.mkdir(parents=True, exist_ok=True)
        self.dists_path.mkdir(parents=True, exist_ok=True)

    def add_package(self, deb_file: Path, component: str = "main") -> bool:
        """Add a .deb package to the repository.
        
        Args:
            deb_file: Path to .deb file
            component: Repository component (main, contrib, non-free)
            
        Returns:
            True if successful
        """
        if not deb_file.exists() or not deb_file.suffix == ".deb":
            logger.error(f"Invalid .deb file: {deb_file}")
            return False

        # Get package info
        package_info = self._get_package_info(deb_file)
        if not package_info:
            return False

        # Determine destination path
        package_name = package_info.get("Package", "unknown")
        first_letter = package_name[0] if package_name else "u"
        
        dest_dir = self.pool_path / component / first_letter / package_name
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        dest_file = dest_dir / deb_file.name
        
        # Copy package
        try:
            import shutil
            shutil.copy2(deb_file, dest_file)
            logger.info(f"Added package: {dest_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to add package: {e}")
            return False

    def _get_package_info(self, deb_file: Path) -> Optional[Dict[str, str]]:
        """Extract package information from .deb file.
        
        Args:
            deb_file: Path to .deb file
            
        Returns:
            Dictionary with package metadata
        """
        try:
            result = subprocess.run(
                ["dpkg-deb", "-f", str(deb_file)],
                capture_output=True,
                text=True,
                check=True
            )
            
            info = {}
            for line in result.stdout.split("\n"):
                if ":" in line:
                    key, value = line.split(":", 1)
                    info[key.strip()] = value.strip()
            
            return info
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Failed to extract package info: {e.stderr}")
            return None

    def generate_packages_file(
        self,
        distribution: str = "stable",
        component: str = "main",
        architecture: str = "amd64"
    ) -> bool:
        """Generate Packages index file.
        
        Args:
            distribution: Distribution name (stable, unstable, etc.)
            component: Repository component
            architecture: Architecture
            
        Returns:
            True if successful
        """
        # Find all .deb files
        pool_component = self.pool_path / component
        if not pool_component.exists():
            logger.warning(f"No packages found in {pool_component}")
            return False

        deb_files = list(pool_component.rglob("*.deb"))
        
        if not deb_files:
            logger.warning(f"No .deb files found in {pool_component}")
            return False

        # Create dist directory structure
        dist_dir = self.dists_path / distribution / component / f"binary-{architecture}"
        dist_dir.mkdir(parents=True, exist_ok=True)
        
        packages_file = dist_dir / "Packages"
        
        # Generate Packages file
        with open(packages_file, "w") as f:
            for deb_file in deb_files:
                # Get package control info
                result = subprocess.run(
                    ["dpkg-deb", "-f", str(deb_file)],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    f.write(result.stdout)
                    
                    # Add Filename field
                    relative_path = deb_file.relative_to(self.repo_path)
                    f.write(f"Filename: {relative_path}\n")
                    
                    # Add Size field
                    size = deb_file.stat().st_size
                    f.write(f"Size: {size}\n")
                    
                    # Add MD5sum, SHA1, SHA256
                    with open(deb_file, "rb") as deb:
                        content = deb.read()
                        md5 = hashlib.md5(content).hexdigest()
                        sha1 = hashlib.sha1(content).hexdigest()
                        sha256 = hashlib.sha256(content).hexdigest()
                    
                    f.write(f"MD5sum: {md5}\n")
                    f.write(f"SHA1: {sha1}\n")
                    f.write(f"SHA256: {sha256}\n")
                    f.write("\n")

        logger.info(f"Generated Packages file: {packages_file}")
        
        # Compress Packages file
        subprocess.run(["gzip", "-k", "-f", str(packages_file)])
        
        return True

    def generate_release_file(
        self,
        distribution: str = "stable",
        components: List[str] = None,
        architectures: List[str] = None
    ) -> bool:
        """Generate Release file for the repository.
        
        Args:
            distribution: Distribution name
            components: List of components
            architectures: List of architectures
            
        Returns:
            True if successful
        """
        if components is None:
            components = ["main"]
        if architectures is None:
            architectures = ["amd64"]

        dist_dir = self.dists_path / distribution
        release_file = dist_dir / "Release"
        
        # Generate Release file
        with open(release_file, "w") as f:
            f.write(f"Origin: {self.name}\n")
            f.write(f"Label: {self.name}\n")
            f.write(f"Suite: {distribution}\n")
            f.write(f"Codename: {distribution}\n")
            f.write(f"Architectures: {' '.join(architectures)}\n")
            f.write(f"Components: {' '.join(components)}\n")
            f.write(f"Description: Local APT repository\n")
            f.write("\n")
            
            # Calculate checksums for index files
            f.write("MD5Sum:\n")
            for component in components:
                for arch in architectures:
                    packages_file = dist_dir / component / f"binary-{arch}" / "Packages"
                    packages_gz = dist_dir / component / f"binary-{arch}" / "Packages.gz"
                    
                    for pkg_file in [packages_file, packages_gz]:
                        if pkg_file.exists():
                            with open(pkg_file, "rb") as pf:
                                content = pf.read()
                                md5 = hashlib.md5(content).hexdigest()
                                size = len(content)
                                relative_path = pkg_file.relative_to(dist_dir)
                                f.write(f" {md5} {size} {relative_path}\n")
            
            f.write("\n")
            f.write("SHA256:\n")
            for component in components:
                for arch in architectures:
                    packages_file = dist_dir / component / f"binary-{arch}" / "Packages"
                    packages_gz = dist_dir / component / f"binary-{arch}" / "Packages.gz"
                    
                    for pkg_file in [packages_file, packages_gz]:
                        if pkg_file.exists():
                            with open(pkg_file, "rb") as pf:
                                content = pf.read()
                                sha256 = hashlib.sha256(content).hexdigest()
                                size = len(content)
                                relative_path = pkg_file.relative_to(dist_dir)
                                f.write(f" {sha256} {size} {relative_path}\n")

        logger.info(f"Generated Release file: {release_file}")
        return True

    def build_repository(
        self,
        distribution: str = "stable",
        components: List[str] = None,
        architectures: List[str] = None
    ) -> bool:
        """Build complete repository with all index files.
        
        Args:
            distribution: Distribution name
            components: List of components
            architectures: List of architectures
            
        Returns:
            True if successful
        """
        if components is None:
            components = ["main"]
        if architectures is None:
            architectures = ["amd64"]

        logger.info(f"Building repository for {distribution}")
        
        # Generate Packages files
        for component in components:
            for arch in architectures:
                if not self.generate_packages_file(distribution, component, arch):
                    logger.warning(f"Failed to generate Packages for {component}/{arch}")
        
        # Generate Release file
        if not self.generate_release_file(distribution, components, architectures):
            return False
        
        logger.info("Repository build complete")
        return True

    def get_sources_list_entry(self, distribution: str = "stable") -> str:
        """Generate sources.list entry for this repository.
        
        Args:
            distribution: Distribution name
            
        Returns:
            sources.list entry string
        """
        repo_url = f"file://{self.repo_path.absolute()}"
        return f"deb {repo_url} {distribution} main"

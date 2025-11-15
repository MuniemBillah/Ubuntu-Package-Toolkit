"""Tests for repository management."""

import pytest
from pathlib import Path
import tempfile
import shutil

from ubuntupkg.repository.apt_repo import AptRepository


class TestAptRepository:
    """Test cases for AptRepository."""

    @pytest.fixture
    def temp_repo_dir(self):
        """Create a temporary repository directory."""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)

    @pytest.fixture
    def repository(self, temp_repo_dir):
        """Create an AptRepository instance."""
        return AptRepository(temp_repo_dir, name="test-repo")

    def test_repository_initialization(self, repository, temp_repo_dir):
        """Test repository initialization creates correct structure."""
        assert repository.repo_path == temp_repo_dir
        assert repository.name == "test-repo"
        assert repository.pool_path.exists()
        assert repository.dists_path.exists()

    def test_pool_directory_structure(self, repository):
        """Test pool directory structure."""
        pool_path = repository.pool_path
        assert pool_path.exists()
        assert "test-repo" in str(pool_path)

    def test_get_sources_list_entry(self, repository):
        """Test generating sources.list entry."""
        entry = repository.get_sources_list_entry("stable")
        
        assert "deb" in entry
        assert "stable" in entry
        assert "main" in entry
        assert str(repository.repo_path.absolute()) in entry

    def test_build_repository_creates_structure(self, repository):
        """Test that building repository creates necessary directories."""
        # Build repository
        result = repository.build_repository(
            distribution="focal",
            components=["main"],
            architectures=["amd64"]
        )
        
        # Check that dist directory structure is created
        dist_dir = repository.dists_path / "focal"
        assert dist_dir.exists()

    def test_repository_name(self, temp_repo_dir):
        """Test repository with custom name."""
        repo = AptRepository(temp_repo_dir, name="custom-name")
        
        assert repo.name == "custom-name"
        assert "custom-name" in str(repo.pool_path)

    def test_multiple_components(self, repository):
        """Test repository with multiple components."""
        result = repository.build_repository(
            distribution="focal",
            components=["main", "contrib", "non-free"],
            architectures=["amd64"]
        )
        
        # Should handle multiple components
        assert result is not None

    def test_multiple_architectures(self, repository):
        """Test repository with multiple architectures."""
        result = repository.build_repository(
            distribution="focal",
            components=["main"],
            architectures=["amd64", "arm64", "i386"]
        )
        
        # Should handle multiple architectures
        assert result is not None

    def test_generate_packages_file_empty(self, repository):
        """Test generating Packages file with no packages."""
        result = repository.generate_packages_file(
            distribution="focal",
            component="main",
            architecture="amd64"
        )
        
        # Should return False when no packages found
        assert result is False

    def test_generate_release_file(self, repository):
        """Test generating Release file."""
        result = repository.generate_release_file(
            distribution="focal",
            components=["main"],
            architectures=["amd64"]
        )
        
        release_file = repository.dists_path / "focal" / "Release"
        assert release_file.exists()
        
        content = release_file.read_text()
        assert "test-repo" in content
        assert "focal" in content
        assert "main" in content
        assert "amd64" in content

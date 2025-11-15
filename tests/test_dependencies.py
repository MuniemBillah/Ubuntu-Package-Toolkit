"""Tests for dependency resolver."""

import pytest
from unittest.mock import Mock, patch

from ubuntupkg.dependencies.resolver import DependencyResolver


class TestDependencyResolver:
    """Test cases for DependencyResolver."""

    @pytest.fixture
    def resolver(self):
        """Create a DependencyResolver instance."""
        return DependencyResolver()

    def test_parse_dependencies_simple(self, resolver):
        """Test parsing simple dependency string."""
        dep_string = "python3, libc6, libssl1.1"
        result = resolver.parse_dependencies(dep_string)
        
        assert "python3" in result
        assert "libc6" in result
        assert "libssl1.1" in result

    def test_parse_dependencies_with_versions(self, resolver):
        """Test parsing dependencies with version constraints."""
        dep_string = "python3 (>= 3.8), libc6 (>= 2.28)"
        result = resolver.parse_dependencies(dep_string)
        
        assert "python3" in result
        assert "libc6" in result

    def test_parse_dependencies_with_alternatives(self, resolver):
        """Test parsing dependencies with alternatives."""
        dep_string = "python3 | python3-minimal, bash | dash"
        result = resolver.parse_dependencies(dep_string)
        
        # Should take first alternative
        assert "python3" in result
        assert "bash" in result

    def test_parse_dependencies_empty(self, resolver):
        """Test parsing empty dependency string."""
        result = resolver.parse_dependencies("")
        assert result == []

    @patch('subprocess.run')
    def test_get_package_dependencies(self, mock_run, resolver):
        """Test getting package dependencies."""
        mock_run.return_value = Mock(
            returncode=0,
            stdout="""python3
  Depends: python3.9
  Depends: libpython3.9-stdlib
  Recommends: python3-pip
  Suggests: python3-doc
"""
        )
        
        result = resolver.get_package_dependencies("python3")
        
        assert "depends" in result
        assert "recommends" in result
        assert "suggests" in result

    def test_resolve_dependencies(self, resolver):
        """Test dependency resolution."""
        # This test would normally require apt-cache
        # For unit testing, we'll just test the basic structure
        packages = ["bash"]
        
        # Mock the get_package_dependencies to avoid actual apt-cache calls
        resolver.get_package_dependencies = lambda pkg: {
            "depends": [],
            "recommends": [],
            "suggests": []
        }
        
        result = resolver.resolve_dependencies(packages)
        
        assert "bash" in result

    def test_resolve_dependencies_with_recommends(self, resolver):
        """Test dependency resolution with recommended packages."""
        packages = ["test-pkg"]
        
        # Mock dependencies
        def mock_deps(pkg):
            if pkg == "test-pkg":
                return {
                    "depends": ["dep1"],
                    "recommends": ["rec1"],
                    "suggests": []
                }
            return {"depends": [], "recommends": [], "suggests": []}
        
        resolver.get_package_dependencies = mock_deps
        
        # Without recommends
        result = resolver.resolve_dependencies(packages, include_recommends=False)
        assert "test-pkg" in result
        assert "dep1" in result
        assert "rec1" not in result
        
        # With recommends
        result = resolver.resolve_dependencies(packages, include_recommends=True)
        assert "test-pkg" in result
        assert "dep1" in result
        assert "rec1" in result

    @patch('subprocess.run')
    def test_check_dependency_availability(self, mock_run, resolver):
        """Test checking package availability."""
        def side_effect(*args, **kwargs):
            pkg_name = args[0][2]  # Package name from apt-cache show <pkg>
            if pkg_name == "available-pkg":
                return Mock(returncode=0)
            else:
                raise Exception("Package not found")
        
        mock_run.side_effect = side_effect
        
        result = resolver.check_dependency_availability(["available-pkg", "missing-pkg"])
        
        assert result["available-pkg"] is True
        assert result["missing-pkg"] is False

    def test_format_dependency_tree(self, resolver):
        """Test formatting dependency tree."""
        # Mock dependencies
        resolver.get_package_dependencies = lambda pkg: {
            "depends": ["dep1", "dep2"] if pkg == "test-pkg" else [],
            "recommends": [],
            "suggests": []
        }
        
        result = resolver.format_dependency_tree("test-pkg", max_depth=1)
        
        assert "test-pkg" in result
        assert "dep1" in result
        assert "dep2" in result

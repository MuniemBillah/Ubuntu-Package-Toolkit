"""Tests for package builder."""

import pytest
from pathlib import Path
import tempfile
import shutil

from ubuntupkg.builder.deb_builder import DebBuilder
from ubuntupkg.builder.changelog import ChangelogManager, ChangelogEntry


class TestDebBuilder:
    """Test cases for DebBuilder."""

    @pytest.fixture
    def temp_source_dir(self):
        """Create a temporary source directory."""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)

    @pytest.fixture
    def debian_dir(self, temp_source_dir):
        """Create a basic debian directory structure."""
        debian = temp_source_dir / "debian"
        debian.mkdir()
        
        # Create minimal required files
        (debian / "control").write_text("""Source: test-package
Section: misc
Priority: optional
Maintainer: Test User <test@example.com>
Build-Depends: debhelper (>= 10)

Package: test-package
Architecture: any
Description: Test package
 This is a test package.
""")
        
        (debian / "changelog").write_text("""test-package (1.0.0) unstable; urgency=medium

  * Initial release.

 -- Test User <test@example.com>  Mon, 01 Jan 2024 12:00:00 +0000
""")
        
        (debian / "rules").write_text("""#!/usr/bin/make -f
%:
\tdh $@
""")
        
        (debian / "rules").chmod(0o755)
        
        (debian / "copyright").write_text("""Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: test-package
Source: https://example.com/test-package

Files: *
Copyright: 2024 Test User <test@example.com>
License: MIT
""")
        
        return debian

    def test_validate_debian_directory_success(self, temp_source_dir, debian_dir):
        """Test successful validation of debian directory."""
        builder = DebBuilder(temp_source_dir)
        assert builder.validate_debian_directory() is True

    def test_validate_debian_directory_missing(self, temp_source_dir):
        """Test validation fails when debian directory is missing."""
        builder = DebBuilder(temp_source_dir)
        assert builder.validate_debian_directory() is False

    def test_validate_debian_directory_missing_files(self, temp_source_dir, debian_dir):
        """Test validation fails when required files are missing."""
        # Remove control file
        (debian_dir / "control").unlink()
        
        builder = DebBuilder(temp_source_dir)
        assert builder.validate_debian_directory() is False

    def test_get_package_info(self, temp_source_dir, debian_dir):
        """Test extracting package information."""
        builder = DebBuilder(temp_source_dir)
        info = builder.get_package_info()
        
        assert info["source"] == "test-package"
        assert info["package"] == "test-package"
        assert info["maintainer"] == "Test User <test@example.com>"

    def test_builder_initialization(self, temp_source_dir):
        """Test builder initialization."""
        builder = DebBuilder(temp_source_dir)
        assert builder.source_dir == temp_source_dir
        assert builder.output_dir.exists()


class TestChangelogManager:
    """Test cases for ChangelogManager."""

    @pytest.fixture
    def temp_changelog(self):
        """Create a temporary changelog file."""
        temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.changelog')
        temp_file.write("""test-package (1.0.0) unstable; urgency=medium

  * Initial release
  * Added new feature

 -- Test User <test@example.com>  Mon, 01 Jan 2024 12:00:00 +0000

test-package (0.9.0) unstable; urgency=low

  * Beta release

 -- Test User <test@example.com>  Sun, 31 Dec 2023 12:00:00 +0000
""")
        temp_file.close()
        yield Path(temp_file.name)
        Path(temp_file.name).unlink()

    def test_parse_changelog(self, temp_changelog):
        """Test parsing existing changelog."""
        manager = ChangelogManager(temp_changelog)
        
        assert len(manager.entries) >= 1
        assert manager.entries[0].package == "test-package"

    def test_get_latest_version(self, temp_changelog):
        """Test getting latest version."""
        manager = ChangelogManager(temp_changelog)
        
        # Latest version should be 1.0.0
        version = manager.get_latest_version()
        assert version is not None

    def test_add_entry(self):
        """Test adding a new changelog entry."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            temp_path = Path(f.name)
        
        try:
            manager = ChangelogManager(temp_path)
            manager.entries = []
            
            # Manually add first entry to set package name
            from datetime import datetime
            entry = ChangelogEntry(
                package="test-package",
                version="1.0.0",
                distribution="unstable",
                urgency="medium",
                changes=["Initial release"],
                maintainer="Test <test@example.com>",
                timestamp=datetime.now()
            )
            manager.entries.append(entry)
            
            # Add new entry
            manager.add_entry(
                version="1.1.0",
                changes=["New feature", "Bug fix"],
                maintainer="Test <test@example.com>"
            )
            
            assert len(manager.entries) == 2
            assert manager.entries[0].version == "1.1.0"
        finally:
            temp_path.unlink()

    def test_save_changelog(self):
        """Test saving changelog to file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
            temp_path = Path(f.name)
        
        try:
            manager = ChangelogManager(temp_path)
            manager.entries = []
            
            from datetime import datetime
            entry = ChangelogEntry(
                package="test-package",
                version="1.0.0",
                distribution="unstable",
                urgency="medium",
                changes=["Initial release"],
                maintainer="Test <test@example.com>",
                timestamp=datetime.now()
            )
            manager.entries.append(entry)
            
            manager.save()
            
            assert temp_path.exists()
            content = temp_path.read_text()
            assert "test-package (1.0.0)" in content
        finally:
            temp_path.unlink()

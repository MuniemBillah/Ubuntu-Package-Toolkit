"""Pytest configuration and fixtures."""

import pytest
import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))


@pytest.fixture
def sample_debian_control():
    """Sample debian/control file content."""
    return """Source: sample-package
Section: misc
Priority: optional
Maintainer: Test User <test@example.com>
Build-Depends: debhelper (>= 10)
Standards-Version: 4.5.0

Package: sample-package
Architecture: any
Depends: ${shlibs:Depends}, ${misc:Depends}
Description: Sample Debian package
 This is a sample package for testing purposes.
 .
 It demonstrates the basic structure of a Debian package.
"""


@pytest.fixture
def sample_debian_changelog():
    """Sample debian/changelog file content."""
    return """sample-package (1.0.0-1) unstable; urgency=medium

  * Initial release
  * Added basic functionality
  * Implemented core features

 -- Test User <test@example.com>  Mon, 01 Jan 2024 12:00:00 +0000
"""


@pytest.fixture
def sample_debian_rules():
    """Sample debian/rules file content."""
    return """#!/usr/bin/make -f

%:
\tdh $@

override_dh_auto_install:
\tdh_auto_install
\t# Custom installation steps here
"""


@pytest.fixture
def sample_debian_copyright():
    """Sample debian/copyright file content."""
    return """Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: sample-package
Upstream-Contact: Test User <test@example.com>
Source: https://example.com/sample-package

Files: *
Copyright: 2024 Test User <test@example.com>
License: MIT

License: MIT
 Permission is hereby granted, free of charge, to any person obtaining a
 copy of this software and associated documentation files (the "Software"),
 to deal in the Software without restriction, including without limitation
 the rights to use, copy, modify, merge, publish, distribute, sublicense,
 and/or sell copies of the Software, and to permit persons to whom the
 Software is furnished to do so, subject to the following conditions:
 .
 The above copyright notice and this permission notice shall be included
 in all copies or substantial portions of the Software.
"""

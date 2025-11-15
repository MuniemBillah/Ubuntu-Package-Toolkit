"""Debian changelog management."""

import re
from datetime import datetime
from pathlib import Path
from typing import List, Optional


class ChangelogEntry:
    """Represents a single changelog entry."""

    def __init__(
        self,
        package: str,
        version: str,
        distribution: str,
        urgency: str,
        changes: List[str],
        maintainer: str,
        timestamp: datetime
    ):
        self.package = package
        self.version = version
        self.distribution = distribution
        self.urgency = urgency
        self.changes = changes
        self.maintainer = maintainer
        self.timestamp = timestamp

    def __str__(self) -> str:
        """Format entry as Debian changelog format."""
        lines = []
        
        # Header
        lines.append(f"{self.package} ({self.version}) {self.distribution}; urgency={self.urgency}")
        lines.append("")
        
        # Changes
        for change in self.changes:
            lines.append(f"  * {change}")
        
        lines.append("")
        
        # Footer
        timestamp_str = self.timestamp.strftime("%a, %d %b %Y %H:%M:%S %z")
        lines.append(f" -- {self.maintainer}  {timestamp_str}")
        lines.append("")
        
        return "\n".join(lines)


class ChangelogManager:
    """Manage Debian changelog files."""

    def __init__(self, changelog_path: Path):
        """Initialize changelog manager.
        
        Args:
            changelog_path: Path to debian/changelog file
        """
        self.changelog_path = Path(changelog_path)
        self.entries: List[ChangelogEntry] = []
        
        if self.changelog_path.exists():
            self.parse()

    def parse(self):
        """Parse existing changelog file."""
        if not self.changelog_path.exists():
            return

        with open(self.changelog_path, "r") as f:
            content = f.read()

        # Simple parsing (could be enhanced with python-debian library)
        entry_pattern = r"(\S+)\s+\(([^)]+)\)\s+(\S+);\s+urgency=(\S+)"
        
        entries = content.split("\n\n -- ")
        
        for i, entry_text in enumerate(entries):
            if i == 0:
                # First entry doesn't have leading separator
                entry_text = entry_text
            else:
                entry_text = " -- " + entry_text
            
            lines = entry_text.split("\n")
            if not lines:
                continue
            
            # Parse header
            match = re.match(entry_pattern, lines[0])
            if not match:
                continue
            
            package, version, distribution, urgency = match.groups()
            
            # Parse changes
            changes = []
            for line in lines[1:]:
                if line.startswith("  * "):
                    changes.append(line[4:])
                elif line.startswith(" -- "):
                    # Footer line
                    break
            
            # For simplicity, use current timestamp
            timestamp = datetime.now()
            maintainer = "Unknown <unknown@example.com>"
            
            # Parse footer if present
            for line in lines:
                if line.startswith(" -- "):
                    parts = line[4:].split("  ")
                    if len(parts) >= 1:
                        maintainer = parts[0]
                    break
            
            entry = ChangelogEntry(
                package=package,
                version=version,
                distribution=distribution,
                urgency=urgency,
                changes=changes,
                maintainer=maintainer,
                timestamp=timestamp
            )
            
            self.entries.append(entry)

    def add_entry(
        self,
        version: str,
        changes: List[str],
        distribution: str = "unstable",
        urgency: str = "medium",
        maintainer: Optional[str] = None
    ):
        """Add a new changelog entry.
        
        Args:
            version: Package version
            changes: List of changes
            distribution: Target distribution
            urgency: Urgency level
            maintainer: Maintainer name and email
        """
        if not maintainer:
            maintainer = "Developer <dev@example.com>"
        
        # Get package name from first entry or use default
        package = self.entries[0].package if self.entries else "package"
        
        entry = ChangelogEntry(
            package=package,
            version=version,
            distribution=distribution,
            urgency=urgency,
            changes=changes,
            maintainer=maintainer,
            timestamp=datetime.now()
        )
        
        # Prepend new entry
        self.entries.insert(0, entry)

    def save(self):
        """Save changelog to file."""
        self.changelog_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.changelog_path, "w") as f:
            for entry in self.entries:
                f.write(str(entry))

    def get_latest_version(self) -> Optional[str]:
        """Get the latest version from changelog."""
        if self.entries:
            return self.entries[0].version
        return None

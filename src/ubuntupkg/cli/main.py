"""Main CLI entry point for Ubuntu Package Toolkit."""

import click
import logging
from pathlib import Path

from ubuntupkg import __version__


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


@click.group()
@click.version_option(version=__version__)
@click.option('-v', '--verbose', is_flag=True, help='Enable verbose output')
def cli(verbose):
    """Ubuntu Package Toolkit - Professional Debian package management.
    
    Build, manage, and distribute Ubuntu/Debian packages with ease.
    """
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Verbose mode enabled")


@cli.command()
def info():
    """Display toolkit information."""
    click.echo(f"Ubuntu Package Toolkit v{__version__}")
    click.echo("\nA professional toolkit for Ubuntu/Debian package management.")
    click.echo("\nFeatures:")
    click.echo("  • Build binary and source packages")
    click.echo("  • Automated dependency resolution")
    click.echo("  • Local APT repository creation")
    click.echo("  • Lintian integration for quality checks")
    click.echo("  • Cross-architecture builds")
    click.echo("\nUse 'ubupkg <command> --help' for command-specific help.")


# Import commands
from ubuntupkg.cli.commands.build import build
from ubuntupkg.cli.commands.repo import repo
from ubuntupkg.cli.commands.check import check

# Register commands
cli.add_command(build)
cli.add_command(repo)
cli.add_command(check)


def main():
    """Entry point for the CLI."""
    cli()


if __name__ == '__main__':
    main()

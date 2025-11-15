"""Repository management commands."""

import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
import logging

from ubuntupkg.repository.apt_repo import AptRepository

logger = logging.getLogger(__name__)
console = Console()


@click.group()
def repo():
    """Manage APT repositories."""
    pass


@repo.command()
@click.argument('repo_path', type=click.Path())
@click.option('-n', '--name', default='local', help='Repository name')
def init(repo_path, name):
    """Initialize a new APT repository.
    
    REPO_PATH: Path to repository directory
    """
    console.print(f"[bold blue]Initializing repository at {repo_path}[/bold blue]")
    
    repository = AptRepository(Path(repo_path), name=name)
    
    console.print(f"[bold green]✓ Repository initialized[/bold green]")
    console.print(f"\nRepository structure created:")
    console.print(f"  • Pool: {repository.pool_path}")
    console.print(f"  • Dists: {repository.dists_path}")


@repo.command()
@click.argument('repo_path', type=click.Path(exists=True))
@click.argument('deb_file', type=click.Path(exists=True))
@click.option('-c', '--component', default='main', help='Repository component')
def add(repo_path, deb_file, component):
    """Add a package to the repository.
    
    REPO_PATH: Path to repository directory
    DEB_FILE: Path to .deb package file
    """
    console.print(f"[bold blue]Adding package to repository[/bold blue]")
    
    repository = AptRepository(Path(repo_path))
    
    with console.status(f"[bold green]Adding {Path(deb_file).name}..."):
        success = repository.add_package(Path(deb_file), component=component)
    
    if success:
        console.print(f"[bold green]✓ Package added successfully[/bold green]")
    else:
        console.print(f"[bold red]❌ Failed to add package[/bold red]")


@repo.command()
@click.argument('repo_path', type=click.Path(exists=True))
@click.option('-d', '--distribution', default='stable', help='Distribution name')
@click.option('-c', '--component', multiple=True, default=['main'], help='Components')
@click.option('-a', '--architecture', multiple=True, default=['amd64'], help='Architectures')
def build(repo_path, distribution, component, architecture):
    """Build repository index files.
    
    REPO_PATH: Path to repository directory
    """
    console.print(f"[bold blue]Building repository indexes[/bold blue]")
    
    repository = AptRepository(Path(repo_path))
    
    with console.status("[bold green]Generating index files..."):
        success = repository.build_repository(
            distribution=distribution,
            components=list(component),
            architectures=list(architecture)
        )
    
    if success:
        console.print(f"[bold green]✓ Repository built successfully[/bold green]")
        console.print(f"\nGenerated indexes for:")
        console.print(f"  • Distribution: {distribution}")
        console.print(f"  • Components: {', '.join(component)}")
        console.print(f"  • Architectures: {', '.join(architecture)}")
    else:
        console.print(f"[bold red]❌ Repository build failed[/bold red]")


@repo.command()
@click.argument('repo_path', type=click.Path(exists=True))
@click.option('-d', '--distribution', default='stable', help='Distribution name')
def sources_entry(repo_path, distribution):
    """Generate sources.list entry for repository.
    
    REPO_PATH: Path to repository directory
    """
    repository = AptRepository(Path(repo_path))
    
    entry = repository.get_sources_list_entry(distribution)
    
    console.print("[bold cyan]Add this line to /etc/apt/sources.list:[/bold cyan]\n")
    console.print(f"  {entry}\n")
    console.print("[bold yellow]Note:[/bold yellow] You may need to run 'sudo apt-get update' after adding.")

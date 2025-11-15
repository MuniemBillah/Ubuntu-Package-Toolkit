"""Build command for package building."""

import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
import logging

from ubuntupkg.builder import DebBuilder

logger = logging.getLogger(__name__)
console = Console()


@click.group()
def build():
    """Build Debian packages."""
    pass


@build.command()
@click.argument('source_dir', type=click.Path(exists=True))
@click.option(
    '-o', '--output',
    type=click.Path(),
    default='./build',
    help='Output directory for built packages'
)
@click.option(
    '-a', '--arch',
    default='amd64',
    help='Target architecture (amd64, arm64, i386, etc.)'
)
@click.option(
    '--sign/--no-sign',
    default=False,
    help='Sign the package with GPG'
)
def binary(source_dir, output, arch, sign):
    """Build binary .deb package.
    
    SOURCE_DIR: Directory containing debian/ subdirectory
    """
    console.print(f"[bold blue]Building binary package from {source_dir}[/bold blue]")
    
    builder = DebBuilder(Path(source_dir), Path(output))
    
    # Validate first
    if not builder.validate_debian_directory():
        console.print("[bold red]❌ Invalid debian directory structure[/bold red]")
        return
    
    # Show package info
    info = builder.get_package_info()
    if info:
        console.print(f"\n[bold]Package:[/bold] {info.get('package', 'unknown')}")
        console.print(f"[bold]Architecture:[/bold] {arch}")
        console.print(f"[bold]Maintainer:[/bold] {info.get('maintainer', 'unknown')}\n")
    
    # Build
    with console.status("[bold green]Building package..."):
        result = builder.build_binary(architecture=arch, sign=sign)
    
    if result['success']:
        console.print("[bold green]✓ Build successful![/bold green]\n")
        
        table = Table(title="Built Packages")
        table.add_column("Package", style="cyan")
        table.add_column("Location", style="green")
        
        for pkg in result['packages']:
            table.add_row(pkg.name, str(pkg))
        
        console.print(table)
    else:
        console.print(f"[bold red]❌ Build failed[/bold red]")
        console.print(f"\n{result.get('error', 'Unknown error')}")


@build.command()
@click.argument('source_dir', type=click.Path(exists=True))
@click.option(
    '-o', '--output',
    type=click.Path(),
    default='./build',
    help='Output directory for source files'
)
@click.option(
    '--sign/--no-sign',
    default=False,
    help='Sign the source package with GPG'
)
def source(source_dir, output, sign):
    """Build source package (.dsc, .tar.gz).
    
    SOURCE_DIR: Directory containing debian/ subdirectory
    """
    console.print(f"[bold blue]Building source package from {source_dir}[/bold blue]")
    
    builder = DebBuilder(Path(source_dir), Path(output))
    
    # Validate first
    if not builder.validate_debian_directory():
        console.print("[bold red]❌ Invalid debian directory structure[/bold red]")
        return
    
    # Show package info
    info = builder.get_package_info()
    if info:
        console.print(f"\n[bold]Source:[/bold] {info.get('source', info.get('package', 'unknown'))}")
        console.print(f"[bold]Maintainer:[/bold] {info.get('maintainer', 'unknown')}\n")
    
    # Build
    with console.status("[bold green]Building source package..."):
        result = builder.build_source(sign=sign)
    
    if result['success']:
        console.print("[bold green]✓ Source build successful![/bold green]\n")
        
        table = Table(title="Built Source Files")
        table.add_column("File", style="cyan")
        table.add_column("Location", style="green")
        
        for file in result['files']:
            table.add_row(file.name, str(file))
        
        console.print(table)
    else:
        console.print(f"[bold red]❌ Build failed[/bold red]")
        console.print(f"\n{result.get('error', 'Unknown error')}")


@build.command()
@click.argument('source_dir', type=click.Path(exists=True))
def clean(source_dir):
    """Clean build artifacts.
    
    SOURCE_DIR: Directory containing debian/ subdirectory
    """
    console.print(f"[bold blue]Cleaning build artifacts from {source_dir}[/bold blue]")
    
    builder = DebBuilder(Path(source_dir))
    
    with console.status("[bold yellow]Cleaning..."):
        success = builder.clean()
    
    if success:
        console.print("[bold green]✓ Cleaned successfully[/bold green]")
    else:
        console.print("[bold red]❌ Clean failed[/bold red]")


@build.command()
@click.argument('source_dir', type=click.Path(exists=True))
def info(source_dir):
    """Show package information.
    
    SOURCE_DIR: Directory containing debian/ subdirectory
    """
    builder = DebBuilder(Path(source_dir))
    
    info = builder.get_package_info()
    
    if not info:
        console.print("[bold red]❌ Could not read package information[/bold red]")
        return
    
    table = Table(title="Package Information")
    table.add_column("Field", style="bold cyan")
    table.add_column("Value", style="green")
    
    for key, value in info.items():
        table.add_row(key, value)
    
    console.print(table)

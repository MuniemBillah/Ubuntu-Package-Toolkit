"""Quality check commands."""

import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
import logging

from ubuntupkg.checks.lintian import LintianRunner
from ubuntupkg.dependencies.resolver import DependencyResolver

logger = logging.getLogger(__name__)
console = Console()


@click.group()
def check():
    """Run quality checks on packages."""
    pass


@check.command()
@click.argument('package_path', type=click.Path(exists=True))
@click.option('--pedantic', is_flag=True, help='Enable pedantic checks')
@click.option('--fail-on-warnings', is_flag=True, help='Treat warnings as errors')
def lintian(package_path, pedantic, fail_on_warnings):
    """Run lintian checks on a package.
    
    PACKAGE_PATH: Path to .deb or source directory
    """
    console.print(f"[bold blue]Running lintian checks on {package_path}[/bold blue]\n")
    
    runner = LintianRunner()
    path = Path(package_path)
    
    # Check if it's a directory or file
    if path.is_dir():
        with console.status("[bold green]Checking source directory..."):
            result = runner.check_source_directory(path)
        
        if result['success']:
            console.print("[bold green]✓ Source directory structure is valid[/bold green]")
        else:
            console.print("[bold red]❌ Source directory has issues:[/bold red]")
            for issue in result.get('issues', []):
                console.print(f"  • {issue}")
    else:
        with console.status("[bold green]Running lintian..."):
            result = runner.check_package(path, pedantic=pedantic, fail_on_warnings=fail_on_warnings)
        
        if result.get('success'):
            formatted = runner.format_results(result)
            console.print(formatted)
            
            counts = result.get('counts', {})
            if counts.get('error', 0) == 0 and counts.get('warning', 0) == 0:
                console.print("\n[bold green]✓ All checks passed![/bold green]")
            else:
                console.print("\n[bold yellow]⚠ Some issues found[/bold yellow]")
        else:
            console.print(f"[bold red]❌ Lintian check failed[/bold red]")
            console.print(f"{result.get('error', 'Unknown error')}")


@check.command()
@click.argument('package_name')
@click.option('--recommends', is_flag=True, help='Include recommended packages')
@click.option('--tree', is_flag=True, help='Show dependency tree')
def depends(package_name, recommends, tree):
    """Check package dependencies.
    
    PACKAGE_NAME: Name of the package to check
    """
    console.print(f"[bold blue]Checking dependencies for {package_name}[/bold blue]\n")
    
    resolver = DependencyResolver()
    
    if tree:
        # Show dependency tree
        console.print("[bold]Dependency Tree:[/bold]\n")
        tree_str = resolver.format_dependency_tree(package_name)
        console.print(tree_str)
    else:
        # Show resolved dependencies
        with console.status("[bold green]Resolving dependencies..."):
            deps = resolver.resolve_dependencies([package_name], include_recommends=recommends)
        
        console.print(f"[bold green]✓ Resolved {len(deps)} packages[/bold green]\n")
        
        # Check availability
        availability = resolver.check_dependency_availability(list(deps))
        
        available = [p for p, avail in availability.items() if avail]
        unavailable = [p for p, avail in availability.items() if not avail]
        
        if available:
            console.print(f"[bold cyan]Available packages ({len(available)}):[/bold cyan]")
            for pkg in sorted(available)[:20]:  # Show first 20
                console.print(f"  • {pkg}")
            if len(available) > 20:
                console.print(f"  ... and {len(available) - 20} more")
        
        if unavailable:
            console.print(f"\n[bold red]Unavailable packages ({len(unavailable)}):[/bold red]")
            for pkg in sorted(unavailable):
                console.print(f"  • {pkg}")


@check.command()
@click.argument('package_name')
def rdepends(package_name):
    """Check reverse dependencies (packages that depend on this one).
    
    PACKAGE_NAME: Name of the package to check
    """
    console.print(f"[bold blue]Checking reverse dependencies for {package_name}[/bold blue]\n")
    
    resolver = DependencyResolver()
    
    with console.status("[bold green]Finding reverse dependencies..."):
        rdeps = resolver.get_reverse_dependencies(package_name)
    
    if rdeps:
        console.print(f"[bold green]Found {len(rdeps)} packages that depend on {package_name}:[/bold green]\n")
        
        for pkg in sorted(rdeps)[:50]:  # Show first 50
            console.print(f"  • {pkg}")
        
        if len(rdeps) > 50:
            console.print(f"\n... and {len(rdeps) - 50} more packages")
    else:
        console.print(f"[bold yellow]No packages depend on {package_name}[/bold yellow]")

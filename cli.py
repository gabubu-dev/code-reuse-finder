#!/usr/bin/env python3
"""
Code Reuse Finder CLI
"""
import click
import os
from pathlib import Path
from analyzer import RepoAnalyzer
from reporter import HTMLReporter
from rich.console import Console

console = Console()


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    Code Reuse Finder - Find duplicate code patterns across repositories.
    
    Scan multiple repositories to identify similar code blocks and suggest
    opportunities for extracting shared libraries.
    """
    pass


@cli.command()
@click.option(
    '--path',
    '-p',
    default='/home/Gabe/gabubu-repos',
    help='Path to the directory containing repositories',
    type=click.Path(exists=True)
)
@click.option(
    '--threshold',
    '-t',
    default=80,
    help='Similarity threshold percentage (0-100)',
    type=click.IntRange(0, 100)
)
@click.option(
    '--output',
    '-o',
    default='reports/code-reuse-report.html',
    help='Output path for the HTML report',
    type=click.Path()
)
@click.option(
    '--no-report',
    is_flag=True,
    help='Skip generating the HTML report'
)
def scan(path, threshold, output, no_report):
    """
    Scan repositories for duplicate code patterns.
    
    Examples:
    
        code-reuse scan
        
        code-reuse scan --threshold 85
        
        code-reuse scan --path /path/to/repos --output my-report.html
    """
    try:
        # Convert threshold to 0.0-1.0 range
        threshold_decimal = threshold / 100.0
        
        # Create analyzer
        analyzer = RepoAnalyzer(repos_path=path, threshold=threshold_decimal)
        
        # Scan repositories
        analyzer.scan_repos()
        
        # Analyze for duplicates
        results = analyzer.analyze()
        
        # Print summary
        analyzer.print_summary(results)
        
        # Generate report
        if not no_report:
            console.print("[bold blue]Generating HTML report...[/bold blue]")
            report_path = HTMLReporter.generate_report(results, output)
            console.print(f"[bold green]✓ Report saved to:[/bold green] {report_path}")
            console.print(f"\n[dim]Open in browser: file://{report_path.absolute()}[/dim]\n")
        
        # Exit with appropriate code
        if results['stats']['duplicate_patterns'] > 0:
            console.print(f"[yellow]⚠ Found {results['stats']['duplicate_patterns']} duplicate patterns![/yellow]")
            console.print("[yellow]Consider extracting these to shared libraries.[/yellow]\n")
        else:
            console.print("[green]✓ No significant code duplication found.[/green]\n")
    
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        raise click.Abort()


@cli.command()
@click.option(
    '--path',
    '-p',
    default='/home/Gabe/gabubu-repos',
    help='Path to the directory containing repositories',
    type=click.Path(exists=True)
)
def stats(path):
    """
    Show statistics about the code repositories.
    
    Examples:
    
        code-reuse stats
        
        code-reuse stats --path /path/to/repos
    """
    try:
        from code_parser import CodeParser
        
        console.print(f"\n[bold blue]Analyzing repositories in:[/bold blue] {path}\n")
        
        # Count files
        stats = {
            'total_files': 0,
            'python_files': 0,
            'javascript_files': 0,
            'typescript_files': 0,
            'repos': set()
        }
        
        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for file in files:
                file_path = os.path.join(root, file)
                
                if CodeParser.should_parse(file_path):
                    stats['total_files'] += 1
                    
                    if file.endswith('.py'):
                        stats['python_files'] += 1
                    elif file.endswith(('.js', '.jsx')):
                        stats['javascript_files'] += 1
                    elif file.endswith(('.ts', '.tsx')):
                        stats['typescript_files'] += 1
                    
                    # Extract repo name
                    parts = file_path.split('/')
                    if 'gabubu-repos' in parts:
                        repo_idx = parts.index('gabubu-repos') + 1
                        if repo_idx < len(parts):
                            stats['repos'].add(parts[repo_idx])
        
        # Print statistics
        console.print("[bold]Repository Statistics:[/bold]\n")
        console.print(f"  📁 Total repositories: {len(stats['repos'])}")
        console.print(f"  📄 Total code files: {stats['total_files']}")
        console.print(f"  🐍 Python files: {stats['python_files']}")
        console.print(f"  📜 JavaScript files: {stats['javascript_files']}")
        console.print(f"  📘 TypeScript files: {stats['typescript_files']}\n")
        
        console.print("[bold]Repositories:[/bold]\n")
        for repo in sorted(stats['repos']):
            console.print(f"  • {repo}")
        
        console.print()
    
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {str(e)}")
        raise click.Abort()


if __name__ == '__main__':
    cli()

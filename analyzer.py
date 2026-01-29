"""
Main analyzer that scans repositories and finds code reuse opportunities.
"""
import os
from pathlib import Path
from typing import List, Dict
from code_parser import CodeParser, CodeBlock
from similarity import SimilarityDetector, ExtractionSuggester
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.console import Console

console = Console()


class RepoAnalyzer:
    """Analyze repositories for code reuse opportunities."""
    
    def __init__(self, repos_path: str, threshold: float = 0.8):
        """
        Initialize the analyzer.
        
        Args:
            repos_path: Path to the directory containing repositories
            threshold: Similarity threshold (0.0 to 1.0)
        """
        self.repos_path = Path(repos_path)
        self.threshold = threshold
        self.detector = SimilarityDetector(threshold=threshold)
        self.all_blocks = []
        self.stats = {
            'total_files': 0,
            'parsed_files': 0,
            'total_blocks': 0,
            'python_blocks': 0,
            'javascript_blocks': 0,
            'functions': 0,
            'classes': 0
        }
    
    def scan_repos(self) -> List[CodeBlock]:
        """
        Scan all repositories and extract code blocks.
        
        Returns:
            List of all code blocks found
        """
        console.print(f"\n[bold blue]Scanning repositories in:[/bold blue] {self.repos_path}")
        
        # Find all code files
        files_to_parse = []
        
        for root, dirs, files in os.walk(self.repos_path):
            # Skip hidden directories
            dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            for file in files:
                file_path = os.path.join(root, file)
                if CodeParser.should_parse(file_path):
                    files_to_parse.append(file_path)
        
        self.stats['total_files'] = len(files_to_parse)
        console.print(f"[green]Found {len(files_to_parse)} code files to analyze[/green]\n")
        
        # Parse files with progress bar
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console
        ) as progress:
            task = progress.add_task("[cyan]Parsing files...", total=len(files_to_parse))
            
            for file_path in files_to_parse:
                blocks = CodeParser.parse_file(file_path)
                
                if blocks:
                    self.stats['parsed_files'] += 1
                    self.all_blocks.extend(blocks)
                    
                    for block in blocks:
                        if block.language == 'python':
                            self.stats['python_blocks'] += 1
                        else:
                            self.stats['javascript_blocks'] += 1
                        
                        if block.type == 'function':
                            self.stats['functions'] += 1
                        else:
                            self.stats['classes'] += 1
                
                progress.update(task, advance=1)
        
        self.stats['total_blocks'] = len(self.all_blocks)
        
        console.print(f"\n[bold green]Parsing complete![/bold green]")
        console.print(f"  📁 Files parsed: {self.stats['parsed_files']}/{self.stats['total_files']}")
        console.print(f"  📦 Total code blocks: {self.stats['total_blocks']}")
        console.print(f"  🐍 Python blocks: {self.stats['python_blocks']}")
        console.print(f"  📜 JavaScript/TypeScript blocks: {self.stats['javascript_blocks']}")
        console.print(f"  ⚡ Functions: {self.stats['functions']}")
        console.print(f"  🏛️  Classes: {self.stats['classes']}\n")
        
        return self.all_blocks
    
    def analyze(self) -> Dict:
        """
        Analyze code blocks for duplicates and reuse opportunities.
        
        Returns:
            Analysis results dictionary
        """
        console.print("[bold blue]Analyzing code similarity...[/bold blue]")
        console.print(f"[yellow]Threshold: {self.threshold * 100}%[/yellow]")
        console.print(f"[dim]Comparing {self.stats['total_blocks']} code blocks...[/dim]\n")
        
        duplicates = self.detector.find_duplicates(self.all_blocks)
        
        console.print(f"\n[bold green]Analysis complete![/bold green]")
        console.print(f"  🔍 Found {len(duplicates)} duplicate patterns\n")
        
        # Generate extraction suggestions
        suggestions = ExtractionSuggester.suggest_extraction(duplicates)
        
        # Calculate statistics
        total_occurrences = sum(len(dupes) + 1 for _, dupes, _ in duplicates)
        
        results = {
            'duplicates': duplicates,
            'suggestions': suggestions,
            'stats': {
                **self.stats,
                'duplicate_patterns': len(duplicates),
                'total_duplicates': total_occurrences,
                'threshold': self.threshold
            }
        }
        
        return results
    
    def print_summary(self, results: Dict):
        """Print a summary of the analysis results."""
        duplicates = results['duplicates']
        suggestions = results['suggestions']
        
        if not duplicates:
            console.print("[yellow]No duplicates found above the threshold.[/yellow]")
            return
        
        console.print("[bold cyan]Top Duplicate Patterns:[/bold cyan]\n")
        
        # Show top 10 patterns
        for i, (original, dupes, similarity) in enumerate(duplicates[:10], 1):
            all_blocks = [original] + dupes
            
            # Get unique repos
            repos = set()
            for block in all_blocks:
                parts = block.file_path.split('/')
                if 'gabubu-repos' in parts:
                    repo_idx = parts.index('gabubu-repos') + 1
                    if repo_idx < len(parts):
                        repos.add(parts[repo_idx])
            
            console.print(f"[bold]{i}. {original.name}[/bold] ({original.type})")
            console.print(f"   Similarity: {similarity * 100:.1f}%")
            console.print(f"   Occurrences: {len(all_blocks)}")
            console.print(f"   Repos: {', '.join(sorted(repos))}")
            console.print(f"   Language: {original.language}\n")
        
        if len(duplicates) > 10:
            console.print(f"[dim]... and {len(duplicates) - 10} more patterns[/dim]\n")
        
        # Print extraction suggestions summary
        console.print("[bold cyan]Extraction Suggestions:[/bold cyan]\n")
        
        for category, items in suggestions.items():
            if items:
                console.print(f"[green]{category}:[/green] {len(items)} candidates")
        
        console.print()

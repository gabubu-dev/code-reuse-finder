"""
Generate HTML reports for code reuse analysis.
"""
import os
from pathlib import Path
from datetime import datetime
from jinja2 import Template
import difflib
from code_parser import CodeBlock


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Code Reuse Analysis Report</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px 20px;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        
        h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .subtitle {
            font-size: 1.1em;
            opacity: 0.9;
        }
        
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .stat-card h3 {
            color: #667eea;
            font-size: 0.9em;
            text-transform: uppercase;
            margin-bottom: 10px;
        }
        
        .stat-card .value {
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }
        
        .duplicate-group {
            background: white;
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 25px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .duplicate-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            padding-bottom: 15px;
            border-bottom: 2px solid #f0f0f0;
        }
        
        .duplicate-title {
            font-size: 1.5em;
            font-weight: bold;
            color: #333;
        }
        
        .duplicate-meta {
            display: flex;
            gap: 15px;
            font-size: 0.9em;
        }
        
        .badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-weight: 500;
        }
        
        .badge-similarity {
            background: #e0f2fe;
            color: #0369a1;
        }
        
        .badge-occurrences {
            background: #fef3c7;
            color: #92400e;
        }
        
        .badge-type {
            background: #ddd6fe;
            color: #5b21b6;
        }
        
        .badge-language {
            background: #dcfce7;
            color: #166534;
        }
        
        .repos {
            margin: 15px 0;
        }
        
        .repos h4 {
            font-size: 0.9em;
            color: #666;
            margin-bottom: 8px;
        }
        
        .repo-tag {
            display: inline-block;
            background: #f3f4f6;
            padding: 4px 10px;
            border-radius: 4px;
            margin: 2px;
            font-size: 0.85em;
            color: #374151;
        }
        
        .code-locations {
            margin-top: 20px;
        }
        
        .code-location {
            background: #f9fafb;
            border-left: 3px solid #667eea;
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
        }
        
        .location-path {
            font-family: 'Courier New', monospace;
            font-size: 0.85em;
            color: #666;
            margin-bottom: 5px;
        }
        
        .location-lines {
            font-size: 0.85em;
            color: #999;
        }
        
        pre {
            background: #1e293b;
            color: #e2e8f0;
            padding: 15px;
            border-radius: 6px;
            overflow-x: auto;
            font-size: 0.85em;
            line-height: 1.5;
            margin: 10px 0;
        }
        
        .diff {
            background: #f9fafb;
            border: 1px solid #e5e7eb;
            border-radius: 6px;
            padding: 10px;
            margin: 15px 0;
            font-family: 'Courier New', monospace;
            font-size: 0.8em;
            overflow-x: auto;
        }
        
        .diff-add {
            background: #dcfce7;
            color: #166534;
        }
        
        .diff-remove {
            background: #fee2e2;
            color: #991b1b;
        }
        
        .diff-context {
            color: #666;
        }
        
        .suggestions {
            background: white;
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 25px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        
        .suggestions h2 {
            color: #333;
            margin-bottom: 20px;
        }
        
        .suggestion-category {
            margin-bottom: 25px;
        }
        
        .suggestion-category h3 {
            color: #667eea;
            margin-bottom: 15px;
            font-size: 1.2em;
        }
        
        .suggestion-item {
            background: #f9fafb;
            padding: 12px;
            margin: 8px 0;
            border-radius: 4px;
            border-left: 3px solid #667eea;
        }
        
        .suggestion-name {
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }
        
        .suggestion-detail {
            font-size: 0.85em;
            color: #666;
            margin: 3px 0;
        }
        
        .toggle-code {
            background: #667eea;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 0.9em;
            margin: 10px 0;
        }
        
        .toggle-code:hover {
            background: #5568d3;
        }
        
        .code-content {
            display: none;
            margin-top: 10px;
        }
        
        .code-content.active {
            display: block;
        }
        
        footer {
            text-align: center;
            padding: 20px;
            color: #666;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📊 Code Reuse Analysis Report</h1>
            <p class="subtitle">Generated on {{ timestamp }}</p>
            <p class="subtitle">Similarity Threshold: {{ threshold }}%</p>
        </header>
        
        <div class="stats">
            <div class="stat-card">
                <h3>Total Files</h3>
                <div class="value">{{ stats.total_files }}</div>
            </div>
            <div class="stat-card">
                <h3>Files Parsed</h3>
                <div class="value">{{ stats.parsed_files }}</div>
            </div>
            <div class="stat-card">
                <h3>Code Blocks</h3>
                <div class="value">{{ stats.total_blocks }}</div>
            </div>
            <div class="stat-card">
                <h3>Duplicate Patterns</h3>
                <div class="value">{{ stats.duplicate_patterns }}</div>
            </div>
            <div class="stat-card">
                <h3>Total Duplicates</h3>
                <div class="value">{{ stats.total_duplicates }}</div>
            </div>
        </div>
        
        {% if suggestions %}
        <div class="suggestions">
            <h2>🎯 Extraction Suggestions</h2>
            {% for category, items in suggestions.items() %}
                {% if items %}
                <div class="suggestion-category">
                    <h3>{{ category }}</h3>
                    {% for item in items %}
                    <div class="suggestion-item">
                        <div class="suggestion-name">{{ item.name }}</div>
                        <div class="suggestion-detail">Type: {{ item.type }} | Language: {{ item.language }}</div>
                        <div class="suggestion-detail">Occurrences: {{ item.occurrences }} | Similarity: {{ item.similarity }}</div>
                        <div class="suggestion-detail">Repos: {{ item.repos | join(', ') }}</div>
                        <div class="suggestion-detail">Suggested location: {{ item.suggested_location }}</div>
                    </div>
                    {% endfor %}
                </div>
                {% endif %}
            {% endfor %}
        </div>
        {% endif %}
        
        <h2 style="margin: 30px 0 20px 0;">🔍 Duplicate Code Patterns</h2>
        
        {% for group in duplicates %}
        <div class="duplicate-group">
            <div class="duplicate-header">
                <div>
                    <div class="duplicate-title">{{ group.original.name }}</div>
                    <div class="duplicate-meta">
                        <span class="badge badge-similarity">{{ "%.1f"|format(group.similarity * 100) }}% similar</span>
                        <span class="badge badge-occurrences">{{ group.occurrences }} occurrences</span>
                        <span class="badge badge-type">{{ group.original.type }}</span>
                        <span class="badge badge-language">{{ group.original.language }}</span>
                    </div>
                </div>
            </div>
            
            <div class="repos">
                <h4>Found in repositories:</h4>
                {% for repo in group.repos %}
                <span class="repo-tag">{{ repo }}</span>
                {% endfor %}
            </div>
            
            <button class="toggle-code" onclick="toggleCode('group-{{ loop.index }}')">
                Show Code Locations
            </button>
            
            <div id="group-{{ loop.index }}" class="code-content">
                <div class="code-locations">
                    <h4>Original:</h4>
                    <div class="code-location">
                        <div class="location-path">{{ group.original.file_path }}</div>
                        <div class="location-lines">Lines {{ group.original.line_start }}-{{ group.original.line_end }}</div>
                        <pre>{{ group.original.code }}</pre>
                    </div>
                    
                    <h4>Duplicates:</h4>
                    {% for duplicate in group.duplicates %}
                    <div class="code-location">
                        <div class="location-path">{{ duplicate.file_path }}</div>
                        <div class="location-lines">Lines {{ duplicate.line_start }}-{{ duplicate.line_end }}</div>
                        <pre>{{ duplicate.code }}</pre>
                    </div>
                    {% endfor %}
                </div>
            </div>
        </div>
        {% endfor %}
        
        <footer>
            Generated by Code Reuse Finder | {{ stats.total_files }} files analyzed
        </footer>
    </div>
    
    <script>
        function toggleCode(id) {
            const element = document.getElementById(id);
            element.classList.toggle('active');
            
            const button = element.previousElementSibling;
            if (element.classList.contains('active')) {
                button.textContent = 'Hide Code Locations';
            } else {
                button.textContent = 'Show Code Locations';
            }
        }
    </script>
</body>
</html>
"""


class HTMLReporter:
    """Generate HTML reports for code reuse analysis."""
    
    @staticmethod
    def generate_report(results: dict, output_path: str):
        """
        Generate an HTML report from analysis results.
        
        Args:
            results: Analysis results dictionary
            output_path: Path where the HTML file should be saved
        """
        duplicates = results['duplicates']
        suggestions = results['suggestions']
        stats = results['stats']
        
        # Prepare data for template
        duplicate_groups = []
        
        for original, dupes, similarity in duplicates:
            all_blocks = [original] + dupes
            
            # Get unique repos
            repos = set()
            for block in all_blocks:
                parts = block.file_path.split('/')
                if 'gabubu-repos' in parts:
                    repo_idx = parts.index('gabubu-repos') + 1
                    if repo_idx < len(parts):
                        repos.add(parts[repo_idx])
            
            duplicate_groups.append({
                'original': original,
                'duplicates': dupes,
                'similarity': similarity,
                'occurrences': len(all_blocks),
                'repos': sorted(list(repos))
            })
        
        # Render template
        template = Template(HTML_TEMPLATE)
        html = template.render(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            threshold=stats['threshold'] * 100,
            stats=stats,
            duplicates=duplicate_groups,
            suggestions=suggestions
        )
        
        # Write to file
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)
        
        return output_path

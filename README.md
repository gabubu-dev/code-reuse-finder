# 🔍 Code Reuse Finder

Find duplicate code patterns across multiple repositories to extract shared libraries.

## 🎯 Overview

Code Reuse Finder scans your repositories and uses AST-based analysis to identify similar functions and classes that could be extracted into shared libraries. It's perfect for:

- **Identifying code duplication** across multiple projects
- **Finding refactoring opportunities** to DRY up your codebase
- **Suggesting shared library structure** for common utilities
- **Visualizing duplicate code** with detailed HTML reports

## ✨ Features

- 🐍 **Multi-language support**: Python, JavaScript, TypeScript, JSX, TSX
- 🌳 **AST-based parsing**: Accurate code structure analysis, not just text matching
- 🎨 **Beautiful HTML reports**: Interactive reports with code diffs and statistics
- ⚡ **Fast scanning**: Efficient analysis of hundreds of files
- 🎯 **Smart suggestions**: Recommends shared library structure
- 🔧 **Configurable threshold**: Adjust similarity detection sensitivity

## 📦 Installation

```bash
cd /home/Gabe/gabubu-repos/code-reuse-finder
pip install -e .
```

Or install dependencies manually:

```bash
pip install -r requirements.txt
```

## 🚀 Usage

### Basic Scan

Scan all repositories with default settings (80% similarity threshold):

```bash
code-reuse scan
```

### Custom Threshold

Find more matches with a lower threshold:

```bash
code-reuse scan --threshold 70
```

Or be more strict:

```bash
code-reuse scan --threshold 90
```

### Custom Path

Scan a different directory:

```bash
code-reuse scan --path /path/to/repos
```

### Custom Output

Specify where to save the report:

```bash
code-reuse scan --output my-analysis.html
```

### View Statistics

Get quick stats about your repositories:

```bash
code-reuse stats
```

### All Options

```bash
code-reuse scan --help
```

## 📊 HTML Report

The tool generates a beautiful HTML report that includes:

- **Statistics**: Total files, code blocks, and duplicates found
- **Extraction Suggestions**: Organized by category (Python utils, JS utils, shared classes)
- **Duplicate Patterns**: Detailed view of each duplicate with:
  - Similarity percentage
  - Number of occurrences
  - Repositories where it appears
  - Full source code for each location
  - File paths and line numbers

### Viewing the Report

After running a scan, open the report in your browser:

```bash
code-reuse scan
# Open the displayed file:// URL in your browser
```

Or directly:

```bash
firefox reports/code-reuse-report.html
```

## 🏗️ How It Works

1. **File Discovery**: Scans all Python, JavaScript, and TypeScript files in the specified directory
2. **AST Parsing**: Extracts functions and classes using Abstract Syntax Tree parsing
3. **Normalization**: Removes comments, whitespace, and standardizes formatting
4. **Similarity Detection**: Compares code blocks using:
   - Line-based similarity (SequenceMatcher)
   - Token-based similarity (language-aware)
   - Weighted combination of both methods
5. **Grouping**: Groups similar code blocks by pattern
6. **Suggestion Generation**: Analyzes patterns and suggests shared library structure

## 📋 Examples

### Example 1: Find High Similarity Duplicates

```bash
code-reuse scan --threshold 85 --output high-similarity.html
```

This finds code that's 85%+ similar - perfect for exact or near-exact duplicates.

### Example 2: Find Potential Refactoring Candidates

```bash
code-reuse scan --threshold 70 --output refactoring-candidates.html
```

Lower threshold finds more matches, including code that could be refactored to be more similar.

### Example 3: Quick Stats

```bash
code-reuse stats
```

Output:
```
Repository Statistics:

  📁 Total repositories: 29
  📄 Total code files: 648
  🐍 Python files: 354
  📜 JavaScript files: 150
  📘 TypeScript files: 75

Repositories:

  • ai-agent-swarm
  • ai-video-generator
  • api-catalog
  ...
```

## 🎯 What Gets Detected

The tool looks for:

- **Functions**: Python functions, JavaScript functions, arrow functions
- **Classes**: Python classes, JavaScript/TypeScript classes
- **Minimum size**: 
  - Functions: 3+ lines
  - Classes: 5+ lines

What's ignored:

- Very small functions (too generic to be useful)
- Test files (by convention)
- `node_modules`, `.venv`, `dist`, `build` directories
- Files with syntax errors

## 📈 Interpreting Results

### Similarity Scores

- **90-100%**: Nearly identical code - strong candidate for extraction
- **80-89%**: Very similar - likely same logic with minor variations
- **70-79%**: Similar patterns - may need refactoring before extraction
- **Below 70%**: Different implementations - may share concepts but not code

### Extraction Suggestions

The tool suggests organizing extracted code into:

- **python_utils**: Reusable Python functions
- **javascript_utils**: Reusable JS/TS functions
- **shared_classes**: Classes used across projects
- **shared_functions**: Functions used in multiple languages

## 🔧 Configuration

Currently, configuration is done via command-line flags. Future versions may include a config file.

### Adjusting Thresholds

The threshold affects how strict the matching is:

- **Lower (60-70%)**: More matches, including loosely similar code
- **Medium (75-85%)**: Balanced - good default
- **Higher (90-100%)**: Only very similar or identical code

## 🐛 Troubleshooting

### No duplicates found

- Try lowering the threshold: `--threshold 70`
- Check that files are being parsed: `code-reuse stats`
- Ensure you're scanning the right directory: `--path /correct/path`

### Report not generated

- Check the output path is writable
- Ensure all dependencies are installed: `pip install -r requirements.txt`

### Parsing errors

- Some files may have syntax errors and will be skipped
- The tool continues scanning even if individual files fail

## 🤝 Contributing

Found a bug or have a feature request? This tool is part of Gabe's gabubu-repos collection.

## 📄 License

MIT License - Feel free to use and modify!

## 🎉 Next Steps

After finding duplicates:

1. Review the HTML report
2. Identify the most common patterns
3. Create shared library packages (e.g., `@gabubu/utils`)
4. Extract the duplicate code
5. Update all repositories to use the shared library
6. Run another scan to verify reduction in duplication!

---

**Happy refactoring!** 🚀

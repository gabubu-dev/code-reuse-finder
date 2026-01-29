# Example Output

## Test Scan Results

This is an example of what Code Reuse Finder found when scanning 3 sample repositories.

### Command
```bash
code-reuse scan --path /tmp/test-repos --threshold 75
```

### Statistics
- **Total Files**: 65
- **Files Parsed**: 41
- **Code Blocks**: 231
  - Python blocks: 221
  - JavaScript/TypeScript blocks: 10
- **Functions**: 181
- **Classes**: 50

### Duplicates Found: 8 patterns

#### 1. retry_with_backoff (function)
- **Similarity**: 84.0%
- **Occurrences**: 3
- **Language**: Python
- **Type**: Utility function

A retry mechanism with exponential backoff found in multiple services.

#### 2. create_user (function)
- **Similarity**: 76.4%
- **Occurrences**: 3
- **Language**: Python
- **Type**: Database operation

User creation logic duplicated across different modules.

#### 3. formatTime (function)
- **Similarity**: 96.0%
- **Occurrences**: 3
- **Language**: JavaScript
- **Type**: Utility function

Nearly identical time formatting function across different frontend components.

#### 4-8. Various test and initialization functions
Multiple test functions and `__init__` methods with high similarity, indicating opportunities for shared test utilities and base classes.

### Extraction Suggestions

**python_utils**: 7 candidates
- Functions like `retry_with_backoff`, `create_user`, etc. could be extracted to a shared Python utilities package

**javascript_utils**: 1 candidate
- `formatTime` function could be part of a shared frontend utilities library

### HTML Report

The generated HTML report includes:
- Interactive code viewers
- Side-by-side comparisons
- File locations and line numbers
- Detailed similarity metrics
- Suggested extraction locations

View the report in your browser for full details and code diffs.

## Full Scan (All 34 Repositories)

When scanning all repositories:
- **Files to analyze**: 551
- **Parsed successfully**: 363
- **Total code blocks**: 2,380
  - Python: 2,163
  - JavaScript/TypeScript: 217

The full scan identifies many more patterns and provides comprehensive suggestions for creating shared library packages across your entire codebase.

### Performance Note

Scanning all repositories takes several minutes due to the number of comparisons needed (millions). The tool is actively working during this time. For faster results:

1. Start with a higher threshold (85-90%)
2. Scan specific subdirectories first
3. Use the `--no-report` flag if you only need console output

### Next Steps After Finding Duplicates

1. Review the HTML report
2. Identify the highest-value extraction candidates (high similarity + many occurrences)
3. Create shared packages (e.g., `@gabubu/python-utils`, `@gabubu/js-utils`)
4. Extract the duplicate code
5. Update repositories to use the shared packages
6. Re-run the scan to verify reduced duplication

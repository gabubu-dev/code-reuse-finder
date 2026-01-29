"""
Code parser for extracting functions and classes from Python and JavaScript/TypeScript files.
Uses AST parsing for accurate code structure extraction.
"""
import ast
import re
from pathlib import Path
from typing import List, Dict, Tuple
from dataclasses import dataclass


@dataclass
class CodeBlock:
    """Represents a code block (function or class)."""
    name: str
    code: str
    type: str  # 'function' or 'class'
    file_path: str
    line_start: int
    line_end: int
    language: str  # 'python', 'javascript', 'typescript'
    
    def __hash__(self):
        return hash((self.file_path, self.line_start, self.name))
    
    def __eq__(self, other):
        return (self.file_path, self.line_start, self.name) == (other.file_path, other.line_start, other.name)


class PythonParser:
    """Parse Python files using AST."""
    
    @staticmethod
    def extract_blocks(file_path: str) -> List[CodeBlock]:
        """Extract functions and classes from a Python file."""
        blocks = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source = f.read()
                lines = source.splitlines()
            
            tree = ast.parse(source)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    # Extract function
                    start_line = node.lineno - 1
                    end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line + 1
                    code = '\n'.join(lines[start_line:end_line])
                    
                    # Skip very small functions (< 3 lines)
                    if end_line - start_line >= 3:
                        blocks.append(CodeBlock(
                            name=node.name,
                            code=code,
                            type='function',
                            file_path=file_path,
                            line_start=node.lineno,
                            line_end=end_line,
                            language='python'
                        ))
                
                elif isinstance(node, ast.ClassDef):
                    # Extract class
                    start_line = node.lineno - 1
                    end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line + 1
                    code = '\n'.join(lines[start_line:end_line])
                    
                    # Skip very small classes (< 5 lines)
                    if end_line - start_line >= 5:
                        blocks.append(CodeBlock(
                            name=node.name,
                            code=code,
                            type='class',
                            file_path=file_path,
                            line_start=node.lineno,
                            line_end=end_line,
                            language='python'
                        ))
        
        except (SyntaxError, UnicodeDecodeError, Exception) as e:
            # Skip files with syntax errors or encoding issues
            pass
        
        return blocks


class JavaScriptParser:
    """Parse JavaScript/TypeScript files using regex patterns."""
    
    @staticmethod
    def extract_blocks(file_path: str) -> List[CodeBlock]:
        """Extract functions and classes from JS/TS files."""
        blocks = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source = f.read()
                lines = source.splitlines()
            
            # Detect language
            lang = 'typescript' if file_path.endswith(('.ts', '.tsx')) else 'javascript'
            
            # Pattern for function declarations
            func_pattern = r'(?:export\s+)?(?:async\s+)?function\s+(\w+)\s*\([^)]*\)\s*\{'
            # Pattern for arrow functions assigned to const/let/var
            arrow_pattern = r'(?:export\s+)?(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>\s*\{'
            # Pattern for class declarations
            class_pattern = r'(?:export\s+)?class\s+(\w+)(?:\s+extends\s+\w+)?\s*\{'
            
            # Find functions
            for match in re.finditer(func_pattern, source):
                name = match.group(1)
                start_pos = match.start()
                start_line = source[:start_pos].count('\n')
                
                # Find matching closing brace
                end_line = JavaScriptParser._find_closing_brace(lines, start_line)
                if end_line and end_line - start_line >= 3:
                    code = '\n'.join(lines[start_line:end_line + 1])
                    blocks.append(CodeBlock(
                        name=name,
                        code=code,
                        type='function',
                        file_path=file_path,
                        line_start=start_line + 1,
                        line_end=end_line + 1,
                        language=lang
                    ))
            
            # Find arrow functions
            for match in re.finditer(arrow_pattern, source):
                name = match.group(1)
                start_pos = match.start()
                start_line = source[:start_pos].count('\n')
                
                end_line = JavaScriptParser._find_closing_brace(lines, start_line)
                if end_line and end_line - start_line >= 3:
                    code = '\n'.join(lines[start_line:end_line + 1])
                    blocks.append(CodeBlock(
                        name=name,
                        code=code,
                        type='function',
                        file_path=file_path,
                        line_start=start_line + 1,
                        line_end=end_line + 1,
                        language=lang
                    ))
            
            # Find classes
            for match in re.finditer(class_pattern, source):
                name = match.group(1)
                start_pos = match.start()
                start_line = source[:start_pos].count('\n')
                
                end_line = JavaScriptParser._find_closing_brace(lines, start_line)
                if end_line and end_line - start_line >= 5:
                    code = '\n'.join(lines[start_line:end_line + 1])
                    blocks.append(CodeBlock(
                        name=name,
                        code=code,
                        type='class',
                        file_path=file_path,
                        line_start=start_line + 1,
                        line_end=end_line + 1,
                        language=lang
                    ))
        
        except (UnicodeDecodeError, Exception) as e:
            pass
        
        return blocks
    
    @staticmethod
    def _find_closing_brace(lines: List[str], start_line: int) -> int:
        """Find the line number of the closing brace for a code block."""
        brace_count = 0
        started = False
        
        for i in range(start_line, min(start_line + 1000, len(lines))):  # Limit search to 1000 lines
            line = lines[i]
            for char in line:
                if char == '{':
                    brace_count += 1
                    started = True
                elif char == '}':
                    brace_count -= 1
                    if started and brace_count == 0:
                        return i
        
        return None


class CodeParser:
    """Main parser that delegates to language-specific parsers."""
    
    PYTHON_EXTENSIONS = {'.py'}
    JAVASCRIPT_EXTENSIONS = {'.js', '.jsx', '.ts', '.tsx'}
    
    @staticmethod
    def parse_file(file_path: str) -> List[CodeBlock]:
        """Parse a file and extract code blocks."""
        path = Path(file_path)
        ext = path.suffix
        
        if ext in CodeParser.PYTHON_EXTENSIONS:
            return PythonParser.extract_blocks(file_path)
        elif ext in CodeParser.JAVASCRIPT_EXTENSIONS:
            return JavaScriptParser.extract_blocks(file_path)
        else:
            return []
    
    @staticmethod
    def should_parse(file_path: str) -> bool:
        """Check if a file should be parsed."""
        path = Path(file_path)
        ext = path.suffix
        
        # Check extension
        if ext not in CodeParser.PYTHON_EXTENSIONS | CodeParser.JAVASCRIPT_EXTENSIONS:
            return False
        
        # Skip common directories to ignore
        parts = path.parts
        ignore_dirs = {'node_modules', '.venv', 'venv', 'env', '__pycache__', 
                      'dist', 'build', '.git', 'coverage', '.next'}
        
        for part in parts:
            if part in ignore_dirs:
                return False
        
        return True

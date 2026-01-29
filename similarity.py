"""
Similarity detection for code blocks using multiple techniques:
1. Normalized code comparison (remove whitespace, comments)
2. Token-based similarity (SequenceMatcher)
3. Structural similarity (AST-based for Python)
"""
import re
import ast
from difflib import SequenceMatcher
from typing import List, Tuple, Set
from code_parser import CodeBlock


class CodeNormalizer:
    """Normalize code for comparison."""
    
    @staticmethod
    def normalize(code: str, language: str) -> str:
        """Normalize code by removing comments, extra whitespace, etc."""
        # Remove comments
        if language == 'python':
            # Remove Python comments
            code = re.sub(r'#.*$', '', code, flags=re.MULTILINE)
            # Remove docstrings
            code = re.sub(r'""".*?"""', '', code, flags=re.DOTALL)
            code = re.sub(r"'''.*?'''", '', code, flags=re.DOTALL)
        else:
            # Remove JS/TS comments
            code = re.sub(r'//.*$', '', code, flags=re.MULTILINE)
            code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
        
        # Normalize whitespace
        lines = [line.strip() for line in code.split('\n')]
        lines = [line for line in lines if line]  # Remove empty lines
        
        return '\n'.join(lines)
    
    @staticmethod
    def extract_tokens(code: str) -> List[str]:
        """Extract meaningful tokens from code."""
        # Split on non-alphanumeric characters
        tokens = re.findall(r'\w+', code)
        # Filter out very short tokens and numbers
        tokens = [t for t in tokens if len(t) > 2 and not t.isdigit()]
        return tokens


class SimilarityDetector:
    """Detect similar code blocks."""
    
    def __init__(self, threshold: float = 0.8):
        """
        Initialize the detector.
        
        Args:
            threshold: Similarity threshold (0.0 to 1.0)
        """
        self.threshold = threshold
    
    def calculate_similarity(self, block1: CodeBlock, block2: CodeBlock) -> float:
        """
        Calculate similarity between two code blocks.
        
        Returns:
            Similarity score (0.0 to 1.0)
        """
        # Don't compare blocks from the same file at the same location
        if block1.file_path == block2.file_path and block1.line_start == block2.line_start:
            return 0.0
        
        # Different types or languages are less likely to be similar
        if block1.type != block2.type:
            return 0.0
        
        # Normalize code
        norm1 = CodeNormalizer.normalize(block1.code, block1.language)
        norm2 = CodeNormalizer.normalize(block2.code, block2.language)
        
        # Calculate line-based similarity
        line_similarity = SequenceMatcher(None, norm1, norm2).ratio()
        
        # Calculate token-based similarity
        tokens1 = CodeNormalizer.extract_tokens(norm1)
        tokens2 = CodeNormalizer.extract_tokens(norm2)
        
        if not tokens1 or not tokens2:
            return 0.0
        
        token_similarity = SequenceMatcher(None, tokens1, tokens2).ratio()
        
        # Combine scores (weighted average)
        combined_score = (line_similarity * 0.6) + (token_similarity * 0.4)
        
        return combined_score
    
    def find_duplicates(self, blocks: List[CodeBlock]) -> List[Tuple[CodeBlock, List[CodeBlock], float]]:
        """
        Find duplicate code blocks.
        
        Returns:
            List of (original_block, duplicate_blocks, similarity_score) tuples
        """
        # Group blocks by language and type for faster comparison
        from collections import defaultdict
        grouped = defaultdict(list)
        
        for block in blocks:
            key = (block.language, block.type)
            grouped[key].append(block)
        
        duplicates = []
        processed = set()
        
        # Only compare blocks within the same group
        for group_key, group_blocks in grouped.items():
            for i, block1 in enumerate(group_blocks):
                if block1 in processed:
                    continue
                
                similar_blocks = []
                
                for j in range(i + 1, len(group_blocks)):
                    block2 = group_blocks[j]
                    
                    if block2 in processed:
                        continue
                    
                    # Quick size check - skip if sizes are very different
                    size1 = len(block1.code)
                    size2 = len(block2.code)
                    size_ratio = min(size1, size2) / max(size1, size2) if max(size1, size2) > 0 else 0
                    
                    if size_ratio < 0.5:  # If one is less than half the size of the other, skip
                        continue
                    
                    similarity = self.calculate_similarity(block1, block2)
                    
                    if similarity >= self.threshold:
                        similar_blocks.append((block2, similarity))
                
                if similar_blocks:
                    # Sort by similarity (highest first)
                    similar_blocks.sort(key=lambda x: x[1], reverse=True)
                    
                    # Mark all similar blocks as processed
                    processed.add(block1)
                    for block, _ in similar_blocks:
                        processed.add(block)
                    
                    # Store result
                    avg_similarity = sum(s for _, s in similar_blocks) / len(similar_blocks)
                    duplicate_blocks = [block for block, _ in similar_blocks]
                    
                    duplicates.append((block1, duplicate_blocks, avg_similarity))
        
        # Sort by number of duplicates (most duplicates first)
        duplicates.sort(key=lambda x: len(x[1]), reverse=True)
        
        return duplicates
    
    def group_by_pattern(self, duplicates: List[Tuple[CodeBlock, List[CodeBlock], float]]) -> dict:
        """
        Group duplicates by common patterns.
        
        Returns:
            Dictionary mapping pattern names to lists of duplicate groups
        """
        patterns = {}
        
        for original, dupes, similarity in duplicates:
            # Create a pattern key based on the function/class name
            pattern_key = f"{original.type}_{original.name}"
            
            if pattern_key not in patterns:
                patterns[pattern_key] = []
            
            patterns[pattern_key].append((original, dupes, similarity))
        
        return patterns


class ExtractionSuggester:
    """Suggest shared library structure for extracted code."""
    
    @staticmethod
    def suggest_extraction(duplicates: List[Tuple[CodeBlock, List[CodeBlock], float]]) -> dict:
        """
        Suggest how to extract duplicates into shared libraries.
        
        Returns:
            Dictionary with extraction suggestions
        """
        suggestions = {
            'python_utils': [],
            'javascript_utils': [],
            'shared_classes': [],
            'shared_functions': []
        }
        
        for original, dupes, similarity in duplicates:
            all_blocks = [original] + dupes
            
            # Determine the best category
            if original.language == 'python':
                if original.type == 'class':
                    category = 'shared_classes'
                else:
                    category = 'python_utils'
            else:
                category = 'javascript_utils'
            
            # Count repositories
            repos = set()
            for block in all_blocks:
                # Extract repo name from path
                parts = block.file_path.split('/')
                if 'gabubu-repos' in parts:
                    repo_idx = parts.index('gabubu-repos') + 1
                    if repo_idx < len(parts):
                        repos.add(parts[repo_idx])
            
            suggestions[category].append({
                'name': original.name,
                'type': original.type,
                'language': original.language,
                'occurrences': len(all_blocks),
                'repos': sorted(list(repos)),
                'similarity': f"{similarity * 100:.1f}%",
                'suggested_location': f"{category}/{original.name}.{'py' if original.language == 'python' else 'js'}"
            })
        
        return suggestions

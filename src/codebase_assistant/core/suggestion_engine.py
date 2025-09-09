"""
Suggestion engine for code improvements and debugging hints
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from .parser import ParsedFile, FunctionInfo, ClassInfo


@dataclass
class Suggestion:
    """A code improvement suggestion"""
    type: str
    category: str
    severity: str
    title: str
    description: str
    suggestion: str
    impact: str
    files: List[str]
    lines: Optional[str] = None


class SuggestionEngine:
    """Generates improvement suggestions for codebases"""
    
    def __init__(self):
        self.suggestion_rules = self._initialize_suggestion_rules()
    
    def generate_suggestions(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any], suggestion_type: str = 'all') -> str:
        """Generate improvement suggestions for the codebase"""
        suggestions = []
        
        if suggestion_type in ['performance', 'all']:
            suggestions.extend(self._generate_performance_suggestions(parsed_files, dependencies))
        
        if suggestion_type in ['security', 'all']:
            suggestions.extend(self._generate_security_suggestions(parsed_files, dependencies))
        
        if suggestion_type in ['style', 'all']:
            suggestions.extend(self._generate_style_suggestions(parsed_files, dependencies))
        
        if suggestion_type == 'all':
            suggestions.extend(self._generate_architecture_suggestions(parsed_files, dependencies))
            suggestions.extend(self._generate_maintainability_suggestions(parsed_files, dependencies))
        
        return self._format_suggestions(suggestions, suggestion_type)
    
    def _initialize_suggestion_rules(self) -> Dict[str, Dict[str, Any]]:
        """Initialize suggestion rules and patterns"""
        return {
            'performance': {
                'large_files': {'threshold': 500, 'severity': 'medium'},
                'complex_functions': {'threshold': 10, 'severity': 'high'},
                'deep_nesting': {'threshold': 4, 'severity': 'medium'},
                'long_parameter_lists': {'threshold': 5, 'severity': 'low'}
            },
            'security': {
                'eval_usage': {'severity': 'high'},
                'exec_usage': {'severity': 'high'},
                'pickle_usage': {'severity': 'medium'},
                'hardcoded_secrets': {'severity': 'high'},
                'sql_injection': {'severity': 'high'}
            },
            'style': {
                'naming_conventions': {'severity': 'low'},
                'code_duplication': {'severity': 'medium'},
                'magic_numbers': {'severity': 'low'},
                'long_lines': {'threshold': 120, 'severity': 'low'},
                'missing_docstrings': {'severity': 'low'}
            }
        }
    
    def _generate_performance_suggestions(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any]) -> List[Suggestion]:
        """Generate performance-related suggestions"""
        suggestions = []
        
        # Check for large files
        for file in parsed_files:
            if file.parsed and file.lines > self.suggestion_rules['performance']['large_files']['threshold']:
                suggestions.append(Suggestion(
                    type='Performance',
                    category='File Size',
                    severity=self.suggestion_rules['performance']['large_files']['severity'],
                    title='Large File Detected',
                    description=f'File {file.path} has {file.lines} lines',
                    suggestion='Consider breaking this file into smaller, more focused modules',
                    impact='Improved maintainability and faster compilation',
                    files=[file.path]
                ))
        
        # Check for complex functions
        for file in parsed_files:
            if file.parsed and file.functions:
                for func in file.functions:
                    if func.complexity > self.suggestion_rules['performance']['complex_functions']['threshold']:
                        suggestions.append(Suggestion(
                            type='Performance',
                            category='Function Complexity',
                            severity=self.suggestion_rules['performance']['complex_functions']['severity'],
                            title='High Complexity Function',
                            description=f'Function {func.name} has cyclomatic complexity of {func.complexity}',
                            suggestion='Break this function into smaller, single-purpose functions',
                            impact='Improved readability and testability',
                            files=[file.path],
                            lines=f'{func.start_line}-{func.end_line}'
                        ))
        
        # Check for long parameter lists
        for file in parsed_files:
            if file.parsed and file.functions:
                for func in file.functions:
                    if len(func.parameters) > self.suggestion_rules['performance']['long_parameter_lists']['threshold']:
                        suggestions.append(Suggestion(
                            type='Performance',
                            category='Function Design',
                            severity=self.suggestion_rules['performance']['long_parameter_lists']['severity'],
                            title='Long Parameter List',
                            description=f'Function {func.name} has {len(func.parameters)} parameters',
                            suggestion='Consider using a dataclass or dictionary for multiple parameters',
                            impact='Improved function usability and maintainability',
                            files=[file.path],
                            lines=f'{func.start_line}-{func.end_line}'
                        ))
        
        return suggestions
    
    def _generate_security_suggestions(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any]) -> List[Suggestion]:
        """Generate security-related suggestions"""
        suggestions = []
        
        for file in parsed_files:
            if file.parsed and file.content:
                # Check for eval usage
                if 'eval(' in file.content:
                    suggestions.append(Suggestion(
                        type='Security',
                        category='Code Injection',
                        severity=self.suggestion_rules['security']['eval_usage']['severity'],
                        title='Eval Usage Detected',
                        description=f'File {file.path} contains eval() usage',
                        suggestion='Replace eval() with safer alternatives like ast.literal_eval() or proper parsing',
                        impact='Prevents code injection vulnerabilities',
                        files=[file.path]
                    ))
                
                # Check for exec usage
                if 'exec(' in file.content:
                    suggestions.append(Suggestion(
                        type='Security',
                        category='Code Injection',
                        severity=self.suggestion_rules['security']['exec_usage']['severity'],
                        title='Exec Usage Detected',
                        description=f'File {file.path} contains exec() usage',
                        suggestion='Replace exec() with safer alternatives or remove if not necessary',
                        impact='Prevents code injection vulnerabilities',
                        files=[file.path]
                    ))
                
                # Check for pickle usage
                if 'pickle.' in file.content or 'import pickle' in file.content:
                    suggestions.append(Suggestion(
                        type='Security',
                        category='Deserialization',
                        severity=self.suggestion_rules['security']['pickle_usage']['severity'],
                        title='Pickle Usage Detected',
                        description=f'File {file.path} uses pickle module',
                        suggestion='Consider using safer serialization formats like JSON or use pickle with proper validation',
                        impact='Prevents deserialization attacks',
                        files=[file.path]
                    ))
                
                # Check for potential hardcoded secrets
                secret_patterns = [
                    r'password\s*=\s*["\'][^"\']+["\']',
                    r'api[_-]?key\s*=\s*["\'][^"\']+["\']',
                    r'secret\s*=\s*["\'][^"\']+["\']',
                    r'token\s*=\s*["\'][^"\']+["\']',
                    r'private[_-]?key\s*=\s*["\'][^"\']+["\']'
                ]
                
                for pattern in secret_patterns:
                    if self._search_pattern(file.content, pattern):
                        suggestions.append(Suggestion(
                            type='Security',
                            category='Secret Management',
                            severity=self.suggestion_rules['security']['hardcoded_secrets']['severity'],
                            title='Potential Hardcoded Secret',
                            description=f'File {file.path} may contain hardcoded secrets',
                            suggestion='Move secrets to environment variables or secure configuration files',
                            impact='Prevents secret exposure in source code',
                            files=[file.path]
                        ))
                        break
                
                # Check for SQL injection patterns
                sql_patterns = [
                    r'execute\s*\(\s*["\'].*%s.*["\']',
                    r'execute\s*\(\s*f["\'].*\{.*\}.*["\']',
                    r'query\s*=\s*["\'].*\+.*["\']'
                ]
                
                for pattern in sql_patterns:
                    if self._search_pattern(file.content, pattern):
                        suggestions.append(Suggestion(
                            type='Security',
                            category='SQL Injection',
                            severity=self.suggestion_rules['security']['sql_injection']['severity'],
                            title='Potential SQL Injection',
                            description=f'File {file.path} may contain SQL injection vulnerabilities',
                            suggestion='Use parameterized queries or ORM methods instead of string concatenation',
                            impact='Prevents SQL injection attacks',
                            files=[file.path]
                        ))
                        break
        
        return suggestions
    
    def _generate_style_suggestions(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any]) -> List[Suggestion]:
        """Generate style-related suggestions"""
        suggestions = []
        
        for file in parsed_files:
            if file.parsed:
                # Check for naming convention issues
                if file.functions:
                    for func in file.functions:
                        if not self._is_valid_function_name(func.name):
                            suggestions.append(Suggestion(
                                type='Style',
                                category='Naming Conventions',
                                severity=self.suggestion_rules['style']['naming_conventions']['severity'],
                                title='Function Naming Convention',
                                description=f'Function {func.name} doesn\'t follow snake_case convention',
                                suggestion='Use snake_case for function names (e.g., get_user_data)',
                                impact='Improved code consistency and readability',
                                files=[file.path],
                                lines=f'{func.start_line}-{func.end_line}'
                            ))
                
                if file.classes:
                    for cls in file.classes:
                        if not self._is_valid_class_name(cls.name):
                            suggestions.append(Suggestion(
                                type='Style',
                                category='Naming Conventions',
                                severity=self.suggestion_rules['style']['naming_conventions']['severity'],
                                title='Class Naming Convention',
                                description=f'Class {cls.name} doesn\'t follow PascalCase convention',
                                suggestion='Use PascalCase for class names (e.g., UserService)',
                                impact='Improved code consistency and readability',
                                files=[file.path],
                                lines=f'{cls.start_line}-{cls.end_line}'
                            ))
                
                # Check for missing docstrings
                missing_docstrings = []
                for func in file.functions:
                    if not func.docstring:
                        missing_docstrings.append(func.name)
                
                if missing_docstrings:
                    suggestions.append(Suggestion(
                        type='Style',
                        category='Documentation',
                        severity=self.suggestion_rules['style']['missing_docstrings']['severity'],
                        title='Missing Function Documentation',
                        description=f'{len(missing_docstrings)} functions in {file.path} lack docstrings',
                        suggestion='Add docstrings to document function purpose, parameters, and return values',
                        impact='Improved code understanding and maintainability',
                        files=[file.path]
                    ))
                
                # Check for long lines
                if file.content:
                    lines = file.content.split('\n')
                    long_lines = []
                    for i, line in enumerate(lines, 1):
                        if len(line) > self.suggestion_rules['style']['long_lines']['threshold']:
                            long_lines.append(i)
                    
                    if long_lines:
                        suggestions.append(Suggestion(
                            type='Style',
                            category='Line Length',
                            severity=self.suggestion_rules['style']['long_lines']['severity'],
                            title='Long Lines Detected',
                            description=f'File {file.path} has {len(long_lines)} lines longer than {self.suggestion_rules["style"]["long_lines"]["threshold"]} characters',
                            suggestion='Break long lines for better readability',
                            impact='Improved code readability and maintainability',
                            files=[file.path]
                        ))
        
        return suggestions
    
    def _generate_architecture_suggestions(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any]) -> List[Suggestion]:
        """Generate architecture-related suggestions"""
        suggestions = []
        
        # Check for circular dependencies
        if dependencies.get('circular'):
            for cycle in dependencies['circular']:
                suggestions.append(Suggestion(
                    type='Architecture',
                    category='Dependency Management',
                    severity='high',
                    title='Circular Dependency Detected',
                    description=f'Circular dependency found: {" → ".join(cycle)}',
                    suggestion='Refactor to break the circular dependency by introducing an abstraction layer',
                    impact='Prevents runtime errors and improves maintainability',
                    files=cycle
                ))
        
        # Check for high coupling
        if dependencies.get('coupling', {}).get('high'):
            for high_coupling in dependencies['coupling']['high']:
                suggestions.append(Suggestion(
                    type='Architecture',
                    category='Coupling',
                    severity='medium',
                    title='High Coupling Detected',
                    description=f'File {high_coupling.file} has high coupling ({high_coupling.total_coupling} connections)',
                    suggestion='Reduce coupling by using dependency injection or event-driven architecture',
                    impact='Improved modularity and testability',
                    files=[high_coupling.file]
                ))
        
        # Check for missing entry points
        if dependencies.get('workflows', {}).get('entry_points') == []:
            suggestions.append(Suggestion(
                type='Architecture',
                category='Structure',
                severity='medium',
                title='No Clear Entry Points',
                description='No clear entry points identified in the codebase',
                suggestion='Define clear entry points (main files, __main__.py) for better organization',
                impact='Improved code organization and easier navigation',
                files=[]
            ))
        
        return suggestions
    
    def _generate_maintainability_suggestions(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any]) -> List[Suggestion]:
        """Generate maintainability-related suggestions"""
        suggestions = []
        
        # Check for code duplication
        duplicated_code = self._find_code_duplication(parsed_files)
        for duplication in duplicated_code:
            suggestions.append(Suggestion(
                type='Maintainability',
                category='Code Duplication',
                severity='medium',
                title='Code Duplication Detected',
                description=f'Similar code found in {len(duplication["files"])} files',
                suggestion='Extract common code into shared utilities or base classes',
                impact='Reduced maintenance burden and improved consistency',
                files=duplication['files']
            ))
        
        return suggestions
    
    def _format_suggestions(self, suggestions: List[Suggestion], suggestion_type: str) -> str:
        """Format suggestions for display"""
        if not suggestions:
            return f"🎉 Great job! No {suggestion_type} issues found in your codebase."
        
        grouped_suggestions = self._group_suggestions_by_type(suggestions)
        
        output = f"# Code Improvement Suggestions ({suggestion_type.upper()})\n\n"
        output += f"Found {len(suggestions)} suggestions across {len(grouped_suggestions)} categories.\n\n"
        
        for category, category_suggestions in grouped_suggestions.items():
            output += f"## {category}\n\n"
            
            for suggestion in category_suggestions:
                output += f"### {suggestion.title} ({suggestion.severity.upper()})\n\n"
                output += f"**Description:** {suggestion.description}\n\n"
                output += f"**Suggestion:** {suggestion.suggestion}\n\n"
                output += f"**Impact:** {suggestion.impact}\n\n"
                
                if suggestion.files:
                    output += f"**Files:** {', '.join(suggestion.files)}\n"
                    if suggestion.lines:
                        output += f"**Lines:** {suggestion.lines}\n"
                    output += "\n"
                
                output += "---\n\n"
        
        return output
    
    def _group_suggestions_by_type(self, suggestions: List[Suggestion]) -> Dict[str, List[Suggestion]]:
        """Group suggestions by type"""
        grouped = {}
        
        for suggestion in suggestions:
            if suggestion.type not in grouped:
                grouped[suggestion.type] = []
            grouped[suggestion.type].append(suggestion)
        
        return grouped
    
    def _search_pattern(self, content: str, pattern: str) -> bool:
        """Search for pattern in content"""
        import re
        return bool(re.search(pattern, content, re.IGNORECASE))
    
    def _is_valid_function_name(self, name: str) -> bool:
        """Check if function name follows snake_case convention"""
        return bool(re.match(r'^[a-z][a-z0-9_]*$', name))
    
    def _is_valid_class_name(self, name: str) -> bool:
        """Check if class name follows PascalCase convention"""
        return bool(re.match(r'^[A-Z][a-zA-Z0-9]*$', name))
    
    def _find_code_duplication(self, parsed_files: List[ParsedFile]) -> List[Dict[str, Any]]:
        """Find code duplication patterns"""
        duplications = []
        function_signatures = {}
        
        for file in parsed_files:
            if file.parsed and file.functions:
                for func in file.functions:
                    signature = self._create_function_signature(func)
                    if signature in function_signatures:
                        function_signatures[signature].append(file.path)
                    else:
                        function_signatures[signature] = [file.path]
        
        for signature, files in function_signatures.items():
            if len(files) > 1:
                duplications.append({
                    'signature': signature,
                    'files': files
                })
        
        return duplications
    
    def _create_function_signature(self, func: FunctionInfo) -> str:
        """Create a signature for function comparison"""
        return f"{func.name}({len(func.parameters)})"

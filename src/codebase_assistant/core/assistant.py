"""
Main CodeBase Assistant class - orchestrates all analysis components
"""

from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

from .parser import CodeParser, ParsedFile
from .dependency_analyzer import DependencyAnalyzer
from .question_answerer import QuestionAnswerer
from .suggestion_engine import SuggestionEngine
from .filesystem import FileSystem
from ..utils.report_generator import ReportGenerator


class CodeBaseAssistant:
    """Main assistant class that orchestrates codebase analysis"""
    
    def __init__(self):
        self.parser = CodeParser()
        self.dependency_analyzer = DependencyAnalyzer()
        self.question_answerer = QuestionAnswerer()
        self.suggestion_engine = SuggestionEngine()
        self.filesystem = FileSystem()
        self.report_generator = ReportGenerator()
    
    def analyze_codebase(self, codebase_path: Path) -> Dict[str, Any]:
        """Analyze a codebase and generate comprehensive insights"""
        print("📁 Scanning codebase structure...")
        files = self.filesystem.scan_codebase(codebase_path)
        
        print("🔍 Parsing code files...")
        parsed_files = self.parser.parse_files(files)
        
        print("🔗 Analyzing dependencies...")
        dependencies = self.dependency_analyzer.analyze(parsed_files)
        
        print("📊 Generating insights...")
        insights = self._generate_insights(parsed_files, dependencies)
        
        return {
            'metadata': {
                'analyzed_at': datetime.now().isoformat(),
                'codebase_path': str(codebase_path),
                'total_files': len(files),
                'parsed_files': len([f for f in parsed_files if f.parsed])
            },
            'structure': self._analyze_structure(parsed_files),
            'dependencies': dependencies,
            'insights': insights,
            'statistics': self._generate_statistics(parsed_files)
        }
    
    def ask_question(self, codebase_path: Path, question: str, include_citations: bool = False) -> str:
        """Ask a question about the codebase"""
        files = self.filesystem.scan_codebase(codebase_path)
        parsed_files = self.parser.parse_files(files)
        dependencies = self.dependency_analyzer.analyze(parsed_files)
        
        return self.question_answerer.answer(question, parsed_files, dependencies, include_citations=include_citations)
    
    def get_suggestions(self, codebase_path: Path, suggestion_type: str = 'all') -> str:
        """Get improvement suggestions for the codebase"""
        files = self.filesystem.scan_codebase(codebase_path)
        parsed_files = self.parser.parse_files(files)
        dependencies = self.dependency_analyzer.analyze(parsed_files)
        
        return self.suggestion_engine.generate_suggestions(parsed_files, dependencies, suggestion_type)
    
    def save_analysis(self, analysis: Dict[str, Any], output_path: Path, format_type: str = 'markdown') -> None:
        """Save analysis results to a file"""
        if format_type == 'json':
            import json
            content = json.dumps(analysis, indent=2, default=str)
        elif format_type == 'html':
            content = self.report_generator.generate_html_report(analysis)
        else:  # markdown
            content = self.report_generator.generate_markdown_report(analysis)
        
        self.filesystem.write_file(output_path, content)
    
    def _generate_insights(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights from parsed files and dependencies"""
        return {
            'architecture': self._analyze_architecture(parsed_files, dependencies),
            'complexity': self._analyze_complexity(parsed_files),
            'patterns': self._identify_patterns(parsed_files),
            'potential_issues': self._identify_potential_issues(parsed_files, dependencies)
        }
    
    def _analyze_structure(self, parsed_files: List[ParsedFile]) -> Dict[str, Any]:
        """Analyze codebase structure"""
        structure = {
            'modules': {},
            'classes': [],
            'functions': [],
            'exports': [],
            'imports': []
        }
        
        for file in parsed_files:
            if file.parsed:
                structure['modules'][file.path] = {
                    'classes': len(file.classes),
                    'functions': len(file.functions),
                    'exports': len(file.exports),
                    'imports': len(file.imports)
                }
                
                structure['classes'].extend(file.classes)
                structure['functions'].extend(file.functions)
                structure['exports'].extend(file.exports)
                structure['imports'].extend(file.imports)
        
        return structure
    
    def _analyze_architecture(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze architecture patterns"""
        return {
            'layers': self._identify_layers(parsed_files),
            'coupling': self._analyze_coupling(dependencies),
            'cohesion': self._analyze_cohesion(parsed_files),
            'design_patterns': self._identify_design_patterns(parsed_files)
        }
    
    def _analyze_complexity(self, parsed_files: List[ParsedFile]) -> Dict[str, Any]:
        """Analyze code complexity"""
        complexity = {
            'cyclomatic': 0,
            'cognitive': 0,
            'maintainability': 0,
            'hotspots': []
        }
        
        for file in parsed_files:
            if file.parsed:
                for func in file.functions:
                    complexity['cyclomatic'] += func.complexity
                    complexity['cognitive'] += func.cognitive_complexity
        
        return complexity
    
    def _identify_patterns(self, parsed_files: List[ParsedFile]) -> List[Dict[str, Any]]:
        """Identify common patterns in the codebase"""
        patterns = []
        
        # Identify common patterns like singletons, factories, etc.
        for file in parsed_files:
            if file.parsed and file.classes:
                for cls in file.classes:
                    # Check for singleton pattern
                    if any(method.name == 'get_instance' for method in cls.methods):
                        patterns.append({
                            'type': 'Singleton',
                            'location': file.path,
                            'class': cls.name
                        })
                    
                    # Check for factory pattern
                    if 'factory' in cls.name.lower():
                        patterns.append({
                            'type': 'Factory',
                            'location': file.path,
                            'class': cls.name
                        })
        
        return patterns
    
    def _identify_potential_issues(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify potential issues in the codebase"""
        issues = []
        
        # Check for circular dependencies
        if dependencies.get('circular'):
            issues.append({
                'type': 'Circular Dependency',
                'severity': 'high',
                'description': 'Circular dependencies detected',
                'details': dependencies['circular']
            })
        
        # Check for large files
        for file in parsed_files:
            if file.parsed and file.lines > 500:
                issues.append({
                    'type': 'Large File',
                    'severity': 'medium',
                    'description': f'File {file.path} has {file.lines} lines',
                    'suggestion': 'Consider breaking into smaller modules'
                })
        
        # Check for complex functions
        for file in parsed_files:
            if file.parsed:
                for func in file.functions:
                    if func.complexity > 10:
                        issues.append({
                            'type': 'High Complexity Function',
                            'severity': 'medium',
                            'description': f'Function {func.name} has complexity {func.complexity}',
                            'suggestion': 'Consider breaking into smaller functions'
                        })
        
        return issues
    
    def _generate_statistics(self, parsed_files: List[ParsedFile]) -> Dict[str, Any]:
        """Generate statistics about the codebase"""
        stats = {
            'total_lines': 0,
            'total_classes': 0,
            'total_functions': 0,
            'total_files': len(parsed_files),
            'languages': {},
            'average_file_size': 0
        }
        
        for file in parsed_files:
            stats['total_lines'] += file.lines
            stats['total_classes'] += len(file.classes)
            stats['total_functions'] += len(file.functions)
            
            language = file.language
            stats['languages'][language] = stats['languages'].get(language, 0) + 1
        
        if stats['total_files'] > 0:
            stats['average_file_size'] = round(stats['total_lines'] / stats['total_files'])
        
        return stats
    
    def _identify_layers(self, parsed_files: List[ParsedFile]) -> Dict[str, int]:
        """Identify architectural layers"""
        layers = {}
        for file in parsed_files:
            if file.parsed:
                path_parts = Path(file.path).parts
                if len(path_parts) > 1:
                    layer = path_parts[0]
                    layers[layer] = layers.get(layer, 0) + 1
        return layers
    
    def _analyze_coupling(self, dependencies: Dict[str, Any]) -> Dict[str, List[Dict[str, Any]]]:
        """Analyze coupling between modules"""
        coupling = dependencies.get('coupling', {})
        return {
            'high': [{'file': c.file, 'total_coupling': c.total_coupling} for c in coupling.get('high', [])],
            'medium': [{'file': c.file, 'total_coupling': c.total_coupling} for c in coupling.get('medium', [])],
            'low': [{'file': c.file, 'total_coupling': c.total_coupling} for c in coupling.get('low', [])]
        }
    
    def _analyze_cohesion(self, parsed_files: List[ParsedFile]) -> Dict[str, int]:
        """Analyze cohesion of modules"""
        return {
            'high': len([f for f in parsed_files if f.parsed and len(f.functions) > 5]),
            'medium': len([f for f in parsed_files if f.parsed and 2 < len(f.functions) <= 5]),
            'low': len([f for f in parsed_files if f.parsed and len(f.functions) <= 2])
        }
    
    def _identify_design_patterns(self, parsed_files: List[ParsedFile]) -> List[Dict[str, Any]]:
        """Identify design patterns in the codebase"""
        patterns = []
        
        for file in parsed_files:
            if file.parsed:
                # Look for common design pattern indicators
                if any('factory' in cls.name.lower() for cls in file.classes):
                    patterns.append({'type': 'Factory Pattern', 'location': file.path})
                
                if any('observer' in cls.name.lower() for cls in file.classes):
                    patterns.append({'type': 'Observer Pattern', 'location': file.path})
                
                if any('singleton' in cls.name.lower() for cls in file.classes):
                    patterns.append({'type': 'Singleton Pattern', 'location': file.path})
        
        return patterns

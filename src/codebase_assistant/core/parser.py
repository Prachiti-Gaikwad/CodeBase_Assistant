"""
Python AST-based code parser for analyzing Python codebases
"""

import ast
import os
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from .filesystem import FileSystem


@dataclass
class FunctionInfo:
    """Information about a Python function"""
    name: str
    location: str
    start_line: int
    end_line: int
    parameters: List[str] = field(default_factory=list)
    return_annotation: Optional[str] = None
    is_async: bool = False
    is_generator: bool = False
    is_method: bool = False
    is_classmethod: bool = False
    is_staticmethod: bool = False
    parent_class: Optional[str] = None
    decorators: List[str] = field(default_factory=list)
    docstring: Optional[str] = None
    complexity: int = 1
    cognitive_complexity: int = 1
    lines: int = 0


@dataclass
class ClassInfo:
    """Information about a Python class"""
    name: str
    location: str
    start_line: int
    end_line: int
    bases: List[str] = field(default_factory=list)
    methods: List[FunctionInfo] = field(default_factory=list)
    properties: List[str] = field(default_factory=list)
    decorators: List[str] = field(default_factory=list)
    docstring: Optional[str] = None
    is_abstract: bool = False


@dataclass
class ImportInfo:
    """Information about Python imports"""
    module: str
    names: List[str] = field(default_factory=list)
    alias: Optional[str] = None
    is_from_import: bool = False
    level: int = 0  # For relative imports


@dataclass
class ParsedFile:
    """Information about a parsed Python file"""
    path: str
    language: str = "python"
    content: str = ""
    lines: int = 0
    parsed: bool = False
    error: Optional[str] = None
    
    # Extracted information
    imports: List[ImportInfo] = field(default_factory=list)
    functions: List[FunctionInfo] = field(default_factory=list)
    classes: List[ClassInfo] = field(default_factory=list)
    variables: List[str] = field(default_factory=list)
    exports: List[str] = field(default_factory=list)


class CodeParser:
    """Python AST-based code parser"""
    
    def __init__(self):
        self.filesystem = FileSystem()
        self.supported_extensions = ['.py', '.pyi']
    
    def parse_files(self, files: List[Path]) -> List[ParsedFile]:
        """Parse multiple Python files and extract code structure"""
        parsed_files = []
        
        for file_path in files:
            try:
                parsed = self.parse_file(file_path)
                parsed_files.append(parsed)
            except Exception as e:
                parsed_files.append(ParsedFile(
                    path=str(file_path),
                    parsed=False,
                    error=str(e)
                ))
        
        return parsed_files
    
    def parse_file(self, file_path: Path) -> ParsedFile:
        """Parse a single Python file and extract code structure"""
        try:
            content = self.filesystem.read_file(file_path)
            lines = len(content.splitlines())
            
            # Parse the AST
            tree = ast.parse(content, filename=str(file_path))
            
            # Extract information
            parsed_file = ParsedFile(
                path=str(file_path),
                content=content,
                lines=lines,
                parsed=True
            )
            
            # Extract imports, functions, classes, etc.
            self._extract_imports(tree, parsed_file)
            self._extract_functions(tree, parsed_file)
            self._extract_classes(tree, parsed_file)
            self._extract_variables(tree, parsed_file)
            self._extract_exports(tree, parsed_file)
            
            return parsed_file
            
        except SyntaxError as e:
            return ParsedFile(
                path=str(file_path),
                parsed=False,
                error=f"Syntax error: {e}"
            )
        except Exception as e:
            return ParsedFile(
                path=str(file_path),
                parsed=False,
                error=str(e)
            )
    
    def _extract_imports(self, tree: ast.AST, parsed_file: ParsedFile):
        """Extract import statements from AST"""
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    parsed_file.imports.append(ImportInfo(
                        module=alias.name,
                        alias=alias.asname,
                        is_from_import=False
                    ))
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                level = node.level
                for alias in node.names:
                    parsed_file.imports.append(ImportInfo(
                        module=module,
                        names=[alias.name],
                        alias=alias.asname,
                        is_from_import=True,
                        level=level
                    ))
    
    def _extract_functions(self, tree: ast.AST, parsed_file: ParsedFile):
        """Extract function definitions from AST"""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                func_info = self._create_function_info(node, parsed_file.path)
                parsed_file.functions.append(func_info)
            elif isinstance(node, ast.AsyncFunctionDef):
                func_info = self._create_function_info(node, parsed_file.path, is_async=True)
                parsed_file.functions.append(func_info)
    
    def _extract_classes(self, tree: ast.AST, parsed_file: ParsedFile):
        """Extract class definitions from AST"""
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_info = self._create_class_info(node, parsed_file.path)
                parsed_file.classes.append(class_info)
    
    def _extract_variables(self, tree: ast.AST, parsed_file: ParsedFile):
        """Extract variable assignments from AST"""
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        parsed_file.variables.append(target.id)
    
    def _extract_exports(self, tree: ast.AST, parsed_file: ParsedFile):
        """Extract exports (__all__) from AST"""
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == '__all__':
                        if isinstance(node.value, ast.List):
                            for elt in node.value.elts:
                                if isinstance(elt, ast.Constant):
                                    parsed_file.exports.append(elt.value)
    
    def _create_function_info(self, node: ast.FunctionDef, file_path: str, is_async: bool = False, parent_class: Optional[str] = None) -> FunctionInfo:
        """Create FunctionInfo from AST node"""
        # Extract parameters
        parameters = []
        for arg in node.args.args:
            param_name = arg.arg
            if arg.annotation:
                param_name += f": {ast.unparse(arg.annotation)}"
            parameters.append(param_name)
        
        # Extract decorators
        decorators = []
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Name):
                decorators.append(decorator.id)
            elif isinstance(decorator, ast.Attribute):
                decorators.append(ast.unparse(decorator))
        
        # Check for special decorators
        is_classmethod = any('classmethod' in dec for dec in decorators)
        is_staticmethod = any('staticmethod' in dec for dec in decorators)
        is_method = parent_class is not None or any('property' in dec for dec in decorators)
        
        # Calculate complexity
        complexity = self._calculate_complexity(node)
        cognitive_complexity = self._calculate_cognitive_complexity(node)
        
        # Extract docstring
        docstring = ast.get_docstring(node)
        
        return FunctionInfo(
            name=node.name,
            location=file_path,
            start_line=node.lineno,
            end_line=node.end_lineno or node.lineno,
            parameters=parameters,
            return_annotation=ast.unparse(node.returns) if node.returns else None,
            is_async=is_async,
            is_generator=isinstance(node, ast.FunctionDef) and any(
                isinstance(n, ast.Yield) for n in ast.walk(node)
            ),
            is_method=is_method,
            is_classmethod=is_classmethod,
            is_staticmethod=is_staticmethod,
            parent_class=parent_class,
            decorators=decorators,
            docstring=docstring,
            complexity=complexity,
            cognitive_complexity=cognitive_complexity,
            lines=(node.end_lineno or node.lineno) - node.lineno + 1
        )
    
    def _create_class_info(self, node: ast.ClassDef, file_path: str) -> ClassInfo:
        """Create ClassInfo from AST node"""
        # Extract base classes
        bases = []
        for base in node.bases:
            if isinstance(base, ast.Name):
                bases.append(base.id)
            else:
                bases.append(ast.unparse(base))
        
        # Extract methods
        methods = []
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_info = self._create_function_info(item, file_path, is_async=isinstance(item, ast.AsyncFunctionDef), parent_class=node.name)
                func_info.is_method = True
                methods.append(func_info)
        
        # Extract properties
        properties = []
        for item in node.body:
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name):
                        properties.append(target.id)
        
        # Extract decorators
        decorators = []
        for decorator in node.decorator_list:
            if isinstance(decorator, ast.Name):
                decorators.append(decorator.id)
            else:
                decorators.append(ast.unparse(decorator))
        
        # Check if abstract
        is_abstract = any('abstract' in dec.lower() for dec in decorators)
        
        # Extract docstring
        docstring = ast.get_docstring(node)
        
        return ClassInfo(
            name=node.name,
            location=file_path,
            start_line=node.lineno,
            end_line=node.end_lineno or node.lineno,
            bases=bases,
            methods=methods,
            properties=properties,
            decorators=decorators,
            docstring=docstring,
            is_abstract=is_abstract
        )
    
    def _calculate_complexity(self, node: ast.AST) -> int:
        """Calculate cyclomatic complexity of a function"""
        complexity = 1  # Base complexity
        
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        
        return complexity
    
    def _calculate_cognitive_complexity(self, node: ast.AST) -> int:
        """Calculate cognitive complexity of a function"""
        complexity = 0
        nesting_level = 0
        
        def visit_node(n, level=0):
            nonlocal complexity, nesting_level
            
            if isinstance(n, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                complexity += 1 + level
                nesting_level += 1
                for child in ast.iter_child_nodes(n):
                    visit_node(child, level + 1)
                nesting_level -= 1
            elif isinstance(n, ast.ExceptHandler):
                complexity += 1 + level
                nesting_level += 1
                for child in ast.iter_child_nodes(n):
                    visit_node(child, level + 1)
                nesting_level -= 1
            elif isinstance(n, ast.BoolOp):
                complexity += len(n.values) - 1 + level
            else:
                for child in ast.iter_child_nodes(n):
                    visit_node(child, level)
        
        visit_node(node)
        return complexity

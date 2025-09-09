"""
Dependency analyzer for Python codebases
"""

from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import re
from .parser import ParsedFile, ImportInfo
from .filesystem import FileSystem


@dataclass
class DependencyNode:
    """Node in the dependency graph"""
    path: str
    type: str
    imports: List[ImportInfo] = field(default_factory=list)
    exports: List[str] = field(default_factory=list)
    dependencies: Set[str] = field(default_factory=set)
    dependents: Set[str] = field(default_factory=set)


@dataclass
class DependencyEdge:
    """Edge in the dependency graph"""
    from_node: str
    to_node: str
    import_type: str
    names: List[str] = field(default_factory=list)
    weight: int = 1


@dataclass
class CouplingInfo:
    """Information about module coupling"""
    file: str
    dependencies: int
    dependents: int
    total_coupling: int
    type: str


@dataclass
class WorkflowInfo:
    """Information about code workflows"""
    name: str
    type: str
    description: str
    files: List[str] = field(default_factory=list)


class DependencyAnalyzer:
    """Analyzes dependencies between Python modules"""
    
    def __init__(self):
        self.filesystem = FileSystem()
        self.dependency_graph: Dict[str, DependencyNode] = {}
        self.dependency_edges: Dict[str, DependencyEdge] = {}
    
    def analyze(self, parsed_files: List[ParsedFile]) -> Dict[str, Any]:
        """Analyze dependencies between modules"""
        # Build dependency graph
        self._build_dependency_graph(parsed_files)
        
        # Find circular dependencies
        circular_dependencies = self._find_circular_dependencies()
        
        # Analyze coupling
        coupling_analysis = self._analyze_coupling()
        
        # Analyze workflows
        workflow_analysis = self._analyze_workflows(parsed_files)
        
        # Generate statistics
        statistics = self._generate_dependency_statistics()
        
        return {
            'graph': self._serialize_graph(),
            'circular': circular_dependencies,
            'coupling': coupling_analysis,
            'workflows': workflow_analysis,
            'statistics': statistics
        }
    
    def _build_dependency_graph(self, parsed_files: List[ParsedFile]):
        """Build dependency graph from parsed files"""
        # Create nodes
        for file in parsed_files:
            if file.parsed:
                node = DependencyNode(
                    path=file.path,
                    type=self._determine_file_type(file),
                    imports=file.imports,
                    exports=file.exports
                )
                self.dependency_graph[file.path] = node
        
        # Create edges based on imports
        for file in parsed_files:
            if file.parsed and file.imports:
                source_node = self.dependency_graph.get(file.path)
                if source_node:
                    for import_info in file.imports:
                        target_path = self._resolve_import_path(import_info, file.path)
                        target_node = self.dependency_graph.get(target_path)
                        
                        if target_node:
                            # Add dependency relationship
                            source_node.dependencies.add(target_path)
                            target_node.dependents.add(file.path)
                            
                            # Create edge
                            edge_key = f"{file.path} -> {target_path}"
                            edge = DependencyEdge(
                                from_node=file.path,
                                to_node=target_path,
                                import_type=import_info.module,
                                names=import_info.names,
                                weight=self._calculate_dependency_weight(import_info)
                            )
                            self.dependency_edges[edge_key] = edge
    
    def _find_circular_dependencies(self) -> List[List[str]]:
        """Find circular dependencies using DFS"""
        visited = set()
        recursion_stack = set()
        circular_dependencies = []
        
        def dfs(node_path: str, path: List[str]):
            if node_path in recursion_stack:
                # Found a cycle
                cycle_start = path.index(node_path)
                cycle = path[cycle_start:] + [node_path]
                circular_dependencies.append(cycle)
                return
            
            if node_path in visited:
                return
            
            visited.add(node_path)
            recursion_stack.add(node_path)
            
            node = self.dependency_graph.get(node_path)
            if node:
                for dep in node.dependencies:
                    dfs(dep, path + [node_path])
            
            recursion_stack.remove(node_path)
        
        # Check each unvisited node
        for node_path in self.dependency_graph:
            if node_path not in visited:
                dfs(node_path, [])
        
        return circular_dependencies
    
    def _analyze_coupling(self) -> Dict[str, List[CouplingInfo]]:
        """Analyze coupling between modules"""
        coupling = {
            'high': [],
            'medium': [],
            'low': []
        }
        
        for node_path, node in self.dependency_graph.items():
            dependency_count = len(node.dependencies)
            dependent_count = len(node.dependents)
            total_coupling = dependency_count + dependent_count
            
            coupling_info = CouplingInfo(
                file=node_path,
                dependencies=dependency_count,
                dependents=dependent_count,
                total_coupling=total_coupling,
                type=node.type
            )
            
            if total_coupling >= 10:
                coupling['high'].append(coupling_info)
            elif total_coupling >= 5:
                coupling['medium'].append(coupling_info)
            else:
                coupling['low'].append(coupling_info)
        
        return coupling
    
    def _analyze_workflows(self, parsed_files: List[ParsedFile]) -> Dict[str, Any]:
        """Analyze workflows and data flow patterns"""
        workflows = {
            'entry_points': self._find_entry_points(),
            'data_flow': self._analyze_data_flow(parsed_files),
            'layers': self._identify_layers(),
            'patterns': self._identify_workflow_patterns(parsed_files)
        }
        
        return workflows
    
    def _find_entry_points(self) -> List[Dict[str, Any]]:
        """Find entry points in the dependency graph"""
        entry_points = []
        
        for node_path, node in self.dependency_graph.items():
            # Files with no dependencies or only external dependencies
            has_internal_dependencies = any(
                dep in self.dependency_graph for dep in node.dependencies
            )
            
            if not has_internal_dependencies:
                entry_points.append({
                    'file': node_path,
                    'type': node.type,
                    'dependents': len(node.dependents),
                    'reason': 'No internal dependencies'
                })
        
        return entry_points
    
    def _analyze_data_flow(self, parsed_files: List[ParsedFile]) -> Dict[str, List[Dict[str, Any]]]:
        """Analyze data flow patterns"""
        data_flow = {
            'sources': [],
            'sinks': [],
            'transformers': []
        }
        
        for file in parsed_files:
            if file.parsed:
                node = self.dependency_graph.get(file.path)
                if node:
                    # Identify data sources (files that export but don't import much)
                    if len(file.exports) > 0 and len(file.imports) < 3:
                        data_flow['sources'].append({
                            'file': file.path,
                            'exports': len(file.exports),
                            'type': 'data-source'
                        })
                    
                    # Identify data sinks (files that import but don't export much)
                    if len(file.imports) > 5 and len(file.exports) < 2:
                        data_flow['sinks'].append({
                            'file': file.path,
                            'imports': len(file.imports),
                            'type': 'data-sink'
                        })
                    
                    # Identify transformers (files that both import and export)
                    if len(file.imports) > 2 and len(file.exports) > 2:
                        data_flow['transformers'].append({
                            'file': file.path,
                            'imports': len(file.imports),
                            'exports': len(file.exports),
                            'type': 'transformer'
                        })
        
        return data_flow
    
    def _identify_layers(self) -> Dict[str, List[Dict[str, Any]]]:
        """Identify architectural layers"""
        layers = {
            'presentation': [],
            'business': [],
            'data': [],
            'utilities': []
        }
        
        for node_path, node in self.dependency_graph.items():
            layer = self._determine_layer(node_path, node)
            layers[layer].append({
                'file': node_path,
                'type': node.type,
                'dependencies': len(node.dependencies),
                'dependents': len(node.dependents)
            })
        
        return layers
    
    def _identify_workflow_patterns(self, parsed_files: List[ParsedFile]) -> List[Dict[str, Any]]:
        """Identify common workflow patterns"""
        patterns = []
        
        # MVC Pattern
        mvc_pattern = self._identify_mvc_pattern(parsed_files)
        if mvc_pattern['found']:
            patterns.append(mvc_pattern)
        
        # Repository Pattern
        repository_pattern = self._identify_repository_pattern(parsed_files)
        if repository_pattern['found']:
            patterns.append(repository_pattern)
        
        # Service Layer Pattern
        service_pattern = self._identify_service_layer_pattern(parsed_files)
        if service_pattern['found']:
            patterns.append(service_pattern)
        
        return patterns
    
    def _identify_mvc_pattern(self, parsed_files: List[ParsedFile]) -> Dict[str, Any]:
        """Identify MVC pattern"""
        mvc = {
            'type': 'MVC',
            'found': False,
            'models': [],
            'views': [],
            'controllers': []
        }
        
        for file in parsed_files:
            if file.parsed:
                path_lower = file.path.lower()
                has_model_indicators = (
                    'model' in path_lower or
                    any('model' in cls.name.lower() for cls in file.classes)
                )
                has_view_indicators = (
                    'view' in path_lower or
                    'template' in path_lower or
                    any('view' in cls.name.lower() for cls in file.classes)
                )
                has_controller_indicators = (
                    'controller' in path_lower or
                    'handler' in path_lower or
                    any('controller' in cls.name.lower() for cls in file.classes)
                )
                
                if has_model_indicators:
                    mvc['models'].append(file.path)
                if has_view_indicators:
                    mvc['views'].append(file.path)
                if has_controller_indicators:
                    mvc['controllers'].append(file.path)
        
        mvc['found'] = len(mvc['models']) > 0 and len(mvc['views']) > 0 and len(mvc['controllers']) > 0
        return mvc
    
    def _identify_repository_pattern(self, parsed_files: List[ParsedFile]) -> Dict[str, Any]:
        """Identify Repository pattern"""
        repository = {
            'type': 'Repository',
            'found': False,
            'repositories': [],
            'entities': []
        }
        
        for file in parsed_files:
            if file.parsed:
                path_lower = file.path.lower()
                has_repository_indicators = (
                    'repository' in path_lower or
                    'dao' in path_lower or
                    any('repository' in cls.name.lower() for cls in file.classes)
                )
                has_entity_indicators = (
                    'entity' in path_lower or
                    'model' in path_lower or
                    any('entity' in cls.name.lower() for cls in file.classes)
                )
                
                if has_repository_indicators:
                    repository['repositories'].append(file.path)
                if has_entity_indicators:
                    repository['entities'].append(file.path)
        
        repository['found'] = len(repository['repositories']) > 0 and len(repository['entities']) > 0
        return repository
    
    def _identify_service_layer_pattern(self, parsed_files: List[ParsedFile]) -> Dict[str, Any]:
        """Identify Service Layer pattern"""
        service = {
            'type': 'Service Layer',
            'found': False,
            'services': [],
            'clients': []
        }
        
        for file in parsed_files:
            if file.parsed:
                path_lower = file.path.lower()
                has_service_indicators = (
                    'service' in path_lower or
                    any('service' in cls.name.lower() for cls in file.classes)
                )
                has_client_indicators = (
                    'client' in path_lower or
                    any('client' in cls.name.lower() for cls in file.classes)
                )
                
                if has_service_indicators:
                    service['services'].append(file.path)
                if has_client_indicators:
                    service['clients'].append(file.path)
        
        service['found'] = len(service['services']) > 0
        return service
    
    def _generate_dependency_statistics(self) -> Dict[str, Any]:
        """Generate dependency statistics"""
        stats = {
            'total_nodes': len(self.dependency_graph),
            'total_edges': len(self.dependency_edges),
            'average_dependencies': 0,
            'max_dependencies': 0,
            'min_dependencies': float('inf'),
            'isolated_nodes': 0
        }
        
        total_deps = 0
        nodes_with_deps = 0
        
        for node in self.dependency_graph.values():
            dep_count = len(node.dependencies)
            total_deps += dep_count
            
            if dep_count > 0:
                nodes_with_deps += 1
                stats['max_dependencies'] = max(stats['max_dependencies'], dep_count)
                stats['min_dependencies'] = min(stats['min_dependencies'], dep_count)
            else:
                stats['isolated_nodes'] += 1
        
        if nodes_with_deps > 0:
            stats['average_dependencies'] = total_deps / nodes_with_deps
        
        if stats['min_dependencies'] == float('inf'):
            stats['min_dependencies'] = 0
        
        return stats
    
    def _determine_file_type(self, file: ParsedFile) -> str:
        """Determine file type based on path and content"""
        path_lower = file.path.lower()
        
        if 'test' in path_lower or 'spec' in path_lower:
            return 'test'
        elif 'config' in path_lower or 'settings' in path_lower:
            return 'config'
        elif 'util' in path_lower or 'helper' in path_lower:
            return 'utility'
        elif 'service' in path_lower:
            return 'service'
        elif 'model' in path_lower or 'entity' in path_lower:
            return 'model'
        elif 'controller' in path_lower or 'handler' in path_lower:
            return 'controller'
        elif 'middleware' in path_lower:
            return 'middleware'
        elif 'route' in path_lower or 'url' in path_lower:
            return 'route'
        else:
            return 'module'
    
    def _resolve_import_path(self, import_info: ImportInfo, current_file: str) -> str:
        """Resolve import path to actual file path"""
        # Simple resolution - in a real implementation, this would be more sophisticated
        if import_info.is_from_import and import_info.level > 0:
            # Relative import
            current_dir = Path(current_file).parent
            for _ in range(import_info.level - 1):
                current_dir = current_dir.parent
            
            if import_info.module:
                target_path = current_dir / f"{import_info.module.replace('.', '/')}.py"
            else:
                target_path = current_dir / f"{import_info.names[0]}.py"
            
            return str(target_path)
        elif import_info.is_from_import and import_info.module:
            # Absolute import
            return f"{import_info.module.replace('.', '/')}.py"
        else:
            # Simple import
            return f"{import_info.module.replace('.', '/')}.py"
    
    def _calculate_dependency_weight(self, import_info: ImportInfo) -> int:
        """Calculate dependency weight based on import info"""
        weight = 1
        
        if import_info.names:
            weight += len(import_info.names) * 0.5
        
        return int(weight)
    
    def _determine_layer(self, file_path: str, node: DependencyNode) -> str:
        """Determine architectural layer based on file path and content"""
        path_lower = file_path.lower()
        
        if 'ui' in path_lower or 'view' in path_lower or 'template' in path_lower:
            return 'presentation'
        elif 'service' in path_lower or 'business' in path_lower or 'logic' in path_lower:
            return 'business'
        elif 'data' in path_lower or 'repository' in path_lower or 'dao' in path_lower:
            return 'data'
        else:
            return 'utilities'
    
    def _serialize_graph(self) -> Dict[str, Any]:
        """Serialize dependency graph for output"""
        return {
            'nodes': {
                path: {
                    'path': node.path,
                    'type': node.type,
                    'dependencies': list(node.dependencies),
                    'dependents': list(node.dependents)
                }
                for path, node in self.dependency_graph.items()
            },
            'edges': {
                key: {
                    'from': edge.from_node,
                    'to': edge.to_node,
                    'import_type': edge.import_type,
                    'names': edge.names,
                    'weight': edge.weight
                }
                for key, edge in self.dependency_edges.items()
            }
        }

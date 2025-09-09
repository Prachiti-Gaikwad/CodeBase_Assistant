"""
Report generator for CodeBase Assistant
"""

from typing import Dict, Any
from datetime import datetime


class ReportGenerator:
    """Generates various types of reports from analysis results"""
    
    def __init__(self):
        self.template = self._initialize_template()
    
    def generate_markdown_report(self, analysis: Dict[str, Any]) -> str:
        """Generate markdown report from analysis results"""
        report = self.template['header']
        
        report += self._generate_metadata_section(analysis.get('metadata', {}))
        report += self._generate_statistics_section(analysis.get('statistics', {}))
        report += self._generate_structure_section(analysis.get('structure', {}))
        report += self._generate_dependencies_section(analysis.get('dependencies', {}))
        report += self._generate_insights_section(analysis.get('insights', {}))
        report += self._generate_recommendations_section(analysis)
        
        return report
    
    def generate_html_report(self, analysis: Dict[str, Any]) -> str:
        """Generate HTML report from analysis results"""
        markdown = self.generate_markdown_report(analysis)
        
        return f"""<!DOCTYPE html>
<html>
<head>
    <title>CodeBase Analysis Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
        h1, h2, h3 {{ color: #333; }}
        code {{ background: #f4f4f4; padding: 2px 4px; border-radius: 3px; }}
        pre {{ background: #f4f4f4; padding: 10px; border-radius: 5px; overflow-x: auto; }}
        .warning {{ color: #d9534f; }}
        .success {{ color: #5cb85c; }}
        .info {{ color: #5bc0de; }}
        .panel {{ border: 1px solid #ddd; border-radius: 5px; padding: 15px; margin: 10px 0; }}
    </style>
</head>
<body>
    <div id="content">
        {self._markdown_to_html(markdown)}
    </div>
</body>
</html>"""
    
    def generate_json_report(self, analysis: Dict[str, Any]) -> str:
        """Generate JSON report from analysis results"""
        import json
        return json.dumps(analysis, indent=2, default=str)
    
    def generate_summary_report(self, analysis: Dict[str, Any]) -> str:
        """Generate summary report from analysis results"""
        stats = analysis.get('statistics', {})
        issues = analysis.get('insights', {}).get('potential_issues', [])
        circular = analysis.get('dependencies', {}).get('circular', [])
        
        return f"""# CodeBase Analysis Summary

## Quick Stats
- **Files:** {stats.get('total_files', 0)} ({stats.get('parsed_files', 0)} parsed)
- **Lines:** {stats.get('total_lines', 0):,}
- **Functions:** {stats.get('total_functions', 0)}
- **Classes:** {stats.get('total_classes', 0)}

## Issues Found
- **Circular Dependencies:** {len(circular)}
- **Potential Issues:** {len(issues)}
- **High Coupling:** {len(analysis.get('dependencies', {}).get('coupling', {}).get('high', []))}

## Health Score
{self._calculate_health_score(analysis)}/100

## Top Recommendations
{chr(10).join(f"- {rec}" for rec in self._get_top_recommendations(analysis)[:3])}
"""
    
    def _initialize_template(self) -> Dict[str, str]:
        """Initialize report template"""
        return {
            'header': f"""# CodeBase Analysis Report

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

""",
            'sections': {
                'metadata': '## 📊 Analysis Metadata\n\n',
                'statistics': '## 📈 Codebase Statistics\n\n',
                'structure': '## 🏗️ Code Structure\n\n',
                'dependencies': '## 🔗 Dependencies\n\n',
                'insights': '## 💡 Insights\n\n',
                'recommendations': '## 🎯 Recommendations\n\n'
            }
        }
    
    def _generate_metadata_section(self, metadata: Dict[str, Any]) -> str:
        """Generate metadata section"""
        return f"""{self.template['sections']['metadata']}
- **Analyzed At:** {metadata.get('analyzed_at', 'Unknown')}
- **Codebase Path:** `{metadata.get('codebase_path', 'Unknown')}`
- **Total Files:** {metadata.get('total_files', 0)}
- **Parsed Files:** {metadata.get('parsed_files', 0)}

"""
    
    def _generate_statistics_section(self, statistics: Dict[str, Any]) -> str:
        """Generate statistics section"""
        return f"""{self.template['sections']['statistics']}
### Code Metrics
- **Total Lines:** {statistics.get('total_lines', 0):,}
- **Total Classes:** {statistics.get('total_classes', 0)}
- **Total Functions:** {statistics.get('total_functions', 0)}
- **Average File Size:** {statistics.get('average_file_size', 0)} lines

### Language Distribution
{chr(10).join(f"- **{lang}:** {count} files" for lang, count in statistics.get('languages', {}).items())}

"""
    
    def _generate_structure_section(self, structure: Dict[str, Any]) -> str:
        """Generate structure section"""
        modules = structure.get('modules', {})
        classes = structure.get('classes', [])
        functions = structure.get('functions', [])
        
        def _anchor_id(kind: str, path: str, name: str, line: int) -> str:
            safe = path.replace('\\', '/').replace(':', '').replace(' ', '-').replace('/', '-').replace('.', '-')
            name_safe = name.replace(' ', '-').replace('.', '-').replace(':', '-')
            return f"{kind}-{name_safe}-{safe}-{line}"

        classes_md = []
        for cls in classes[:10]:
            aid = _anchor_id('class', getattr(cls, 'location', ''), getattr(cls, 'name', ''), getattr(cls, 'start_line', 1))
            classes_md.append(
                f"<a id=\"{aid}\"></a>\n- **{cls.name}** ({cls.location}:{cls.start_line})\n  - Methods: {len(cls.methods)}\n  - Properties: {len(cls.properties)}"
            )

        functions_md = []
        for func in functions[:10]:
            aid = _anchor_id('func', getattr(func, 'location', ''), getattr(func, 'name', ''), getattr(func, 'start_line', 1))
            functions_md.append(
                f"<a id=\"{aid}\"></a>\n- **{func.name}** ({func.location}:{func.start_line})\n  - Parameters: {len(func.parameters)}\n  - Complexity: {func.complexity}\n  - Lines: {func.lines}"
            )

        return f"""{self.template['sections']['structure']}
### Module Overview
{chr(10).join(f"- **{path}**{chr(10)}  - Classes: {info.get('classes', 0)}{chr(10)}  - Functions: {info.get('functions', 0)}{chr(10)}  - Exports: {info.get('exports', 0)}{chr(10)}  - Imports: {info.get('imports', 0)}" for path, info in list(modules.items())[:10])}

### Top Classes
{chr(10).join(classes_md)}

### Top Functions
{chr(10).join(functions_md)}

"""
    
    def _generate_dependencies_section(self, dependencies: Dict[str, Any]) -> str:
        """Generate dependencies section"""
        section = f"{self.template['sections']['dependencies']}"
        
        # Circular dependencies
        circular = dependencies.get('circular', [])
        if circular:
            section += f"### ⚠️ Circular Dependencies\n\n"
            for i, cycle in enumerate(circular, 1):
                section += f"{i}. {' → '.join(cycle)}\n"
            section += "\n"
        else:
            section += f"### ✅ No Circular Dependencies Found\n\n"
        
        # Coupling analysis
        coupling = dependencies.get('coupling', {})
        section += f"### Coupling Analysis\n\n"
        section += f"- **High Coupling:** {len(coupling.get('high', []))} files\n"
        section += f"- **Medium Coupling:** {len(coupling.get('medium', []))} files\n"
        section += f"- **Low Coupling:** {len(coupling.get('low', []))} files\n\n"
        
        # Workflows
        workflows = dependencies.get('workflows', {})
        if workflows:
            section += f"### Workflow Analysis\n\n"
            
            entry_points = workflows.get('entry_points', [])
            if entry_points:
                section += f"#### Entry Points\n"
                for entry in entry_points:
                    section += f"- **{entry['file']}** ({entry['type']})\n"
                section += "\n"
            
            layers = workflows.get('layers', {})
            if layers:
                section += f"#### Architectural Layers\n"
                for layer, files in layers.items():
                    section += f"- **{layer}:** {len(files)} files\n"
                section += "\n"
            
            patterns = workflows.get('patterns', [])
            if patterns:
                section += f"#### Design Patterns\n"
                for pattern in patterns:
                    section += f"- **{pattern['type']}:** {'Detected' if pattern.get('found') else 'Not Found'}\n"
                section += "\n"
        
        # Statistics
        stats = dependencies.get('statistics', {})
        if stats:
            section += f"### Dependency Statistics\n\n"
            section += f"- **Total Nodes:** {stats.get('total_nodes', 0)}\n"
            section += f"- **Total Edges:** {stats.get('total_edges', 0)}\n"
            section += f"- **Average Dependencies:** {stats.get('average_dependencies', 0):.2f}\n"
            section += f"- **Max Dependencies:** {stats.get('max_dependencies', 0)}\n"
            section += f"- **Isolated Nodes:** {stats.get('isolated_nodes', 0)}\n\n"
        
        return section
    
    def _generate_insights_section(self, insights: Dict[str, Any]) -> str:
        """Generate insights section"""
        section = f"{self.template['sections']['insights']}"
        
        # Architecture insights
        architecture = insights.get('architecture', {})
        if architecture:
            section += f"### Architecture Insights\n\n"
            
            layers = architecture.get('layers', {})
            if layers:
                section += f"#### Layer Distribution\n"
                for layer, count in layers.items():
                    section += f"- **{layer}:** {count} files\n"
                section += "\n"
            
            patterns = architecture.get('design_patterns', [])
            if patterns:
                section += f"#### Design Patterns Identified\n"
                for pattern in patterns:
                    section += f"- **{pattern['type']}** in {pattern['location']}\n"
                section += "\n"
        
        # Complexity insights
        complexity = insights.get('complexity', {})
        if complexity:
            section += f"### Complexity Analysis\n\n"
            section += f"- **Total Cyclomatic Complexity:** {complexity.get('cyclomatic', 0)}\n"
            section += f"- **Total Cognitive Complexity:** {complexity.get('cognitive', 0)}\n"
            section += f"- **Maintainability Index:** {complexity.get('maintainability', 0)}\n\n"
        
        # Patterns
        patterns = insights.get('patterns', [])
        if patterns:
            section += f"### Code Patterns\n\n"
            for pattern in patterns:
                section += f"- **{pattern['type']}** in {pattern['location']} ({pattern.get('class', 'N/A')})\n"
            section += "\n"
        
        # Potential issues
        issues = insights.get('potential_issues', [])
        if issues:
            section += f"### Potential Issues\n\n"
            for issue in issues:
                section += f"#### {issue['type']} ({issue['severity']})\n"
                section += f"- **Description:** {issue['description']}\n"
                if issue.get('suggestion'):
                    section += f"- **Suggestion:** {issue['suggestion']}\n"
                if issue.get('details'):
                    section += f"- **Details:** {issue['details']}\n"
                section += "\n"
        
        return section
    
    def _generate_recommendations_section(self, analysis: Dict[str, Any]) -> str:
        """Generate recommendations section"""
        section = f"{self.template['sections']['recommendations']}"
        
        recommendations = self._generate_recommendations(analysis)
        
        for rec in recommendations:
            section += f"### {rec['title']}\n\n"
            section += f"{rec['description']}\n\n"
            if rec.get('actions'):
                section += f"**Recommended Actions:**\n"
                for action in rec['actions']:
                    section += f"- {action}\n"
                section += "\n"
        
        return section
    
    def _generate_recommendations(self, analysis: Dict[str, Any]) -> list:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Complexity recommendations
        complexity = analysis.get('insights', {}).get('complexity', {})
        if complexity.get('cyclomatic', 0) > 100:
            recommendations.append({
                'title': 'Reduce Code Complexity',
                'description': 'The codebase has high cyclomatic complexity which can impact maintainability.',
                'actions': [
                    'Break down complex functions into smaller, single-purpose functions',
                    'Use early returns to reduce nesting levels',
                    'Extract complex conditional logic into separate functions',
                    'Consider using design patterns to simplify complex interactions'
                ]
            })
        
        # Circular dependency recommendations
        circular = analysis.get('dependencies', {}).get('circular', [])
        if circular:
            recommendations.append({
                'title': 'Resolve Circular Dependencies',
                'description': 'Circular dependencies can cause runtime errors and make the code harder to maintain.',
                'actions': [
                    'Introduce abstraction layers to break circular dependencies',
                    'Use dependency injection to decouple modules',
                    'Consider using event-driven architecture',
                    'Move shared functionality to a common module'
                ]
            })
        
        # High coupling recommendations
        high_coupling = analysis.get('dependencies', {}).get('coupling', {}).get('high', [])
        if high_coupling:
            recommendations.append({
                'title': 'Reduce Module Coupling',
                'description': 'High coupling between modules makes the code harder to test and maintain.',
                'actions': [
                    'Use interfaces to define contracts between modules',
                    'Implement dependency injection',
                    'Apply the Single Responsibility Principle',
                    'Consider using the Observer pattern for loose coupling'
                ]
            })
        
        # Large files recommendations
        modules = analysis.get('structure', {}).get('modules', {})
        large_files = [(path, info) for path, info in modules.items() 
                      if info.get('classes', 0) + info.get('functions', 0) > 20]
        
        if large_files:
            recommendations.append({
                'title': 'Split Large Modules',
                'description': 'Large modules can be difficult to understand and maintain.',
                'actions': [
                    'Break large modules into smaller, focused modules',
                    'Group related functionality together',
                    'Use composition over inheritance',
                    'Consider using __init__.py for related modules'
                ]
            })
        
        return recommendations
    
    def _calculate_health_score(self, analysis: Dict[str, Any]) -> int:
        """Calculate health score for the codebase"""
        score = 100
        
        # Deduct points for issues
        circular_deps = len(analysis.get('dependencies', {}).get('circular', []))
        potential_issues = len(analysis.get('insights', {}).get('potential_issues', []))
        high_coupling = len(analysis.get('dependencies', {}).get('coupling', {}).get('high', []))
        
        score -= circular_deps * 10  # -10 points per circular dependency
        score -= potential_issues * 5  # -5 points per potential issue
        score -= high_coupling * 3  # -3 points per high coupling file
        
        # Deduct points for complexity
        complexity = analysis.get('insights', {}).get('complexity', {}).get('cyclomatic', 0)
        if complexity > 100:
            score -= min(20, (complexity - 100) // 10)  # -20 points max for high complexity
        
        return max(0, score)
    
    def _get_top_recommendations(self, analysis: Dict[str, Any]) -> list:
        """Get top recommendations"""
        recommendations = []
        
        if analysis.get('dependencies', {}).get('circular'):
            recommendations.append('Resolve circular dependencies')
        
        if analysis.get('dependencies', {}).get('coupling', {}).get('high'):
            recommendations.append('Reduce high coupling between modules')
        
        if analysis.get('insights', {}).get('complexity', {}).get('cyclomatic', 0) > 100:
            recommendations.append('Reduce code complexity')
        
        modules = analysis.get('structure', {}).get('modules', {})
        large_files = [path for path, info in modules.items() 
                      if info.get('classes', 0) + info.get('functions', 0) > 20]
        
        if large_files:
            recommendations.append('Split large modules into smaller ones')
        
        return recommendations
    
    def _markdown_to_html(self, markdown: str) -> str:
        """Simple markdown to HTML conversion"""
        # This is a very basic conversion - in production, you'd use a proper markdown library
        html = markdown
        html = html.replace('\n# ', '\n<h1>').replace('\n## ', '\n<h2>').replace('\n### ', '\n<h3>')
        html = html.replace('\n- ', '\n<li>')
        html = html.replace('**', '<strong>').replace('**', '</strong>')
        html = html.replace('`', '<code>').replace('`', '</code>')
        html = html.replace('\n', '<br>\n')
        
        return html

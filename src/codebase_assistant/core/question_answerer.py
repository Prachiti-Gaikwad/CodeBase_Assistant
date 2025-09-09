"""
Question answering system for CodeBase Assistant
"""

import re
from typing import Dict, List, Any, Optional
from .parser import ParsedFile, FunctionInfo, ClassInfo


class QuestionAnswerer:
    """Handles natural language questions about the codebase"""
    
    def __init__(self):
        self.question_patterns = self._initialize_question_patterns()
    
    def answer(self, question: str, parsed_files: List[ParsedFile], dependencies: Dict[str, Any], include_citations: bool = False) -> str:
        """Answer questions about the codebase"""
        question_type = self._classify_question(question)
        context = self._build_context(parsed_files, dependencies)
        
        if question_type == 'function':
            answer_text, refs = self._answer_function_question(question, context, with_refs=True)
        elif question_type == 'class':
            answer_text, refs = self._answer_class_question(question, context, with_refs=True)
        elif question_type == 'module':
            answer_text, refs = self._answer_module_question(question, context, with_refs=True)
        elif question_type == 'workflow':
            answer_text, refs = self._answer_workflow_question(question, context), []
        elif question_type == 'dependency':
            answer_text, refs = self._answer_dependency_question(question, context), []
        elif question_type == 'architecture':
            answer_text, refs = self._answer_architecture_question(question, context), []
        elif question_type == 'debugging':
            answer_text, refs = self._answer_debugging_question(question, context), []
        else:
            answer_text, refs = self._answer_general_question(question, context), []

        if include_citations and refs:
            citations = []
            for r in refs:
                link = f"analysis.html#{r['anchor']}" if r.get('anchor') else None
                if link:
                    citations.append(f"- {r['path']}:{r['start']}-{r['end']} ({r['note']}) → {link}")
                else:
                    citations.append(f"- {r['path']}:{r['start']}-{r['end']} ({r['note']})")
            answer_text += "\n\n## References\n\n" + "\n".join(citations)
        return answer_text
    
    def _initialize_question_patterns(self) -> Dict[str, List[str]]:
        """Initialize question patterns for classification"""
        return {
            'function': [
                r'what does the function (.+) do',
                r'how does (.+) work',
                r'where is (.+) defined',
                r'what parameters does (.+) take',
                r'what does (.+) return',
                r'show me the (.+) function',
                r'show the code for function (.+)',
                r'show code for function (.+)',
                r'show function (.+)',
                r'explain function (.+)'
            ],
            'class': [
                r'what is the (.+) class',
                r'how does the (.+) class work',
                r'what methods does (.+) have',
                r'where is (.+) class defined',
                r'show me the (.+) class',
                r'show the code for class (.+)',
                r'show class (.+)'
            ],
            'module': [
                r'what is in (.+) module',
                r'what does (.+) module do',
                r'where is (.+) module',
                r'show me (.+) module'
            ],
            'workflow': [
                r'how does the (.+) workflow work',
                r'what is the flow of (.+)',
                r'how is (.+) processed',
                r'what happens when (.+)',
                r'show me the (.+) flow'
            ],
            'dependency': [
                r'what depends on (.+)',
                r'what does (.+) depend on',
                r'show me dependencies of (.+)',
                r'what imports (.+)',
                r'what exports (.+)'
            ],
            'architecture': [
                r'what is the architecture',
                r'how is the code organized',
                r'what patterns are used',
                r'show me the structure'
            ],
            'debugging': [
                r'why is (.+) not working',
                r'what\'s wrong with (.+)',
                r'how to fix (.+)',
                r'debug (.+)',
                r'troubleshoot (.+)'
            ]
        }
    
    def _classify_question(self, question: str) -> str:
        """Classify the type of question being asked"""
        question_lower = question.lower()
        
        for question_type, patterns in self.question_patterns.items():
            for pattern in patterns:
                if re.search(pattern, question_lower):
                    return question_type
        
        return 'general'
    
    def _build_context(self, parsed_files: List[ParsedFile], dependencies: Dict[str, Any]) -> Dict[str, Any]:
        """Build context from parsed files and dependencies"""
        return {
            'files': parsed_files,
            'dependencies': dependencies,
            'functions': self._extract_all_functions(parsed_files),
            'classes': self._extract_all_classes(parsed_files),
            'modules': self._extract_all_modules(parsed_files),
            'exports': self._extract_all_exports(parsed_files),
            'imports': self._extract_all_imports(parsed_files)
        }
    
    def _answer_function_question(self, question: str, context: Dict[str, Any], with_refs: bool = False):
        """Answer questions about functions"""
        function_name = self._extract_entity_name(question)
        file_hint = self._extract_file_hint(question)
        functions = self._find_functions(function_name, context['functions'], file_hint)
        
        if not functions:
            return (f"I couldn't find any function named '{function_name}'. Here are some available functions:\n{self._list_available_functions(context['functions'])}", [])
        
        # If the question asks to "show code", include a code snippet
        wants_code = 'show the code' in question.lower() or 'show code' in question.lower()
        if len(functions) == 1:
            func = functions[0]
            text = self._describe_function(func, context['files'] if wants_code else None)
            anchor = self._make_anchor_id('func', func.location, func.name, func.start_line)
            refs = [{'path': func.location, 'start': func.start_line, 'end': func.end_line, 'note': f"function {func.name}", 'anchor': anchor}] if with_refs else []
            return text, refs
        
        text = self._describe_multiple_functions(functions)
        refs = [{'path': f.location, 'start': f.start_line, 'end': f.end_line, 'note': f"function {f.name}", 'anchor': self._make_anchor_id('func', f.location, f.name, f.start_line)} for f in functions] if with_refs else []
        return text, refs
    
    def _answer_class_question(self, question: str, context: Dict[str, Any], with_refs: bool = False):
        """Answer questions about classes"""
        class_name = self._extract_entity_name(question)
        file_hint = self._extract_file_hint(question)
        classes = self._find_classes(class_name, context['classes'], file_hint)
        
        if not classes:
            return (f"I couldn't find any class named '{class_name}'. Here are some available classes:\n{self._list_available_classes(context['classes'])}", [])
        
        if len(classes) == 1:
            cls = classes[0]
            text = self._describe_class(cls)
            anchor = self._make_anchor_id('class', cls.location, cls.name, cls.start_line)
            refs = [{'path': cls.location, 'start': cls.start_line, 'end': cls.end_line, 'note': f"class {cls.name}", 'anchor': anchor}] if with_refs else []
            return text, refs
        
        text = self._describe_multiple_classes(classes)
        refs = [{'path': c.location, 'start': c.start_line, 'end': c.end_line, 'note': f"class {c.name}", 'anchor': self._make_anchor_id('class', c.location, c.name, c.start_line)} for c in classes] if with_refs else []
        return text, refs
    
    def _answer_module_question(self, question: str, context: Dict[str, Any], with_refs: bool = False):
        """Answer questions about modules"""
        module_name = self._extract_entity_name(question)
        modules = self._find_modules(module_name, context['modules'])
        
        if not modules:
            return (f"I couldn't find any module matching '{module_name}'. Here are some available modules:\n{self._list_available_modules(context['modules'])}", [])
        
        if len(modules) == 1:
            m = modules[0]
            text = self._describe_module(m)
            # No anchor for module in structure list; keep plain ref
            refs = [{'path': m.path, 'start': 1, 'end': m.lines, 'note': 'module'}] if with_refs else []
            return text, refs
        
        text = self._describe_multiple_modules(modules)
        refs = [{'path': m.path, 'start': 1, 'end': m.lines, 'note': 'module'}] if with_refs else []
        return text, refs

    def _make_anchor_id(self, kind: str, path: str, name: str, line: int) -> str:
        safe_path = path.replace('\\', '/').replace(':', '').replace(' ', '-').replace('/', '-').replace('.', '-')
        name_safe = name.replace(' ', '-').replace('.', '-').replace(':', '-')
        return f"{kind}-{name_safe}-{safe_path}-{line}"
    
    def _answer_workflow_question(self, question: str, context: Dict[str, Any]) -> str:
        """Answer questions about workflows"""
        workflow_name = self._extract_entity_name(question)
        workflows = self._analyze_workflows(context['dependencies'])
        
        if workflow_name and workflow_name != 'workflow':
            specific_workflow = next((w for w in workflows if workflow_name.lower() in w['name'].lower()), None)
            if specific_workflow:
                return self._describe_workflow(specific_workflow)
        
        return self._describe_all_workflows(workflows)
    
    def _answer_dependency_question(self, question: str, context: Dict[str, Any]) -> str:
        """Answer questions about dependencies"""
        entity_name = self._extract_entity_name(question)
        
        if 'depends on' in question.lower():
            return self._show_dependencies(entity_name, context)
        elif 'imports' in question.lower():
            return self._show_imports(entity_name, context)
        elif 'exports' in question.lower():
            return self._show_exports(entity_name, context)
        
        return self._show_dependency_info(entity_name, context)
    
    def _answer_architecture_question(self, question: str, context: Dict[str, Any]) -> str:
        """Answer questions about architecture"""
        architecture = self._analyze_architecture(context)
        
        return f"""## Architecture Overview

**Layers Identified:**
{chr(10).join(f"- **{layer}**: {count} files" for layer, count in architecture['layers'].items())}

**Design Patterns Found:**
{chr(10).join(f"- **{pattern['type']}**: {pattern['location']}" for pattern in architecture['patterns'])}

**Entry Points:**
{chr(10).join(f"- {entry['file']} ({entry['type']})" for entry in architecture['entry_points'])}

**Data Flow:**
- Sources: {len(architecture['data_flow']['sources'])} files
- Sinks: {len(architecture['data_flow']['sinks'])} files  
- Transformers: {len(architecture['data_flow']['transformers'])} files

**Coupling Analysis:**
- High coupling: {len(architecture['coupling']['high'])} files
- Medium coupling: {len(architecture['coupling']['medium'])} files
- Low coupling: {len(architecture['coupling']['low'])} files"""
    
    def _answer_debugging_question(self, question: str, context: Dict[str, Any]) -> str:
        """Answer debugging questions"""
        entity_name = self._extract_entity_name(question)
        issues = self._identify_potential_issues(entity_name, context)
        
        if not issues:
            return f"I couldn't identify specific issues with '{entity_name}'. Here are some general debugging suggestions:\n\n{self._get_general_debugging_tips()}"
        
        return self._format_debugging_suggestions(issues)
    
    def _answer_general_question(self, question: str, context: Dict[str, Any]) -> str:
        """Answer general questions"""
        return f"""I can help you understand this codebase! Here's what I found:

**Codebase Statistics:**
- Total files: {len(context['files'])}
- Total functions: {len(context['functions'])}
- Total classes: {len(context['classes'])}
- Total modules: {len(context['modules'])}

**Available Commands:**
- Ask about specific functions: "What does [functionName] do?"
- Ask about classes: "Show me the [className] class"
- Ask about workflows: "How does [process] work?"
- Ask about dependencies: "What depends on [module]?"
- Ask about architecture: "What is the architecture?"

Try asking a more specific question about the codebase!"""
    
    def _extract_entity_name(self, question: str) -> str:
        """Extract entity name from question"""
        # Simple extraction - look for quoted strings or common patterns
        match = re.search(r'["\']([^"\']+)["\']', question)
        if match:
            return match.group(1)
        
        q = question
        # Look for "the <Name> class"
        match = re.search(r'\bthe\s+([A-Za-z_][A-Za-z0-9_]*)\s+class\b', q, re.IGNORECASE)
        if match:
            return match.group(1)
        # Look for "class <Name>" but not "class in"
        match = re.search(r'\bclass\s+(?!in\b)([A-Za-z_][A-Za-z0-9_]*)\b', q, re.IGNORECASE)
        if match:
            return match.group(1)
        # Look for function <Name>
        match = re.search(r'\bfunction\s+([A-Za-z_][A-Za-z0-9_\.\:]*)\b', q, re.IGNORECASE)
        if match:
            return match.group(1)
        # Generic fallback: first CamelCase or snake_name token
        match = re.search(r'\b([A-Z][A-Za-z0-9_]+)\b', q)
        if match:
            return match.group(1)
        match = re.search(r'\b([a-z_][a-z0-9_]+)\b', q)
        if match:
            return match.group(1)
        
        return ''

    def _extract_file_hint(self, question: str) -> Optional[str]:
        """Extract an optional file path hint from the question (e.g., 'in app/advanced_features.py')."""
        match = re.search(r'\bin\s+([\w\\/\.-]+\.py)\b', question, re.IGNORECASE)
        if match:
            return match.group(1).replace('\\', '/').lower()
        return None
    
    def _extract_all_functions(self, parsed_files: List[ParsedFile]) -> List[FunctionInfo]:
        """Extract all functions from parsed files"""
        functions = []
        for file in parsed_files:
            if file.parsed:
                functions.extend(file.functions)
        return functions
    
    def _extract_all_classes(self, parsed_files: List[ParsedFile]) -> List[ClassInfo]:
        """Extract all classes from parsed files"""
        classes = []
        for file in parsed_files:
            if file.parsed:
                classes.extend(file.classes)
        return classes
    
    def _extract_all_modules(self, parsed_files: List[ParsedFile]) -> List[ParsedFile]:
        """Extract all modules from parsed files"""
        return [f for f in parsed_files if f.parsed]
    
    def _extract_all_exports(self, parsed_files: List[ParsedFile]) -> List[str]:
        """Extract all exports from parsed files"""
        exports = []
        for file in parsed_files:
            if file.parsed:
                exports.extend(file.exports)
        return exports
    
    def _extract_all_imports(self, parsed_files: List[ParsedFile]) -> List[str]:
        """Extract all imports from parsed files"""
        imports = []
        for file in parsed_files:
            if file.parsed:
                imports.extend([imp.module for imp in file.imports])
        return imports
    
    def _find_functions(self, name: str, functions: List[FunctionInfo], file_hint: Optional[str] = None) -> List[FunctionInfo]:
        """Find functions by name"""
        if not name:
            return functions[:10]  # Return first 10 if no name specified
        
        # Support class-qualified names like ClassName.method or ClassName:method
        class_part: Optional[str] = None
        method_part = name
        if '.' in name:
            class_part, method_part = name.split('.', 1)
        elif ':' in name:
            class_part, method_part = name.split(':', 1)

        results = [f for f in functions if method_part.lower() in f.name.lower()]
        if class_part:
            results = [f for f in results if (f.parent_class or '').lower() == class_part.lower()]
        # If a class is specified, further narrow down using the file hint if provided
        # Since FunctionInfo doesn't carry class name, we approximate using file_hint only
        if file_hint:
            file_hint_norm = file_hint
            results = [f for f in results if f.location.replace('\\', '/').lower().endswith(file_hint_norm)]
        return results
    
    def _find_classes(self, name: str, classes: List[ClassInfo], file_hint: Optional[str] = None) -> List[ClassInfo]:
        """Find classes by name"""
        if not name:
            return classes[:10]
        results = [c for c in classes if name.lower() in c.name.lower()]
        if file_hint:
            results = [c for c in results if c.location.replace('\\', '/').lower().endswith(file_hint)]
        return results
    
    def _find_modules(self, name: str, modules: List[ParsedFile]) -> List[ParsedFile]:
        """Find modules by name"""
        if not name:
            return modules[:10]
        
        return [m for m in modules if name.lower() in m.path.lower()]
    
    def _describe_function(self, func: FunctionInfo, files: Optional[List[ParsedFile]] = None) -> str:
        """Describe a function in detail"""
        description = f"""## Function: {func.name}

**Location:** {func.location}:{func.start_line}-{func.end_line}

**Parameters:**
{chr(10).join(f"- {param}" for param in func.parameters)}

**Return Type:** {func.return_annotation or 'Not specified'}

**Properties:**
- Async: {'Yes' if func.is_async else 'No'}
- Generator: {'Yes' if func.is_generator else 'No'}
- Method: {'Yes' if func.is_method else 'No'}
- Class Method: {'Yes' if func.is_classmethod else 'No'}
- Static Method: {'Yes' if func.is_staticmethod else 'No'}
- Parent Class: {func.parent_class or 'None'}
- Complexity: {func.complexity}
- Cognitive Complexity: {func.cognitive_complexity}
- Lines: {func.lines}

**Decorators:**
{', '.join(func.decorators) if func.decorators else 'None'}

**Docstring:**
{func.docstring or 'No documentation available'}"""

        # Optionally include code snippet
        if files is not None:
            code = self._get_code_snippet(func, files)
            if code:
                description += f"\n\n**Code:**\n\n{code}"
        return description

    def _get_code_snippet(self, func: FunctionInfo, files: List[ParsedFile]) -> str:
        """Return the source code snippet for the given function."""
        target_path = func.location.replace('\\', '/')
        for pf in files:
            if pf.parsed and pf.path.replace('\\', '/') == target_path and pf.content:
                lines = pf.content.splitlines()
                start = max(func.start_line - 1, 0)
                end = min(func.end_line, len(lines))
                snippet = "\n".join(lines[start:end])
                return f"```python\n{snippet}\n```"
        return ""
    
    def _describe_class(self, cls: ClassInfo) -> str:
        """Describe a class in detail"""
        def _one_line(text: Optional[str]) -> str:
            if not text:
                return ""
            first = text.strip().splitlines()[0].strip()
            return (first[:117] + '...') if len(first) > 120 else first

        methods_block_lines = []
        for method in cls.methods:
            modifiers = []
            if method.is_async:
                modifiers.append('async')
            if method.is_classmethod:
                modifiers.append('classmethod')
            if method.is_staticmethod:
                modifiers.append('staticmethod')
            mod = (" " + " ".join(modifiers)) if modifiers else ""
            summary = _one_line(method.docstring) or f"Implements {method.name.replace('_',' ')}"
            methods_block_lines.append(f"- {method.name}{mod}: {summary}")

        properties_block = "\n".join(f"- {prop}" for prop in cls.properties)
        methods_block = "\n".join(methods_block_lines)

        return f"""## Class: {cls.name}

**Location:** {cls.location}:{cls.start_line}-{cls.end_line}

**Base Classes:** {', '.join(cls.bases) if cls.bases else 'None'}

**Methods ({len(cls.methods)}):**
{methods_block}

**Properties ({len(cls.properties)}):**
{properties_block}

**Decorators:**
{', '.join(cls.decorators) if cls.decorators else 'None'}

**Abstract:** {'Yes' if cls.is_abstract else 'No'}

**Docstring:**
{cls.docstring or 'No documentation available'}"""
    
    def _describe_module(self, module: ParsedFile) -> str:
        """Describe a module in detail"""
        return f"""## Module: {module.path}

**Language:** {module.language}
**Lines:** {module.lines}

**Exports ({len(module.exports)}):**
{chr(10).join(f"- {exp}" for exp in module.exports)}

**Imports ({len(module.imports)}):**
{chr(10).join(f"- {imp.module}" for imp in module.imports)}

**Classes ({len(module.classes)}):**
{chr(10).join(f"- {cls.name}" for cls in module.classes)}

**Functions ({len(module.functions)}):**
{chr(10).join(f"- {func.name}" for func in module.functions)}"""
    
    def _list_available_functions(self, functions: List[FunctionInfo]) -> str:
        """List available functions"""
        return '\n'.join(f"- {func.name} ({func.location})" for func in functions[:20])
    
    def _list_available_classes(self, classes: List[ClassInfo]) -> str:
        """List available classes"""
        return '\n'.join(f"- {cls.name} ({cls.location})" for cls in classes[:20])
    
    def _list_available_modules(self, modules: List[ParsedFile]) -> str:
        """List available modules"""
        return '\n'.join(f"- {module.path}" for module in modules[:20])
    
    def _describe_multiple_functions(self, functions: List[FunctionInfo]) -> str:
        """Describe multiple functions"""
        descriptions = [self._describe_function(func) for func in functions]
        return f"Found {len(functions)} functions matching your query:\n\n" + "\n\n".join(descriptions)
    
    def _describe_multiple_classes(self, classes: List[ClassInfo]) -> str:
        """Describe multiple classes"""
        descriptions = [self._describe_class(cls) for cls in classes]
        return f"Found {len(classes)} classes matching your query:\n\n" + "\n\n".join(descriptions)
    
    def _describe_multiple_modules(self, modules: List[ParsedFile]) -> str:
        """Describe multiple modules"""
        descriptions = [self._describe_module(module) for module in modules]
        return f"Found {len(modules)} modules matching your query:\n\n" + "\n\n".join(descriptions)
    
    def _analyze_workflows(self, dependencies: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Analyze workflows from dependencies"""
        workflows = []
        
        if 'workflows' in dependencies:
            entry_points = dependencies['workflows'].get('entry_points', [])
            for entry in entry_points:
                workflows.append({
                    'name': entry['file'],
                    'type': 'entry-point',
                    'description': f"Entry point: {entry['reason']}"
                })
        
        return workflows
    
    def _describe_workflow(self, workflow: Dict[str, Any]) -> str:
        """Describe a workflow"""
        return f"""## Workflow: {workflow['name']}

**Type:** {workflow['type']}
**Description:** {workflow['description']}"""
    
    def _describe_all_workflows(self, workflows: List[Dict[str, Any]]) -> str:
        """Describe all workflows"""
        if not workflows:
            return 'No specific workflows identified. The codebase appears to be organized in a modular structure.'
        
        descriptions = [self._describe_workflow(workflow) for workflow in workflows]
        return "## Identified Workflows\n\n" + "\n\n".join(descriptions)
    
    def _show_dependencies(self, entity_name: str, context: Dict[str, Any]) -> str:
        """Show dependencies for an entity"""
        return f"Dependencies for '{entity_name}' would be shown here."
    
    def _show_imports(self, entity_name: str, context: Dict[str, Any]) -> str:
        """Show imports for an entity"""
        return f"Imports for '{entity_name}' would be shown here."
    
    def _show_exports(self, entity_name: str, context: Dict[str, Any]) -> str:
        """Show exports for an entity"""
        return f"Exports for '{entity_name}' would be shown here."
    
    def _show_dependency_info(self, entity_name: str, context: Dict[str, Any]) -> str:
        """Show dependency information for an entity"""
        return f"Dependency information for '{entity_name}' would be shown here."
    
    def _analyze_architecture(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze architecture from context"""
        dependencies = context['dependencies']
        return {
            'layers': dependencies.get('workflows', {}).get('layers', {}),
            'patterns': dependencies.get('workflows', {}).get('patterns', []),
            'entry_points': dependencies.get('workflows', {}).get('entry_points', []),
            'data_flow': dependencies.get('workflows', {}).get('data_flow', {}),
            'coupling': dependencies.get('coupling', {})
        }
    
    def _identify_potential_issues(self, entity_name: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify potential issues for an entity"""
        issues = []
        
        # Look for common issues
        functions = self._find_functions(entity_name, context['functions'])
        for func in functions:
            if func.complexity > 10:
                issues.append({
                    'type': 'High Complexity',
                    'severity': 'medium',
                    'description': f"Function {func.name} has high cyclomatic complexity ({func.complexity})",
                    'suggestion': 'Consider breaking this function into smaller, more focused functions'
                })
        
        return issues
    
    def _format_debugging_suggestions(self, issues: List[Dict[str, Any]]) -> str:
        """Format debugging suggestions"""
        if not issues:
            return "No specific issues found."
        
        suggestions = ["## Debugging Suggestions\n"]
        for issue in issues:
            suggestions.append(f"""
**{issue['type']}** ({issue['severity']})
- Issue: {issue['description']}
- Suggestion: {issue['suggestion']}
""")
        
        return "\n".join(suggestions)
    
    def _get_general_debugging_tips(self) -> str:
        """Get general debugging tips"""
        return """## General Debugging Tips

1. **Check for syntax errors** - Look for missing colons, brackets, or parentheses
2. **Verify imports** - Ensure all imported modules and functions exist
3. **Check function parameters** - Verify that function calls match the expected parameters
4. **Look for type mismatches** - Ensure variables are used with correct types
5. **Check async/await usage** - Verify proper handling of asynchronous operations
6. **Review error handling** - Look for unhandled exceptions or missing try-catch blocks
7. **Validate data flow** - Ensure data is properly passed between functions and modules"""

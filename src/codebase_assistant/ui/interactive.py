"""
Interactive mode for CodeBase Assistant
"""

from typing import Optional
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text
from rich.table import Table

from ..core.assistant import CodeBaseAssistant


class InteractiveMode:
    """Interactive mode for exploring codebases"""
    
    def __init__(self, assistant: CodeBaseAssistant, codebase_path: Path):
        self.assistant = assistant
        self.codebase_path = codebase_path
        self.analysis: Optional[dict] = None
        self.console = Console()
        self.is_running = True
    
    def start(self):
        """Start interactive mode"""
        self.console.print("[blue]🚀 Welcome to CodeBase Assistant Interactive Mode![/blue]")
        self.console.print(f"[gray]Analyzing codebase: {self.codebase_path}[/gray]")
        
        try:
            # Perform initial analysis
            self.console.print("[yellow]📊 Performing initial analysis...[/yellow]")
            self.analysis = self.assistant.analyze_codebase(self.codebase_path)
            self.console.print("[green]✅ Analysis complete![/green]")
            
            # Show welcome message with quick stats
            self._show_welcome_message()
            
            # Start main loop
            self._main_loop()
        except Exception as error:
            self.console.print(f"[red]❌ Error during analysis: {error}[/red]")
            raise
    
    def _show_welcome_message(self):
        """Show welcome message with quick stats"""
        stats = self.analysis.get('statistics', {})
        self.console.print("\n[cyan]📈 Quick Stats:[/cyan]")
        self.console.print(f"   Files: {stats.get('total_files', 0)} ({stats.get('parsed_files', 0)} parsed)")
        self.console.print(f"   Lines: {stats.get('total_lines', 0):,}")
        self.console.print(f"   Functions: {stats.get('total_functions', 0)}")
        self.console.print(f"   Classes: {stats.get('total_classes', 0)}")
        
        issues = self.analysis.get('insights', {}).get('potential_issues', [])
        circular = self.analysis.get('dependencies', {}).get('circular', [])
        
        if issues or circular:
            self.console.print("\n[yellow]⚠️  Issues Found:[/yellow]")
            if circular:
                self.console.print(f"   [red]Circular Dependencies: {len(circular)}[/red]")
            if issues:
                self.console.print(f"   [yellow]Potential Issues: {len(issues)}[/yellow]")
        else:
            self.console.print("\n[green]✅ No major issues found![/green]")
        
        self.console.print("\n[blue]💡 Type 'help' for available commands or ask me anything about your codebase![/blue]")
    
    def _main_loop(self):
        """Main interactive loop"""
        while self.is_running:
            try:
                user_input = Prompt.ask("\n[cyan]❓ What would you like to know?[/cyan]")
                
                if not user_input.strip():
                    self.console.print("[red]Please enter a question or command[/red]")
                    continue
                
                self._process_input(user_input.strip())
            except KeyboardInterrupt:
                self._exit()
                break
            except Exception as error:
                self.console.print(f"[red]❌ Error: {error}[/red]")
    
    def _process_input(self, user_input: str):
        """Process user input"""
        lower_input = user_input.lower()
        
        # Handle commands
        if lower_input in ['help', 'h']:
            self._show_help()
        elif lower_input in ['exit', 'quit', 'q']:
            self._exit()
        elif lower_input in ['stats', 'statistics']:
            self._show_statistics()
        elif lower_input in ['structure', 'arch']:
            self._show_architecture()
        elif lower_input in ['deps', 'dependencies']:
            self._show_dependencies()
        elif lower_input in ['issues', 'problems']:
            self._show_issues()
        elif lower_input in ['suggestions', 'improve']:
            self._show_suggestions()
        elif lower_input in ['functions', 'funcs']:
            self._show_functions()
        elif lower_input in ['classes']:
            self._show_classes()
        elif lower_input in ['modules']:
            self._show_modules()
        else:
            # Handle questions
            self._answer_question(user_input)
    
    def _show_help(self):
        """Show help information"""
        help_text = Text()
        help_text.append("📚 Available Commands:\n", style="bold cyan")
        help_text.append("  help, h          - Show this help message\n", style="white")
        help_text.append("  exit, quit, q    - Exit interactive mode\n", style="white")
        help_text.append("  stats            - Show codebase statistics\n", style="white")
        help_text.append("  structure, arch  - Show architecture overview\n", style="white")
        help_text.append("  deps             - Show dependency information\n", style="white")
        help_text.append("  issues           - Show potential issues\n", style="white")
        help_text.append("  suggestions      - Get improvement suggestions\n", style="white")
        help_text.append("  functions        - List all functions\n", style="white")
        help_text.append("  classes          - List all classes\n", style="white")
        help_text.append("  modules          - List all modules\n", style="white")
        
        help_text.append("\n💬 Example Questions:\n", style="bold cyan")
        help_text.append('  "What does the validateUser function do?"\n', style="white")
        help_text.append('  "Show me the UserService class"\n', style="white")
        help_text.append('  "How does authentication work?"\n', style="white")
        help_text.append('  "What depends on the database module?"\n', style="white")
        help_text.append('  "Where is the login function defined?"\n', style="white")
        help_text.append('  "What is the architecture of this project?"\n', style="white")
        
        self.console.print(Panel(help_text, title="Help", border_style="blue"))
    
    def _show_statistics(self):
        """Show codebase statistics"""
        stats = self.analysis.get('statistics', {})
        
        table = Table(title="📊 Codebase Statistics")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="white")
        
        table.add_row("Total Files", str(stats.get('total_files', 0)))
        table.add_row("Parsed Files", str(stats.get('parsed_files', 0)))
        table.add_row("Total Lines", f"{stats.get('total_lines', 0):,}")
        table.add_row("Total Functions", str(stats.get('total_functions', 0)))
        table.add_row("Total Classes", str(stats.get('total_classes', 0)))
        table.add_row("Average File Size", f"{stats.get('average_file_size', 0)} lines")
        
        self.console.print(table)
        
        # Language distribution
        languages = stats.get('languages', {})
        if languages:
            lang_table = Table(title="📝 Language Distribution")
            lang_table.add_column("Language", style="cyan")
            lang_table.add_column("Files", style="white")
            
            for lang, count in languages.items():
                lang_table.add_row(lang, str(count))
            
            self.console.print(lang_table)
    
    def _show_architecture(self):
        """Show architecture overview"""
        insights = self.analysis.get('insights', {})
        architecture = insights.get('architecture', {})
        
        arch_text = Text()
        arch_text.append("🏗️  Architecture Overview\n\n", style="bold cyan")
        
        layers = architecture.get('layers', {})
        if layers:
            arch_text.append("📁 Layers:\n", style="bold white")
            for layer, count in layers.items():
                arch_text.append(f"  {layer}: {count} files\n", style="white")
        
        patterns = architecture.get('design_patterns', [])
        if patterns:
            arch_text.append("\n🎨 Design Patterns:\n", style="bold white")
            for pattern in patterns:
                arch_text.append(f"  {pattern['type']} in {pattern['location']}\n", style="white")
        
        patterns = insights.get('patterns', [])
        if patterns:
            arch_text.append("\n🔍 Code Patterns:\n", style="bold white")
            for pattern in patterns:
                arch_text.append(f"  {pattern['type']} in {pattern['location']}\n", style="white")
        
        self.console.print(Panel(arch_text, title="Architecture", border_style="blue"))
    
    def _show_dependencies(self):
        """Show dependency information"""
        deps = self.analysis.get('dependencies', {})
        
        deps_text = Text()
        deps_text.append("🔗 Dependency Information\n\n", style="bold cyan")
        
        circular = deps.get('circular', [])
        if circular:
            deps_text.append("⚠️  Circular Dependencies:\n", style="bold red")
            for i, cycle in enumerate(circular, 1):
                deps_text.append(f"  {i}. {' → '.join(cycle)}\n", style="red")
        else:
            deps_text.append("✅ No Circular Dependencies\n", style="bold green")
        
        coupling = deps.get('coupling', {})
        if coupling:
            deps_text.append("\n📊 Coupling Analysis:\n", style="bold white")
            deps_text.append(f"  High Coupling: {len(coupling.get('high', []))} files\n", style="red")
            deps_text.append(f"  Medium Coupling: {len(coupling.get('medium', []))} files\n", style="yellow")
            deps_text.append(f"  Low Coupling: {len(coupling.get('low', []))} files\n", style="green")
        
        workflows = deps.get('workflows', {})
        entry_points = workflows.get('entry_points', [])
        if entry_points:
            deps_text.append("\n🚪 Entry Points:\n", style="bold white")
            for entry in entry_points:
                deps_text.append(f"  {entry['file']} ({entry['type']})\n", style="white")
        
        self.console.print(Panel(deps_text, title="Dependencies", border_style="blue"))
    
    def _show_issues(self):
        """Show potential issues"""
        issues = self.analysis.get('insights', {}).get('potential_issues', [])
        circular = self.analysis.get('dependencies', {}).get('circular', [])
        
        issues_text = Text()
        issues_text.append("⚠️  Issues Found\n\n", style="bold cyan")
        
        if circular:
            issues_text.append(f"🔄 Circular Dependencies ({len(circular)}):\n", style="bold red")
            for i, cycle in enumerate(circular, 1):
                issues_text.append(f"  {i}. {' → '.join(cycle)}\n", style="red")
        
        if issues:
            issues_text.append(f"\n⚠️  Potential Issues ({len(issues)}):\n", style="bold yellow")
            for i, issue in enumerate(issues, 1):
                issues_text.append(f"  {i}. {issue['type']} ({issue['severity']})\n", style="yellow")
                issues_text.append(f"     {issue['description']}\n", style="white")
                if issue.get('suggestion'):
                    issues_text.append(f"     💡 {issue['suggestion']}\n", style="gray")
        
        if not issues and not circular:
            issues_text.append("✅ No issues found! Your codebase looks healthy.\n", style="bold green")
        
        self.console.print(Panel(issues_text, title="Issues", border_style="yellow"))
    
    def _show_suggestions(self):
        """Show improvement suggestions"""
        self.console.print("[yellow]💡 Generating improvement suggestions...[/yellow]")
        
        try:
            suggestions = self.assistant.get_suggestions(self.codebase_path, 'all')
            self.console.print(Panel(suggestions, title="🎯 Suggestions", border_style="yellow"))
        except Exception as error:
            self.console.print(f"[red]❌ Error generating suggestions: {error}[/red]")
    
    def _show_functions(self):
        """Show functions list"""
        functions = self.analysis.get('structure', {}).get('functions', [])
        
        func_text = Text()
        func_text.append(f"🔧 Functions ({len(functions)}):\n\n", style="bold cyan")
        
        if not functions:
            func_text.append("  No functions found\n", style="gray")
        else:
            # Group functions by file
            functions_by_file = {}
            for func in functions:
                file_path = func.location
                if file_path not in functions_by_file:
                    functions_by_file[file_path] = []
                functions_by_file[file_path].append(func)
            
            for file_path, file_functions in list(functions_by_file.items())[:5]:  # Show first 5 files
                func_text.append(f"  📄 {file_path}:\n", style="white")
                for func in file_functions[:10]:  # Show first 10 functions per file
                    func_text.append(f"    {func.name} ({len(func.parameters)} params, complexity: {func.complexity})\n", style="gray")
                if len(file_functions) > 10:
                    func_text.append(f"    ... and {len(file_functions) - 10} more\n", style="gray")
        
        self.console.print(Panel(func_text, title="Functions", border_style="blue"))
    
    def _show_classes(self):
        """Show classes list"""
        classes = self.analysis.get('structure', {}).get('classes', [])
        
        class_text = Text()
        class_text.append(f"🏛️  Classes ({len(classes)}):\n\n", style="bold cyan")
        
        if not classes:
            class_text.append("  No classes found\n", style="gray")
        else:
            for cls in classes[:20]:  # Show first 20 classes
                class_text.append(f"  {cls.name} ({cls.location})\n", style="white")
                class_text.append(f"    Methods: {len(cls.methods)}, Properties: {len(cls.properties)}\n", style="gray")
            
            if len(classes) > 20:
                class_text.append(f"\n  ... and {len(classes) - 20} more classes\n", style="gray")
        
        self.console.print(Panel(class_text, title="Classes", border_style="blue"))
    
    def _show_modules(self):
        """Show modules list"""
        modules = self.analysis.get('structure', {}).get('modules', {})
        
        module_text = Text()
        module_text.append(f"📦 Modules ({len(modules)}):\n\n", style="bold cyan")
        
        for path, info in list(modules.items())[:10]:  # Show first 10 modules
            module_text.append(f"  {path}\n", style="white")
            module_text.append(f"    Classes: {info.get('classes', 0)}, Functions: {info.get('functions', 0)}, Exports: {info.get('exports', 0)}, Imports: {info.get('imports', 0)}\n", style="gray")
        
        if len(modules) > 10:
            module_text.append(f"\n  ... and {len(modules) - 10} more modules\n", style="gray")
        
        self.console.print(Panel(module_text, title="Modules", border_style="blue"))
    
    def _answer_question(self, question: str):
        """Answer a question about the codebase"""
        self.console.print("[yellow]🤔 Processing your question...[/yellow]")
        
        try:
            answer = self.assistant.ask_question(self.codebase_path, question)
            self.console.print(Panel(answer, title="💡 Answer", border_style="green"))
        except Exception as error:
            self.console.print(f"[red]❌ Error processing question: {error}[/red]")
    
    def _exit(self):
        """Exit interactive mode"""
        self.console.print("\n[blue]👋 Thanks for using CodeBase Assistant![/blue]")
        self.console.print("[gray]Happy coding! 🚀[/gray]")
        self.is_running = False

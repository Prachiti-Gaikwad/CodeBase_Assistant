#!/usr/bin/env python3
"""
Command Line Interface for CodeBase Assistant
"""

import click
import sys
import os
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from .core.assistant import CodeBaseAssistant
from .ui.interactive import InteractiveMode

def _create_console() -> Console:
    """Create a Console configured safely for Windows and non-UTF8 terminals."""
    encoding = (getattr(sys.stdout, "encoding", None) or "utf-8").lower()
    force_plain = os.environ.get("RICH_FORCE_TERMINAL", "0") == "0"
    no_color = os.environ.get("RICH_NO_COLOR", "0") == "1"
    # If using a legacy Windows codepage (e.g., cp1252), disable emojis and colors
    is_legacy_cp = encoding.startswith("cp") and encoding != "cp65001"
    return Console(emoji=not is_legacy_cp, no_color=no_color or is_legacy_cp, force_terminal=not force_plain)

console = _create_console()

@click.group()
@click.version_option(version="1.0.0", prog_name="CodeBase Assistant")
def main():
    """
    CodeBase Assistant - AI-powered codebase analysis tool
    
    Help developers understand large codebases by answering questions,
    analyzing dependencies, and suggesting improvements.
    """
    pass

@main.command()
@click.argument('path', type=click.Path(exists=True, path_type=Path))
@click.option('-o', '--output', type=click.Path(path_type=Path), help='Output file for analysis results')
@click.option('-f', '--format', type=click.Choice(['json', 'markdown', 'html']), default='markdown', help='Output format')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def analyze(path, output, format, verbose):
    """Analyze a codebase and generate insights."""
    try:
        console.print(f"[blue]🔍 Analyzing codebase: {path}[/blue]")
        
        assistant = CodeBaseAssistant()
        analysis = assistant.analyze_codebase(path)
        
        if output:
            assistant.save_analysis(analysis, output, format)
            console.print(f"[green]✅ Analysis saved to {output}[/green]")
        else:
            # Display summary
            _display_analysis_summary(analysis)
            
    except Exception as e:
        console.print(f"[red]❌ Error analyzing codebase: {e}[/red]")
        sys.exit(1)

@main.command()
@click.argument('path', type=click.Path(exists=True, path_type=Path))
@click.argument('question', type=str)
@click.option('--output', '-o', type=click.Path(path_type=Path), help='Write the answer to a file instead of the console')
@click.option('--citations', is_flag=True, help='Append a References section with file paths and line ranges used')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def ask(path, question, output, citations, verbose):
    """Ask questions about the codebase."""
    try:
        console.print(f"[blue]🤔 Processing your question...[/blue]")
        
        assistant = CodeBaseAssistant()
        answer = assistant.ask_question(path, question, include_citations=citations)
        
        if output:
            # Save plain text answer
            assistant.filesystem.write_file(output, answer)
            console.print(f"[green]✅ Answer written to {output}[/green]")
        else:
            console.print(Panel(answer, title="💡 Answer", border_style="green"))
        
    except Exception as e:
        console.print(f"[red]❌ Error processing question: {e}[/red]")
        sys.exit(1)

@main.command()
@click.argument('path', type=click.Path(exists=True, path_type=Path))
@click.option('-t', '--type', type=click.Choice(['performance', 'security', 'style', 'all']), default='all', help='Type of suggestions')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def suggest(path, type, verbose):
    """Get improvement suggestions for the codebase."""
    try:
        console.print(f"[blue]💡 Generating improvement suggestions...[/blue]")
        
        assistant = CodeBaseAssistant()
        suggestions = assistant.get_suggestions(path, type)
        
        console.print(Panel(suggestions, title="🎯 Suggestions", border_style="yellow"))
        
    except Exception as e:
        console.print(f"[red]❌ Error generating suggestions: {e}[/red]")
        sys.exit(1)

@main.command()
@click.argument('path', type=click.Path(exists=True, path_type=Path))
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def interactive(path, verbose):
    """Start interactive mode for exploring the codebase."""
    try:
        console.print(f"[blue]🚀 Starting interactive mode...[/blue]")
        
        assistant = CodeBaseAssistant()
        interactive_mode = InteractiveMode(assistant, path)
        interactive_mode.start()
        
    except Exception as e:
        console.print(f"[red]❌ Error starting interactive mode: {e}[/red]")
        sys.exit(1)

def _display_analysis_summary(analysis):
    """Display a summary of the analysis results."""
    stats = analysis.get('statistics', {})
    insights = analysis.get('insights', {})
    dependencies = analysis.get('dependencies', {})
    
    # Create summary panel
    summary_text = Text()
    summary_text.append("📊 Analysis Summary\n\n", style="bold blue")
    
    # Statistics
    summary_text.append("📈 Statistics:\n", style="bold")
    summary_text.append(f"  Files: {stats.get('total_files', 0)} ({stats.get('parsed_files', 0)} parsed)\n")
    summary_text.append(f"  Lines: {stats.get('total_lines', 0):,}\n")
    summary_text.append(f"  Functions: {stats.get('total_functions', 0)}\n")
    summary_text.append(f"  Classes: {stats.get('total_classes', 0)}\n\n")
    
    # Issues
    issues = insights.get('potential_issues', [])
    circular_deps = dependencies.get('circular', [])
    
    if issues or circular_deps:
        summary_text.append("⚠️ Issues Found:\n", style="bold yellow")
        if circular_deps:
            summary_text.append(f"  Circular Dependencies: {len(circular_deps)}\n", style="red")
        if issues:
            summary_text.append(f"  Potential Issues: {len(issues)}\n", style="yellow")
    else:
        summary_text.append("✅ No major issues found!\n", style="bold green")
    
    # Languages
    languages = stats.get('languages', {})
    if languages:
        summary_text.append("\n📝 Languages:\n", style="bold")
        for lang, count in languages.items():
            summary_text.append(f"  {lang}: {count} files\n")
    
    console.print(Panel(summary_text, title="CodeBase Analysis", border_style="blue"))

if __name__ == '__main__':
    main()

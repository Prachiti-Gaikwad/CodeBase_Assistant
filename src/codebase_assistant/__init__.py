"""
CodeBase Assistant - Python Version

An AI-powered assistant to help developers understand large codebases.
The assistant can answer questions about functions, classes, and modules,
explain workflows and dependencies, and suggest code improvements.
"""

__version__ = "1.0.0"
__author__ = "CodeBase Assistant Team"
__email__ = "team@codebase-assistant.com"

from .core.assistant import CodeBaseAssistant
from .core.parser import CodeParser
from .core.dependency_analyzer import DependencyAnalyzer
from .core.question_answerer import QuestionAnswerer
from .core.suggestion_engine import SuggestionEngine

__all__ = [
    "CodeBaseAssistant",
    "CodeParser", 
    "DependencyAnalyzer",
    "QuestionAnswerer",
    "SuggestionEngine",
]

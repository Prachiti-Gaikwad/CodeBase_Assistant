"""
Core modules for CodeBase Assistant
"""

from .assistant import CodeBaseAssistant
from .parser import CodeParser
from .dependency_analyzer import DependencyAnalyzer
from .question_answerer import QuestionAnswerer
from .suggestion_engine import SuggestionEngine

__all__ = [
    "CodeBaseAssistant",
    "CodeParser",
    "DependencyAnalyzer", 
    "QuestionAnswerer",
    "SuggestionEngine",
]

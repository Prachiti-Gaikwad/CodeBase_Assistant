#!/usr/bin/env python3
"""
CodeBase Assistant - Python Version
An AI-powered assistant to help developers understand large codebases.
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="codebase-assistant",
    version="1.0.0",
    author="CodeBase Assistant Team",
    author_email="team@codebase-assistant.com",
    description="An AI-powered assistant to help developers understand large codebases",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/codebase-assistant/codebase-assistant",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Software Development :: Quality Assurance",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "graph": [
            "networkx>=3.0.0",
            "matplotlib>=3.7.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "codebase-assistant=codebase_assistant.cli:main",
            "cba=codebase_assistant.cli:main",
        ],
    },
    keywords=[
        "codebase",
        "assistant",
        "developer-tools",
        "code-analysis",
        "documentation",
        "python",
        "ast",
        "dependencies",
    ],
    project_urls={
        "Bug Reports": "https://github.com/codebase-assistant/codebase-assistant/issues",
        "Source": "https://github.com/codebase-assistant/codebase-assistant",
        "Documentation": "https://codebase-assistant.readthedocs.io/",
    },
)

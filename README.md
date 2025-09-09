# CodeBase Assistant

An AI-powered assistant to help developers understand large Python codebases. The assistant can answer questions about functions, classes, and modules, explain workflows and dependencies, and suggest code improvements or debugging hints.

## ✨ Latest Features

- **Symbol-Aware Q&A**: Get precise answers with code snippets and references
- **Clickable Citations**: HTML reports with clickable links to specific code locations
- **Enhanced Analysis**: Detailed method summaries and architectural insights
- **Interactive Mode**: Explore codebases through an intuitive command-line interface

## 🚀 Features

- **Python Code Analysis**: Parse and analyze Python codebases using AST
- **Question Answering**: Ask questions about functions, classes, modules, and workflows
- **Dependency Analysis**: Understand module dependencies and identify circular dependencies
- **Architecture Insights**: Identify design patterns and architectural layers
- **Improvement Suggestions**: Get suggestions for performance, security, and style improvements
- **Interactive Mode**: Explore your codebase through an interactive command-line interface
- **Report Generation**: Generate detailed analysis reports in Markdown, HTML, or JSON format

## 📦 Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/codebase-assistant.git
cd codebase-assistant

# Install dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .

# Or install globally
pip install .
```

## 🛠️ Usage

### Command Line Interface

The CodeBase Assistant provides several commands to analyze and explore your Python codebase:

#### Analyze a Codebase

```bash
# Basic analysis
codebase-assistant analyze /path/to/your/codebase

# Save analysis to file
codebase-assistant analyze /path/to/your/codebase -o analysis.md

# Generate JSON report
codebase-assistant analyze /path/to/your/codebase -o analysis.json -f json

# Generate HTML report
codebase-assistant analyze /path/to/your/codebase -o analysis.html -f html
```

#### Ask Questions

```bash
# Ask about a specific function
codebase-assistant ask /path/to/your/codebase "What does the validate_user function do?"

# Ask about a class with citations
codebase-assistant ask /path/to/your/codebase "Show me the UserService class" --citations

# Ask about workflows
codebase-assistant ask /path/to/your/codebase "How does authentication work?"

# Ask about dependencies
codebase-assistant ask /path/to/your/codebase "What depends on the database module?"

# Save answers to file
codebase-assistant ask /path/to/your/codebase "Show me the main function" -o answer.md
```

#### Get Improvement Suggestions

```bash
# Get all suggestions
codebase-assistant suggest /path/to/your/codebase

# Get specific type of suggestions
codebase-assistant suggest /path/to/your/codebase -t performance
codebase-assistant suggest /path/to/your/codebase -t security
codebase-assistant suggest /path/to/your/codebase -t style
```

#### Interactive Mode

```bash
# Start interactive exploration
codebase-assistant interactive /path/to/your/codebase
```

In interactive mode, you can:
- Ask questions naturally
- Use commands like `stats`, `structure`, `deps`, `issues`
- Get real-time suggestions
- Explore your codebase step by step

### Example Questions

The assistant can answer various types of questions:

**Function Questions:**
- "What does the `calculate_total` function do?"
- "Where is the `login` function defined?"
- "What parameters does `process_payment` take?"
- "Show me the `validate_user` function"

**Class Questions:**
- "What is the `UserService` class?"
- "What methods does `DatabaseConnection` have?"
- "Show me the `AuthenticationManager` class"

**Module Questions:**
- "What is in the `utils` module?"
- "What does the `auth` module do?"
- "Show me the `database` module"

**Workflow Questions:**
- "How does the user registration workflow work?"
- "What is the flow of payment processing?"
- "How is data validated in this system?"

**Dependency Questions:**
- "What depends on the `config` module?"
- "What does `user_service` import?"
- "Show me dependencies of `auth`"

**Architecture Questions:**
- "What is the architecture of this project?"
- "How is the code organized?"
- "What patterns are used?"

**Debugging Questions:**
- "Why is the `login` function not working?"
- "What's wrong with the `payment` module?"
- "How to fix the authentication issue?"

## 📊 Analysis Features

### Python Code Structure Analysis
- Function extraction with complexity metrics
- Class analysis with methods and properties
- Module organization and imports/exports
- Type hints and annotations analysis
- Decorator analysis

### Dependency Analysis
- Import dependency graph construction
- Circular dependency detection
- Coupling analysis (high/medium/low)
- Entry point identification
- Data flow analysis

### Architecture Insights
- Layer identification (presentation, business, data, utilities)
- Design pattern detection (MVC, Repository, Service Layer)
- Workflow pattern analysis
- Entry point and data flow mapping

### Quality Metrics
- Cyclomatic complexity calculation
- Cognitive complexity analysis
- Code duplication detection
- File size and structure metrics
- Python-specific best practices

## 🎯 Improvement Suggestions

The assistant provides suggestions in several categories:

### Performance
- Large file detection and splitting recommendations
- High complexity function identification
- Deep nesting detection
- Long parameter list suggestions
- Inefficient loop patterns

### Security
- `eval()` and `exec()` usage detection
- Pickle deserialization warnings
- Hardcoded secret detection
- SQL injection pattern detection
- Input validation suggestions

### Style
- PEP 8 naming convention validation
- Code duplication identification
- Magic number detection
- Long line identification
- Missing docstring detection

### Architecture
- Circular dependency resolution
- High coupling reduction
- Missing entry point identification
- Design pattern recommendations

### Maintainability
- Missing documentation detection
- Code organization suggestions
- Refactoring recommendations
- Python best practices

## 📁 Project Structure

```
codebase-assistant/
├── src/
│   └── codebase_assistant/
│       ├── core/
│       │   ├── assistant.py          # Main assistant class
│       │   ├── parser.py             # Python AST parser
│       │   ├── dependency_analyzer.py # Dependency analysis
│       │   ├── question_answerer.py  # Q&A system with citations
│       │   ├── suggestion_engine.py  # Improvement suggestions
│       │   └── filesystem.py         # File system utilities
│       ├── ui/
│       │   └── interactive.py        # Interactive CLI interface
│       ├── utils/
│       │   └── report_generator.py   # Report generation with anchors
│       ├── cli.py                    # CLI entry point
│       └── __init__.py
├── examples/
│   ├── sample_project.py             # Test codebase
│   └── usage_examples.md             # Usage guide
├── requirements.txt                  # Python dependencies
├── setup.py                         # Package setup
├── README.md                        # This file
├── LICENSE                          # MIT license
└── .gitignore                       # Git ignore rules
```

## 🔧 Configuration

The assistant automatically detects and analyzes:
- Python files (`.py`)
- Python stub files (`.pyi`)

It ignores common directories:
- `__pycache__/`
- `.git/`
- `node_modules/`
- `dist/`, `build/`, `coverage/`
- `.pytest_cache/`, `.mypy_cache/`, `.tox/`
- `venv/`, `env/`, `.venv/`
- `site-packages/`

## 🚀 Getting Started

1. **Install the tool:**
   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

2. **Analyze your first codebase:**
   ```bash
   codebase-assistant analyze ./my-python-project
   ```

3. **Try interactive mode:**
   ```bash
   codebase-assistant interactive ./my-python-project
   ```

4. **Ask your first question:**
   ```bash
   codebase-assistant ask ./my-python-project "What is the main entry point?"
   ```

## 🐍 Python-Specific Features

### AST-Based Analysis
- Full Python AST parsing for accurate analysis
- Support for Python 3.8+ syntax
- Type hint analysis
- Decorator pattern recognition
- Async/await support

### Python Best Practices
- PEP 8 style checking
- Python naming conventions
- Docstring analysis
- Import organization
- Exception handling patterns

### Advanced Python Features
- Class inheritance analysis
- Method resolution order (MRO)
- Property and descriptor detection
- Context manager analysis
- Generator and coroutine detection

## 📈 Real-World Scenarios

### Scenario 1: Understanding a New Python Codebase

```bash
# Start with overall analysis
codebase-assistant analyze ./django-project -o initial-analysis.md

# Get architecture overview
codebase-assistant ask ./django-project "What is the overall architecture?"

# Find entry points
codebase-assistant ask ./django-project "What are the main entry points?"

# Understand key workflows
codebase-assistant ask ./django-project "How does the main business logic work?"
```

### Scenario 2: Debugging Python Issues

```bash
# Find potential issues
codebase-assistant suggest ./flask-app -t all

# Ask about specific error-prone areas
codebase-assistant ask ./flask-app "What could cause authentication failures?"

# Check for circular dependencies
codebase-assistant ask ./flask-app "Are there any circular dependencies?"
```

### Scenario 3: Code Review Preparation

```bash
# Get comprehensive analysis
codebase-assistant analyze ./feature-branch -o review-analysis.md

# Check for style issues
codebase-assistant suggest ./feature-branch -t style

# Understand complex functions
codebase-assistant ask ./feature-branch "What are the most complex functions?"
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with Python's built-in `ast` module for parsing
- Uses [Click](https://click.palletsprojects.com/) for CLI interface
- Interactive mode powered by [Rich](https://rich.readthedocs.io/)
- Enhanced with [Radon](https://radon.readthedocs.io/) for complexity analysis



---

**Happy Python coding! 🐍🚀**

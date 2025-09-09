# CodeBase Assistant Python Usage Examples

This document provides practical examples of how to use the CodeBase Assistant with Python codebases.

## 🚀 Getting Started

First, make sure you have the CodeBase Assistant installed and ready to use:

```bash
# Install dependencies
pip install -r requirements.txt
pip install -e .

# Test with the sample project
codebase-assistant analyze examples/sample_python_project.py
```

## 📊 Analysis Examples

### Basic Analysis

```bash
# Analyze a single Python file
codebase-assistant analyze examples/sample_python_project.py

# Analyze a directory
codebase-assistant analyze ./src

# Save analysis to file
codebase-assistant analyze ./src -o analysis-report.md
```

### Generate Different Report Formats

```bash
# Markdown report (default)
codebase-assistant analyze ./src -o report.md -f markdown

# JSON report
codebase-assistant analyze ./src -o report.json -f json

# HTML report
codebase-assistant analyze ./src -o report.html -f html
```

## 💬 Question Examples

### Function Questions

```bash
# Ask about a specific function
codebase-assistant ask examples/sample_python_project.py "What does the create_user function do?"

# Ask about function parameters
codebase-assistant ask examples/sample_python_project.py "What parameters does authenticate_user take?"

# Ask about function location
codebase-assistant ask examples/sample_python_project.py "Where is the hash_password function defined?"

# Ask about function complexity
codebase-assistant ask examples/sample_python_project.py "Show me the most complex functions"
```

### Class Questions

```bash
# Ask about a specific class
codebase-assistant ask examples/sample_python_project.py "What is the UserService class?"

# Ask about class methods
codebase-assistant ask examples/sample_python_project.py "What methods does DatabaseConnection have?"

# Ask about class structure
codebase-assistant ask examples/sample_python_project.py "Show me the UserRepository class"

# Ask about class relationships
codebase-assistant ask examples/sample_python_project.py "How does UserService relate to UserRepository?"
```

### Module Questions

```bash
# Ask about module contents
codebase-assistant ask examples/sample_python_project.py "What is in the sample_python_project module?"

# Ask about module exports
codebase-assistant ask examples/sample_python_project.py "What does the sample_python_project module export?"

# Ask about module structure
codebase-assistant ask examples/sample_python_project.py "Show me the module structure"
```

### Workflow Questions

```bash
# Ask about authentication workflow
codebase-assistant ask examples/sample_python_project.py "How does user authentication work?"

# Ask about user creation flow
codebase-assistant ask examples/sample_python_project.py "What is the flow for creating a new user?"

# Ask about data flow
codebase-assistant ask examples/sample_python_project.py "How does data flow through the application?"

# Ask about error handling
codebase-assistant ask examples/sample_python_project.py "How are errors handled in this system?"
```

### Dependency Questions

```bash
# Ask about dependencies
codebase-assistant ask examples/sample_python_project.py "What depends on the database module?"

# Ask about imports
codebase-assistant ask examples/sample_python_project.py "What does UserService import?"

# Ask about exports
codebase-assistant ask examples/sample_python_project.py "What does the sample_python_project export?"

# Ask about circular dependencies
codebase-assistant ask examples/sample_python_project.py "Are there any circular dependencies?"
```

### Architecture Questions

```bash
# Ask about overall architecture
codebase-assistant ask examples/sample_python_project.py "What is the architecture of this project?"

# Ask about design patterns
codebase-assistant ask examples/sample_python_project.py "What design patterns are used?"

# Ask about code organization
codebase-assistant ask examples/sample_python_project.py "How is the code organized?"

# Ask about layers
codebase-assistant ask examples/sample_python_project.py "What are the different layers in this system?"
```

### Debugging Questions

```bash
# Ask about potential issues
codebase-assistant ask examples/sample_python_project.py "What could be wrong with the authentication?"

# Ask about error scenarios
codebase-assistant ask examples/sample_python_project.py "What happens when authentication fails?"

# Ask about debugging tips
codebase-assistant ask examples/sample_python_project.py "How to debug login issues?"

# Ask about troubleshooting
codebase-assistant ask examples/sample_python_project.py "Troubleshoot database connection problems"
```

## 🎯 Suggestion Examples

### Get All Suggestions

```bash
# Get comprehensive improvement suggestions
codebase-assistant suggest examples/sample_python_project.py
```

### Get Specific Types of Suggestions

```bash
# Performance suggestions
codebase-assistant suggest examples/sample_python_project.py -t performance

# Security suggestions
codebase-assistant suggest examples/sample_python_project.py -t security

# Style suggestions
codebase-assistant suggest examples/sample_python_project.py -t style
```

## 🎮 Interactive Mode Examples

Start interactive mode and try these commands:

```bash
codebase-assistant interactive examples/sample_python_project.py
```

### Interactive Commands

```
❓ What would you like to know? help
❓ What would you like to know? stats
❓ What would you like to know? structure
❓ What would you like to know? deps
❓ What would you like to know? issues
❓ What would you like to know? suggestions
❓ What would you like to know? functions
❓ What would you like to know? classes
❓ What would you like to know? modules
```

### Interactive Questions

```
❓ What would you like to know? What does the create_user function do?
❓ What would you like to know? Show me the UserService class
❓ What would you like to know? How does user authentication work?
❓ What would you like to know? What depends on the database?
❓ What would you like to know? What is the architecture of this project?
❓ What would you like to know? Are there any potential issues?
```

## 📈 Real-World Python Scenarios

### Scenario 1: Understanding a Django Project

```bash
# Start with overall analysis
codebase-assistant analyze ./my-django-project -o initial-analysis.md

# Get architecture overview
codebase-assistant ask ./my-django-project "What is the overall architecture?"

# Find entry points
codebase-assistant ask ./my-django-project "What are the main entry points?"

# Understand Django patterns
codebase-assistant ask ./my-django-project "How are Django models organized?"
```

### Scenario 2: Debugging Flask Issues

```bash
# Find potential issues
codebase-assistant suggest ./flask-app -t all

# Ask about specific error-prone areas
codebase-assistant ask ./flask-app "What could cause authentication failures?"

# Check for circular dependencies
codebase-assistant ask ./flask-app "Are there any circular dependencies?"
```

### Scenario 3: Code Review for FastAPI

```bash
# Get comprehensive analysis
codebase-assistant analyze ./fastapi-service -o review-analysis.md

# Check for style issues
codebase-assistant suggest ./fastapi-service -t style

# Understand complex functions
codebase-assistant ask ./fastapi-service "What are the most complex functions?"
```

### Scenario 4: Refactoring Legacy Python Code

```bash
# Identify high coupling
codebase-assistant ask ./legacy-python "What modules have high coupling?"

# Find code duplication
codebase-assistant suggest ./legacy-python -t style

# Understand dependencies before refactoring
codebase-assistant ask ./legacy-python "What depends on the old authentication module?"
```

## 🐍 Python-Specific Features

### AST Analysis Examples

```bash
# Analyze Python decorators
codebase-assistant ask ./project "What decorators are used in this codebase?"

# Check for async/await patterns
codebase-assistant ask ./project "How are async functions used?"

# Analyze type hints
codebase-assistant ask ./project "What type hints are used?"
```

### Python Best Practices

```bash
# Check PEP 8 compliance
codebase-assistant suggest ./project -t style

# Find missing docstrings
codebase-assistant ask ./project "Which functions lack documentation?"

# Analyze import organization
codebase-assistant ask ./project "How are imports organized?"
```

### Advanced Python Features

```bash
# Analyze class inheritance
codebase-assistant ask ./project "What is the class inheritance hierarchy?"

# Check for design patterns
codebase-assistant ask ./project "What design patterns are implemented?"

# Analyze exception handling
codebase-assistant ask ./project "How are exceptions handled?"
```

## 🔧 Advanced Usage

### Combining Commands

```bash
# Analyze and get suggestions in one workflow
codebase-assistant analyze ./src -o analysis.md && \
codebase-assistant suggest ./src -t performance > performance-suggestions.md && \
codebase-assistant suggest ./src -t security > security-suggestions.md
```

### Batch Question Processing

```bash
# Create a script to ask multiple questions
cat > questions.txt << EOF
What is the main architecture?
What are the entry points?
How does authentication work?
What are the potential issues?
EOF

# Process questions (you'd need to create a wrapper script)
while read question; do
  echo "Q: $question"
  codebase-assistant ask ./src "$question"
  echo "---"
done < questions.txt
```

### Integration with Python Development Tools

```bash
# Add to your CI pipeline
codebase-assistant analyze ./src -o analysis.json -f json
codebase-assistant suggest ./src -t security > security-report.md

# Check for critical issues
if grep -q "severity.*high" security-report.md; then
  echo "High severity security issues found!"
  exit 1
fi
```

### Integration with pytest

```bash
# Analyze test files
codebase-assistant analyze ./tests -o test-analysis.md

# Check test coverage patterns
codebase-assistant ask ./tests "How are tests organized?"
```

## 📝 Python-Specific Tips and Best Practices

### 1. Start with Analysis
Always begin with a full analysis to understand the Python codebase structure:
```bash
codebase-assistant analyze ./your-python-project -o analysis.md
```

### 2. Use Interactive Mode for Exploration
Interactive mode is great for exploring Python-specific patterns:
```bash
codebase-assistant interactive ./your-python-project
```

### 3. Ask Python-Specific Questions
Be specific about Python concepts in your questions:
- ✅ "What does the `validate_user` function do?"
- ✅ "How are Django models structured?"
- ✅ "What decorators are used in this codebase?"
- ❌ "What does this function do?"

### 4. Focus on Python Best Practices
Use suggestions to improve Python code quality:
```bash
codebase-assistant suggest ./src -t style  # PEP 8 compliance
codebase-assistant suggest ./src -t security  # Python security issues
```

### 5. Regular Health Checks
Run regular analysis to track Python codebase health:
```bash
# Weekly analysis
codebase-assistant analyze ./src -o weekly-analysis-$(date +%Y-%m-%d).md
```

### 6. Python Framework-Specific Analysis
For specific Python frameworks:
```bash
# Django projects
codebase-assistant ask ./django-project "How are Django models organized?"

# Flask applications
codebase-assistant ask ./flask-app "What are the Flask routes?"

# FastAPI services
codebase-assistant ask ./fastapi-service "How are FastAPI endpoints structured?"
```

## 🚨 Troubleshooting

### Common Issues

1. **"No files found" error**
   - Check if the path exists
   - Ensure the directory contains Python files (.py, .pyi)

2. **"Parsing failed" warnings**
   - Check for syntax errors in your Python code
   - Ensure files are valid Python 3.8+ code

3. **"No questions answered"**
   - Try more specific questions
   - Check if the function/class names exist in your codebase

### Getting Help

```bash
# Show help for any command
codebase-assistant --help
codebase-assistant analyze --help
codebase-assistant ask --help
codebase-assistant suggest --help
codebase-assistant interactive --help
```

## 🎯 Python-Specific Recommendations

### 1. Use Type Hints
The assistant can analyze type hints and suggest improvements:
```bash
codebase-assistant suggest ./src -t style  # Will suggest adding type hints
```

### 2. Follow PEP 8
Check for Python style compliance:
```bash
codebase-assistant suggest ./src -t style
```

### 3. Use Python Design Patterns
The assistant can identify and suggest design patterns:
```bash
codebase-assistant ask ./src "What design patterns are used?"
```

### 4. Optimize Python Performance
Get Python-specific performance suggestions:
```bash
codebase-assistant suggest ./src -t performance
```

---

These examples should help you get started with the CodeBase Assistant for Python projects. The tool is specifically designed to understand Python's unique features and provide relevant insights for Python development!

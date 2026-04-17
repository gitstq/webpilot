# 🚀 WebPilot

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Playwright-Powered-orange.svg" alt="Playwright Powered">
</p>

<p align="center">
  <b>YAML-Driven AI Browser Automation Framework</b><br>
  Enable AI agents to automate browser operations with zero coding - just configure and run
</p>

<p align="center">
  🌐 <a href="README.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <b>English</b>
</p>

---

## 🎉 Introduction

WebPilot is a lightweight, user-friendly browser automation framework inspired by [browser-use](https://github.com/browser-use/browser-use), but with a completely different design philosophy:

- **YAML Configuration-Driven** - Define automation tasks via YAML files without writing Python code
- **Visual Execution Reports** - Automatically generate beautiful HTML execution reports with step-by-step screenshots
- **Task Chain Orchestration** - Support complex multi-step task workflows
- **AI Enhancement** - Optional LLM integration for intelligent decision-making and adaptive operations
- **Multi-language Documentation** - Available in Simplified Chinese, Traditional Chinese, and English

### Pain Points Solved

| Traditional Solutions | WebPilot |
|---------------------|----------|
| Need to write complex selectors and code | YAML configuration, get started in 5 minutes |
| Difficult debugging, hard to track execution | Automatic screenshots at each step, visual reports |
| Single task execution, hard to orchestrate workflows | Support conditional branches, loops, variable passing |
| Depend on foreign network resources | Built-in mirror configuration support |

### Inspiration

This project is inspired by [browser-use](https://github.com/browser-use/browser-use), with the following differentiated improvements:
- Lighter architecture design
- YAML configuration-first workflow
- Enhanced observability and reporting capabilities
- Optimized for network environments in mainland China

---

## ✨ Core Features

- 📝 **YAML Configuration** - Declarative task definition, no programming skills required
- 🎨 **Visual Reports** - Auto-generate HTML/Markdown/JSON execution reports
- 📸 **Auto Screenshots** - Automatic screenshots at each step for debugging and auditing
- 🔗 **Task Chains** - Support multi-step task orchestration, conditional branches, loops
- 🤖 **AI Integration** - Optional OpenAI/Claude/Ollama support
- 🌐 **Multi-LLM Support** - Support mainstream LLM providers
- 📦 **Zero-Dependency Deployment** - Pure Python implementation, easy to install
- 🚀 **Async Architecture** - Based on Playwright, high-performance async execution

---

## 🚀 Quick Start

### Requirements

- Python 3.10+
- Playwright browser drivers

### Installation

```bash
# Install with pip
pip install webpilot

# Install browser drivers
playwright install chromium
```

### Get Started in One Minute

1. **Create task file** `my_task.yaml`:

```yaml
name: My First Task
description: Visit example website and take screenshot
url: https://example.com

steps:
  - name: Wait for page load
    action: wait
    params:
      seconds: 2

  - name: Take screenshot
    action: screenshot
    params:
      path: "screenshots/example.png"
      full_page: true
```

2. **Run the task**:

```bash
webpilot run my_task.yaml
```

3. **View the report**:

After execution, check the generated HTML report in the `reports/` directory.

---

## 📖 Detailed Usage Guide

### CLI Commands

```bash
# Run task file
webpilot run task.yaml

# Run in headless mode
webpilot run task.yaml --headless

# Generate Markdown report
webpilot run task.yaml --report markdown

# Quick open webpage
webpilot open https://example.com

# Create example task
webpilot init my_task

# Check environment
webpilot doctor

# View configuration
webpilot config
```

### Task Configuration

```yaml
name: Task Name
description: Task Description
url: https://starting-url.com

variables:
  # Define variables, can be referenced in steps
  username: "admin"
  password: "secret"

steps:
  - name: Step Name
    action: Action Type
    params:
      # Action parameters
    description: Step description (optional)
    timeout: 30  # Timeout in seconds
    on_error: stop  # Error handling: stop/continue/retry
    retry_count: 1  # Retry count
```

### Supported Action Types

| Action | Description | Example Parameters |
|--------|-------------|-------------------|
| `navigate` | Navigate to URL | `url: "https://example.com"` |
| `click` | Click element | `selector: "#button"` |
| `type` | Type text | `selector: "#input", text: "hello"` |
| `select` | Select dropdown option | `selector: "#select", value: "option1"` |
| `scroll` | Scroll page | `direction: "down", amount: 500` |
| `wait` | Wait | `seconds: 2` |
| `screenshot` | Take screenshot | `path: "img.png", full_page: true` |
| `extract` | Extract data | `selector: ".content", var_name: "data"` |
| `condition` | Conditional branch | `selector: "#elem", exists_steps: [...]` |
| `loop` | Loop operation | `selector: ".item", steps: [...]` |

### Complete Examples

#### Form Automation

```yaml
name: Form Automation
description: Automatically fill web forms
url: https://httpbin.org/forms/post

variables:
  customer_name: "John Doe"
  customer_email: "john@example.com"

steps:
  - name: Fill name
    action: type
    params:
      selector: "input[name='custname']"
      text: "${customer_name}"
      clear: true

  - name: Fill email
    action: type
    params:
      selector: "input[name='custemail']"
      text: "${customer_email}"
      clear: true

  - name: Submit form
    action: click
    params:
      selector: "button[type='submit']"
```

#### Data Extraction

```yaml
name: Data Scraping
description: Extract structured data from web pages
url: https://quotes.toscrape.com/

steps:
  - name: Extract quotes
    action: extract
    params:
      selector: "div.quote span.text"
      var_name: "quotes"

  - name: Extract authors
    action: extract
    params:
      selector: "div.quote small.author"
      var_name: "authors"

  - name: Save screenshot
    action: screenshot
    params:
      path: "screenshots/quotes.png"
      full_page: true
```

### AI Agent Mode (Optional)

After configuring API keys, you can use AI agent mode:

```python
from webpilot import Agent, Browser
import asyncio

async def main():
    browser = await Browser().start()
    
    agent = Agent(
        task="Search for the most starred Python project on GitHub",
        browser=browser,
        llm_config={
            "provider": "openai",
            "api_key": "your-api-key",
        }
    )
    
    result = await agent.run()
    print(f"Execution result: {result.success}")

asyncio.run(main())
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Configuration First** - Lower the barrier to entry, enabling non-programmers to use
2. **Observability** - Every step is recorded for debugging and auditing
3. **Extensibility** - Modular design for easy feature additions
4. **Localization** - Optimized for network environments in mainland China

### Technology Choices

| Technology | Reason |
|------------|--------|
| Playwright | Modern, stable, multi-browser support |
| Pydantic | Type safety, configuration validation |
| Rich | Beautiful terminal output |
| Jinja2 | Flexible report templates |
| Click | Powerful CLI framework |

### Roadmap

- [x] v1.0.0 - Core functionality
- [ ] v1.1.0 - More action types (drag & drop, file upload, etc.)
- [ ] v1.2.0 - Task scheduler (scheduled execution)
- [ ] v1.3.0 - Web UI management interface
- [ ] v2.0.0 - Distributed execution support

### Community Contribution Areas

- Add more action types
- Improve documentation and examples
- Beautify report templates
- Bug fixes and performance optimization

---

## 📦 Packaging & Deployment

### Install from Source

```bash
git clone https://github.com/gitstq/webpilot.git
cd webpilot
pip install -e ".[all]"
```

### Build Release Package

```bash
# Install build tools
pip install build twine

# Build
python -m build

# Upload to PyPI
python -m twine upload dist/*
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

RUN pip install webpilot playwright
RUN playwright install chromium

WORKDIR /app
COPY . .

CMD ["webpilot", "run", "task.yaml"]
```

---

## 🤝 Contributing

We welcome all forms of contributions! Please check [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### Quick Start

```bash
# Fork and clone the repository
git clone https://github.com/your-username/webpilot.git
cd webpilot

# Install development dependencies
pip install -e ".[all]"
pip install pytest pytest-asyncio

# Run tests
pytest tests/ -v
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

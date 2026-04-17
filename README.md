# 🚀 WebPilot

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Playwright-Powered-orange.svg" alt="Playwright Powered">
</p>

<p align="center">
  <b>YAML驱动的AI浏览器自动化框架</b><br>
  让AI代理轻松自动化浏览器操作，无需编写代码，配置即可运行
</p>

<p align="center">
  🌐 <b>简体中文</b> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.en.md">English</a>
</p>

---

## 🎉 项目介绍

WebPilot 是一个轻量级、易用的浏览器自动化框架，灵感来源于 [browser-use](https://github.com/browser-use/browser-use)，但采用完全不同的设计理念：

- **YAML配置驱动** - 无需编写Python代码，通过YAML文件定义自动化任务
- **可视化执行报告** - 自动生成美观的HTML执行报告，包含每步截图
- **任务链编排** - 支持复杂的多步骤任务流程
- **AI增强** - 可选集成LLM，实现智能决策和自适应操作
- **多语言文档** - 提供简体中文、繁体中文、英文三语言文档

### 解决的痛点

| 传统方案 | WebPilot |
|---------|----------|
| 需要编写复杂的选择器和代码 | YAML配置，5分钟上手 |
| 调试困难，难以追踪执行过程 | 每步自动截图，可视化报告 |
| 单任务执行，难以编排流程 | 支持条件分支、循环、变量传递 |
| 依赖外网资源，国内使用困难 | 内置国内镜像配置支持 |

### 灵感来源

本项目受到 [browser-use](https://github.com/browser-use/browser-use) 启发，但进行了以下差异化改进：
- 更轻量的架构设计
- YAML配置优先的工作流
- 更强的可观测性和报告能力
- 针对中国大陆网络环境的优化

---

## ✨ 核心特性

- 📝 **YAML配置** - 声明式任务定义，无需编程基础
- 🎨 **可视化报告** - 自动生成HTML/Markdown/JSON执行报告
- 📸 **自动截图** - 每步操作自动截图，便于调试和审计
- 🔗 **任务链** - 支持多步骤任务编排、条件分支、循环
- 🤖 **AI集成** - 可选OpenAI/Claude/Ollama支持
- 🌐 **多LLM支持** - 支持主流LLM提供商
- 📦 **零依赖部署** - 纯Python实现，易于安装
- 🚀 **异步架构** - 基于Playwright，高性能异步执行

---

## 🚀 快速开始

### 环境要求

- Python 3.10+
- Playwright 浏览器驱动

### 安装

```bash
# 使用 pip 安装
pip install webpilot

# 安装浏览器驱动
playwright install chromium
```

**中国大陆用户加速安装：**

```bash
# 使用阿里云PyPI镜像
pip install webpilot -i https://mirrors.aliyun.com/pypi/simple/

# 安装Playwright时设置代理
set PLAYWRIGHT_DOWNLOAD_HOST=https://playwright.azureedge.net
playwright install chromium
```

### 一分钟上手

1. **创建任务文件** `my_task.yaml`：

```yaml
name: 我的第一个任务
description: 访问示例网站并截图
url: https://example.com

steps:
  - name: 等待页面加载
    action: wait
    params:
      seconds: 2

  - name: 截图保存
    action: screenshot
    params:
      path: "screenshots/example.png"
      full_page: true
```

2. **运行任务**：

```bash
webpilot run my_task.yaml
```

3. **查看报告**：

执行完成后，在 `reports/` 目录下查看生成的HTML报告。

---

## 📖 详细使用指南

### 命令行工具

```bash
# 运行任务文件
webpilot run task.yaml

# 无头模式运行
webpilot run task.yaml --headless

# 生成Markdown报告
webpilot run task.yaml --report markdown

# 快速打开网页
webpilot open https://example.com

# 创建示例任务
webpilot init my_task

# 检查环境配置
webpilot doctor

# 查看配置信息
webpilot config
```

### 任务配置详解

```yaml
name: 任务名称
description: 任务描述
url: https://起始网址.com

variables:
  # 定义变量，可在步骤中引用
  username: "admin"
  password: "secret"

steps:
  - name: 步骤名称
    action: 操作类型
    params:
      # 操作参数
    description: 步骤描述（可选）
    timeout: 30  # 超时时间（秒）
    on_error: stop  # 错误处理: stop/continue/retry
    retry_count: 1  # 重试次数
```

### 支持的操作类型

| 操作 | 说明 | 示例参数 |
|-----|------|---------|
| `navigate` | 导航到URL | `url: "https://example.com"` |
| `click` | 点击元素 | `selector: "#button"` |
| `type` | 输入文本 | `selector: "#input", text: "hello"` |
| `select` | 选择下拉框 | `selector: "#select", value: "option1"` |
| `scroll` | 滚动页面 | `direction: "down", amount: 500` |
| `wait` | 等待 | `seconds: 2` |
| `screenshot` | 截图 | `path: "img.png", full_page: true` |
| `extract` | 提取数据 | `selector: ".content", var_name: "data"` |
| `condition` | 条件分支 | `selector: "#elem", exists_steps: [...]` |
| `loop` | 循环操作 | `selector: ".item", steps: [...]` |

### 完整示例

#### 表单自动填写

```yaml
name: 表单自动化
description: 自动填写网页表单
url: https://httpbin.org/forms/post

variables:
  customer_name: "张三"
  customer_email: "zhangsan@example.com"

steps:
  - name: 填写姓名
    action: type
    params:
      selector: "input[name='custname']"
      text: "${customer_name}"
      clear: true

  - name: 填写邮箱
    action: type
    params:
      selector: "input[name='custemail']"
      text: "${customer_email}"
      clear: true

  - name: 提交表单
    action: click
    params:
      selector: "button[type='submit']"
```

#### 数据提取

```yaml
name: 数据抓取
description: 从网页提取结构化数据
url: https://quotes.toscrape.com/

steps:
  - name: 提取名言
    action: extract
    params:
      selector: "div.quote span.text"
      var_name: "quotes"

  - name: 提取作者
    action: extract
    params:
      selector: "div.quote small.author"
      var_name: "authors"

  - name: 保存截图
    action: screenshot
    params:
      path: "screenshots/quotes.png"
      full_page: true
```

### AI代理模式（可选）

配置API密钥后，可以使用AI代理模式：

```python
from webpilot import Agent, Browser
import asyncio

async def main():
    browser = await Browser().start()
    
    agent = Agent(
        task="搜索GitHub上stars最多的Python项目",
        browser=browser,
        llm_config={
            "provider": "openai",
            "api_key": "your-api-key",
        }
    )
    
    result = await agent.run()
    print(f"执行结果: {result.success}")

asyncio.run(main())
```

---

## 💡 设计思路与迭代规划

### 设计理念

1. **配置优先** - 降低使用门槛，让非程序员也能使用
2. **可观测性** - 每一步都有记录，便于调试和审计
3. **扩展性** - 模块化设计，易于添加新功能
4. **本土化** - 针对中国大陆网络环境优化

### 技术选型理由

| 技术 | 选择理由 |
|-----|---------|
| Playwright | 现代、稳定、支持多浏览器 |
| Pydantic | 类型安全、配置验证 |
| Rich | 美观的终端输出 |
| Jinja2 | 灵活的报告模板 |
| Click | 强大的CLI框架 |

### 路线图

- [x] v1.0.0 - 核心功能实现
- [ ] v1.1.0 - 更多操作类型（拖拽、文件上传等）
- [ ] v1.2.0 - 任务调度器（定时执行）
- [ ] v1.3.0 - Web UI 管理界面
- [ ] v2.0.0 - 分布式执行支持

### 社区贡献方向

- 添加更多操作类型
- 完善文档和示例
- 报告模板美化
- Bug修复和性能优化

---

## 📦 打包与部署

### 从源码安装

```bash
git clone https://github.com/gitstq/webpilot.git
cd webpilot
pip install -e ".[all]"
```

### 构建发布包

```bash
# 安装构建工具
pip install build twine

# 构建
python -m build

# 上传到PyPI
python -m twine upload dist/*
```

### Docker部署

```dockerfile
FROM python:3.11-slim

RUN pip install webpilot playwright
RUN playwright install chromium

WORKDIR /app
COPY . .

CMD ["webpilot", "run", "task.yaml"]
```

---

## 🤝 贡献指南

我们欢迎各种形式的贡献！请查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

### 快速开始

```bash
# Fork 并克隆仓库
git clone https://github.com/your-username/webpilot.git
cd webpilot

# 安装开发依赖
pip install -e ".[all]"
pip install pytest pytest-asyncio

# 运行测试
pytest tests/ -v
```

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

# 贡献指南

感谢您对 WebPilot 的兴趣！我们欢迎各种形式的贡献。

## 如何贡献

### 报告问题

如果您发现了 bug 或有功能建议，请通过 GitHub Issues 提交：

1. 检查是否已有类似 issue
2. 使用相应的 issue 模板
3. 提供详细的复现步骤和环境信息

### 提交代码

1. **Fork 仓库**
   ```bash
   git clone https://github.com/your-username/webpilot.git
   cd webpilot
   ```

2. **创建分支**
   ```bash
   git checkout -b feature/your-feature-name
   # 或
   git checkout -b fix/your-bug-fix
   ```

3. **安装开发依赖**
   ```bash
   pip install -e ".[all]"
   pip install pytest pytest-asyncio
   playwright install
   ```

4. **编写代码**
   - 遵循 PEP 8 代码规范
   - 添加必要的注释和文档
   - 确保代码通过类型检查

5. **运行测试**
   ```bash
   pytest tests/ -v
   ```

6. **提交更改**
   ```bash
   git add .
   git commit -m "feat: add new feature"
   git push origin feature/your-feature-name
   ```

7. **创建 Pull Request**
   - 描述更改的内容和原因
   - 关联相关的 issue
   - 确保 CI 检查通过

## 提交规范

我们使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

- `feat:` 新功能
- `fix:` 修复 bug
- `docs:` 文档更新
- `style:` 代码格式调整
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

示例：
```bash
git commit -m "feat: add support for custom user agents"
git commit -m "fix: resolve timeout issue in slow networks"
git commit -m "docs: update README with new examples"
```

## 代码规范

### Python 代码风格

- 使用 4 空格缩进
- 最大行长度 100 字符
- 使用双引号表示字符串
- 添加类型注解

### 文档规范

- 所有公共 API 必须有 docstring
- 使用 Google 风格的 docstring
- 更新 README 中的相关说明

## 开发环境设置

### 使用 venv

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

pip install -e ".[all]"
```

### 使用 uv（推荐）

```bash
uv venv
source .venv/bin/activate  # Linux/Mac
# 或
.venv\Scripts\activate  # Windows

uv pip install -e ".[all]"
```

## 测试

### 运行所有测试

```bash
pytest tests/ -v
```

### 运行特定测试

```bash
pytest tests/test_config.py -v
pytest tests/test_browser.py::TestBrowser -v
```

### 生成覆盖率报告

```bash
pytest tests/ --cov=webpilot --cov-report=html
```

## 发布流程

维护者使用以下流程发布新版本：

1. 更新 `__version__` 和 `CHANGELOG.md`
2. 创建 git tag: `git tag v1.0.0`
3. 推送 tag: `git push origin v1.0.0`
4. GitHub Actions 自动发布到 PyPI

## 社区

- 💬 讨论: [GitHub Discussions](https://github.com/gitstq/webpilot/discussions)
- 🐛 问题: [GitHub Issues](https://github.com/gitstq/webpilot/issues)

## 许可证

通过提交代码，您同意将您的贡献在 MIT 许可证下发布。

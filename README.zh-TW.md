# 🚀 WebPilot

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Playwright-Powered-orange.svg" alt="Playwright Powered">
</p>

<p align="center">
  <b>YAML驅動的AI瀏覽器自動化框架</b><br>
  讓AI代理輕鬆自動化瀏覽器操作，無需編寫代碼，配置即可運行
</p>

<p align="center">
  🌐 <a href="README.md">简体中文</a> | <b>繁體中文</b> | <a href="README.en.md">English</a>
</p>

---

## 🎉 項目介紹

WebPilot 是一個輕量級、易用的瀏覽器自動化框架，靈感來源於 [browser-use](https://github.com/browser-use/browser-use)，但採用完全不同的設計理念：

- **YAML配置驅動** - 無需編寫Python代碼，通過YAML文件定義自動化任務
- **可視化執行報告** - 自動生成美觀的HTML執行報告，包含每步截圖
- **任務鏈編排** - 支持複雜的多步驟任務流程
- **AI增強** - 可選集成LLM，實現智能決策和自適應操作
- **多語言文檔** - 提供簡體中文、繁體中文、英文三語言文檔

### 解決的痛點

| 傳統方案 | WebPilot |
|---------|----------|
| 需要編寫複雜的選擇器和代碼 | YAML配置，5分鐘上手 |
| 調試困難，難以追蹤執行過程 | 每步自動截圖，可視化報告 |
| 單任務執行，難以編排流程 | 支持條件分支、循環、變量傳遞 |
| 依賴外網資源，國內使用困難 | 內置國內鏡像配置支持 |

### 靈感來源

本項目受到 [browser-use](https://github.com/browser-use/browser-use) 啟發，但進行了以下差異化改進：
- 更輕量的架構設計
- YAML配置優先的工作流
- 更強的可觀測性和報告能力
- 針對中國大陸網絡環境的優化

---

## ✨ 核心特性

- 📝 **YAML配置** - 聲明式任務定義，無需編程基礎
- 🎨 **可視化報告** - 自動生成HTML/Markdown/JSON執行報告
- 📸 **自動截圖** - 每步操作自動截圖，便於調試和審計
- 🔗 **任務鏈** - 支持多步驟任務編排、條件分支、循環
- 🤖 **AI集成** - 可選OpenAI/Claude/Ollama支持
- 🌐 **多LLM支持** - 支持主流LLM提供商
- 📦 **零依賴部署** - 純Python實現，易於安裝
- 🚀 **異步架構** - 基於Playwright，高性能異步執行

---

## 🚀 快速開始

### 環境要求

- Python 3.10+
- Playwright 瀏覽器驅動

### 安裝

```bash
# 使用 pip 安裝
pip install webpilot

# 安裝瀏覽器驅動
playwright install chromium
```

**中國大陸用戶加速安裝：**

```bash
# 使用阿里雲PyPI鏡像
pip install webpilot -i https://mirrors.aliyun.com/pypi/simple/

# 安裝Playwright時設置代理
set PLAYWRIGHT_DOWNLOAD_HOST=https://playwright.azureedge.net
playwright install chromium
```

### 一分鐘上手

1. **創建任務文件** `my_task.yaml`：

```yaml
name: 我的第一個任務
description: 訪問示例網站並截圖
url: https://example.com

steps:
  - name: 等待頁面加載
    action: wait
    params:
      seconds: 2

  - name: 截圖保存
    action: screenshot
    params:
      path: "screenshots/example.png"
      full_page: true
```

2. **運行任務**：

```bash
webpilot run my_task.yaml
```

3. **查看報告**：

執行完成後，在 `reports/` 目錄下查看生成的HTML報告。

---

## 📖 詳細使用指南

### 命令行工具

```bash
# 運行任務文件
webpilot run task.yaml

# 無頭模式運行
webpilot run task.yaml --headless

# 生成Markdown報告
webpilot run task.yaml --report markdown

# 快速打開網頁
webpilot open https://example.com

# 創建示例任務
webpilot init my_task

# 檢查環境配置
webpilot doctor

# 查看配置信息
webpilot config
```

### 任務配置詳解

```yaml
name: 任務名稱
description: 任務描述
url: https://起始網址.com

variables:
  # 定義變量，可在步驟中引用
  username: "admin"
  password: "secret"

steps:
  - name: 步驟名稱
    action: 操作類型
    params:
      # 操作參數
    description: 步驟描述（可選）
    timeout: 30  # 超時時間（秒）
    on_error: stop  # 錯誤處理: stop/continue/retry
    retry_count: 1  # 重試次數
```

### 支持的操作類型

| 操作 | 說明 | 示例參數 |
|-----|------|---------|
| `navigate` | 導航到URL | `url: "https://example.com"` |
| `click` | 點擊元素 | `selector: "#button"` |
| `type` | 輸入文本 | `selector: "#input", text: "hello"` |
| `select` | 選擇下拉框 | `selector: "#select", value: "option1"` |
| `scroll` | 滾動頁面 | `direction: "down", amount: 500` |
| `wait` | 等待 | `seconds: 2` |
| `screenshot` | 截圖 | `path: "img.png", full_page: true` |
| `extract` | 提取數據 | `selector: ".content", var_name: "data"` |
| `condition` | 條件分支 | `selector: "#elem", exists_steps: [...]` |
| `loop` | 循環操作 | `selector: ".item", steps: [...]` |

### 完整示例

#### 表單自動填寫

```yaml
name: 表單自動化
description: 自動填寫網頁表單
url: https://httpbin.org/forms/post

variables:
  customer_name: "張三"
  customer_email: "zhangsan@example.com"

steps:
  - name: 填寫姓名
    action: type
    params:
      selector: "input[name='custname']"
      text: "${customer_name}"
      clear: true

  - name: 填寫郵箱
    action: type
    params:
      selector: "input[name='custemail']"
      text: "${customer_email}"
      clear: true

  - name: 提交表單
    action: click
    params:
      selector: "button[type='submit']"
```

#### 數據提取

```yaml
name: 數據抓取
description: 從網頁提取結構化數據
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

  - name: 保存截圖
    action: screenshot
    params:
      path: "screenshots/quotes.png"
      full_page: true
```

### AI代理模式（可選）

配置API密鑰後，可以使用AI代理模式：

```python
from webpilot import Agent, Browser
import asyncio

async def main():
    browser = await Browser().start()
    
    agent = Agent(
        task="搜索GitHub上stars最多的Python項目",
        browser=browser,
        llm_config={
            "provider": "openai",
            "api_key": "your-api-key",
        }
    )
    
    result = await agent.run()
    print(f"執行結果: {result.success}")

asyncio.run(main())
```

---

## 💡 設計思路與迭代規劃

### 設計理念

1. **配置優先** - 降低使用門檻，讓非程序員也能使用
2. **可觀測性** - 每一步都有記錄，便於調試和審計
3. **擴展性** - 模塊化設計，易於添加新功能
4. **本土化** - 針對中國大陸網絡環境優化

### 技術選型理由

| 技術 | 選擇理由 |
|-----|---------|
| Playwright | 現代、穩定、支持多瀏覽器 |
| Pydantic | 類型安全、配置驗證 |
| Rich | 美觀的終端輸出 |
| Jinja2 | 靈活的報告模板 |
| Click | 強大的CLI框架 |

### 路線圖

- [x] v1.0.0 - 核心功能實現
- [ ] v1.1.0 - 更多操作類型（拖拽、文件上傳等）
- [ ] v1.2.0 - 任務調度器（定時執行）
- [ ] v1.3.0 - Web UI 管理界面
- [ ] v2.0.0 - 分佈式執行支持

### 社區貢獻方向

- 添加更多操作類型
- 完善文檔和示例
- 報告模板美化
- Bug修復和性能優化

---

## 📦 打包與部署

### 從源碼安裝

```bash
git clone https://github.com/gitstq/webpilot.git
cd webpilot
pip install -e ".[all]"
```

### 構建發布包

```bash
# 安裝構建工具
pip install build twine

# 構建
python -m build

# 上傳到PyPI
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

## 🤝 貢獻指南

我們歡迎各種形式的貢獻！請查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

### 快速開始

```bash
# Fork 並克隆倉庫
git clone https://github.com/your-username/webpilot.git
cd webpilot

# 安裝開發依賴
pip install -e ".[all]"
pip install pytest pytest-asyncio

# 運行測試
pytest tests/ -v
```

---

## 📄 開源協議

本項目採用 [MIT License](LICENSE) 開源協議。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

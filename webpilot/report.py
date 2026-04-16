"""报告生成模块"""

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from jinja2 import Template
from rich.console import Console

from .executor import ExecutionResult, StepResult

console = Console()


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WebPilot 执行报告 - {{ result.task_name }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        .header {
            background: white;
            border-radius: 16px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        
        .header h1 {
            color: #333;
            font-size: 28px;
            margin-bottom: 20px;
        }
        
        .status-badge {
            display: inline-block;
            padding: 8px 16px;
            border-radius: 20px;
            font-weight: bold;
            font-size: 14px;
        }
        
        .status-success {
            background: #d4edda;
            color: #155724;
        }
        
        .status-failed {
            background: #f8d7da;
            color: #721c24;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        
        .stat-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 12px;
            text-align: center;
        }
        
        .stat-value {
            font-size: 32px;
            font-weight: bold;
            color: #667eea;
        }
        
        .stat-label {
            color: #666;
            font-size: 14px;
            margin-top: 5px;
        }
        
        .section {
            background: white;
            border-radius: 16px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.1);
        }
        
        .section h2 {
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        
        .step-list {
            list-style: none;
        }
        
        .step-item {
            border-left: 4px solid #ddd;
            padding: 20px;
            margin-bottom: 15px;
            background: #f8f9fa;
            border-radius: 0 12px 12px 0;
            transition: all 0.3s ease;
        }
        
        .step-item:hover {
            transform: translateX(5px);
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }
        
        .step-item.success {
            border-left-color: #28a745;
        }
        
        .step-item.failed {
            border-left-color: #dc3545;
        }
        
        .step-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }
        
        .step-name {
            font-weight: bold;
            color: #333;
            font-size: 16px;
        }
        
        .step-action {
            background: #667eea;
            color: white;
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 12px;
        }
        
        .step-time {
            color: #666;
            font-size: 12px;
        }
        
        .step-message {
            color: #555;
            margin-top: 10px;
            padding: 10px;
            background: white;
            border-radius: 8px;
        }
        
        .step-error {
            color: #dc3545;
            margin-top: 10px;
            padding: 10px;
            background: #f8d7da;
            border-radius: 8px;
        }
        
        .screenshot {
            margin-top: 15px;
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        
        .screenshot img {
            width: 100%;
            height: auto;
            display: block;
        }
        
        .data-section {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 12px;
            margin-top: 20px;
        }
        
        .data-section h3 {
            color: #333;
            margin-bottom: 15px;
        }
        
        pre {
            background: #2d2d2d;
            color: #f8f8f2;
            padding: 20px;
            border-radius: 8px;
            overflow-x: auto;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 14px;
        }
        
        .footer {
            text-align: center;
            color: white;
            padding: 20px;
            opacity: 0.8;
        }
        
        .info-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 15px;
        }
        
        .info-item {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #eee;
        }
        
        .info-label {
            color: #666;
        }
        
        .info-value {
            color: #333;
            font-weight: 500;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 WebPilot 执行报告</h1>
            <span class="status-badge {{ 'status-success' if result.success else 'status-failed' }}">
                {{ '✅ 执行成功' if result.success else '❌ 执行失败' }}
            </span>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">{{ result.steps|length }}</div>
                    <div class="stat-label">执行步骤</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{{ "%.1f"|format(result.success_rate) }}%</div>
                    <div class="stat-label">成功率</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{{ "%.1f"|format(result.duration) }}s</div>
                    <div class="stat-label">执行时长</div>
                </div>
            </div>
        </div>
        
        <div class="section">
            <h2>📋 任务信息</h2>
            <div class="info-grid">
                <div class="info-item">
                    <span class="info-label">任务名称</span>
                    <span class="info-value">{{ result.task_name }}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">开始时间</span>
                    <span class="info-value">{{ result.start_time.strftime('%Y-%m-%d %H:%M:%S') }}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">结束时间</span>
                    <span class="info-value">{{ result.end_time.strftime('%Y-%m-%d %H:%M:%S') }}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">最终页面</span>
                    <span class="info-value">{{ result.final_title or 'N/A' }}</span>
                </div>
            </div>
            {% if result.final_url %}
            <div class="info-item" style="margin-top: 15px;">
                <span class="info-label">最终URL</span>
                <span class="info-value" style="word-break: break-all;">{{ result.final_url }}</span>
            </div>
            {% endif %}
        </div>
        
        <div class="section">
            <h2>📊 执行步骤详情</h2>
            <ul class="step-list">
                {% for step in result.steps %}
                <li class="step-item {{ 'success' if step.success else 'failed' }}">
                    <div class="step-header">
                        <span class="step-name">{{ step.step_name }}</span>
                        <span class="step-action">{{ step.action }}</span>
                    </div>
                    <div class="step-time">
                        {{ step.start_time.strftime('%H:%M:%S') }} - {{ step.end_time.strftime('%H:%M:%S') }}
                        ({{ "%.1f"|format((step.end_time - step.start_time).total_seconds()) }}s)
                    </div>
                    {% if step.message %}
                    <div class="step-message">{{ step.message }}</div>
                    {% endif %}
                    {% if step.error %}
                    <div class="step-error">❌ {{ step.error }}</div>
                    {% endif %}
                    {% if step.screenshot %}
                    <div class="screenshot">
                        <img src="{{ step.screenshot }}" alt="步骤截图">
                    </div>
                    {% endif %}
                </li>
                {% endfor %}
            </ul>
        </div>
        
        {% if result.extracted_data %}
        <div class="section">
            <h2>📦 提取数据</h2>
            <div class="data-section">
                <pre>{{ extracted_data_json }}</pre>
            </div>
        </div>
        {% endif %}
        
        {% if result.error %}
        <div class="section">
            <h2>⚠️ 错误信息</h2>
            <div class="step-error">{{ result.error }}</div>
        </div>
        {% endif %}
    </div>
    
    <div class="footer">
        <p>Generated by WebPilot on {{ result.end_time.strftime('%Y-%m-%d %H:%M:%S') }}</p>
    </div>
</body>
</html>
"""


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self, output_dir: str = "./reports"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_html(self, result: ExecutionResult) -> str:
        """生成HTML报告"""
        template = Template(HTML_TEMPLATE)
        
        html_content = template.render(
            result=result,
            extracted_data_json=json.dumps(result.extracted_data, ensure_ascii=False, indent=2),
        )
        
        filename = f"report_{result.task_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        filepath = self.output_dir / filename
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        console.print(f"[green]📄 HTML报告已生成: {filepath}[/green]")
        return str(filepath)
    
    def generate_markdown(self, result: ExecutionResult) -> str:
        """生成Markdown报告"""
        lines = [
            f"# WebPilot 执行报告: {result.task_name}",
            "",
            f"**执行状态**: {'✅ 成功' if result.success else '❌ 失败'}",
            f"**执行时间**: {result.start_time.strftime('%Y-%m-%d %H:%M:%S')} - {result.end_time.strftime('%H:%M:%S')}",
            f"**执行时长**: {result.duration:.1f} 秒",
            f"**成功率**: {result.success_rate:.1f}%",
            "",
            "## 📋 任务信息",
            "",
        ]
        
        if result.final_url:
            lines.append(f"- **最终URL**: {result.final_url}")
        if result.final_title:
            lines.append(f"- **页面标题**: {result.final_title}")
        
        lines.extend([
            "",
            "## 📊 执行步骤",
            "",
        ])
        
        for i, step in enumerate(result.steps, 1):
            status = "✅" if step.success else "❌"
            lines.extend([
                f"### 步骤 {i}: {step.step_name} {status}",
                "",
                f"- **操作类型**: `{step.action}`",
                f"- **执行时间**: {step.start_time.strftime('%H:%M:%S')} - {step.end_time.strftime('%H:%M:%S')}",
            ])
            
            if step.message:
                lines.append(f"- **执行结果**: {step.message}")
            if step.error:
                lines.append(f"- **错误信息**: {step.error}")
            if step.screenshot:
                lines.append(f"- **截图**: {step.screenshot}")
            
            lines.append("")
        
        if result.extracted_data:
            lines.extend([
                "## 📦 提取数据",
                "",
                "```json",
                json.dumps(result.extracted_data, ensure_ascii=False, indent=2),
                "```",
                "",
            ])
        
        if result.error:
            lines.extend([
                "## ⚠️ 错误信息",
                "",
                f"```\n{result.error}\n```",
                "",
            ])
        
        lines.append(f"\n---\n*Generated by WebPilot*")
        
        content = "\n".join(lines)
        
        filename = f"report_{result.task_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = self.output_dir / filename
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        
        console.print(f"[green]📝 Markdown报告已生成: {filepath}[/green]")
        return str(filepath)
    
    def generate_json(self, result: ExecutionResult) -> str:
        """生成JSON报告"""
        data = {
            "task_name": result.task_name,
            "success": result.success,
            "start_time": result.start_time.isoformat(),
            "end_time": result.end_time.isoformat(),
            "duration": result.duration,
            "success_rate": result.success_rate,
            "final_url": result.final_url,
            "final_title": result.final_title,
            "steps": [
                {
                    "step_name": s.step_name,
                    "action": s.action,
                    "success": s.success,
                    "start_time": s.start_time.isoformat(),
                    "end_time": s.end_time.isoformat(),
                    "message": s.message,
                    "error": s.error,
                    "screenshot": s.screenshot,
                    "data": s.data,
                }
                for s in result.steps
            ],
            "extracted_data": result.extracted_data,
            "error": result.error,
        }
        
        filename = f"report_{result.task_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        console.print(f"[green]📊 JSON报告已生成: {filepath}[/green]")
        return str(filepath)
    
    def generate(self, result: ExecutionResult, format_type: str = "html") -> str:
        """生成报告"""
        if format_type == "html":
            return self.generate_html(result)
        elif format_type == "markdown":
            return self.generate_markdown(result)
        elif format_type == "json":
            return self.generate_json(result)
        else:
            raise ValueError(f"不支持的报告格式: {format_type}")

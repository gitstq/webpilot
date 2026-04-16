"""命令行接口模块"""

import asyncio
import os
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import __version__
from .browser import Browser
from .config import BrowserConfig, Config, LLMConfig, load_task_from_yaml
from .executor import TaskExecutor
from .report import ReportGenerator

console = Console()


def print_banner():
    """打印欢迎横幅"""
    banner = """
    ╦ ╦┌─┐┌─┐┌─┐┌─┐┬  ┌┬┐
    ╠╩╗├┤ ├─┘├─┘├┤ │   │ 
    ╚═╝└─┘┴  ┴  └─┘┴─┘ ┴ 
    """
    console.print(f"[cyan]{banner}[/cyan]")
    console.print(f"[bold]WebPilot v{__version__}[/bold] - YAML驱动的AI浏览器自动化框架\n")


@click.group(invoke_without_command=True)
@click.option("--version", is_flag=True, help="显示版本信息")
@click.pass_context
def main(ctx, version):
    """WebPilot - 让AI代理轻松自动化浏览器操作"""
    if version:
        console.print(f"WebPilot v{__version__}")
        return
    
    if ctx.invoked_subcommand is None:
        print_banner()
        console.print("[yellow]使用 --help 查看可用命令[/yellow]")


@main.command()
@click.argument("task_file", type=click.Path(exists=True))
@click.option("--headless", is_flag=True, help="无头模式运行")
@click.option("--slow-mo", default=100, help="操作延迟(毫秒)")
@click.option("--report", default="html", help="报告格式(html/markdown/json)")
@click.option("--output-dir", default="./reports", help="报告输出目录")
@click.option("--api-key", envvar="OPENAI_API_KEY", help="OpenAI API密钥")
def run(task_file, headless, slow_mo, report, output_dir, api_key):
    """运行YAML任务文件"""
    print_banner()
    
    task_path = Path(task_file)
    console.print(f"[blue]📄 加载任务文件: {task_path.absolute()}[/blue]")
    
    try:
        task = load_task_from_yaml(task_path)
    except Exception as e:
        console.print(f"[red]❌ 加载任务失败: {e}[/red]")
        sys.exit(1)
    
    console.print(f"[green]✅ 任务 '{task.name}' 加载成功[/green]")
    console.print(f"[dim]描述: {task.description or 'N/A'}[/dim]")
    console.print(f"[dim]步骤数: {len(task.steps)}[/dim]\n")
    
    # 配置
    browser_config = BrowserConfig(
        headless=headless,
        slow_mo=slow_mo,
    )
    
    llm_config = None
    if api_key:
        llm_config = LLMConfig(
            provider="openai",
            api_key=api_key,
        )
    
    # 执行任务
    async def execute():
        async with Browser(browser_config) as browser:
            executor = TaskExecutor(browser, llm_config)
            result = await executor.execute(task)
            
            # 生成报告
            if report:
                report_gen = ReportGenerator(output_dir)
                report_path = report_gen.generate(result, report)
                console.print(f"\n[green]📄 报告已保存: {report_path}[/green]")
            
            return result
    
    result = asyncio.run(execute())
    
    # 输出结果
    console.print(f"\n[bold]{'✅ 任务执行成功' if result.success else '❌ 任务执行失败'}[/bold]")
    console.print(f"[dim]执行时长: {result.duration:.1f} 秒[/dim]")
    console.print(f"[dim]成功率: {result.success_rate:.1f}%[/dim]")
    
    if result.extracted_data:
        console.print(f"\n[blue]📦 提取数据:[/blue]")
        for key, value in result.extracted_data.items():
            console.print(f"  [dim]{key}:[/dim] {value}")
    
    sys.exit(0 if result.success else 1)


@main.command()
@click.option("--name", default="example", help="示例任务名称")
def init(name):
    """初始化示例任务文件"""
    print_banner()
    
    example_yaml = f"""name: {name}
description: 示例任务 - 搜索GitHub trending
url: https://github.com/trending

variables:
  keyword: "python"

steps:
  - name: 等待页面加载
    action: wait
    params:
      seconds: 2
    description: 等待页面完全加载

  - name: 截图首页
    action: screenshot
    params:
      path: "screenshots/trending_home.png"
      full_page: true
    description: 保存首页截图

  - name: 提取仓库列表
    action: extract
    params:
      selector: "article h2 a"
      var_name: "repos"
    description: 提取 trending 仓库名称

  - name: 滚动页面
    action: scroll
    params:
      direction: down
      amount: 800
    description: 向下滚动查看更多内容

  - name: 最终截图
    action: screenshot
    params:
      path: "screenshots/trending_final.png"
    description: 保存最终页面截图
"""
    
    output_path = Path(f"{name}_task.yaml")
    
    if output_path.exists():
        if not click.confirm(f"文件 {output_path} 已存在，是否覆盖?"):
            console.print("[yellow]已取消[/yellow]")
            return
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(example_yaml)
    
    console.print(f"[green]✅ 示例任务文件已创建: {output_path.absolute()}[/green]")
    console.print(f"\n[blue]运行命令:[/blue]")
    console.print(f"  [dim]webpilot run {output_path}[/dim]")


@main.command()
def config():
    """显示配置信息"""
    print_banner()
    
    table = Table(title="环境配置")
    table.add_column("配置项", style="cyan")
    table.add_column("值", style="green")
    
    # Python版本
    table.add_row("Python版本", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    
    # WebPilot版本
    table.add_row("WebPilot版本", __version__)
    
    # 环境变量
    table.add_row("OPENAI_API_KEY", "✅ 已设置" if os.getenv("OPENAI_API_KEY") else "❌ 未设置")
    table.add_row("ANTHROPIC_API_KEY", "✅ 已设置" if os.getenv("ANTHROPIC_API_KEY") else "❌ 未设置")
    
    console.print(table)
    
    console.print("\n[blue]配置说明:[/blue]")
    console.print("  [dim]1. 设置 OPENAI_API_KEY 环境变量以使用AI功能[/dim]")
    console.print("  [dim]2. 或使用 --api-key 参数临时指定[/dim]")
    console.print("  [dim]3. 运行 'playwright install' 安装浏览器驱动[/dim]")


@main.command()
@click.argument("url")
@click.option("--headless", is_flag=True, help="无头模式")
def open(url, headless):
    """快速打开网页"""
    async def quick_open():
        browser_config = BrowserConfig(headless=headless)
        
        async with Browser(browser_config) as browser:
            await browser.navigate(url)
            console.print(f"[green]✅ 已打开: {url}[/green]")
            
            if not headless:
                console.print("[yellow]按 Ctrl+C 关闭浏览器...[/yellow]")
                try:
                    while True:
                        await asyncio.sleep(1)
                except KeyboardInterrupt:
                    pass
    
    asyncio.run(quick_open())


@main.command()
def doctor():
    """检查环境配置"""
    print_banner()
    
    console.print("[blue]🔍 检查环境配置...[/blue]\n")
    
    checks = []
    
    # 检查Python版本
    py_version = sys.version_info
    if py_version >= (3, 10):
        checks.append(("✅", "Python版本", f"{py_version.major}.{py_version.minor}.{py_version.micro}"))
    else:
        checks.append(("❌", "Python版本", f"{py_version.major}.{py_version.minor} (需要 >= 3.10)"))
    
    # 检查Playwright
    try:
        import playwright
        checks.append(("✅", "Playwright", playwright.__version__))
    except ImportError:
        checks.append(("❌", "Playwright", "未安装"))
    
    # 检查Pydantic
    try:
        import pydantic
        checks.append(("✅", "Pydantic", pydantic.__version__))
    except ImportError:
        checks.append(("❌", "Pydantic", "未安装"))
    
    # 检查Rich
    try:
        import rich
        checks.append(("✅", "Rich", rich.__version__))
    except ImportError:
        checks.append(("❌", "Rich", "未安装"))
    
    # 检查浏览器
    try:
        from playwright.async_api import async_playwright
        checks.append(("✅", "Playwright API", "可用"))
    except ImportError:
        checks.append(("❌", "Playwright API", "不可用"))
    
    # 检查API密钥
    if os.getenv("OPENAI_API_KEY"):
        checks.append(("✅", "OpenAI API Key", "已配置"))
    else:
        checks.append(("⚠️", "OpenAI API Key", "未配置 (可选)"))
    
    # 显示结果
    table = Table()
    table.add_column("状态", style="bold")
    table.add_column("组件", style="cyan")
    table.add_column("信息", style="green")
    
    for status, name, info in checks:
        table.add_row(status, name, info)
    
    console.print(table)
    
    # 建议
    console.print("\n[blue]💡 建议:[/blue]")
    console.print("  [dim]1. 如果缺少依赖，请运行: pip install webpilot[/dim]")
    console.print("  [dim]2. 如果浏览器未安装，请运行: playwright install chromium[/dim]")
    console.print("  [dim]3. 如需AI功能，请设置 OPENAI_API_KEY 环境变量[/dim]")


if __name__ == "__main__":
    main()

"""任务执行器模块"""

import asyncio
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .browser import Browser
from .config import TaskConfig, TaskStep
from .llm import BaseLLM, create_llm
from .config import LLMConfig

console = Console()


@dataclass
class StepResult:
    """步骤执行结果"""
    step_name: str
    action: str
    success: bool
    start_time: datetime
    end_time: datetime
    message: str = ""
    screenshot: Optional[str] = None
    data: dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


@dataclass
class ExecutionResult:
    """任务执行结果"""
    task_name: str
    success: bool
    start_time: datetime
    end_time: datetime
    steps: list[StepResult]
    final_url: Optional[str] = None
    final_title: Optional[str] = None
    extracted_data: dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    
    @property
    def duration(self) -> float:
        """执行时长(秒)"""
        return (self.end_time - self.start_time).total_seconds()
    
    @property
    def success_rate(self) -> float:
        """成功率"""
        if not self.steps:
            return 0.0
        return sum(1 for s in self.steps if s.success) / len(self.steps) * 100


class TaskExecutor:
    """任务执行器"""
    
    def __init__(
        self,
        browser: Browser,
        llm_config: Optional[LLMConfig] = None,
    ):
        self.browser = browser
        self.llm: Optional[BaseLLM] = None
        if llm_config and llm_config.api_key:
            self.llm = create_llm(llm_config)
        self._variables: dict[str, Any] = {}
        self._extracted_data: dict[str, Any] = {}
    
    async def execute(self, task: TaskConfig) -> ExecutionResult:
        """执行任务"""
        console.print(f"\n[bold blue]🎯 开始执行任务: {task.name}[/bold blue]")
        
        start_time = datetime.now()
        steps_results: list[StepResult] = []
        
        # 初始化变量
        self._variables.update(task.variables)
        
        try:
            # 导航到起始URL
            if task.url:
                await self.browser.navigate(task.url)
            
            # 执行每个步骤
            for step in task.steps:
                step_result = await self._execute_step(step)
                steps_results.append(step_result)
                
                if not step_result.success:
                    if step.on_error == "stop":
                        console.print(f"[red]❌ 步骤 '{step.name}' 失败，停止执行[/red]")
                        break
                    elif step.on_error == "retry" and step.retry_count > 0:
                        console.print(f"[yellow]⚠️ 步骤 '{step.name}' 失败，正在重试...[/yellow]")
                        for i in range(step.retry_count):
                            await asyncio.sleep(1)
                            step_result = await self._execute_step(step)
                            if step_result.success:
                                break
                            console.print(f"[yellow]⚠️ 重试 {i+1}/{step.retry_count} 失败[/yellow]")
            
            final_url = await self.browser.get_url()
            final_title = await self.browser.get_title()
            
        except Exception as e:
            console.print(f"[red]❌ 任务执行异常: {e}[/red]")
            return ExecutionResult(
                task_name=task.name,
                success=False,
                start_time=start_time,
                end_time=datetime.now(),
                steps=steps_results,
                error=str(e),
            )
        finally:
            if self.llm:
                await self.llm.close()
        
        end_time = datetime.now()
        success = all(s.success for s in steps_results)
        
        return ExecutionResult(
            task_name=task.name,
            success=success,
            start_time=start_time,
            end_time=end_time,
            steps=steps_results,
            final_url=final_url if 'final_url' in locals() else None,
            final_title=final_title if 'final_title' in locals() else None,
            extracted_data=self._extracted_data,
        )
    
    async def _execute_step(self, step: TaskStep) -> StepResult:
        """执行单个步骤"""
        start_time = datetime.now()
        
        console.print(f"\n[bold cyan]▶️ 执行步骤: {step.name}[/bold cyan]")
        if step.description:
            console.print(f"[dim]{step.description}[/dim]")
        
        try:
            result = await self._do_action(step.action, step.params)
            
            # 截图
            screenshot = None
            if result.get("screenshot", True):
                screenshot_path = f"screenshots/step_{int(time.time())}.png"
                screenshot = await self.browser.screenshot(screenshot_path)
            
            end_time = datetime.now()
            
            console.print(f"[green]✅ 步骤 '{step.name}' 完成[/green]")
            
            return StepResult(
                step_name=step.name,
                action=step.action,
                success=True,
                start_time=start_time,
                end_time=end_time,
                message=result.get("message", ""),
                screenshot=screenshot,
                data=result.get("data", {}),
            )
            
        except Exception as e:
            end_time = datetime.now()
            console.print(f"[red]❌ 步骤 '{step.name}' 失败: {e}[/red]")
            
            return StepResult(
                step_name=step.name,
                action=step.action,
                success=False,
                start_time=start_time,
                end_time=end_time,
                error=str(e),
            )
    
    async def _do_action(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        """执行具体操作"""
        result = {"message": "", "data": {}, "screenshot": True}
        
        if action == "navigate":
            url = self._resolve_value(params.get("url", ""))
            await self.browser.navigate(url)
            result["message"] = f"导航到 {url}"
        
        elif action == "click":
            selector = params.get("selector", "")
            await self.browser.click(selector)
            result["message"] = f"点击元素: {selector}"
        
        elif action == "type":
            selector = params.get("selector", "")
            text = self._resolve_value(params.get("text", ""))
            clear = params.get("clear", True)
            await self.browser.type(selector, text, clear=clear)
            result["message"] = f"输入文本到: {selector}"
        
        elif action == "select":
            selector = params.get("selector", "")
            value = params.get("value", "")
            await self.browser.select(selector, value)
            result["message"] = f"选择选项: {value}"
        
        elif action == "scroll":
            direction = params.get("direction", "down")
            amount = params.get("amount", 500)
            await self.browser.scroll(direction, amount)
            result["message"] = f"滚动{direction} {amount}px"
        
        elif action == "wait":
            seconds = params.get("seconds", 1)
            await self.browser.wait(seconds)
            result["message"] = f"等待 {seconds} 秒"
        
        elif action == "screenshot":
            path = params.get("path")
            full_page = params.get("full_page", False)
            screenshot_path = await self.browser.screenshot(path, full_page)
            result["message"] = f"截图保存到: {screenshot_path}"
            result["screenshot"] = False  # 已经截图了
        
        elif action == "extract":
            selector = params.get("selector")
            attribute = params.get("attribute")
            var_name = params.get("var_name", "extracted")
            
            if attribute:
                data = await self.browser.extract_attribute(selector, attribute)
            else:
                data = await self.browser.extract_text(selector)
            
            self._extracted_data[var_name] = data
            self._variables[var_name] = data
            result["message"] = f"提取数据到变量: {var_name}"
            result["data"] = {var_name: data}
        
        elif action == "condition":
            selector = params.get("selector", "")
            exists_steps = params.get("exists_steps", [])
            not_exists_steps = params.get("not_exists_steps", [])
            
            exists = await self.browser.wait_for_selector(selector, timeout=5)
            
            if exists and exists_steps:
                result["message"] = f"条件满足，执行分支步骤"
                for sub_step_data in exists_steps:
                    sub_step = TaskStep(**sub_step_data)
                    await self._execute_step(sub_step)
            elif not exists and not_exists_steps:
                result["message"] = f"条件不满足，执行替代步骤"
                for sub_step_data in not_exists_steps:
                    sub_step = TaskStep(**sub_step_data)
                    await self._execute_step(sub_step)
        
        elif action == "loop":
            selector = params.get("selector", "")
            sub_steps = params.get("steps", [])
            max_iterations = params.get("max_iterations", 10)
            
            elements = await self.browser.page.locator(selector).all()
            result["message"] = f"循环处理 {len(elements)} 个元素"
            
            for i, elem in enumerate(elements[:max_iterations]):
                for sub_step_data in sub_steps:
                    sub_step = TaskStep(**sub_step_data)
                    # 替换变量
                    sub_step_data_resolved = self._resolve_dict(sub_step_data)
                    sub_step = TaskStep(**sub_step_data_resolved)
                    await self._execute_step(sub_step)
        
        else:
            raise ValueError(f"未知的操作类型: {action}")
        
        return result
    
    def _resolve_value(self, value: Any) -> Any:
        """解析变量值"""
        if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
            var_name = value[2:-1]
            return self._variables.get(var_name, value)
        return value
    
    def _resolve_dict(self, data: dict) -> dict:
        """递归解析字典中的变量"""
        resolved = {}
        for key, value in data.items():
            if isinstance(value, str):
                resolved[key] = self._resolve_value(value)
            elif isinstance(value, dict):
                resolved[key] = self._resolve_dict(value)
            elif isinstance(value, list):
                resolved[key] = [
                    self._resolve_dict(item) if isinstance(item, dict) else self._resolve_value(item)
                    for item in value
                ]
            else:
                resolved[key] = value
        return resolved

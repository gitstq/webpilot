"""智能代理模块 - 支持AI驱动的自动化"""

import json
from typing import Any, Optional

from rich.console import Console
from rich.panel import Panel

from .browser import Browser
from .config import LLMConfig
from .executor import ExecutionResult, TaskExecutor
from .llm import create_llm

console = Console()


SYSTEM_PROMPT = """你是一个浏览器自动化专家。你的任务是将用户的自然语言指令转换为结构化的浏览器操作步骤。

可用的操作类型:
1. navigate - 导航到指定URL
   参数: {"url": "https://example.com"}

2. click - 点击元素
   参数: {"selector": "css选择器"}

3. type - 输入文本
   参数: {"selector": "css选择器", "text": "要输入的文本", "clear": true}

4. select - 选择下拉框选项
   参数: {"selector": "css选择器", "value": "选项值"}

5. scroll - 滚动页面
   参数: {"direction": "down|up|bottom|top", "amount": 500}

6. wait - 等待
   参数: {"seconds": 2}

7. screenshot - 截图
   参数: {"path": "截图路径", "full_page": false}

8. extract - 提取数据
   参数: {"selector": "css选择器", "attribute": "属性名(可选)", "var_name": "变量名"}

请根据用户的任务描述，生成JSON格式的步骤列表。每个步骤包含:
- name: 步骤名称
- action: 操作类型
- params: 操作参数
- description: 步骤描述(可选)
- timeout: 超时时间(秒，默认30)

只返回JSON数组，不要包含其他说明文字。
"""


class Agent:
    """智能代理"""
    
    def __init__(
        self,
        task: str,
        browser: Browser,
        llm_config: Optional[LLMConfig] = None,
    ):
        self.task = task
        self.browser = browser
        self.llm_config = llm_config
        self.llm = None
        if llm_config and llm_config.api_key:
            self.llm = create_llm(llm_config)
    
    async def run(self) -> ExecutionResult:
        """运行代理任务"""
        console.print(Panel(
            f"[bold blue]🤖 AI代理任务[/bold blue]\n\n{self.task}",
            title="WebPilot Agent",
            border_style="blue",
        ))
        
        if not self.llm:
            console.print("[red]❌ 未配置LLM，无法使用AI代理功能[/red]")
            console.print("[yellow]提示: 请配置API密钥以启用AI功能，或使用YAML任务模式[/yellow]")
            raise RuntimeError("LLM未配置")
        
        # 生成执行计划
        console.print("[cyan]🧠 正在分析任务并生成执行计划...[/cyan]")
        plan = await self._generate_plan()
        
        console.print(f"[green]✅ 已生成 {len(plan)} 个执行步骤[/green]")
        
        # 创建任务配置
        from .config import TaskConfig, TaskStep
        
        task_config = TaskConfig(
            name="AI Agent Task",
            description=self.task,
            steps=[TaskStep(**step) for step in plan],
        )
        
        # 执行任务
        executor = TaskExecutor(self.browser, self.llm_config)
        result = await executor.execute(task_config)
        
        # 关闭LLM连接
        await self.llm.close()
        
        return result
    
    async def _generate_plan(self) -> list[dict[str, Any]]:
        """生成执行计划"""
        prompt = f"""请为以下任务生成浏览器自动化步骤:

任务描述: {self.task}

请生成JSON格式的步骤列表，格式如下:
[
    {{
        "name": "步骤名称",
        "action": "操作类型",
        "params": {{参数}},
        "description": "步骤描述",
        "timeout": 30
    }}
]

只返回JSON数组，不要包含markdown代码块或其他说明。"""
        
        try:
            response = await self.llm.generate(prompt, system_prompt=SYSTEM_PROMPT)
            
            # 清理响应内容
            response = response.strip()
            if response.startswith("```json"):
                response = response[7:]
            if response.startswith("```"):
                response = response[3:]
            if response.endswith("```"):
                response = response[:-3]
            response = response.strip()
            
            plan = json.loads(response)
            
            if not isinstance(plan, list):
                raise ValueError("返回的不是步骤列表")
            
            return plan
            
        except json.JSONDecodeError as e:
            console.print(f"[red]❌ 解析执行计划失败: {e}[/red]")
            console.print(f"[dim]原始响应: {response[:500]}...[/dim]")
            raise
        except Exception as e:
            console.print(f"[red]❌ 生成执行计划失败: {e}[/red]")
            raise

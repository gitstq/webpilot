"""配置管理模块"""

from typing import Any, Literal, Optional
from pathlib import Path

from pydantic import BaseModel, Field, field_validator
import yaml


class LLMConfig(BaseModel):
    """LLM配置"""
    provider: Literal["openai", "anthropic", "ollama"] = Field(default="openai", description="LLM提供商")
    model: str = Field(default="gpt-4o-mini", description="模型名称")
    api_key: Optional[str] = Field(default=None, description="API密钥")
    base_url: Optional[str] = Field(default=None, description="自定义API基础URL")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="采样温度")
    max_tokens: int = Field(default=2000, ge=1, description="最大生成token数")


class BrowserConfig(BaseModel):
    """浏览器配置"""
    headless: bool = Field(default=False, description="无头模式")
    slow_mo: int = Field(default=100, ge=0, description="操作延迟(毫秒)")
    viewport_width: int = Field(default=1920, ge=800, description="视口宽度")
    viewport_height: int = Field(default=1080, ge=600, description="视口高度")
    user_agent: Optional[str] = Field(default=None, description="自定义User-Agent")
    proxy: Optional[str] = Field(default=None, description="代理服务器地址")
    downloads_path: Optional[str] = Field(default=None, description="下载目录")


class TaskStep(BaseModel):
    """任务步骤"""
    name: str = Field(description="步骤名称")
    action: Literal[
        "navigate", "click", "type", "select", "scroll", 
        "wait", "screenshot", "extract", "condition", "loop"
    ] = Field(description="操作类型")
    params: dict[str, Any] = Field(default_factory=dict, description="操作参数")
    description: Optional[str] = Field(default=None, description="步骤描述")
    timeout: int = Field(default=30, ge=1, description="超时时间(秒)")
    on_error: Literal["stop", "continue", "retry"] = Field(default="stop", description="错误处理方式")
    retry_count: int = Field(default=1, ge=0, le=5, description="重试次数")


class TaskConfig(BaseModel):
    """任务配置"""
    name: str = Field(description="任务名称")
    description: Optional[str] = Field(default=None, description="任务描述")
    url: Optional[str] = Field(default=None, description="起始URL")
    steps: list[TaskStep] = Field(default_factory=list, description="任务步骤列表")
    variables: dict[str, Any] = Field(default_factory=dict, description="变量定义")
    
    @field_validator("steps")
    @classmethod
    def validate_steps(cls, v: list[TaskStep]) -> list[TaskStep]:
        if not v:
            raise ValueError("任务步骤不能为空")
        return v


class ReportConfig(BaseModel):
    """报告配置"""
    enabled: bool = Field(default=True, description="启用报告生成")
    format: Literal["html", "markdown", "json"] = Field(default="html", description="报告格式")
    include_screenshots: bool = Field(default=True, description="包含截图")
    output_dir: str = Field(default="./reports", description="输出目录")
    template: Optional[str] = Field(default=None, description="自定义模板路径")


class Config(BaseModel):
    """全局配置"""
    llm: LLMConfig = Field(default_factory=LLMConfig, description="LLM配置")
    browser: BrowserConfig = Field(default_factory=BrowserConfig, description="浏览器配置")
    report: ReportConfig = Field(default_factory=ReportConfig, description="报告配置")
    
    @classmethod
    def from_yaml(cls, path: str | Path) -> "Config":
        """从YAML文件加载配置"""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"配置文件不存在: {path}")
        
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        return cls.model_validate(data)
    
    @classmethod
    def from_task_yaml(cls, path: str | Path) -> TaskConfig:
        """从YAML文件加载任务配置"""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"任务文件不存在: {path}")
        
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        return TaskConfig.model_validate(data)
    
    def to_yaml(self, path: str | Path) -> None:
        """保存配置到YAML文件"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(self.model_dump(), f, allow_unicode=True, sort_keys=False)


def load_task_from_yaml(path: str | Path) -> TaskConfig:
    """从YAML文件加载任务"""
    return Config.from_task_yaml(path)

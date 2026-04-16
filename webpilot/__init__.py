"""
WebPilot - YAML驱动的AI浏览器自动化框架

🚀 让AI代理轻松自动化浏览器操作
"""

__version__ = "1.0.0"
__author__ = "gitstq"

from .agent import Agent
from .browser import Browser
from .config import Config, TaskConfig
from .executor import TaskExecutor
from .report import ReportGenerator

__all__ = [
    "Agent",
    "Browser", 
    "Config",
    "TaskConfig",
    "TaskExecutor",
    "ReportGenerator",
]

"""配置模块测试"""

import pytest
from pathlib import Path
import tempfile
import yaml

from webpilot.config import (
    BrowserConfig,
    Config,
    LLMConfig,
    TaskConfig,
    TaskStep,
    load_task_from_yaml,
)


class TestLLMConfig:
    """测试LLM配置"""
    
    def test_default_values(self):
        config = LLMConfig()
        assert config.provider == "openai"
        assert config.model == "gpt-4o-mini"
        assert config.temperature == 0.7
        assert config.max_tokens == 2000
    
    def test_custom_values(self):
        config = LLMConfig(
            provider="anthropic",
            model="claude-3-sonnet",
            api_key="test-key",
            temperature=0.5,
            max_tokens=1000,
        )
        assert config.provider == "anthropic"
        assert config.model == "claude-3-sonnet"
        assert config.api_key == "test-key"
        assert config.temperature == 0.5
        assert config.max_tokens == 1000
    
    def test_temperature_validation(self):
        with pytest.raises(ValueError):
            LLMConfig(temperature=3.0)
        
        with pytest.raises(ValueError):
            LLMConfig(temperature=-0.1)


class TestBrowserConfig:
    """测试浏览器配置"""
    
    def test_default_values(self):
        config = BrowserConfig()
        assert config.headless is False
        assert config.slow_mo == 100
        assert config.viewport_width == 1920
        assert config.viewport_height == 1080
    
    def test_custom_values(self):
        config = BrowserConfig(
            headless=True,
            slow_mo=500,
            viewport_width=1280,
            viewport_height=720,
            proxy="http://proxy.example.com:8080",
        )
        assert config.headless is True
        assert config.slow_mo == 500
        assert config.viewport_width == 1280
        assert config.viewport_height == 720
        assert config.proxy == "http://proxy.example.com:8080"


class TestTaskStep:
    """测试任务步骤"""
    
    def test_basic_step(self):
        step = TaskStep(
            name="点击按钮",
            action="click",
            params={"selector": "#submit"},
        )
        assert step.name == "点击按钮"
        assert step.action == "click"
        assert step.params == {"selector": "#submit"}
        assert step.timeout == 30
        assert step.on_error == "stop"
    
    def test_step_with_description(self):
        step = TaskStep(
            name="填写表单",
            action="type",
            params={"selector": "#name", "text": "test"},
            description="填写用户名",
            timeout=60,
            on_error="retry",
            retry_count=3,
        )
        assert step.description == "填写用户名"
        assert step.timeout == 60
        assert step.on_error == "retry"
        assert step.retry_count == 3


class TestTaskConfig:
    """测试任务配置"""
    
    def test_basic_task(self):
        task = TaskConfig(
            name="测试任务",
            url="https://example.com",
            steps=[
                TaskStep(name="步骤1", action="navigate", params={"url": "https://example.com"}),
                TaskStep(name="步骤2", action="click", params={"selector": "#btn"}),
            ],
        )
        assert task.name == "测试任务"
        assert task.url == "https://example.com"
        assert len(task.steps) == 2
    
    def test_empty_steps_validation(self):
        with pytest.raises(ValueError):
            TaskConfig(name="无效任务", steps=[])
    
    def test_variables(self):
        task = TaskConfig(
            name="变量测试",
            steps=[
                TaskStep(name="步骤1", action="type", params={"selector": "#input", "text": "test"}),
            ],
            variables={"username": "admin", "password": "secret"},
        )
        assert task.variables["username"] == "admin"
        assert task.variables["password"] == "secret"


class TestConfigLoading:
    """测试配置加载"""
    
    def test_load_task_from_yaml(self):
        yaml_content = """
name: YAML测试任务
description: 从YAML加载的任务
url: https://example.com
steps:
  - name: 导航
    action: navigate
    params:
      url: "https://example.com"
    timeout: 30
  - name: 点击
    action: click
    params:
      selector: "#button"
variables:
  key: value
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False, encoding='utf-8') as f:
            f.write(yaml_content)
            temp_path = f.name
        
        try:
            task = load_task_from_yaml(temp_path)
            assert task.name == "YAML测试任务"
            assert task.description == "从YAML加载的任务"
            assert task.url == "https://example.com"
            assert len(task.steps) == 2
            assert task.steps[0].name == "导航"
            assert task.steps[0].action == "navigate"
            assert task.variables["key"] == "value"
        finally:
            Path(temp_path).unlink()
    
    def test_load_nonexistent_file(self):
        with pytest.raises(FileNotFoundError):
            load_task_from_yaml("/nonexistent/file.yaml")


class TestGlobalConfig:
    """测试全局配置"""
    
    def test_default_config(self):
        config = Config()
        assert isinstance(config.llm, LLMConfig)
        assert isinstance(config.browser, BrowserConfig)
        assert config.report.enabled is True
        assert config.report.format == "html"
    
    def test_config_to_yaml(self):
        config = Config(
            llm=LLMConfig(provider="anthropic", model="claude-3"),
            browser=BrowserConfig(headless=True),
        )
        
        with tempfile.TemporaryDirectory() as tmpdir:
            yaml_path = Path(tmpdir) / "config.yaml"
            config.to_yaml(yaml_path)
            
            assert yaml_path.exists()
            
            loaded_config = Config.from_yaml(yaml_path)
            assert loaded_config.llm.provider == "anthropic"
            assert loaded_config.browser.headless is True

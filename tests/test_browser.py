"""浏览器模块测试"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from webpilot.browser import Browser
from webpilot.config import BrowserConfig


class TestBrowserConfig:
    """测试浏览器配置"""
    
    def test_default_config(self):
        config = BrowserConfig()
        assert config.headless is False
        assert config.slow_mo == 100
        assert config.viewport_width == 1920
        assert config.viewport_height == 1080


class TestBrowser:
    """测试浏览器类"""
    
    @pytest.mark.asyncio
    async def test_browser_initialization(self):
        browser = Browser()
        assert browser.config.headless is False
        assert browser._playwright is None
        assert browser._browser is None
        assert browser._page is None
    
    @pytest.mark.asyncio
    async def test_browser_with_custom_config(self):
        config = BrowserConfig(headless=True, slow_mo=500)
        browser = Browser(config)
        assert browser.config.headless is True
        assert browser.config.slow_mo == 500
    
    @pytest.mark.asyncio
    async def test_page_property_before_start(self):
        browser = Browser()
        with pytest.raises(RuntimeError):
            _ = browser.page


class TestBrowserActions:
    """测试浏览器操作"""
    
    @pytest.mark.asyncio
    async def test_navigate(self):
        browser = Browser()
        browser._page = AsyncMock()
        browser._page.goto = AsyncMock()
        
        await browser.navigate("https://example.com")
        browser._page.goto.assert_called_once_with("https://example.com", wait_until="networkidle")
    
    @pytest.mark.asyncio
    async def test_click(self):
        browser = Browser()
        browser._page = AsyncMock()
        browser._page.click = AsyncMock()
        
        await browser.click("#button")
        browser._page.click.assert_called_once_with("#button", timeout=30000)
    
    @pytest.mark.asyncio
    async def test_type(self):
        browser = Browser()
        browser._page = AsyncMock()
        mock_locator = AsyncMock()
        browser._page.locator = MagicMock(return_value=mock_locator)
        mock_locator.first = mock_locator
        mock_locator.wait_for = AsyncMock()
        mock_locator.fill = AsyncMock()
        
        await browser.type("#input", "test text")
        browser._page.locator.assert_called_once_with("#input")
    
    @pytest.mark.asyncio
    async def test_scroll_down(self):
        browser = Browser()
        browser._page = AsyncMock()
        browser._page.evaluate = AsyncMock()
        
        await browser.scroll("down", 500)
        browser._page.evaluate.assert_called_once_with("window.scrollBy(0, 500)")
    
    @pytest.mark.asyncio
    async def test_scroll_up(self):
        browser = Browser()
        browser._page = AsyncMock()
        browser._page.evaluate = AsyncMock()
        
        await browser.scroll("up", 300)
        browser._page.evaluate.assert_called_once_with("window.scrollBy(0, -300)")
    
    @pytest.mark.asyncio
    async def test_wait(self):
        browser = Browser()
        start = asyncio.get_event_loop().time()
        await browser.wait(0.1)
        elapsed = asyncio.get_event_loop().time() - start
        assert elapsed >= 0.1
    
    @pytest.mark.asyncio
    async def test_screenshot(self):
        browser = Browser()
        browser._page = AsyncMock()
        browser._page.screenshot = AsyncMock()
        
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "test.png"
            await browser.screenshot(str(path))
            browser._page.screenshot.assert_called_once()
            assert len(browser.get_screenshots()) == 1
    
    @pytest.mark.asyncio
    async def test_extract_text(self):
        browser = Browser()
        browser._page = AsyncMock()
        mock_element = AsyncMock()
        mock_element.text_content = AsyncMock(return_value="Test content")
        browser._page.locator = MagicMock(return_value=[mock_element])
        
        result = await browser.extract_text(".content")
        assert result == "Test content"
    
    @pytest.mark.asyncio
    async def test_get_url(self):
        browser = Browser()
        browser._page = MagicMock()
        browser._page.url = "https://example.com"
        
        result = await browser.get_url()
        assert result == "https://example.com"
    
    @pytest.mark.asyncio
    async def test_get_title(self):
        browser = Browser()
        browser._page = AsyncMock()
        browser._page.title = AsyncMock(return_value="Test Page")
        
        result = await browser.get_title()
        assert result == "Test Page"


import tempfile
from pathlib import Path

"""浏览器管理模块"""

import asyncio
from pathlib import Path
from typing import Optional

from playwright.async_api import Browser as PWBrowser
from playwright.async_api import BrowserContext, Page, Playwright, async_playwright
from rich.console import Console

from .config import BrowserConfig

console = Console()


class Browser:
    """浏览器管理器"""
    
    def __init__(self, config: Optional[BrowserConfig] = None):
        self.config = config or BrowserConfig()
        self._playwright: Optional[Playwright] = None
        self._browser: Optional[PWBrowser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None
        self._screenshots: list[dict] = []
    
    async def __aenter__(self) -> "Browser":
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        await self.stop()
    
    async def start(self) -> "Browser":
        """启动浏览器"""
        console.print("[blue]🚀 正在启动浏览器...[/blue]")
        
        self._playwright = await async_playwright().start()
        
        # 启动Chromium
        launch_options = {
            "headless": self.config.headless,
            "slow_mo": self.config.slow_mo,
        }
        
        if self.config.proxy:
            launch_options["proxy"] = {"server": self.config.proxy}
        
        self._browser = await self._playwright.chromium.launch(**launch_options)
        
        # 创建上下文
        context_options = {
            "viewport": {
                "width": self.config.viewport_width,
                "height": self.config.viewport_height,
            },
            "accept_downloads": True,
        }
        
        if self.config.user_agent:
            context_options["user_agent"] = self.config.user_agent
        
        if self.config.downloads_path:
            Path(self.config.downloads_path).mkdir(parents=True, exist_ok=True)
            context_options["downloads_path"] = self.config.downloads_path
        
        self._context = await self._browser.new_context(**context_options)
        
        # 创建页面
        self._page = await self._context.new_page()
        
        # 设置默认超时
        self._page.set_default_timeout(self.config.slow_mo * 10)
        
        console.print("[green]✅ 浏览器启动成功[/green]")
        return self
    
    async def stop(self) -> None:
        """关闭浏览器"""
        console.print("[blue]🛑 正在关闭浏览器...[/blue]")
        
        if self._context:
            await self._context.close()
        
        if self._browser:
            await self._browser.close()
        
        if self._playwright:
            await self._playwright.stop()
        
        console.print("[green]✅ 浏览器已关闭[/green]")
    
    @property
    def page(self) -> Page:
        """获取当前页面"""
        if not self._page:
            raise RuntimeError("浏览器未启动")
        return self._page
    
    async def navigate(self, url: str, wait_until: str = "networkidle") -> None:
        """导航到指定URL"""
        console.print(f"[cyan]🔗 导航到: {url}[/cyan]")
        await self.page.goto(url, wait_until=wait_until)
        await asyncio.sleep(0.5)
    
    async def click(self, selector: str, timeout: int = 30) -> None:
        """点击元素"""
        console.print(f"[cyan]🖱️ 点击: {selector}[/cyan]")
        await self.page.click(selector, timeout=timeout * 1000)
        await asyncio.sleep(0.3)
    
    async def type(self, selector: str, text: str, clear: bool = True, timeout: int = 30) -> None:
        """输入文本"""
        console.print(f"[cyan]⌨️ 输入: {text[:50]}{'...' if len(text) > 50 else ''}[/cyan]")
        
        element = self.page.locator(selector).first
        await element.wait_for(timeout=timeout * 1000)
        
        if clear:
            await element.fill("")
        
        await element.fill(text)
        await asyncio.sleep(0.3)
    
    async def select(self, selector: str, value: str, timeout: int = 30) -> None:
        """选择下拉框选项"""
        console.print(f"[cyan]📋 选择: {value}[/cyan]")
        await self.page.select_option(selector, value, timeout=timeout * 1000)
        await asyncio.sleep(0.3)
    
    async def scroll(self, direction: str = "down", amount: int = 500) -> None:
        """滚动页面"""
        console.print(f"[cyan]📜 滚动{direction}: {amount}px[/cyan]")
        
        if direction == "down":
            await self.page.evaluate(f"window.scrollBy(0, {amount})")
        elif direction == "up":
            await self.page.evaluate(f"window.scrollBy(0, -{amount})")
        elif direction == "bottom":
            await self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        elif direction == "top":
            await self.page.evaluate("window.scrollTo(0, 0)")
        
        await asyncio.sleep(0.3)
    
    async def wait(self, seconds: float) -> None:
        """等待指定时间"""
        console.print(f"[yellow]⏳ 等待 {seconds} 秒...[/yellow]")
        await asyncio.sleep(seconds)
    
    async def wait_for_selector(self, selector: str, timeout: int = 30) -> bool:
        """等待元素出现"""
        try:
            await self.page.wait_for_selector(selector, timeout=timeout * 1000)
            return True
        except Exception:
            return False
    
    async def screenshot(self, path: Optional[str] = None, full_page: bool = False) -> str:
        """截图"""
        if path:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        else:
            path = f"screenshot_{len(self._screenshots)}.png"
        
        await self.page.screenshot(path=path, full_page=full_page)
        console.print(f"[green]📸 截图已保存: {path}[/green]")
        
        self._screenshots.append({
            "path": path,
            "full_page": full_page,
        })
        
        return path
    
    async def extract_text(self, selector: Optional[str] = None) -> str:
        """提取文本内容"""
        if selector:
            elements = await self.page.locator(selector).all()
            texts = []
            for elem in elements:
                text = await elem.text_content()
                if text:
                    texts.append(text.strip())
            return "\n".join(texts)
        else:
            return await self.page.content()
    
    async def extract_attribute(self, selector: str, attribute: str) -> list[str]:
        """提取元素属性"""
        elements = await self.page.locator(selector).all()
        values = []
        for elem in elements:
            value = await elem.get_attribute(attribute)
            if value:
                values.append(value)
        return values
    
    async def get_url(self) -> str:
        """获取当前URL"""
        return self.page.url
    
    async def get_title(self) -> str:
        """获取页面标题"""
        return await self.page.title()
    
    def get_screenshots(self) -> list[dict]:
        """获取所有截图记录"""
        return self._screenshots.copy()

"""
Enterprise Logger using Rich Console
"""
import sys
from rich.console import Console
from rich.theme import Theme

custom_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "metric": "bold magenta",
})

console = Console(theme=custom_theme)

def log_info(msg: str):
    console.print(f"[info]ℹ [INFO][/info] {msg}")

def log_success(msg: str):
    console.print(f"[success]✔ [SUCCESS][/success] {msg}")

def log_warning(msg: str):
    console.print(f"[warning]⚠ [WARN][/warning] {msg}")

def log_error(msg: str):
    console.print(f"[error]✖ [ERROR][/error] {msg}")

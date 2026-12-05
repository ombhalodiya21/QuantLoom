import ast
import json
import os
import subprocess
import sys
from pathlib import Path

from ..market_data.base import OHLCVBar
from .strategy import BacktestResult


class StrategyValidationError(ValueError):
    """Raised when user strategy code violates AST security constraints."""


class StrategyTimeoutError(TimeoutError):
    """Raised when sandboxed strategy execution exceeds the CPU/wall timeout."""


ALLOWED_IMPORT_MODULES = {
    "math",
    "statistics",
    "dataclasses",
    "typing",
    "collections",
    "enum",
    "numpy",
    "pandas",
    "app.backtest.strategy",
    "app.backtest",
}

FORBIDDEN_IMPORT_ROOTS = {
    "os",
    "subprocess",
    "socket",
    "sys",
    "pathlib",
    "shutil",
    "ctypes",
    "importlib",
    "builtins",
    "io",
    "http",
    "urllib",
    "requests",
    "httpx",
    "websockets",
    "multiprocessing",
    "threading",
    "signal",
    "resource",
    "pickle",
    "marshal",
    "inspect",
    "traceback",
    "linecache",
    "gc",
    "types",
    "code",
    "codeop",
}

FORBIDDEN_CALLS = {
    "open",
    "eval",
    "exec",
    "compile",
    "__import__",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "input",
    "breakpoint",
}

FORBIDDEN_ATTRIBUTES = {
    "__builtins__",
    "__subclasses__",
    "__globals__",
    "__code__",
    "__closure__",
    "__import__",
    "__class__",
    "__bases__",
    "__mro__",
    "__dict__",
    "__traceback__",
    "__frame__",
    "_pending_orders",
}


def validate_strategy_ast(code: str) -> ast.Module:
    """Validate user strategy code via AST before sandbox execution."""
    if not code or not code.strip():
        raise StrategyValidationError("Strategy code cannot be empty.")
    if len(code) > 65000:
        raise StrategyValidationError("Strategy code exceeds 65,000 character limit.")

    try:
        tree = ast.parse(code, mode="exec")
    except SyntaxError as exc:
        lineno = exc.lineno or 1
        src_lines = code.splitlines()
        bad_line = src_lines[lineno - 1] if 1 <= lineno <= len(src_lines) else (exc.text or "")
        caret = " " * max(0, (exc.offset or 1) - 1) + "^"
        raise StrategyValidationError(
            f"SyntaxError on line {lineno}: {exc.msg}\n"
            f'  File "<quantloom-strategy>", line {lineno}\n'
            f"    {bad_line}\n"
            f"    {caret}\n"
            f"SyntaxError: {exc.msg}"
        ) from exc

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root in FORBIDDEN_IMPORT_ROOTS or alias.name not in ALLOWED_IMPORT_MODULES:
                    raise StrategyValidationError(
                        f"Blocked import '{alias.name}': "
                        "only safe quantitative modules are allowed."
                    )
        elif isinstance(node, ast.ImportFrom):
            module_name = node.module or ""
            root = module_name.split(".")[0]
            if root in FORBIDDEN_IMPORT_ROOTS or module_name not in ALLOWED_IMPORT_MODULES:
                raise StrategyValidationError(
                    f"Blocked import from '{module_name}': forbidden in strategy sandbox."
                )
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                raise StrategyValidationError(
                    f"Blocked call '{node.func.id}()': forbidden in strategy sandbox."
                )
        elif isinstance(node, ast.Name) and node.id in FORBIDDEN_CALLS:
            raise StrategyValidationError(
                f"Blocked symbol '{node.id}': forbidden in strategy sandbox."
            )
        elif isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_ATTRIBUTES:
            raise StrategyValidationError(
                f"Blocked attribute access '.{node.attr}': forbidden in strategy sandbox."
            )

    return tree


def run_sandboxed_backtest(
    code: str,
    bars: list[OHLCVBar],
    symbol: str,
    timeframe: str = "1h",
    initial_capital: float = 100000.0,
    slippage_bps: float = 5.0,
    commission_model: str = "binance_spot",
    commission_pct: float = 0.1,
    timeout_seconds: float = 10.0,
) -> BacktestResult:
    """Validate AST and execute the strategy inside an isolated subprocess."""
    validate_strategy_ast(code)

    payload = {
        "code": code,
        "bars": [bar.model_dump() for bar in bars],
        "symbol": symbol,
        "timeframe": timeframe,
        "initial_capital": initial_capital,
        "slippage_bps": slippage_bps,
        "commission_model": commission_model,
        "commission_pct": commission_pct,
    }

    backend_root = Path(__file__).resolve().parents[2]
    safe_env = {
        "PATH": os.environ.get("PATH", ""),
        "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONUNBUFFERED": "1",
    }

    try:
        completed = subprocess.run(
            [sys.executable, "-m", "app.backtest.worker"],
            cwd=str(backend_root),
            input=json.dumps(payload),
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            env=safe_env,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise StrategyTimeoutError(
            f"Backtest execution exceeded {timeout_seconds:.1f}s timeout limit."
        ) from exc

    if completed.returncode != 0:
        err_msg = (completed.stderr or completed.stdout or "Sandbox execution failed").strip()
        raise StrategyValidationError(err_msg)

    raw_output = json.loads(completed.stdout)
    if isinstance(raw_output, dict) and raw_output.get("error"):
        raise StrategyValidationError(str(raw_output["error"]))
    return BacktestResult.model_validate(raw_output)

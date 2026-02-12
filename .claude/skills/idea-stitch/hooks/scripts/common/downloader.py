"""
Stitch 资源下载器（多策略版）

用于下载 Stitch MCP 返回的截图和代码资源。
采用多策略下载链确保在各种环境下（特别是 macOS LibreSSL）均能可靠下载。

策略链顺序:
  1. requests（如已安装）
  2. urllib（Python 标准库 + SSL 回退）
  3. curl（子进程后备）

当所有方法都失败且提供了 refresh_url 回调时，会刷新 URL 后重试一轮。
"""
import os
import ssl
import time
import subprocess
import urllib.request
import urllib.error
import logging
from typing import Tuple, Optional, Dict, Callable, List

try:
    import requests as _requests_lib
    HAS_REQUESTS = True
except ImportError:
    _requests_lib = None
    HAS_REQUESTS = False

# ---------------------------------------------------------------------------
# 配置
# ---------------------------------------------------------------------------
MAX_RETRIES = 3
TIMEOUT = 60
RETRY_DELAY = 2  # 重试间隔秒数

DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                  'AppleWebKit/537.36 (KHTML, like Gecko) '
                  'Chrome/120.0.0.0 Safari/537.36',
    'Accept': '*/*',
    'Accept-Language': 'en-US,en;q=0.9',
    'Referer': 'https://stitch.withgoogle.com/',
    'Origin': 'https://stitch.withgoogle.com',
}

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 内部下载方法
# ---------------------------------------------------------------------------

def _download_with_requests(
    url: str,
    output_path: str,
    timeout: int = TIMEOUT,
) -> Tuple[bool, Optional[str]]:
    """使用 requests 库下载（策略 1）"""
    if not HAS_REQUESTS:
        return False, "requests 库未安装，跳过此策略"

    try:
        response = _requests_lib.get(
            url,
            timeout=timeout,
            stream=True,
            headers=DEFAULT_HEADERS,
        )
        response.raise_for_status()

        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return True, None

    except Exception as e:
        return False, f"[requests] {type(e).__name__}: {e}"


def _download_with_urllib(
    url: str,
    output_path: str,
    timeout: int = TIMEOUT,
    disable_ssl: bool = False,
) -> Tuple[bool, Optional[str]]:
    """使用 urllib 标准库下载（策略 2）

    Args:
        disable_ssl: 为 True 时禁用 SSL 证书验证（用于 macOS LibreSSL 兼容性回退）
    """
    try:
        req = urllib.request.Request(url, headers=DEFAULT_HEADERS)

        ssl_context = None
        if disable_ssl:
            ssl_context = ssl.create_default_context()
            ssl_context.check_hostname = False
            ssl_context.verify_mode = ssl.CERT_NONE
        else:
            # 尝试使用系统默认 SSL 上下文
            try:
                ssl_context = ssl.create_default_context()
            except Exception:
                ssl_context = None

        kwargs = {'timeout': timeout}
        if ssl_context is not None:
            kwargs['context'] = ssl_context

        with urllib.request.urlopen(req, **kwargs) as response:
            content = response.read()

        with open(output_path, 'wb') as f:
            f.write(content)

        ssl_note = "（SSL 验证已禁用）" if disable_ssl else ""
        return True, None

    except ssl.SSLError as e:
        return False, f"[urllib] SSL 错误{' (已禁用验证仍失败)' if disable_ssl else ''}: {e}"
    except urllib.error.HTTPError as e:
        return False, f"[urllib] HTTP 错误: {e.code} {e.reason}"
    except urllib.error.URLError as e:
        return False, f"[urllib] URL 错误: {e.reason}"
    except Exception as e:
        return False, f"[urllib] {type(e).__name__}: {e}"


def _download_with_curl(
    url: str,
    output_path: str,
    timeout: int = TIMEOUT,
) -> Tuple[bool, Optional[str]]:
    """使用 curl 子进程下载（策略 3 / 最终后备）"""
    try:
        cmd = [
            'curl',
            '-fsSL',                    # fail silently, follow redirects
            '--max-time', str(timeout),
            '-H', f'User-Agent: {DEFAULT_HEADERS["User-Agent"]}',
            '-H', 'Accept: */*',
            '-H', f'Referer: {DEFAULT_HEADERS["Referer"]}',
            '-H', f'Origin: {DEFAULT_HEADERS["Origin"]}',
            '-o', output_path,
            url,
        ]

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout + 10,  # 给 subprocess 额外缓冲
        )

        if result.returncode != 0:
            stderr = result.stderr.strip() if result.stderr else f"exit code {result.returncode}"
            return False, f"[curl] 失败: {stderr}"

        return True, None

    except FileNotFoundError:
        return False, "[curl] curl 命令未找到"
    except subprocess.TimeoutExpired:
        return False, f"[curl] 超时 ({timeout}s)"
    except Exception as e:
        return False, f"[curl] {type(e).__name__}: {e}"


# ---------------------------------------------------------------------------
# 文件验证
# ---------------------------------------------------------------------------

def _verify_file(file_path: str, min_size: int = 50) -> Tuple[bool, Optional[str]]:
    """验证下载的文件是否有效

    检查项:
    - 文件存在且非空
    - 文件大小 >= min_size
    - PNG 文件检查魔数
    - HTML 文件检查是否包含有效标签
    """
    if not os.path.exists(file_path):
        return False, "文件不存在"

    file_size = os.path.getsize(file_path)
    if file_size == 0:
        _safe_remove(file_path)
        return False, "下载的文件为空 (0 bytes)"

    if file_size < min_size:
        _safe_remove(file_path)
        return False, f"文件过小 ({file_size} bytes < {min_size} bytes)"

    # PNG 魔数校验
    if file_path.endswith('.png'):
        with open(file_path, 'rb') as f:
            header = f.read(8)
            if header[:8] != b'\x89PNG\r\n\x1a\n':
                _safe_remove(file_path)
                return False, "无效的 PNG 文件（文件头不匹配）"

    # HTML 内容校验
    if file_path.endswith('.html') or file_path.endswith('.htm'):
        try:
            with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                content_head = f.read(2048).lower()
            if '<html' not in content_head and '<!doctype' not in content_head:
                _safe_remove(file_path)
                return False, "无效的 HTML 文件（未找到 <html 或 <!DOCTYPE 标签）"
        except Exception as e:
            _safe_remove(file_path)
            return False, f"HTML 内容读取失败: {e}"

    return True, None


def _safe_remove(path: str) -> None:
    """安全删除文件"""
    try:
        if os.path.exists(path):
            os.remove(path)
    except OSError:
        pass


# ---------------------------------------------------------------------------
# 核心下载函数（多策略链）
# ---------------------------------------------------------------------------

def download_file(
    url: str,
    output_path: str,
    retries: int = MAX_RETRIES,
    timeout: int = TIMEOUT,
    refresh_url: Optional[Callable[[], Optional[str]]] = None,
) -> Tuple[bool, Optional[str], Dict]:
    """使用多策略链下载文件

    策略链: requests → urllib → urllib(SSL禁用) → curl
    当所有策略都失败且提供了 refresh_url 回调时，刷新 URL 后再重试一轮。

    Args:
        url: 下载链接
        output_path: 保存路径
        retries: 每种方法的最大重试次数
        timeout: 超时时间（秒）
        refresh_url: 可选回调，返回新的 URL（用于 URL 过期时刷新）

    Returns:
        (成功标志, 错误信息, 详细日志)
        详细日志格式: {
            "method": "requests|urllib|urllib_no_ssl|curl",
            "attempts": [...],
            "url_refreshed": bool,
            "file_size": int or None,
        }
    """
    if not url:
        return False, "URL 为空", {"method": None, "attempts": [], "url_refreshed": False, "file_size": None}

    # 确保目录存在
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)

    detail = {
        "method": None,
        "attempts": [],
        "url_refreshed": False,
        "file_size": None,
    }

    def _try_all_strategies(target_url: str) -> Tuple[bool, Optional[str]]:
        """尝试所有下载策略"""
        strategies = [
            ("requests", lambda: _download_with_requests(target_url, output_path, timeout)),
            ("urllib", lambda: _download_with_urllib(target_url, output_path, timeout, disable_ssl=False)),
            ("urllib_no_ssl", lambda: _download_with_urllib(target_url, output_path, timeout, disable_ssl=True)),
            ("curl", lambda: _download_with_curl(target_url, output_path, timeout)),
        ]

        last_error = None

        for strategy_name, strategy_fn in strategies:
            # 跳过 requests（如果未安装）
            if strategy_name == "requests" and not HAS_REQUESTS:
                detail["attempts"].append({
                    "method": strategy_name,
                    "success": False,
                    "error": "requests 库未安装，跳过",
                    "skipped": True,
                })
                continue

            for attempt in range(retries):
                _safe_remove(output_path)  # 清理上次可能的残留

                success, error = strategy_fn()

                if success:
                    # 验证文件
                    valid, verify_error = _verify_file(output_path)
                    if valid:
                        detail["method"] = strategy_name
                        detail["file_size"] = os.path.getsize(output_path)
                        detail["attempts"].append({
                            "method": strategy_name,
                            "attempt": attempt + 1,
                            "success": True,
                            "error": None,
                        })
                        return True, None
                    else:
                        error = f"下载成功但验证失败: {verify_error}"

                detail["attempts"].append({
                    "method": strategy_name,
                    "attempt": attempt + 1,
                    "success": False,
                    "error": error,
                })
                last_error = error
                logger.debug(f"策略 {strategy_name} 尝试 {attempt + 1}/{retries} 失败: {error}")

                # HTTP 4xx 错误不在同一策略内重试，直接尝试下一策略
                if error and ("HTTP 错误: 4" in error or "HTTP 错误: 5" in error):
                    break

                # 重试前等待
                if attempt < retries - 1:
                    time.sleep(RETRY_DELAY * (attempt + 1))

            # 当前策略的所有重试都失败，尝试下一个策略

        return False, last_error

    # ---- 第一轮: 使用原始 URL ----
    success, error = _try_all_strategies(url)
    if success:
        return True, None, detail

    # ---- 第二轮: 刷新 URL 后重试 ----
    if refresh_url is not None:
        logger.info("所有下载策略失败，尝试刷新 URL 后重试...")
        try:
            new_url = refresh_url()
            if new_url and new_url != url:
                detail["url_refreshed"] = True
                detail["attempts"].append({
                    "method": "url_refresh",
                    "success": True,
                    "error": None,
                    "new_url": new_url[:80] + "..." if len(new_url) > 80 else new_url,
                })
                success, error = _try_all_strategies(new_url)
                if success:
                    return True, None, detail
            else:
                detail["attempts"].append({
                    "method": "url_refresh",
                    "success": False,
                    "error": "刷新 URL 未返回新地址" if not new_url else "刷新后 URL 未变化",
                })
        except Exception as e:
            detail["attempts"].append({
                "method": "url_refresh",
                "success": False,
                "error": f"URL 刷新回调失败: {e}",
            })

    return False, error, detail


# ---------------------------------------------------------------------------
# 向后兼容：保留旧版 download_file 的二元组返回值签名
# ---------------------------------------------------------------------------

def download_file_simple(
    url: str,
    output_path: str,
    retries: int = MAX_RETRIES,
    timeout: int = TIMEOUT,
) -> Tuple[bool, Optional[str]]:
    """简化版下载（向后兼容旧接口，仅返回二元组）"""
    success, error, _detail = download_file(url, output_path, retries, timeout)
    return success, error


# ---------------------------------------------------------------------------
# 资源下载入口
# ---------------------------------------------------------------------------

def download_screen_assets(
    screenshot_url: str,
    code_url: str,
    output_dir: str,
    refresh_screenshot_url: Optional[Callable[[], Optional[str]]] = None,
    refresh_code_url: Optional[Callable[[], Optional[str]]] = None,
) -> Dict:
    """下载页面的截图和代码

    Args:
        screenshot_url: 截图下载链接
        code_url: 代码下载链接
        output_dir: 输出目录
        refresh_screenshot_url: 可选，截图 URL 刷新回调
        refresh_code_url: 可选，代码 URL 刷新回调

    Returns:
        {
            "screenshot": bool,
            "code": bool,
            "screenshot_path": str,
            "code_path": str,
            "errors": [...],
            "details": {
                "screenshot": {...},  # download_file 返回的详细日志
                "code": {...},
            }
        }
    """
    result = {
        "screenshot": False,
        "code": False,
        "screenshot_path": "",
        "code_path": "",
        "errors": [],
        "details": {},
    }

    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)

    # 下载截图
    if screenshot_url:
        screenshot_path = os.path.join(output_dir, "screenshot.png")
        success, error, detail = download_file(
            screenshot_url, screenshot_path,
            refresh_url=refresh_screenshot_url,
        )
        result["screenshot"] = success
        result["screenshot_path"] = screenshot_path if success else ""
        result["details"]["screenshot"] = detail
        if error:
            result["errors"].append(f"截图下载失败: {error}")
    else:
        result["errors"].append("截图 URL 为空")

    # 下载代码
    if code_url:
        code_path = os.path.join(output_dir, "code.html")
        success, error, detail = download_file(
            code_url, code_path,
            refresh_url=refresh_code_url,
        )
        result["code"] = success
        result["code_path"] = code_path if success else ""
        result["details"]["code"] = detail
        if error:
            result["errors"].append(f"代码下载失败: {error}")
    else:
        result["errors"].append("代码 URL 为空")

    return result



# ---------------------------------------------------------------------------
# 多 screen 下载逻辑
# ---------------------------------------------------------------------------

def download_screens_from_json(
    screens_file: str,
    output_dir: str,
) -> Dict:
    """从 screens.json 下载所有 screens 的资源

    Args:
        screens_file: screens.json 文件路径
        output_dir: 输出目录

    Returns:
        {
            "total": int,
            "success": int,
            "failed": int,
            "results": [
                {
                    "screen_id": "...",
                    "screenshot": bool,
                    "code": bool,
                    "error": str
                },
                ...
            ]
        }
    """
    if not os.path.isfile(screens_file):
        return {"error": f"screens.json 文件不存在: {screens_file}"}

    try:
        with open(screens_file, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return {"error": f"读取 screens.json 失败: {e}"}

    screens = data.get("screens", [])
    if not screens:
        return {"error": "screens.json 中没有找到 screens列表"}

    results = []
    success_count = 0
    failed_count = 0

    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)

    for screen in screens:
        screen_id = screen.get("screen_id")
        screenshot_url = screen.get("screenshot_url")
        code_url = screen.get("code_url")
        local_screenshot = screen.get("local_screenshot", f"screen_{screen_id}_screenshot.png")
        local_code = screen.get("local_code", f"screen_{screen_id}_code.html")

        screen_result = {
            "screen_id": screen_id,
            "screenshot": False,
            "code": False,
            "errors": []
        }

        # 1. 下载截图
        if screenshot_url:
            s_path = os.path.join(output_dir, local_screenshot)
            s_success, s_error, _ = download_file(screenshot_url, s_path)
            screen_result["screenshot"] = s_success
            if not s_success:
                screen_result["errors"].append(f"截图下载失败: {s_error}")
        else:
            screen_result["errors"].append("无截图 URL")

        # 2. 下载代码
        if code_url:
            c_path = os.path.join(output_dir, local_code)
            c_success, c_error, _ = download_file(code_url, c_path)
            screen_result["code"] = c_success
            if not c_success:
                screen_result["errors"].append(f"代码下载失败: {c_error}")
        else:
            screen_result["errors"].append("无代码 URL")

        # 判定该 screen 是否完全成功 (都下载成功或部分 URL 缺失但存在的下载成功)
        is_success = True
        if screenshot_url and not screen_result["screenshot"]:
            is_success = False
        if code_url and not screen_result["code"]:
            is_success = False

        if is_success:
            success_count += 1
        else:
            failed_count += 1

        results.append(screen_result)

    return {
        "total": len(screens),
        "success": success_count,
        "failed": failed_count,
        "results": results
    }


# ---------------------------------------------------------------------------
# 命令行入口
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    import json
    import argparse

    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

    SUBCOMMANDS = {"single", "assets", "from-file", "from-screens", "-h", "--help"}

    # ---- 向后兼容检测 ----
    # 如果第一个参数不是子命令且不是 flag，按旧格式处理:
    #   python downloader.py <url> <output_path>
    raw_args = sys.argv[1:]
    if len(raw_args) >= 2 and raw_args[0] not in SUBCOMMANDS and not raw_args[0].startswith("-"):
        url = raw_args[0]
        output_path = raw_args[1]
        success, error, detail = download_file(url, output_path)
        result = {
            "success": success,
            "error": error,
            "path": output_path if success else None,
            "detail": detail,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0)

    # ---- 标准 argparse 模式 ----
    parser = argparse.ArgumentParser(
        description="Stitch 资源下载器（多策略版）",
        epilog="策略链: requests → urllib → urllib(SSL禁用) → curl\n\n"
               "向后兼容: python downloader.py <url> <output_path>",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command")

    # ---- 子命令 1: single — 单文件下载 ----
    p_single = subparsers.add_parser("single", help="下载单个文件")
    p_single.add_argument("url", help="下载 URL")
    p_single.add_argument("output_path", help="保存路径")

    # ---- 子命令 2: assets — 批量下载截图+代码 ----
    p_assets = subparsers.add_parser("assets", help="下载截图和代码（批量模式）")
    p_assets.add_argument("--screenshot-url", required=True, help="截图下载 URL")
    p_assets.add_argument("--code-url", required=True, help="代码下载 URL")
    p_assets.add_argument("--output-dir", required=True, help="输出目录")

    # ---- 子命令 3: from-file — 从 JSON 文件读取 URL 下载 ----
    p_fromfile = subparsers.add_parser("from-file", help="从 JSON 文件读取 URL 下载（推荐）")
    p_fromfile.add_argument("--urls-file", required=True, help="包含 URL 的 JSON 文件路径")
    p_fromfile.add_argument("--output-dir", required=True, help="输出目录")

    # ---- 子命令 4: from-screens — 从 screens.json 下载所有 screens ----
    p_screens = subparsers.add_parser("from-screens", help="从 screens.json 下载所有 screens")
    p_screens.add_argument("--screens-file", required=True, help="screens.json 文件路径")
    p_screens.add_argument("--output-dir", required=True, help="输出目录")

    args = parser.parse_args()

    if args.command == "single":
        success, error, detail = download_file(args.url, args.output_path)
        result = {
            "success": success,
            "error": error,
            "path": args.output_path if success else None,
            "detail": detail,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == "assets":
        result = download_screen_assets(
            args.screenshot_url,
            args.code_url,
            args.output_dir,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == "from-file":
        urls_file = args.urls_file
        if not os.path.isfile(urls_file):
            print(json.dumps({"error": f"URL 文件不存在: {urls_file}"}, ensure_ascii=False, indent=2))
            sys.exit(1)
        try:
            with open(urls_file, "r", encoding="utf-8") as f:
                urls_data = json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(json.dumps({"error": f"读取 URL 文件失败: {e}"}, ensure_ascii=False, indent=2))
            sys.exit(1)

        screenshot_url = urls_data.get("screenshot_url", "")
        code_url = urls_data.get("code_url", "")

        result = download_screen_assets(
            screenshot_url,
            code_url,
            args.output_dir,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == "from-screens":
        result = download_screens_from_json(
            args.screens_file,
            args.output_dir
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))

    else:
        parser.print_help()
        sys.exit(1)

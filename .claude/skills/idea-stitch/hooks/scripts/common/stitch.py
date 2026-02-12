"""
Stitch 状态管理模块

用于管理 Phase 4 的生成和下载状态追踪
"""
import re
import os
from typing import List, Dict, Optional, Any


# Phase 4 表格列索引 (新结构)
P4_COLUMNS = [
    "page_id",      # 0: 页面ID
    "page_name",    # 1: 页面名称
    "session_id",   # 2: Session ID
    "screens",      # 3: Screen 数量
    "model",        # 4: 模型
    "gen_status",   # 5: 生成状态
    "dl_status",    # 6: 下载状态
    "retry"         # 7: 重试次数
]

# 状态常量
class GenStatus:
    PENDING = "pending"
    GENERATING = "generating"
    GENERATED = "generated"
    FAILED = "gen_failed"


class DlStatus:
    PENDING = "pending"
    DOWNLOADING = "downloading"
    COMPLETE = "complete"
    FAILED = "dl_failed"


def parse_phase4_table(content: str) -> List[Dict]:
    """
    解析 Phase 4 追踪表 (新结构)

    Args:
        content: tracker 文件内容

    Returns:
        页面状态列表，每个元素包含：
        {
            "page_id": "P1",
            "page_name": "01-login",
            "session_id": "6778105..." or None,
            "screens": 2,
            "model": "flash",
            "gen_status": "pending",
            "dl_status": "-",
            "retry": 0
        }
    """
    pages = []

    # 查找 Phase 4 表格区域
    phase4_match = re.search(
        r'## Phase 4: Stitch UI 生成\s*\n(.*?)(?=\n##|\n---|$)',
        content,
        re.DOTALL
    )

    if not phase4_match:
        return pages

    table_content = phase4_match.group(1)

    # 新表结构: 页面ID | 页面名称 | Session ID | Screens | 模型 | 生成状态 | 下载状态 | 重试
    row_pattern = r'\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*([^|]*)\s*\|\s*(\d+)\s*\|\s*([^|]*)\s*\|\s*([^|]*)\s*\|\s*([^|]*)\s*\|\s*(\d+)\s*\|'

    for match in re.finditer(row_pattern, table_content):
        # 跳过表头
        if match.group(1).strip() == "页面ID":
            continue

        page = {
            "page_id": match.group(1).strip(),
            "page_name": match.group(2).strip(),
            "session_id": match.group(3).strip() or None,
            "screens": int(match.group(4).strip()) if match.group(4).strip() else 0,
            "model": match.group(5).strip() or "flash",
            "gen_status": match.group(6).strip() or GenStatus.PENDING,
            "dl_status": match.group(7).strip() or "-",
            "retry": int(match.group(8).strip()) if match.group(8).strip() else 0
        }

        # 标准化状态值
        if page["session_id"] == "-":
            page["session_id"] = None

        pages.append(page)

    return pages


def update_phase4_row(content: str, page_id: str, updates: Dict[str, Any]) -> str:
    """
    更新 Phase 4 表中的某一行 (新结构)

    Args:
        content: tracker 文件内容
        page_id: 要更新的页面ID (如 "P1")
        updates: 要更新的字段 {"gen_status": "generated", "session_id": "xxx", "screens": 2}

    Returns:
        更新后的文件内容
    """
    # 查找并解析当前行 (新结构: 页面ID | 页面名称 | Session ID | Screens | 模型 | 生成状态 | 下载状态 | 重试)
    row_pattern = rf'\|\s*{re.escape(page_id)}\s*\|\s*([^|]+)\s*\|\s*([^|]*)\s*\|\s*(\d+)\s*\|\s*([^|]*)\s*\|\s*([^|]*)\s*\|\s*([^|]*)\s*\|\s*(\d+)\s*\|'

    match = re.search(row_pattern, content)
    if not match:
        return content

    # 提取当前值
    current = {
        "page_name": match.group(1).strip(),
        "session_id": match.group(2).strip() or "-",
        "screens": match.group(3).strip() or "0",
        "model": match.group(4).strip() or "flash",
        "gen_status": match.group(5).strip() or "pending",
        "dl_status": match.group(6).strip() or "-",
        "retry": match.group(7).strip() or "0"
    }

    # 应用更新
    for key, value in updates.items():
        if key in current:
            current[key] = str(value) if value is not None else "-"

    # 构建新行
    new_row = f'| {page_id} | {current["page_name"]} | {current["session_id"]} | {current["screens"]} | {current["model"]} | {current["gen_status"]} | {current["dl_status"]} | {current["retry"]} |'

    # 替换原行
    return re.sub(row_pattern, new_row, content)


def add_phase4_row(content: str, page_id: str, page_name: str, model: str = "flash") -> str:
    """
    向 Phase 4 表添加新行 (新结构)

    Args:
        content: tracker 文件内容
        page_id: 页面ID
        page_name: 页面名称
        model: 使用的模型

    Returns:
        更新后的文件内容
    """
    new_row = f'| {page_id} | {page_name} | - | 0 | {model} | pending | - | 0 |'

    # 查找表格结束位置（在状态说明之前）
    pattern = r'(## Phase 4: Stitch UI 生成\s*\n.*?\|.*?\|.*?\n)(生成状态:)'

    match = re.search(pattern, content, re.DOTALL)
    if match:
        # 在状态说明之前插入新行
        return content[:match.end(1)] + new_row + '\n\n' + content[match.start(2):]

    return content


def sync_phase4_from_phase3(content: str) -> str:
    """
    从 Phase 3 表同步页面列表到 Phase 4 表

    Args:
        content: tracker 文件内容

    Returns:
        更新后的文件内容
    """
    # 解析 Phase 3 表
    p3_pattern = r'\|\s*(P\d+(?:-\d+)?)\s*\|\s*([^|]+)\s*\|\s*\[([x ])\]\s*\|'
    p3_pages = []
    for match in re.finditer(p3_pattern, content):
        if match.group(1).strip() != "页面ID":
            p3_pages.append({
                "page_id": match.group(1).strip(),
                "page_name": match.group(2).strip()
            })

    # 解析现有 Phase 4 表
    p4_pages = parse_phase4_table(content)
    existing_ids = {p["page_id"] for p in p4_pages}

    # 添加缺失的页面
    for page in p3_pages:
        if page["page_id"] not in existing_ids:
            content = add_phase4_row(content, page["page_id"], page["page_name"])

    return content


def get_pending_pages(content: str) -> List[Dict]:
    """
    获取所有待处理的页面

    Args:
        content: tracker 文件内容

    Returns:
        待处理页面列表
    """
    pages = parse_phase4_table(content)
    return [p for p in pages if p["gen_status"] == GenStatus.PENDING]


def get_failed_pages(content: str) -> List[Dict]:
    """
    获取所有失败的页面（生成失败或下载失败）

    Args:
        content: tracker 文件内容

    Returns:
        失败页面列表
    """
    pages = parse_phase4_table(content)
    return [
        p for p in pages
        if p["gen_status"] == GenStatus.FAILED or p["dl_status"] == DlStatus.FAILED
    ]


def get_download_failed_pages(content: str) -> List[Dict]:
    """
    获取下载失败的页面

    Args:
        content: tracker 文件内容

    Returns:
        下载失败页面列表
    """
    pages = parse_phase4_table(content)
    return [p for p in pages if p["dl_status"] == DlStatus.FAILED]


def is_phase4_complete(content: str) -> bool:
    """
    检查 Phase 4 是否全部完成

    Args:
        content: tracker 文件内容

    Returns:
        是否全部完成
    """
    pages = parse_phase4_table(content)
    if not pages:
        return False

    return all(
        p["gen_status"] == GenStatus.GENERATED and p["dl_status"] == DlStatus.COMPLETE
        for p in pages
    )


def get_phase4_summary(content: str) -> Dict:
    """
    获取 Phase 4 状态摘要

    Args:
        content: tracker 文件内容

    Returns:
        {
            "total": 10,
            "pending": 3,
            "generating": 1,
            "generated": 5,
            "gen_failed": 1,
            "downloading": 0,
            "complete": 4,
            "dl_failed": 1
        }
    """
    pages = parse_phase4_table(content)

    summary = {
        "total": len(pages),
        "pending": 0,
        "generating": 0,
        "generated": 0,
        "gen_failed": 0,
        "downloading": 0,
        "complete": 0,
        "dl_failed": 0
    }

    for page in pages:
        gen = page["gen_status"]
        dl = page["dl_status"]

        if gen == GenStatus.PENDING:
            summary["pending"] += 1
        elif gen == GenStatus.GENERATING:
            summary["generating"] += 1
        elif gen == GenStatus.GENERATED:
            summary["generated"] += 1
        elif gen == GenStatus.FAILED:
            summary["gen_failed"] += 1

        if dl == DlStatus.DOWNLOADING:
            summary["downloading"] += 1
        elif dl == DlStatus.COMPLETE:
            summary["complete"] += 1
        elif dl == DlStatus.FAILED:
            summary["dl_failed"] += 1

    return summary


def parse_stitch_response(response_json: Dict) -> Optional[Dict]:
    """
    解析 Stitch MCP 返回的响应 (支持多 screen)

    Args:
        response_json: MCP 返回的 JSON

    Returns:
        {
            "session_id": "6778105...",
            "screens": [
                {
                    "screen_id": "abc123",
                    "title": "Login Screen",
                    "screenshot_url": "https://...",
                    "code_url": "https://...",
                    "status": "COMPLETE"
                },
                ...
            ]
        }
        或 None（如果解析失败）
    """
    try:
        session_id = response_json.get("sessionId")
        output_components = response_json.get("outputComponents", [])

        screens = []
        for component in output_components:
            if "design" in component:
                for screen in component["design"].get("screens", []):
                    screens.append({
                        "screen_id": screen.get("id"),
                        "title": screen.get("title"),
                        "screenshot_url": screen.get("screenshot", {}).get("downloadUrl"),
                        "code_url": screen.get("htmlCode", {}).get("downloadUrl"),
                        "status": screen.get("screenMetadata", {}).get("status")
                    })

        if screens:
            return {
                "session_id": session_id,
                "screens": screens
            }

        return None
    except Exception:
        return None


# ---------------------------------------------------------------------------
# screens.json 操作函数
# ---------------------------------------------------------------------------

import json as json_module
from datetime import datetime, timezone


def write_screens_json(output_dir: str, session_id: str, screens: List[Dict]) -> str:
    """
    将生成结果写入 screens.json

    Args:
        output_dir: 输出目录（prompt 所在目录）
        session_id: Stitch 返回的 session ID
        screens: screen 列表，每个元素包含 screen_id, title, screenshot_url, code_url

    Returns:
        screens.json 文件路径
    """
    screens_data = {
        "session_id": session_id,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "screens": []
    }

    for idx, screen in enumerate(screens):
        # 生成本地文件名
        if len(screens) == 1:
            local_screenshot = "screenshot.png"
            local_code = "code.html"
        else:
            # 多 screen 时使用 screen_{index}_{title_slug} 格式
            title_slug = slugify(screen.get("title", f"screen_{idx+1}"))
            local_screenshot = f"screen_{idx+1}_{title_slug}.png"
            local_code = f"screen_{idx+1}_{title_slug}.html"

        screens_data["screens"].append({
            "index": idx + 1,
            "screen_id": screen.get("screen_id"),
            "title": screen.get("title"),
            "screenshot_url": screen.get("screenshot_url"),
            "code_url": screen.get("code_url"),
            "local_screenshot": local_screenshot,
            "local_code": local_code,
            "dl_status": "pending"
        })

    file_path = os.path.join(output_dir, "screens.json")
    with open(file_path, 'w', encoding='utf-8') as f:
        json_module.dump(screens_data, f, ensure_ascii=False, indent=2)

    return file_path


def slugify(text: str) -> str:
    """将文本转换为 URL 友好的 slug 格式"""
    if not text:
        return "untitled"
    # 保留字母数字和空格，替换空格为下划线
    slug = re.sub(r'[^a-zA-Z0-9\s]', '', text)
    slug = re.sub(r'\s+', '_', slug.strip())
    return slug.lower()[:30] or "untitled"


def read_screens_json(screens_file: str) -> Optional[Dict]:
    """
    读取 screens.json 文件

    Args:
        screens_file: screens.json 文件路径

    Returns:
        解析后的 JSON 对象，或 None（文件不存在或解析失败）
    """
    if not os.path.exists(screens_file):
        return None

    try:
        with open(screens_file, 'r', encoding='utf-8') as f:
            return json_module.load(f)
    except Exception:
        return None


def update_screen_dl_status(screens_file: str, screen_id: str, dl_status: str,
                            local_screenshot: str = None, local_code: str = None) -> bool:
    """
    更新 screens.json 中某个 screen 的下载状态

    Args:
        screens_file: screens.json 文件路径
        screen_id: 要更新的 screen ID
        dl_status: 新的下载状态 (pending/downloading/complete/dl_failed)
        local_screenshot: 本地截图文件名（可选）
        local_code: 本地代码文件名（可选）

    Returns:
        是否更新成功
    """
    data = read_screens_json(screens_file)
    if not data:
        return False

    updated = False
    for screen in data.get("screens", []):
        if screen.get("screen_id") == screen_id:
            screen["dl_status"] = dl_status
            if local_screenshot:
                screen["local_screenshot"] = local_screenshot
            if local_code:
                screen["local_code"] = local_code
            updated = True
            break

    if updated:
        with open(screens_file, 'w', encoding='utf-8') as f:
            json_module.dump(data, f, ensure_ascii=False, indent=2)

    return updated


def get_overall_dl_status(screens_file: str) -> str:
    """
    计算所有 screens 的整体下载状态

    Args:
        screens_file: screens.json 文件路径

    Returns:
        整体状态: complete / dl_failed / pending / downloading
    """
    data = read_screens_json(screens_file)
    if not data or not data.get("screens"):
        return "-"

    statuses = [s.get("dl_status", "pending") for s in data["screens"]]

    if all(s == "complete" for s in statuses):
        return "complete"
    if any(s == "dl_failed" for s in statuses):
        return "dl_failed"
    if any(s == "downloading" for s in statuses):
        return "downloading"
    return "pending"


def get_pending_screens(screens_file: str) -> List[Dict]:
    """
    获取待下载的 screens

    Args:
        screens_file: screens.json 文件路径

    Returns:
        待下载的 screen 列表
    """
    data = read_screens_json(screens_file)
    if not data:
        return []

    return [s for s in data.get("screens", []) if s.get("dl_status") != "complete"]


# ---------------------------------------------------------------------------
# 命令行入口：程序化更新 tracker Phase 4 表格
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    import json
    import argparse

    sys.path.append(os.path.dirname(os.path.abspath(__file__)))

    parser = argparse.ArgumentParser(
        description="Stitch Phase 4 Tracker 管理工具",
    )
    subparsers = parser.add_subparsers(dest="command")

    # ---- 子命令: update-row — 更新 Phase 4 表中的某一行 (新结构) ----
    p_update = subparsers.add_parser("update-row", help="更新 Phase 4 表格行")
    p_update.add_argument("--tracker", required=True, help="tracker 文件路径")
    p_update.add_argument("--page-id", required=True, help="页面 ID (如 P1)")
    p_update.add_argument("--session-id", help="Session ID")
    p_update.add_argument("--screens", type=int, help="Screen 数量")
    p_update.add_argument("--model", help="模型 (flash/pro)")
    p_update.add_argument("--gen-status", help="生成状态")
    p_update.add_argument("--dl-status", help="下载状态")
    p_update.add_argument("--retry", type=int, help="重试次数")

    # ---- 子命令: show — 显示 Phase 4 状态 ----
    p_show = subparsers.add_parser("show", help="显示 Phase 4 状态摘要")
    p_show.add_argument("--tracker", required=True, help="tracker 文件路径")

    # ---- 子命令: update-frontmatter — 更新 frontmatter 字段 ----
    p_fm = subparsers.add_parser("update-frontmatter", help="更新 tracker frontmatter 字段")
    p_fm.add_argument("--tracker", required=True, help="tracker 文件路径")
    p_fm.add_argument("--set", action="append", metavar="KEY=VALUE",
                       help="设置字段 (可多次使用，如 --set stitch_session_id=123 --set last_updated=...)")

    # ---- 子命令: write-screens — 写入 screens.json ----
    p_ws = subparsers.add_parser("write-screens", help="写入 screens.json 文件")
    p_ws.add_argument("--output-dir", required=True, help="输出目录 (prompt 所在目录)")
    p_ws.add_argument("--session-id", required=True, help="Stitch Session ID")
    p_ws.add_argument("--screens", required=True, help="Screens JSON 数组")

    # ---- 子命令: update-screen-dl — 更新 screens.json 中某个 screen 的下载状态 ----
    p_usd = subparsers.add_parser("update-screen-dl", help="更新 screen 下载状态")
    p_usd.add_argument("--screens-file", required=True, help="screens.json 文件路径")
    p_usd.add_argument("--screen-id", required=True, help="Screen ID")
    p_usd.add_argument("--dl-status", required=True, help="下载状态")
    p_usd.add_argument("--local-screenshot", help="本地截图文件名")
    p_usd.add_argument("--local-code", help="本地代码文件名")

    # ---- 子命令: show-screens — 显示 screens.json 内容 ----
    p_ss = subparsers.add_parser("show-screens", help="显示 screens.json 内容")
    p_ss.add_argument("--screens-file", required=True, help="screens.json 文件路径")

    args = parser.parse_args()

    if args.command == "update-row":
        # 构建 updates 字典（仅包含用户指定的字段，新结构）
        updates = {}
        field_map = {
            "session_id": args.session_id,
            "screens": str(args.screens) if args.screens is not None else None,
            "model": args.model,
            "gen_status": args.gen_status,
            "dl_status": args.dl_status,
            "retry": str(args.retry) if args.retry is not None else None,
        }
        for key, value in field_map.items():
            if value is not None:
                updates[key] = value

        if not updates:
            print(json.dumps({"success": False, "error": "未指定任何要更新的字段"}))
            sys.exit(1)

        with open(args.tracker, 'r', encoding='utf-8') as f:
            content = f.read()

        new_content = update_phase4_row(content, args.page_id, updates)

        if new_content == content:
            print(json.dumps({"success": False, "error": f"未找到页面 {args.page_id} 或内容未变化"}))
            sys.exit(1)

        with open(args.tracker, 'w', encoding='utf-8') as f:
            f.write(new_content)

        print(json.dumps({"success": True, "page_id": args.page_id, "updates": updates}, ensure_ascii=False))

    elif args.command == "show":
        with open(args.tracker, 'r', encoding='utf-8') as f:
            content = f.read()

        pages = parse_phase4_table(content)
        summary = get_phase4_summary(content)
        complete = is_phase4_complete(content)

        result = {
            "pages": pages,
            "summary": summary,
            "all_complete": complete,
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif args.command == "update-frontmatter":
        from tracker import parse_frontmatter, update_frontmatter

        if not args.set:
            print(json.dumps({"success": False, "error": "未指定 --set 参数"}))
            sys.exit(1)

        updates = {}
        for item in args.set:
            if "=" not in item:
                print(json.dumps({"success": False, "error": f"格式错误: {item}，应为 KEY=VALUE"}))
                sys.exit(1)
            key, value = item.split("=", 1)
            updates[key.strip()] = value.strip()

        success = update_frontmatter(args.tracker, updates)
        print(json.dumps({"success": success, "updates": updates}, ensure_ascii=False))

    elif args.command == "write-screens":
        try:
            screens = json.loads(args.screens)
            file_path = write_screens_json(args.output_dir, args.session_id, screens)
            print(json.dumps({
                "success": True,
                "file_path": file_path,
                "screen_count": len(screens)
            }, ensure_ascii=False))
        except Exception as e:
            print(json.dumps({"success": False, "error": str(e)}))
            sys.exit(1)

    elif args.command == "update-screen-dl":
        success = update_screen_dl_status(
            args.screens_file,
            args.screen_id,
            args.dl_status,
            args.local_screenshot,
            args.local_code
        )
        if success:
            overall = get_overall_dl_status(args.screens_file)
            print(json.dumps({
                "success": True,
                "screen_id": args.screen_id,
                "dl_status": args.dl_status,
                "overall_dl_status": overall
            }, ensure_ascii=False))
        else:
            print(json.dumps({"success": False, "error": f"未找到 screen {args.screen_id}"}))
            sys.exit(1)

    elif args.command == "show-screens":
        data = read_screens_json(args.screens_file)
        if data:
            overall = get_overall_dl_status(args.screens_file)
            pending = get_pending_screens(args.screens_file)
            print(json.dumps({
                "data": data,
                "overall_dl_status": overall,
                "pending_count": len(pending)
            }, ensure_ascii=False, indent=2))
        else:
            print(json.dumps({"success": False, "error": "文件不存在或解析失败"}))
            sys.exit(1)

    else:
        parser.print_help()
        sys.exit(1)

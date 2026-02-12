"""
PostToolUse Hook: 自动同步 Tracker 状态

在文件写入/编辑后，自动更新 _tracker.md 的状态
"""
import sys
import json
import os
import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from common import tracker

def main():
    try:
        # 从 stdin 读取数据，如果 stdin 为空则捕获异常
        if sys.stdin.isatty():
            return

        try:
            input_data = json.load(sys.stdin)
        except json.JSONDecodeError:
            return

        file_path = input_data.get('tool_input', {}).get('file_path')

        if not file_path:
            return

        tracker_path = tracker.get_tracker_path()
        if not tracker_path:
            return

        # 路径标准化处理
        norm_path = os.path.normpath(file_path)
        updates = {}
        now = datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

        # 根据文件路径判定状态更新
        if "highlevel.md" in norm_path:
            updates["current_phase"] = "Phase 1"
            updates["last_updated"] = now
            # 注意：phase1_complete 通常由命令确认，这里只做被动更新

        elif "prd.md" in norm_path:
            updates["last_updated"] = now
            # prd.md 可能在 Phase 2 或 5 更新，这里仅更新时间戳

        elif "prompt.md" in norm_path:
            updates["current_phase"] = "Phase 3"
            updates["last_updated"] = now

        elif "screenshot.png" in norm_path or "code.html" in norm_path:
            # Phase 4: Stitch UI 生成的资源下载
            updates["current_phase"] = "Phase 4"
            updates["last_updated"] = now

        elif "_tracker.md" in norm_path:
            # tracker 自身更新，无需操作
            pass

        if updates:
            tracker.update_frontmatter(tracker_path, updates)

    except Exception:
        pass

if __name__ == "__main__":
    main()

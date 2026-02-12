"""
SessionStart Hook: 检查 Stitch UI 生成状态

在会话开始时检查 Phase 4 的进度，提示用户继续未完成的任务
"""
import sys
import json
import os

# 将当前脚本所在目录添加到 sys.path 以便导入 common
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common import tracker, stitch


def main():
    tracker_path = tracker.get_tracker_path()

    if not tracker_path:
        sys.exit(0)

    data = tracker.parse_frontmatter(tracker_path)
    current_phase = data.get('current_phase', '')

    # 仅在 Phase 4 相关状态时检查
    if 'Phase 4' not in current_phase and 'Phase 3 完成' not in current_phase:
        sys.exit(0)

    # 读取 tracker 内容
    try:
        with open(tracker_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception:
        sys.exit(0)

    # 获取 Phase 4 状态摘要
    summary = stitch.get_phase4_summary(content)

    # 如果没有 Phase 4 数据，退出
    if summary["total"] == 0:
        sys.exit(0)

    # 构建状态消息
    messages = []

    if summary["generating"] > 0:
        messages.append(f"{summary['generating']} 个页面正在生成中")

    if summary["gen_failed"] > 0:
        messages.append(f"{summary['gen_failed']} 个页面生成失败")

    if summary["dl_failed"] > 0:
        messages.append(f"{summary['dl_failed']} 个页面下载失败")

    if summary["pending"] > 0:
        messages.append(f"{summary['pending']} 个页面待生成")

    # 计算完成进度
    completed = summary["complete"]
    total = summary["total"]

    if messages:
        status_msg = ", ".join(messages)
        progress_msg = f"进度: {completed}/{total}"

        output = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": (
                    f"🎨 Phase 4 Stitch UI 生成状态:\n"
                    f"  {status_msg}\n"
                    f"  {progress_msg}\n\n"
                    f"使用以下命令继续:\n"
                    f"  /prd-ui-generate --resume    # 继续未完成任务\n"
                    f"  /prd-ui-generate --retry-download  # 重试下载失败的资源"
                )
            }
        }
        print(json.dumps(output, ensure_ascii=False))

    elif completed == total and total > 0:
        # 全部完成
        output = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": (
                    f"✅ Phase 4 Stitch UI 生成已完成 ({completed}/{total})\n"
                    f"运行 /prd-finalize 进入 Phase 5 回填阶段。"
                )
            }
        }
        print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()

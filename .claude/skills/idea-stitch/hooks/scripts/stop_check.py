"""
Stop Hook: 检查任务完成状态

在对话结束前检查 _tracker.md 状态，如果有未完成任务则提示用户。
返回标准 JSON 格式：
- 不阻止停止：输出 {}
- 阻止停止：输出 {"decision": "block", "reason": "..."}
"""
import sys
import json
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from common import tracker


def main():
    try:
        tracker_path = tracker.get_tracker_path()

        if not tracker_path:
            # 没有 tracker 文件，静默通过（不阻止）
            print(json.dumps({}))
            return

        data = tracker.parse_frontmatter(tracker_path)

        project = data.get('project', '')
        status = data.get('status', '')
        current_phase = data.get('current_phase', '')
        current_task = data.get('current_task', '')

        # 仅在 in_progress 状态下提示（但不阻止停止）
        if status == 'in_progress' and project:
            # 输出提示信息到 stderr（供日志查看），但不阻止停止
            msg = (
                f'📋 项目 "{project}" 仍在进行中\n'
                f'- 当前阶段: {current_phase}\n'
                f'- 当前任务: {current_task}\n\n'
                f'💡 提示: 使用对应的 /prd-* 命令继续工作。'
            )
            print(msg, file=sys.stderr)

        # 不阻止停止
        print(json.dumps({}))

    except Exception as e:
        # 出错时也不阻止用户停止
        print(f"检查状态时出错: {str(e)}", file=sys.stderr)
        print(json.dumps({}))


if __name__ == "__main__":
    main()

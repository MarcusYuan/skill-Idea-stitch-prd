import sys
import json
import os

# 将当前脚本所在目录添加到 sys.path 以便导入 common
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from common import tracker

def main():
    tracker_path = tracker.get_tracker_path()

    if not tracker_path:
        sys.exit(0)

    data = tracker.parse_frontmatter(tracker_path)

    project = data.get('project')
    phase = data.get('current_phase')
    task = data.get('current_task')
    status = data.get('status')

    # 仅在非完成状态下提示
    if status != 'completed' and project:
        message = (
            f'Detected active IdeaStitch project: "{project}"\n'
            f'- Phase: {phase}\n'
            f'- Current Task: {task}\n\n'
            f'Context restored from {os.path.basename(tracker_path)}. '
            f'Continue with the appropriate /prd-* command.'
        )

        output = {
            "hookSpecificOutput": {
                "hookEventName": "SessionStart",
                "additionalContext": message
            }
        }

        print(json.dumps(output))

if __name__ == "__main__":
    main()

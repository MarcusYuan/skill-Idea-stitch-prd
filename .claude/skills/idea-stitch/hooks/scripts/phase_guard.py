import sys
import json
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from common import tracker


def validate_tracker_content(content: str) -> tuple:
    """验证 _tracker.md 内容格式

    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    stripped = content.strip()

    # 检查 1: 必须以 YAML frontmatter 开头
    if not stripped.startswith('---'):
        return False, "文件必须以 '---' 开头 (YAML frontmatter)"

    # 检查 2: 必须有结束标记
    parts = stripped.split('---', 2)
    if len(parts) < 3:
        return False, "缺少 YAML frontmatter 结束标记 '---'"

    # 检查 3: 必须包含关键字段
    yaml_block = parts[1]
    required_fields = ['project:', 'current_phase:', 'status:']
    for field in required_fields:
        if field not in yaml_block:
            return False, f"YAML frontmatter 缺少必要字段: {field}"

    return True, ""


def main():
    # 默认允许输出
    default_output = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow"}}

    try:
        # 检查 stdin 是否有数据
        if sys.stdin.isatty():
            print(json.dumps(default_output))
            return

        try:
            input_data = json.load(sys.stdin)
        except json.JSONDecodeError:
            print(json.dumps(default_output))
            return

        file_path = input_data.get('tool_input', {}).get('file_path', '')
        content = input_data.get('tool_input', {}).get('content', '')

        if not file_path:
            print(json.dumps(default_output))
            return

        # 路径标准化处理
        norm_path = os.path.normpath(file_path)

        # ============================================================
        # 层级 2 防护: 验证 _tracker.md 内容格式
        # ============================================================
        if '_tracker.md' in norm_path and content:
            valid, error = validate_tracker_content(content)
            if not valid:
                block_output = {
                    "hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "block"},
                    "reason": f"""
格式错误: {error}

请使用正确的 YAML frontmatter 格式:
---
project: "项目名称"
current_phase: Phase 1
status: pending
---

提示: 请先读取 assets/_tracker-template.md 模板，复制其结构后仅替换占位符值。
"""
                }
                print(json.dumps(block_output))
                return

        tracker_path = tracker.get_tracker_path()
        if not tracker_path:
            # 如果没有 tracker，可能是初始化阶段，允许操作
            print(json.dumps(default_output))
            return

        data = tracker.parse_frontmatter(tracker_path)
        current_phase = data.get('current_phase', '')

        message = None

        # 路径标准化处理（处理 Windows 反斜杠）
        norm_path = os.path.normpath(file_path)

        # 验证逻辑
        if "highlevel.md" in norm_path:
            if not current_phase.startswith("Phase 1"):
                # 这是一个警告场景：在非 P1 阶段修改 High-level 文档
                message = f"Warning: Editing High-Level requirements while in {current_phase}. Ensure you update the tracker."

        elif "prd.md" in norm_path:
            if current_phase == "Phase 1":
                message = "Warning: Creating PRD before Phase 1 completion."

        elif os.path.join("", "prompt.md") in norm_path: # 简单匹配文件名
            if not current_phase.startswith("Phase 3"):
                message = f"Warning: Generating UI prompts while in {current_phase}."

        if message:
            # 允许操作但附带警告消息
            output = {
                "hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow"},
                "systemMessage": message
            }
            print(json.dumps(output))
        else:
            print(json.dumps(default_output))

    except Exception:
        # 发生错误时安全退出（允许操作）
        print(json.dumps(default_output))

if __name__ == "__main__":
    main()

import os
import re

# 定义 Tracker 文件可能存在的相对路径
TRACKER_LOCATIONS = ["docs/_tracker.md", "_tracker.md"]

def get_tracker_path():
    """查找 tracker 文件的绝对路径"""
    # 获取当前工作目录 (CWD) - 也就是用户打开项目的根目录
    cwd = os.getcwd()

    for loc in TRACKER_LOCATIONS:
        # 使用 os.path.join 处理 Windows/Unix 路径分隔符差异
        path = os.path.join(cwd, loc)
        if os.path.exists(path):
            return path
    return None

def parse_frontmatter(file_path):
    """
    解析 Markdown 文件的 YAML Frontmatter
    返回一个字典，例如: {'current_phase': 'Phase 1', 'status': 'active'}
    """
    if not file_path or not os.path.exists(file_path):
        return {}

    data = {}
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 使用非贪婪匹配获取第一个 YAML 块
        match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
        if match:
            yaml_block = match.group(1)
            # 逐行解析 key: value
            for line in yaml_block.split('\n'):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                # 分割 key: value
                parts = line.split(':', 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    # 去除值周围的引号和空格
                    value = parts[1].strip().strip('"\'')
                    data[key] = value
    except Exception:
        pass # 解析失败时返回空字典

    return data

def update_frontmatter(file_path, updates):
    """
    更新 Frontmatter 中的指定字段
    updates: 字典 {key: value}
    """
    if not file_path or not os.path.exists(file_path):
        return False

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 定位 YAML 块
        match = re.search(r'^---\n(.*?)\n---', content, re.DOTALL)
        if not match:
            return False

        yaml_block_content = match.group(1)
        new_yaml_lines = []

        # 将现有的 YAML 转为行列表处理
        lines = yaml_block_content.split('\n')
        processed_keys = set()

        for line in lines:
            line_stripped = line.strip()
            if not line_stripped or line_stripped.startswith('#'):
                new_yaml_lines.append(line)
                continue

            parts = line_stripped.split(':', 1)
            if len(parts) == 2:
                key = parts[0].strip()
                if key in updates:
                    # 更新值，确保包含引号以防止格式问题
                    new_yaml_lines.append(f'{key}: "{updates[key]}"')
                    processed_keys.add(key)
                else:
                    new_yaml_lines.append(line)
            else:
                new_yaml_lines.append(line)

        new_yaml_block = '\n'.join(new_yaml_lines)
        # 替换原文内容
        new_content = content.replace(match.group(1), new_yaml_block)

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)

        return True
    except Exception:
        return False

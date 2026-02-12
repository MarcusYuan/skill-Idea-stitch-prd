# 阶段四: Stitch UI 自动生成

## 触发命令

`/prd-ui-generate`

## 功能

自动调用 Stitch MCP 生成 UI 设计，并下载资源到本地。**支持多 Screen 生成**。

## 参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `--page <name>` | 指定单页面生成 | `--page 01-login` |
| `--model <type>` | 模型选择：flash(默认)/pro | `--model pro` |
| `--device <type>` | 设备类型覆盖 | `--device desktop` |
| `--regenerate` | 强制重新生成 | `--regenerate` |
| `--retry-download` | 仅重试下载失败的 | `--retry-download` |
| `--resume` | 恢复中断的任务 | `--resume` |

## 输入文件

- `docs/{feature}-ui/**/prompt.md` - Phase 3 生成的提示词（支持嵌套子目录）
- `docs/{feature}-highlevel.md` - 读取设备类型
- `docs/_tracker.md` - 状态追踪

## 输出文件

```
docs/{feature}-ui/
├── 01-login/
│   ├── prompt.md         # 已有
│   ├── screens.json      # 新增：Screen 信息元数据
│   ├── screenshot.png    # 新增：默认截图 (单屏时)
│   ├── code.html         # 新增：默认代码 (单屏时)
│   ├── screen_1_title.png  # 多屏时：Screen 1 截图
│   ├── screen_1_title.html # 多屏时：Screen 1 代码
│   └── ...
└── ...
```

---

## 工作流程

### Step 0: 读取上下文

1. 读取 `docs/_tracker.md`
2. 检查 Phase 3 是否完成
3. 从 Phase 3 表同步页面列表到 Phase 4 表
4. 从 `highlevel.md` 读取设备类型（Mobile/Desktop）

### Step 1.5: 修复中断的过渡状态（必须在处理前执行）

> **`generating` 和 `downloading` 是过渡态，不应长期存在。**

对 Phase 4 表中每一行检查：

**修复 `generating` 状态：**
```
如果 gen_status == "generating":
  如果 screens > 0 且 screens.json 存在:
    → 说明生成已完成但状态未更新
    → gen_status = "generated", dl_status = "pending"
  否则:
    如果 retry >= 3: → gen_status = "gen_failed"
    否则: → gen_status = "pending"（允许重新生成）
```

**修复 `downloading` 状态：**
```
如果 dl_status == "downloading":
  检查 screens.json 中的 overall_dl_status
  如果为 "complete":
    → dl_status = "complete"
  否则:
    → dl_status = "pending"（允许重新下载）
```

使用 `stitch.py update-row` 修复状态。

---

### Step 1: 创建/获取 Stitch 项目

检查 tracker 中是否已有 `stitch_project_id`。如有直接复用，无则新建。

> **强制规则**: tracker 中必须存储**纯数字 ID**（不带 "projects/" 前缀）。

### Step 2: 确定处理范围

| 模式 | 处理范围 |
|------|----------|
| 默认 | 所有 `pending` 状态的页面 |
| `--page` | 仅指定页面 |
| `--resume` | 所有非 `complete` 状态的页面 |
| `--retry-download` | 仅 `dl_failed` 状态的页面 |
| `--regenerate` | 强制重新生成指定页面 |

#### `--regenerate` 模式的特殊处理

必须先重置目标页面的状态：

```bash
# 重置页面状态
python3 .claude/skills/idea-stitch/hooks/scripts/common/stitch.py update-row \
  --tracker docs/_tracker.md \
  --page-id P1 \
  --session-id "-" \
  --screens 0 \
  --gen-status pending \
  --dl-status "-" \
  --retry 0
```

---

### Step 3: 逐页生成

对每个待处理页面执行：

```
┌─────────────────────────────────────────────────────────────┐
│ 3.1 读取 prompt.md 并验证内容                                │
│     ⚠️ 必须移除 emoji 字符，否则 Stitch API 会报错 400           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ 3.2 更新 tracker: gen_status = generating                   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ 3.3 调用 Stitch MCP 生成 (generate_screen_from_text)        │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ 3.4 解析返回结果 (支持多 Screen)                             │
│     提取 session_id 和 screens 列表                           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ 3.5 写入 screens.json 并更新 tracker                         │
│                                                             │
│     写入 JSON:                                              │
│     python3 stitch.py write-screens \                       │
│       --output-dir ... --session-id ... --screens '[...]'   │
│                                                             │
│     更新 Tracker:                                           │
│     python3 stitch.py update-row \                          │
│       --page-id ... --session-id ... --screens N \          │
│       --gen-status generated --dl-status pending            │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ 3.6 下载资源 (使用 downloader.py from-screens CLI)           │
│                                                             │
│     python3 downloader.py from-screens \                    │
│       --screens-file docs/.../screens.json \                │
│       --output-dir docs/...                                 │
│                                                             │
│     此命令会自动：                                           │
│     1. 读取 screens.json                                    │
│     2. 逐个下载 screen 的截图和代码                           │
│     3. 自动处理重试和多策略回退                               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ 3.7 更新 screens.json 状态                                   │
│                                                             │
│     对每个 screen 的下载结果：                                │
│     python3 stitch.py update-screen-dl \                    │
│       --screens-file ... --screen-id ... \                  │
│       --dl-status complete/dl_failed                        │
│                                                             │
│     (update-screen-dl 会自动计算并返回整体 status)            │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│ 3.8 更新 tracker 最终状态                                    │
│                                                             │
│     python3 stitch.py update-row \                          │
│       --page-id ... --dl-status complete (或 dl_failed)      │
└─────────────────────────────────────────────────────────────┘
```

### Step 4: 处理失败

#### 4.0 Prompt 内容错误 (不可重试)
特征：`Invalid request body` / `MessageContent`
操作：**立即停止**，回退 Phase 3 修复 prompt（通常是 emoji 问题）。

#### 4.1 生成失败 (可重试)
操作：`gen_status: gen_failed`, `retry: +1`。retry < 3 时自动重试。

#### 4.2 下载失败
操作：由 `downloader.py` 内部处理重试。最终失败时更新 `screens.json` 为 `dl_failed`。

---

## Tracker Phase 4 表结构

```markdown
| 页面ID | 页面名称 | Session ID | Screens | 模型 | 生成状态 | 下载状态 | 重试 |
|--------|----------|------------|---------|------|----------|----------|------|
| P1 | 01-login | 123456789 | 1 | flash | generated | complete | 0 |
```

**更新命令示例**：

```bash
python3 .claude/skills/idea-stitch/hooks/scripts/common/stitch.py update-row \
  --tracker docs/_tracker.md \
  --page-id P1 \
  --session-id "123456789" \
  --screens 2 \
  --gen-status generated \
  --dl-status pending
```

---

## Agent 执行约束

1.  **下载必须使用 `downloader.py from-screens`**：禁止手动 curl 或 requests，以确保并发控制和错误处理一致性。
2.  **更新表格必须使用 `stitch.py update-row`**：禁止使用 StrReplace 手动修改 Markdown 表格。
3.  **Prompt 必须过滤 emoji**：防止 400 错误。
4.  **文件名由 `write_screens_json` 统一管理**：
    *   单屏：`screenshot.png`, `code.html`
    *   多屏：`screen_{index}_{slug}.png`, `screen_{index}_{slug}.html`

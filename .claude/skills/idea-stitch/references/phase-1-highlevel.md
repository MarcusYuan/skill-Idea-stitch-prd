# 阶段一: High-Level 需求收集

## 触发命令

- 创建模式: `/prd-highlevel`
- 更新模式: `/prd-highlevel --update`

## 运行模式

### 1. 创建模式 (Default)
用于从零开始收集需求，生成初始的高层需求文档和追踪表。

### 2. 更新模式 (Update)
用于在 Phase 2 细化过程中发现需要修改高层需求时调用。
- 读取现有 `docs/{feature}-highlevel.md`
- 读取 `docs/_tracker.md`
- 交互式修改需求
- 更新文档和追踪表

## 输出文件

- `docs/{feature}-highlevel.md`
- `docs/_tracker.md` (过程追踪文件)
- `design-system/MASTER.md`（通过 ui-ux-pro-max 生成）

---

## 工作流程 (创建模式)

### Step 0: 初始化追踪表

**⚠️ 强制性指令 - 必须严格遵循**

1. **读取模板**: 使用 Read 工具读取 `assets/_tracker-template.md` 的完整内容
2. **字面复制**: 将模板内容作为新文件的基础，**不要重新创建结构**
3. **仅替换占位符**: 只修改以下字段值，保持其他所有内容不变：
   - `project: ""` → `project: "实际项目名"`
   - `last_updated: ""` → `last_updated: "当前时间戳"`
   - `{feature}` → 实际功能名

**Few-Shot 示例**:

<example>
输入 (模板片段):
```yaml
---
project: ""
current_phase: Phase 1
status: pending
---
```

正确输出:
```yaml
---
project: "健身打卡 App"
current_phase: Phase 1
status: pending
---
```
</example>

**❌ 禁止行为 (负面示例)**:
```markdown
# 这是错误格式！不要这样做！
# IdeaStitch Tracker
**Project**: 健身打卡 App
**Status**: Phase 1
```
↑ 这种纯 Markdown 格式会导致 Hooks 解析失败！

**✅ 正确行为**:
- 文件必须以 `---` 开头（YAML frontmatter 起始标记）
- 必须包含完整的 YAML frontmatter 块
- frontmatter 块必须以 `---` 结束
- 必须包含关键字段: `project:`, `current_phase:`, `status:`

**完整模板结构参考**:
```markdown
---
# 机器可读断点信息 (Hooks 自动维护)
project: "项目名称"
current_phase: Phase 1
current_task: 需求收集
status: in_progress
last_updated: "2026-02-07T10:00:00Z"
phase1_complete: false
phase2_complete: false
phase3_complete: false
phase4_complete: false
phase5_complete: false
current_feature_id: ""
current_page_index: 0
total_pages: 0
stitch_project_id: ""
stitch_session_id: ""
phase4_default_model: "flash"
phase4_device_type: "MOBILE"
---

# 需求追踪: {feature}
... (后续 Markdown 内容)
```

### Step 1: 问候与初始理解

```
"你好！我是 Marcus，你的产品经理。我会帮你把想法转化为清晰的产品需求。

首先，请告诉我你想做什么？"
```

收集用户的初始想法，提取：
- 产品类型（App/Web/Both）
- 目标用户群体
- 核心问题/需求

### Step 2: 平台与设备确认

使用 `AskUserQuestion` 确认：

| 选项 | 方案 | 说明 |
|------|------|------|
| A | **Mobile App** | iOS/Android 原生或跨平台 |
| B | **Web 应用** | 响应式网站或 Web App |
| C | **Mobile + Web** | 全平台覆盖 |

### Step 3: 核心功能识别

引导用户描述核心功能，提问：
- "这个产品最核心的 3 个功能是什么？"
- "用户完成主要任务需要经过哪些步骤？"
- "有没有参考的竞品或类似产品？"

**更新 Tracker**:
- 将识别出的核心功能填入 `_tracker.md` 的 "Phase 1: High-Level 需求" 表
- 状态标记为 `[/] 定义中`

### Step 4: 目标用户与成功指标

收集：
- 主要用户画像（角色、年龄、技术水平）
- 成功指标（DAU、转化率、留存率等）
- 商业目标

### Step 5: UI/UX 风格确定

**调用 `/ui-ux-pro-max`** 生成设计系统：

```bash
python3 skills/ui-ux-pro-max/scripts/search.py "<产品类型> <行业> <风格关键词>" --design-system --persist -p "<项目名>"
```

如果用户没有明确风格偏好，使用 `AskUserQuestion`：

| 选项 | 方案 | 说明 |
|------|------|------|
| A | **简约现代** | 干净、留白多、专注内容 |
| B | **活力多彩** | 鲜艳配色、适合年轻用户 |
| C | **专业商务** | 稳重、信任感、适合 B2B |
| D | **温暖亲和** | 圆角、柔和色彩、适合生活类 |

### Step 6: 核心页面识别

基于功能列表，识别需要哪些页面（粗粒度）：

示例：
```
核心页面清单：
1. 登录/注册
2. 首页/Dashboard
3. 功能 A 主页面
4. 功能 B 主页面
5. 个人中心/设置
```

### Step 7: 生成 High-Level 文档

1. 生成 `docs/{feature}-highlevel.md`，内容结构见下方模板。
2. 更新 `docs/_tracker.md`：
   - 将 Phase 1 表中所有功能状态标记为 `[x] 已完成`
   - 将 Tracker 头部状态更新为 `Phase 1 完成`

---

## 工作流程 (更新模式)

### Step 1: 读取上下文
读取 `docs/{feature}-highlevel.md` 和 `docs/_tracker.md`。

### Step 2: 确认变更
询问用户需要修改的内容（新增功能/修改描述/删除功能）。

### Step 3: 执行更新
1. 更新 `highlevel.md` 内容
2. 更新 `_tracker.md`：
   - 更新 "Phase 1: High-Level 需求" 表（添加/修改/删除行）
   - 在 "变更日志" 中添加记录：`{时间} | P1 | {类型} | {内容} | 用户调整`
   - **不要**修改 Phase 2 表的状态（由 Phase 2 处理同步）

---

## highlevel.md 模板

```markdown
# High-Level 需求: {Feature Name}

**创建日期**: {YYYY-MM-DD}
**产品经理**: Marcus
**状态**: 待细化

---

## Executive Summary

{2-3 句话描述这个产品/功能是什么，解决什么问题}

---

## 目标用户

### 主要用户
- **角色**: {用户类型}
- **特征**: {年龄、职业、技术水平}
- **核心需求**: {他们想要解决的问题}

### 次要用户（如有）
- ...

---

## 核心功能

| 优先级 | 功能 | 描述 |
|--------|------|------|
| P0 | {功能1} | {简要描述} |
| P0 | {功能2} | {简要描述} |
| P1 | {功能3} | {简要描述} |

---

## 成功指标

| 指标 | 目标值 | 衡量方式 |
|------|--------|----------|
| {指标1} | {目标} | {如何衡量} |
| {指标2} | {目标} | {如何衡量} |

---

## 平台与设备

- **平台**: {Mobile / Web / Both}
- **设备**: {iOS, Android, Desktop, Tablet}
- **最低支持**: {如 iOS 14+, Android 10+}

---

## 核心页面清单

| 序号 | 页面 | 用途 |
|------|------|------|
| 1 | {页面名} | {简要用途} |
| 2 | {页面名} | {简要用途} |
| ... | ... | ... |

---

## UI/UX 风格

**设计系统**: [design-system/MASTER.md](../design-system/MASTER.md)

### 风格概要
- **设计风格**: {如 Soft Minimalism}
- **主色调**: {#HEXCODE}
- **字体**: {如 Inter}
- **情感调性**: {如 专业、信任、现代}

---

## 竞品参考

| 竞品 | 参考点 |
|------|--------|
| {竞品1} | {我们可以借鉴的地方} |
| {竞品2} | {我们可以借鉴的地方} |

---

## 下一步

完成 High-Level 需求后，运行 `/prd-detailed` 进行详细功能设计。
```

---

## 质量检查

完成前确认：
- [ ] 平台/设备已确认
- [ ] 核心功能列表完整（至少 3 个）
- [ ] 目标用户已定义
- [ ] 成功指标已设定
- [ ] UI/UX 风格已确定（design-system/MASTER.md 已生成）
- [ ] 核心页面已识别
- [ ] **_tracker.md 已创建并同步**

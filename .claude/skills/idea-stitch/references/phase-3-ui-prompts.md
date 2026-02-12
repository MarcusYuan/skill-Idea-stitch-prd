# 阶段三: Stitch UI Prompts 生成

## 触发命令

`/prd-ui-prompts`

## 输入文件

- `docs/{feature}-prd.md`
- `design-system/MASTER.md`

## 输出文件

```
docs/{feature}-ui/
├── README.md                   # User Flow 概览 + 页面导航
├── 01-{page}/                  # 多状态页面（拆分为子页面）
│   ├── 01-{state}/
│   │   └── prompt.md           # 子页面 1 的 Stitch Prompt
│   └── 02-{state}/
│       └── prompt.md           # 子页面 2 的 Stitch Prompt
├── 02-{page}/                  # 单状态页面（无子目录）
│   └── prompt.md
└── ...
```

> 单状态页面保持 `{page}/prompt.md` 结构；多状态页面拆分为 `{page}/{sub-seq}-{state}/prompt.md`。

---

## 工作流程

### Step 0: 初始化追踪
1. 读取 `docs/_tracker.md`
2. 检查元信息：当前阶段应为 "Phase 2 完成" 或 "Phase 3"
3. 从 PRD 提取所有页面，同步到 Tracker 的 "Phase 3: UI Prompts 生成" 表（状态为 `[ ]`）
4. 更新 Tracker "当前任务"：
   ```markdown
   ## 当前任务
   - 阶段: Phase 3
   - 任务: 生成 UI Prompts
   - 进度:
     - [ ] 生成 User Flow README
     - [ ] 生成各页面 prompt.md ({0}/{N})
   ```

### Step 1: 读取上游文档

读取 PRD 和设计系统，提取：
- 所有页面列表
- 每个页面的元素、交互、状态
- 设计风格、配色、字体

**反向修正机制**:
如果在提取过程中发现 PRD 缺少关键信息（如缺少某个页面的描述或元素定义不清晰）：
1. 暂停当前任务
2. 调用 `/prd-detailed --update`
3. 修正 PRD 后，重新运行 `/prd-ui-prompts`

```
"我已读取 PRD 和设计系统，现在为每个页面生成 Stitch UI Prompt。

共 {N} 个页面需要生成。"
```

### Step 2: 生成 User Flow README

创建 `docs/{feature}-ui/README.md`，并在 Tracker "当前任务" 中标记第一项为 `[x]`。

```markdown
# {Feature Name} - UI 设计

## User Flow

{使用 Mermaid 或文字描述页面跳转关系}

```mermaid
graph TD
    A[登录页] --> B[首页]
    A --> C[注册页]
    A --> D[忘记密码]
    C --> B
    D --> E[重置密码]
    E --> A
```

## 页面清单

| 序号 | 页面 | Prompt 文件 | 状态 |
|------|------|-------------|------|
| 01 | 登录页 | [prompt.md](./01-login/prompt.md) | 待生成 |
| 02 | 注册页 | [prompt.md](./02-signup/prompt.md) | 待生成 |
| ... | ... | ... | ... |

## 设计系统

参考: [design-system/MASTER.md](../../design-system/MASTER.md)

## 使用说明

1. 打开页面对应的 `prompt.md`
2. 复制 "Stitch Prompt" 部分内容
3. 粘贴到 [stitch.withgoogle.com](https://stitch.withgoogle.com)
4. 生成并调整满意后下载
5. 所有页面完成后运行 `/prd-finalize`
```

### Step 3: 为每个页面生成 prompt.md

#### 3.1 多状态页面拆分判断

对每个 PRD 页面，检查其"页面状态"列表：

**需要拆分为子页面的情况**（创建子目录）：
- 页面有 2+ 个视觉差异显著的状态（如空状态 vs 有数据 vs 全屏覆盖层）
- 每个状态需要独立的 Stitch Prompt 才能准确描述
- 不同状态的布局、元素组成有本质差异

**不需要拆分的情况**（保持单 prompt.md）：
- 页面只有 1 个主要状态
- 状态差异很小（如 hover/focus/active 效果），一个 prompt 可以描述
- 多个状态只是数据量不同（如列表 0 条 vs 10 条），可在同一个 prompt 中用文字说明

#### 3.2 拆分方式

**单状态页面**（不拆分）：
```
目录: docs/{feature}-ui/{seq}-{page}/prompt.md
Tracker: P{N} | {seq}-{page} | [x]
```

**多状态页面**（拆分为子页面）：
```
目录:
  docs/{feature}-ui/{seq}-{page}/{sub-seq}-{state}/prompt.md
  docs/{feature}-ui/{seq}-{page}/{sub-seq}-{state}/prompt.md

Tracker:
  P{N}-1 | {seq}-{page}/{sub-seq}-{state1} | [x]
  P{N}-2 | {seq}-{page}/{sub-seq}-{state2} | [x]
```

**示例**：闹钟主页有"默认态"和"触发态"两个独立状态：
```
目录:
  docs/alarm-clock-ui/01-alarm-home/01-default/prompt.md
  docs/alarm-clock-ui/01-alarm-home/02-triggered/prompt.md

Tracker Phase 3 表:
  | P1-1 | 01-alarm-home/01-default   | [x] | 默认态 |
  | P1-2 | 01-alarm-home/02-triggered | [x] | 触发态 |
```

每个子页面的 prompt.md 只包含**一个** `## Stitch Prompt`，描述该状态的独立设计。

#### 3.3 生成 prompt.md

使用模板为每个页面（或子页面）生成 prompt.md。

**追踪规则**:
每生成一个 prompt.md：
1. 更新 `docs/_tracker.md` "Phase 3" 表中对应页面的状态为 `[x]`
2. 更新 "当前任务" 中的进度描述（如 `{M}/{N}`）

---

### Step 4: 完成阶段

当所有页面生成完毕：
1. 更新 Tracker 元信息：
   - 当前阶段: `Phase 3 完成`
2. 清空 Tracker "当前任务"
3. 提示用户操作：

```
Phase 3 完成！已生成所有 Stitch Prompts。

下一步：
1. 请前往 https://stitch.withgoogle.com
2. 使用生成的 prompt 创建 UI
3. 将结果下载到本地目录（如 ./stitch-output）
4. 运行 `/prd-finalize --ui-path <path>` 进行回填
```

## prompt.md 模板

> **严格规则**：
> 1. prompt.md **只能包含以下章节**，禁止添加任何其他章节。
>    禁止出现：生成提示、生成参数、迭代优化建议、预期输出、质量检查清单等元信息。
>    这些内容属于工作流文档（phase-3/phase-4 references），不属于 prompt.md。
> 2. 每个 prompt.md 只能包含**一个** `## Stitch Prompt` 章节。
>    如果页面有多个需要独立设计的状态，必须拆分为子页面（参见 Step 3.1-3.2）。

```markdown
# {页面名称}

## 整体风格

从 design-system/MASTER.md 提取:

- **设计风格**: {如 Soft Minimalism}
- **主色**: {#HEXCODE} {颜色名}
- **辅助色**: {#HEXCODE}
- **背景色**: {#HEXCODE}
- **字体**: {如 Inter}
- **圆角**: {如 12px}
- **阴影**: {如 Subtle drop shadow}

---

## 功能描述

{从 PRD 提取该页面的功能描述}

### 页面元素

{从 PRD 提取元素列表，按视觉顺序排列}

- {元素1}: {简要说明}
- {元素2}: {简要说明}
- ...

### 交互说明

{从 PRD 提取关键交互，简化描述}

- {交互1}
- {交互2}
- ...

### 页面状态

需要设计的状态:
- [ ] 默认态
- [ ] 错误态（如适用）
- [ ] 加载态（如适用）
- [ ] 空状态（如适用）

---

## Stitch Prompt

> 以下内容可直接复制到 [stitch.withgoogle.com](https://stitch.withgoogle.com)
> ⚠️ **Stitch Prompt 中严禁包含 emoji 字符**（⏰🔔✅❌🎵📱等会导致 API 400 错误）
> 用英文文字描述替代：如 "alarm bell icon" 而非 "⏰"

{平台} {页面类型} for {应用类型/场景}.

Style: {风格描述}, {圆角}, {阴影}.
Colors: Primary {#HEX} {颜色名}, Background {#HEX}, Text {#HEX}.
Typography: {字体} font family.

Layout (top to bottom, {对齐方式}):
1. {元素1描述}
2. {元素2描述}
3. {元素3描述}
...

{额外的组件细节或特殊要求}
```

### prompt.md 允许的章节（白名单）

| 章节 | 必须/可选 | 说明 |
|------|-----------|------|
| `# {页面名称}` | 必须 | 页面标题 |
| `## 整体风格` | 必须 | 从 MASTER.md 提取的设计规范 |
| `## 功能描述` | 必须 | 页面功能 + 元素 + 交互 + 状态 |
| `## Stitch Prompt` | 必须 | 给 Stitch 用的英文 prompt（每个文件**仅一个**） |

### prompt.md 禁止的内容（黑名单）

| 禁止内容 | 原因 |
|----------|------|
| `## 生成提示` / `### Stitch 生成参数` | 属于 Phase 4 工作流，不属于页面设计 |
| `### 迭代优化建议` | 属于工作流指南，已在 stitch-prompt-template.md 中 |
| `### 预期输出` | 属于验收标准，应在 Phase 4/5 |
| `## 质量检查清单` | 已在本文件（phase-3-ui-prompts.md）的"质量检查"中 |
| 任何 emoji 字符 | Stitch Prompt 部分会导致 API 400 错误 |
| `✅` `❌` `🔄` 等状态 emoji | 用文字 "完成"/"失败" 替代 |

---

## Stitch Prompt 编写规范

### 结构要素

| 要素 | 说明 | 示例 |
|------|------|------|
| **平台** | Mobile/Web/Tablet | Mobile app |
| **页面类型** | 页面功能 | login screen, dashboard, settings page |
| **应用场景** | 产品类型 | wellness app, e-commerce platform |
| **风格** | 视觉风格关键词 | soft minimalist, modern, glassmorphism |
| **颜色** | 主色 + 背景 + 文字 | Primary #7C3AED purple |
| **字体** | 字体族 | Inter, SF Pro, Roboto |
| **布局** | 从上到下的元素顺序 | center aligned, single column |
| **组件** | 具体 UI 组件描述 | input with icon, primary button |

### 最佳实践

1. **使用英文**: Stitch 对英文 prompt 效果更好
2. **具体描述**: "rounded corners (12px radius)" 优于 "rounded"
3. **明确颜色**: 使用 HEX 值 + 颜色名称
4. **顺序清晰**: Layout 部分按视觉顺序从上到下
5. **控制长度**: 保持在 100-200 词，过长会降低效果
6. **禁止 Emoji**: Stitch Prompt 部分**严禁包含任何 emoji 字符**（如 ⏰🔔✅❌🎵📱等）。Stitch API 的序列化机制无法处理 emoji，会导致 `400 Invalid request body: MessageContent` 错误。用英文文字描述替代：`"alarm icon"` 而非 `"⏰"`，`"bell icon"` 而非 `"🔔"`

### 示例 Prompt

**登录页**:
```
Mobile app login screen for a wellness app.

Style: Soft minimalist, rounded corners (12px radius), subtle shadows.
Colors: Primary #7C3AED purple, Background #FAFAFA off-white, Text #1F2937 dark gray.
Typography: Inter font family.

Layout (top to bottom, center aligned):
1. App logo placeholder (64x64)
2. "Welcome Back" heading, large bold text
3. Email input field with mail icon, placeholder "Enter your email"
4. Password input field with lock icon and show/hide toggle
5. "Sign In" primary button, full width, purple background, white text
6. "Forgot Password?" text link, muted color
7. Divider line with "or" text in center
8. "Continue with Google" button with Google icon, outlined style
9. "Don't have an account? Sign Up" text at bottom

All inputs have light gray borders that turn purple on focus.
```

**Dashboard**:
```
Mobile app dashboard for a fitness tracking app.

Style: Clean modern with card-based layout, subtle shadows, rounded corners (16px).
Colors: Primary #10B981 green, Secondary #3B82F6 blue, Background #F9FAFB, Cards #FFFFFF.
Typography: Inter font, semi-bold for headings.

Layout (top to bottom):
1. Header: User avatar (left), "Good morning, {Name}" greeting, notification bell (right)
2. Today's summary card: Steps count with circular progress, calories burned, active minutes
3. Weekly activity chart: Bar chart showing 7 days
4. Quick actions row: 4 icon buttons (Start Workout, Log Meal, Add Water, Sleep)
5. Recent workouts section: Horizontal scrollable cards with workout type, duration, date

Bottom navigation bar with 5 icons: Home (active), Workouts, Nutrition, Progress, Profile.
```

---

## 质量检查

完成前确认：
- [ ] README.md 包含完整 User Flow
- [ ] 每个页面（或子页面）都有 prompt.md
- [ ] 每个 prompt.md 只包含一个 `## Stitch Prompt`
- [ ] 多状态页面已拆分为子页面（子目录 + P{N}-{M} 格式 ID）
- [ ] Prompt 使用英文
- [ ] 颜色使用 HEX 值
- [ ] 布局描述从上到下有序
- [ ] 风格与 design-system/MASTER.md 一致
- [ ] **Stitch Prompt 部分不包含任何 emoji 字符**（⏰🔔✅❌🎵📱等会导致 Stitch API 400 错误）

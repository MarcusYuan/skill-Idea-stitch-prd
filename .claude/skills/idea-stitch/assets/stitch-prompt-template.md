# Stitch Prompt 模板

## 变量映射表

> Phase 3 生成 prompt.md 时，从以下文件提取对应变量：

| 模板变量 | 来源文件 | 字段 |
|----------|----------|------|
| `{风格}` | MASTER.md | Design Style |
| `{主色}` `{辅助色}` | MASTER.md | Colors |
| `{背景色}` `{文字色}` | MASTER.md | Colors |
| `{字体}` | MASTER.md | Typography |
| `{圆角}` | MASTER.md | Border Radius |
| `{阴影}` | MASTER.md | Shadows |
| `{应用类型}` | highlevel.md | Product Type |
| `{页面元素}` | prd.md | 页面元素表 |
| `{交互说明}` | prd.md | 交互行为表 |

---

## Prompt 最佳实践

> 来源：Google 官方论坛 + 社区经验总结

### 核心原则

| 原则 | 说明 |
|------|------|
| **长度** | 80-150 词最佳，超过 200 词效果下降 |
| **语言** | 使用英文，Stitch 对英文理解更准确 |
| **结构** | Goal → Mood → Device → Style → Layout |
| **具体性** | "12px rounded corners" 优于 "rounded" |
| **颜色** | 必须使用 HEX + 颜色名 (e.g., `#7C3AED purple`) |
| **禁止 Emoji** | Prompt 中严禁包含 emoji 字符（⏰🔔✅❌🎵等），用英文描述替代（如 `"alarm icon"`） |

### Foundation Prompt 结构

```
Goal: 你在设计什么，给谁用
Mood/Vibe: 品牌感觉 (minimal, bold, warm, playful, professional)
Device: 平台 (Mobile app, Web dashboard, Tablet)
```

### 使用 UI 专业术语

Stitch 对以下术语理解更准确，优先使用：

| 类别 | 推荐术语 |
|------|----------|
| 布局 | `navbar`, `sidebar`, `header`, `footer`, `bottom sheet` |
| 容器 | `card`, `modal`, `drawer`, `floating action button` |
| 按钮 | `primary button`, `outlined button`, `text link`, `icon button` |
| 间距 | `auto-spacing`, `full-width`, `center-aligned`, `padding 16px` |
| 状态 | `hover state`, `active state`, `disabled`, `loading skeleton` |

### 真实世界类比 (可选增强)

引用知名产品可显著提升效果：

```
"Design a music player like Spotify's Now Playing screen"
"Create a feed layout similar to Instagram stories"
"Dashboard widgets like Notion's database views"
```

### 迭代修改技巧

| ❌ 模糊 | ✅ 具体 |
|--------|---------|
| "Change the button color" | "Change the primary button on the signup form to #7C3AED purple" |
| "Make it look better" | "Add subtle drop shadow to cards, increase padding to 24px" |
| "Fix the header" | "On the dashboard header, move the notification bell to the right of the avatar" |

### Vibe 形容词参考

| 风格方向 | 推荐形容词 |
|----------|------------|
| 专业商务 | professional, trustworthy, corporate, structured |
| 年轻活力 | vibrant, playful, energetic, bold, dynamic |
| 简约高端 | minimal, refined, elegant, sophisticated, clean |
| 温暖友好 | warm, friendly, approachable, soft, inviting |
| 科技未来 | futuristic, sleek, innovative, cutting-edge |

---

## 基础结构

```
{平台} {页面类型} for {应用场景}.

Style: {风格}, {圆角}, {阴影}.
Colors: Primary {#HEX} {颜色名}, Background {#HEX}, Text {#HEX}.
Typography: {字体} font family.

Layout ({方向}, {对齐}):
1. {元素1}
2. {元素2}
...

{补充说明}
```

---

## 按页面类型的模板

### 登录页

```
Mobile app login screen for a {应用类型} app.

Style: {风格}, rounded corners ({圆角}px radius), {阴影}.
Colors: Primary {#主色} {颜色名}, Background {#背景色}, Text {#文字色}.
Typography: {字体} font family.

Layout (top to bottom, center aligned):
1. App logo placeholder ({尺寸})
2. "{欢迎语}" heading, large bold text
3. Email input field with mail icon, placeholder "Enter your email"
4. Password input field with lock icon and show/hide toggle
5. "Sign In" primary button, full width, {主色} background, white text
6. "Forgot Password?" text link, muted color
7. Divider line with "or" text in center
8. "{第三方登录}" button with icon, outlined style
9. "Don't have an account? Sign Up" text at bottom

All inputs have light gray borders that turn {主色} on focus.
```

### 注册页

```
Mobile app signup screen for a {应用类型} app.

Style: {风格}, rounded corners ({圆角}px radius), {阴影}.
Colors: Primary {#主色}, Background {#背景色}, Text {#文字色}.
Typography: {字体} font family.

Layout (top to bottom, center aligned):
1. App logo placeholder
2. "Create Account" heading
3. Full name input field with user icon
4. Email input field with mail icon
5. Password input field with lock icon, show/hide toggle
6. Confirm password input field
7. Terms checkbox: "I agree to Terms and Privacy Policy"
8. "Sign Up" primary button, full width
9. "Already have an account? Sign In" text at bottom

Password strength indicator below password field.
```

### Dashboard/首页

```
Mobile app dashboard for a {应用类型} app.

Style: {风格} with card-based layout, {阴影}, rounded corners ({圆角}px).
Colors: Primary {#主色}, Secondary {#辅助色}, Background {#背景色}, Cards #FFFFFF.
Typography: {字体} font, semi-bold for headings.

Layout (top to bottom):
1. Header: User avatar (left), "{问候语}" greeting, notification bell icon (right)
2. {主要统计卡片描述}
3. {图表或数据可视化描述}
4. Quick actions row: {快捷操作按钮列表}
5. {列表或内容区域描述}

Bottom navigation bar with {N} icons: {导航项列表}.
```

### 列表页

```
Mobile app list screen for a {应用类型} app.

Style: {风格}, clean card layout, {阴影}.
Colors: Primary {#主色}, Background {#背景色}, Cards #FFFFFF.
Typography: {字体} font family.

Layout (top to bottom):
1. Header: Back arrow (left), "{页面标题}" title (center), {右侧操作} (right)
2. Search bar with search icon, placeholder "{搜索提示}"
3. Filter chips row: {筛选选项列表}
4. List of cards, each card contains:
   - {卡片内容描述}
5. Floating action button (bottom right) with plus icon

Pull to refresh enabled. Empty state shows illustration with "{空状态文案}".
```

### 详情页

```
Mobile app detail screen for a {应用类型} app.

Style: {风格}, {阴影}, rounded corners ({圆角}px).
Colors: Primary {#主色}, Background {#背景色}, Text {#文字色}.
Typography: {字体} font family.

Layout (top to bottom):
1. Header image/banner, full width, {高度}px height
2. Back button overlay on top left of image
3. Title section: "{标题}" large bold, {副标题} muted text below
4. {内容区域描述}
5. {操作区域描述}

Sticky bottom bar with "{主操作按钮}" primary button.
```

### 设置页

```
Mobile app settings screen for a {应用类型} app.

Style: {风格}, grouped list layout.
Colors: Primary {#主色}, Background {#背景色} light gray, Cards #FFFFFF.
Typography: {字体} font family.

Layout (top to bottom):
1. Header: Back arrow, "Settings" title
2. Profile section card: Avatar, name, email, "Edit Profile" link
3. Preferences group:
   - {设置项1} with toggle
   - {设置项2} with chevron
   - ...
4. Account group:
   - Change Password with chevron
   - Privacy Settings with chevron
5. Support group:
   - Help Center with chevron
   - Contact Us with chevron
6. "Log Out" destructive button at bottom, red text

Each group has gray header label and white background cards.
```

### 表单页

```
Mobile app form screen for a {应用类型} app.

Style: {风格}, clean input fields, {阴影}.
Colors: Primary {#主色}, Background {#背景色}, Error #EF4444 red.
Typography: {字体} font family.

Layout (top to bottom):
1. Header: Close/Back button, "{表单标题}" title, "Save" text button
2. Form fields:
   - {字段1}: {类型} input with label
   - {字段2}: {类型} input with label
   - ...
3. {可选的辅助信息}
4. "{提交按钮}" primary button, full width

Required fields marked with red asterisk. Error messages appear below invalid fields in red.
Keyboard aware - form scrolls when keyboard appears.
```

---

## 状态变体模板

> PRD 定义了 5 种页面状态，以下是各状态的 Prompt 修饰方式：

### 加载态 (Loading)

在基础 Prompt 末尾添加：
```
Show loading state: skeleton placeholders for content areas,
subtle shimmer animation effect on cards and text blocks.
```

### 空状态 (Empty)

在基础 Prompt 末尾添加：
```
Show empty state: centered illustration placeholder (200x200),
"{空状态标题}" heading below, "{空状态描述}" muted text,
"{操作按钮}" primary button to guide user action.
```

### 错误态 (Error)

在基础 Prompt 末尾添加：
```
Show error state: error icon (red circle with exclamation),
"{错误标题}" heading, "{错误描述}" muted text below,
"Try Again" button with outline style.
```

### 成功态 (Success)

在基础 Prompt 末尾添加：
```
Show success state: checkmark icon in green circle,
"{成功标题}" heading, "{成功描述}" text,
"{下一步操作}" primary button.
```

---

## 组件模板

### Modal / 弹窗

```
Modal dialog overlay for a {应用类型} app.

Style: {风格}, centered card on dark overlay (50% opacity).
Colors: Card background white, overlay #000000 50%.

Layout:
1. Modal card: {宽度}px width, {圆角}px radius, padding 24px
2. Header: "{标题}" bold text, close X button (top right)
3. Body: {内容描述}
4. Footer: "{取消按钮}" secondary button, "{确认按钮}" primary button

Card has subtle drop shadow. Clicking overlay dismisses modal.
```

### 确认弹窗 (Confirm Dialog)

```
Confirmation dialog for a {应用类型} app.

Style: {风格}, compact modal centered on screen.
Colors: Primary {#主色}, Destructive #EF4444 red.

Layout:
1. Icon: {图标类型} icon in circle (warning yellow / danger red / info blue)
2. Title: "{确认标题}" bold
3. Message: "{确认描述}" muted text
4. Buttons row: "Cancel" outlined, "{确认操作}" {按钮颜色} filled

Modal width 320px, rounded corners, white background.
```

### Toast / 通知

```
Toast notification component for a {应用类型} app.

Style: {风格}, floating notification.
Colors: Success #10B981 green, Error #EF4444 red, Info #3B82F6 blue.

Layout:
1. Container: Horizontal, rounded pill shape, shadow
2. Icon: {状态} icon (checkmark/X/info) on left
3. Message: "{通知文案}" text
4. Dismiss: X button on right (optional)

Position: bottom center, 16px from bottom edge.
Auto-dismiss after 3 seconds with fade animation.
```

### Onboarding / 引导页

```
Onboarding carousel screen for a {应用类型} app.

Style: {风格}, full screen illustration focus.
Colors: Primary {#主色}, Background {#背景色}.

Layout:
1. Skip button: "Skip" text (top right corner)
2. Illustration: Large centered image placeholder (280x280)
3. Title: "{引导标题}" large bold text
4. Description: "{引导描述}" muted text, 2-3 lines max
5. Pagination dots: {总页数} dots, current dot filled with {主色}
6. Next button: "Next" or "Get Started" (last page), full width

Swipe gesture enabled for page navigation.
```

### Bottom Sheet

```
Bottom sheet component for a {应用类型} app.

Style: {风格}, slides up from bottom.
Colors: Background white, overlay #000000 30%.

Layout:
1. Handle bar: Small rounded bar centered at top (drag indicator)
2. Header: "{标题}" bold text (optional)
3. Content area: {内容描述}
4. Action buttons: {按钮列表}

Sheet has top rounded corners ({圆角}px), shadow above.
Swipe down to dismiss.
```

### Tab Bar / 分段控制器

```
Segmented tab bar for a {应用类型} app.

Style: {风格}, inline tab selector.
Colors: Active tab {#主色}, inactive gray.

Layout:
1. Container: Horizontal row, light gray background, rounded
2. Tabs: "{Tab1}", "{Tab2}", "{Tab3}"
3. Active indicator: Filled background {#主色} with white text

Equal width tabs, smooth transition animation on switch.
```

---

## 风格关键词参考

| 风格 | 描述关键词 |
|------|------------|
| Minimalist | clean, simple, lots of white space, subtle |
| Glassmorphism | frosted glass, blur background, translucent |
| Neumorphism | soft shadows, extruded, pressed, soft UI |
| Material Design | elevation, ripple, bold colors, Google style |
| iOS Style | SF Pro font, blur effects, Apple HIG |
| Brutalism | raw, bold typography, high contrast |
| Flat Design | no shadows, solid colors, 2D |
| Gradient | color gradients, vibrant, modern |

## 阴影描述

| 强度 | 描述 |
|------|------|
| 无 | flat, no shadows |
| 轻微 | subtle shadows, soft shadows |
| 中等 | medium shadows, card shadows |
| 强烈 | prominent shadows, elevated |

## 圆角描述

| 尺寸 | 像素 | 描述 |
|------|------|------|
| 无 | 0px | sharp corners, no radius |
| 小 | 4-6px | slightly rounded |
| 中 | 8-12px | rounded corners |
| 大 | 16-24px | very rounded, pill-shaped buttons |
| 全圆 | 9999px | fully rounded, circular |

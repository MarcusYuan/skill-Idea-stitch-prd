# 阶段五: UI 回填与文档完成

## 触发命令

`/prd-finalize`

## 功能

将 Phase 4 生成的 UI 资源回填到 PRD 文档中，完成最终交付文档。

## 输入

- `docs/{feature}-ui/**/screenshot.png` - Phase 4 下载的截图（支持嵌套子目录）
- `docs/{feature}-ui/**/code.html` - Phase 4 下载的代码（支持嵌套子目录）
- `docs/{feature}-prd.md` - 详细 PRD
- `docs/_tracker.md` - 状态追踪

## 输出

- 更新后的 `docs/{feature}-prd.md`（包含 UI 图和代码引用）

---

## 工作流程

### Step 0: 读取追踪表

1. 读取 `docs/_tracker.md`
2. 检查元信息：当前阶段应为 "Phase 4 完成" 或 "Phase 5"
3. 从 Phase 4 表获取已完成的页面列表
4. 初始化 Tracker "当前任务"：
   ```markdown
   ## 当前任务
   - 阶段: Phase 5
   - 任务: UI 资源回填
   - 进度:
     - [ ] 检查资源完整性
     - [ ] 回填各页面资源 ({0}/{N})
   ```

### Step 1: 检查资源完整性

扫描 `docs/{feature}-ui/` 目录（包括嵌套子目录），验证每个页面/子页面的资源。

路径从 tracker Phase 4 表的 `page_name` 推导：`docs/{feature}-ui/{page_name}/screenshot.png`。

```
📊 资源检查结果:

✅ 资源完整:
  - 01-alarm-home/01-default: screenshot.png ✓, code.html ✓
  - 01-alarm-home/02-triggered: screenshot.png ✓, code.html ✓
  - 02-settings: screenshot.png ✓, code.html ✓

❌ 资源缺失:
  - 03-profile: screenshot.png ✗ (文件不存在)

是否继续回填已完整的页面？
```

如有缺失，使用 `AskUserQuestion` 确认：

| 选项 | 方案 |
|------|------|
| A | 继续回填已完整的页面，缺失页面稍后补充 |
| B | 暂停，先运行 `/prd-ui-generate --page <page_name>` 生成缺失资源 |

### Step 2: 回填 UI 资源到 PRD

更新 `docs/{feature}-prd.md`，在每个页面的 "UI 资源" 部分填入路径。

**追踪规则**:
每回填一个页面：
1. 更新 `docs/_tracker.md` "Phase 5" 表中对应页面的状态为 `[x]` (已回填)
2. 更新 "当前任务" 中的进度描述

**回填前**:
```markdown
**UI 资源**
| 类型 | 路径 |
|------|------|
| 设计稿 | ![UI](./placeholder.png) |
| 代码 | [code.html](./placeholder.html) |
```

**回填后**（路径从 tracker 的 page_name 推导）:
```markdown
**UI 资源**
| 类型 | 路径 |
|------|------|
| 设计稿 | ![闹钟默认态 UI](./{feature}-ui/01-alarm-home/01-default/screenshot.png) |
| 代码 | [code.html](./{feature}-ui/01-alarm-home/01-default/code.html) |
```

### Step 3: 更新文档状态

1. 修改 PRD 头部状态：
   ```markdown
   **Status**: 待 UI 设计  →  **Status**: 已完成
   ```
2. 更新 UI README 中的页面状态。

3. **完成 Tracker**:
   - 清空 "当前任务"
   - 元信息.当前阶段: `Phase 5 完成`
   - 元信息.状态: `✅ 已完成`
   - phase5_complete: true

### Step 4: 生成完成报告

```
✅ PRD 回填完成!

📄 更新的文件:
  - docs/{feature}-prd.md
  - docs/{feature}-ui/README.md

📊 统计:
  - 已回填页面: 8/8
  - 全部完成 ✓

🔗 文档链接:
  - [查看 PRD](./docs/{feature}-prd.md)

🎉 项目已完成，PRD 可交付给开发团队开始实施！
```

---

## 文件验证

回填时检查文件是否存在：

| 检查项 | 处理 |
|--------|------|
| screenshot.png 不存在 | 警告，使用占位符 `[图片待补充]` |
| code.html 不存在 | 警告，代码列显示 `[代码待补充]` |
| 文件夹为空 | 跳过该页面，标记为未完成 |

---

## 质量检查

完成前确认：
- [ ] 所有已完成页面的 UI 资源已回填
- [ ] 缺失页面已明确列出
- [ ] PRD 状态已更新为"已完成"
- [ ] UI README 状态已更新
- [ ] 图片路径可正确渲染（Markdown 预览测试）
- [ ] Tracker 状态为 Phase 5 完成

---
# 机器可读断点信息 (Hooks 自动维护，请勿手动修改)
project: ""
current_phase: Phase 1
current_task: 初始化
status: pending
last_updated: ""
phase1_complete: false
phase2_complete: false
phase3_complete: false
phase4_complete: false
phase5_complete: false
current_feature_id: ""
current_page_index: 0
total_pages: 0
# Phase 4 专用字段
stitch_project_id: ""
stitch_session_id: ""
phase4_default_model: "flash"
phase4_device_type: "MOBILE"
---

# 需求追踪: {feature}

## 元信息
- 创建时间: {timestamp}
- 当前阶段: Phase 1 | Phase 1 完成 | Phase 2 | Phase 2 完成 | Phase 3 | Phase 3 完成 | Phase 4 | Phase 4 完成 | Phase 5 | Phase 5 完成
- 状态: 🔄 进行中 | ✅ 已完成

## 当前任务
> 无论在哪个阶段，这里记录正在进行的具体工作

- 阶段: {Phase X}
- 任务: {具体任务描述}
- 进度:
  - [x] {已完成步骤}
  - [/] {进行中步骤}
  - [ ] {待完成步骤}

---

## Phase 1: High-Level 需求
| ID | 功能名称 | 优先级 | 状态 | 备注 |
|----|----------|--------|------|------|
| F1 | {功能1} | P0 | [ ] | - |

状态: [ ] 待定义 / [/] 定义中 / [x] 已完成

## Phase 2: 功能细化追踪
| 功能ID | 功能名称 | 细化状态 | 页面数 | 完成页面 | 备注 |
|--------|----------|----------|--------|----------|------|
| F1 | {功能1} | [ ] | 3 | 0 | - |

状态: [ ] 待开始 / [/] 进行中 / [x] 已完成

## Phase 3: UI Prompts 生成
| 页面ID | 页面名称 | 状态 | 备注 |
|--------|----------|------|------|
| P1 | {单状态页面} | [ ] | - |
| P2-1 | {多状态页面}/{sub-seq}-{state1} | [ ] | 默认态 |
| P2-2 | {多状态页面}/{sub-seq}-{state2} | [ ] | 触发态 |

页面ID 格式: P{N} 单状态页面 / P{N}-{M} 多状态子页面
页面名称: 相对于 docs/{feature}-ui/ 的目录路径
状态: [ ] 待生成 / [x] 已生成

## Phase 4: Stitch UI 生成
| 页面ID | 页面名称 | Session ID | Screens | 模型 | 生成状态 | 下载状态 | 重试 |
|--------|----------|------------|---------|------|----------|----------|------|
| P1 | {单状态页面} | - | 0 | flash | pending | - | 0 |
| P2-1 | {多状态页面}/{sub-seq}-{state1} | - | 0 | flash | pending | - | 0 |
| P2-2 | {多状态页面}/{sub-seq}-{state2} | - | 0 | flash | pending | - | 0 |

生成状态: pending (待生成) / generating (生成中) / generated (已生成) / gen_failed (生成失败)
下载状态: pending (待下载) / downloading (下载中) / complete (已完成) / dl_failed (下载失败)
详情文件: 每个 prompt 目录下的 screens.json 存储 screen 详细信息和 per-screen 下载状态

## Phase 5: UI 回填
| 页面ID | 页面名称 | Stitch匹配 | 状态 | 备注 |
|--------|----------|------------|------|------|
| P1 | {单状态页面} | - | [ ] | - |
| P2-1 | {多状态页面}/{sub-seq}-{state1} | - | [ ] | - |
| P2-2 | {多状态页面}/{sub-seq}-{state2} | - | [ ] | - |

状态: [ ] 待回填 / [?] 未匹配 / [x] 已回填

---

## 变更日志
| 时间 | 阶段 | 类型 | 内容 | 原因 |
|------|------|------|------|------|
| {timestamp} | P1 | 新增 | 添加功能 F1 | 初始需求 |

## 待确认问题
- [ ] {问题描述}

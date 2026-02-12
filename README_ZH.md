# IdeaStitch

[English](./README.md) | [中文](./README_ZH.md)

## 什么是 IdeaStitch？

**IdeaStitch** 是一个端到端的产品需求与 UI 设计工作流工具。它能够帮助你将模糊的产品想法，一步步转化为：

- 📋 完整的产品需求文档 (PRD)
- 🎨 可用于开发的 UI 设计资源（通过 Google Stitch 自动生成）

无论你是产品经理、设计师还是开发者，IdeaStitch 都能让你的创意落地变得更简单、更高效！

---

## 为什么做这个

### 痛点问题

创建一个新产品需要经历无数挑战：

1. **需求难以捕捉** - 从"我有一个想法"到清晰的需求文档，这个过程痛苦且低效
2. **PRD 与 UI 脱节** - 设计师和开发者往往各自为战，导致需求和实现不对齐
3. **难以保持连续性** - 跨对话、跨阶段的工作难以追踪和延续
4. **UI 手工生成耗时** - 创建Mockup需要反复沟通，耗时数小时

### 我们的解决方案

IdeaStitch 提供了一个结构化的 5 阶段工作流，弥合想法与实现之间的鸿沟：

| 阶段 | 命令 | 作用 |
|------|------|------|
| **阶段一** | `/prd-highlevel` | 🧠 高层需求收集 - 从零开始，收集你的想法，生成宏观需求文档 |
| **阶段二** | `/prd-detailed` | 📝 详细 PRD 设计 - 逐个功能细化，定义页面、元素、交互和状态 |
| **阶段三** | `/prd-ui-prompts` | ✍️ Stitch Prompt 生成 - 为每个页面生成 Google Stitch 可用的提示词 |
| **阶段四** | `/prd-ui-generate` | 🎨 自动 UI 生成 - 调用 Stitch MCP 自动生成 UI，下载截图和代码 |
| **阶段五** | `/prd-finalize` | 📦 文档收尾 - 回填 UI 资源到 PRD，完成最终交付文档 |

---

## 核心特性

- **角色驱动**: Marcus (产品经理) 引导全程
- **全流程追踪**: 独立的 `_tracker.md` 实时记录 P1-P5 完整状态
- **自动化生成**: Phase 4 自动调用 Stitch MCP 生成 UI 并下载资源
- **闭环迭代**: 详细设计阶段支持随时修改高层需求
- **断点续传**: 通用任务追踪支持跨对话、跨阶段的工作恢复
- **系统化**: 高层需求 → 详细 PRD → UI Prompts → 自动生成 → 完整文档

---

## 快速开始

### 前置要求

在使用 IdeaStitch 之前，你需要先配置以下依赖：

#### 1. 支持 Skills 的 AI 编程工具
IdeaStitch 是一个 **Skill**，可以运行在任何支持 Skills 规范的 AI 编程工具上。

**支持的平台：**
- Claude Code
- Cursor
- Windsurf
- Codex
- Antigravity
- 以及其他 17+ 种 AI 编程工具

**示例：以 Claude Code 为例安装**

1. 安装 Claude Code：https://claude.com/claude-code

2. 将整个 `skill-Idea-stitch-prd` 文件夹复制到你的 Claude Code 技能目录：
   ```
   ~/.claude/skills/idea-stitch/
   ```

3. 重启 Claude Code 以加载新技能

---

#### 2. Python 3.8+（必需）
IdeaStitch 使用 Python 脚本进行工作流自动化（tracker 管理、Stitch API 集成等）。

**安装方法：**
- **macOS**：`brew install python3` 或从 https://www.python.org 下载
- **Linux**：`sudo apt install python3` 或 `sudo yum install python3`
- **Windows**：从 https://www.python.org 下载或通过 Microsoft Store 安装

**必需包：**
```bash
pip install requests
```

---

#### 3. Stitch MCP（阶段四必需）
**Google Stitch MCP** 让 AI Agent 能够直接从 IDE 生成 UI 设计。

**官方文档：**
- **安装指南**: https://stitch.withgoogle.com/docs/mcp/setup
- **MCP 使用指南**: https://stitch.withgoogle.com/docs/mcp/guide/
- **Google Cloud MCP 概述**: https://docs.cloud.google.com/mcp/manage-mcp-servers

---

#### 4. UI UX Pro Max 技能（阶段一必需）
**UI UX Pro Max** 提供设计智能，用于生成设计系统。

**安装方法：**
在 Claude Code 中运行：
```
/plugin install ui-ux-pro-max@ui-ux-pro-max-skill
```

了解更多：
- **GitHub**: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
- **官网**: https://ui-ux-pro-max-skill.nextlevelbuilder.io/
- **插件市场**: https://www.claudepluginhub.com/plugins/nextlevelbuilder-ui-ux-pro-max

### 使用

#### 快速安装
```bash
npx skills add MarcusYuan/skill-Idea-stitch-prd
```

#### 开始工作流

从阶段一开始捕捉你的想法：

```
/prd-highlevel
```

然后按照引导完成全部 5 个阶段。技能会追踪你的进度并在每一步给你指引。

---

## 项目结构

```
project/
├── docs/
│   ├── _tracker.md               # 过程追踪文件（通用状态管理）
│   ├── {feature}-highlevel.md   # 阶段一输出
│   ├── {feature}-prd.md         # 阶段二/五输出
│   └── {feature}-ui/            # 阶段三/四输出
│       ├── README.md
│       ├── 01-login/
│       │   ├── prompt.md        # P3 生成
│       │   ├── screenshot.png   # P4 下载
│       │   └── code.html        # P4 下载
│       └── ...
└── design-system/
    └── MASTER.md                # 阶段一输出
```

---

## 如何贡献

### 报告问题

如果你发现 bug 或有新功能建议：

1. 先检查是否已有相关 issue
2. 创建新 issue，包含：
   - 清晰的描述
   - 复现步骤
   - 预期行为 vs 实际行为
   - 如有截图请附上

### 提交 Pull Request

1. Fork 本仓库
2. 创建功能分支：`git checkout -b feature/你的功能`
3. 进行你的修改
4. 如有测试请运行
5. 提交清晰的 PR 描述

### 开发环境搭建

```bash
# 克隆你的 fork
git clone https://github.com/你的用户名/skill-Idea-stitch-prd.git

# 为你的功能创建新分支
cd skill-Idea-stitch-prd
git checkout -b feature/你的功能
```

---

## 许可证

**MIT License**

版权所有 (c) 2025 Marcus.Yuan

特此免费授予获得本软件及相关文档文件（"软件"）副本的任何人不受限制地处理本软件的权利，包括但不限于使用、复制、修改、合并、发布、分发、再许可和/或出售本软件副本，并允许获得本软件的人在满足以下条件的情况下这样做：

上述版权声明和本许可声明应包含在本软件的所有副本或重要部分中。

**商业使用声明：**
任何商业使用本软件的行为，**必须联系作者获得授权**。

📧 **联系方式**: 008byebye@gmail.com

本软件按"原样"提供，不提供任何形式的明示或暗示担保，包括但不限于对适销性、特定用途适用性和非侵权性的担保。在任何情况下，作者或版权持有人均不对任何索赔、损害或其他责任承担责任，无论是在合同、侵权或其他诉讼中，均由本软件或本软件的使用或其他交易引起或与之相关。

---

## 联系方式

**作者**: Marcus.Yuan  
**邮箱**: 008byebye@gmail.com

### 社区

加入我们的社区，与其他用户连接并获得支持：

| 平台 | 链接 |
|------|------|
| **Discord** | [加入 Discord 群](https://discord.gg/etwtxPtAu) |
| **微信** | ![微信二维码](./image.png) |

### 支持我们

如果你觉得 IdeaStitch 有帮助，请考虑：
- **给本项目点个星星** ⭐ - 帮助更多人发现这个项目
- **分享** 给你的朋友

欢迎通过以下方式联系：
- 关于技能的问题
- 功能建议
- 合作机会
- 或者只是想打个招呼！👋

---

## 致谢

- [Google Stitch](https://stitch.withgoogle.com) - AI 驱动的 UI 生成
- [Claude Code](https://claude.com/claude-code) - AI 助手平台
- 所有为 IdeaStitch 改进做出贡献的贡献者和用户

---

_用 IdeaStitch 将你的想法变成现实！ 🚀_

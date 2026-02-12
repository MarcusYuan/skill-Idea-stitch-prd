# IdeaStitch

[English](./README.md) | [中文](./README_ZH.md)

## What is IdeaStitch?

**IdeaStitch** is an end-to-end product requirements and UI design workflow tool. It transforms your vague product ideas into:

- 📋 Complete Product Requirements Documents (PRD)
- 🎨 Production-ready UI design resources (automatically generated via Google Stitch)

Whether you're a product manager, designer, or developer, IdeaStitch makes turning your creative ideas into reality simpler and more efficient!

---

## Why We Built This

### The Problem

Creating a new product involves countless challenges:

1. **Requirements are hard to capture** - Going from "I have an idea" to a clear requirements document is painful
2. **PRD and UI are disconnected** - Designers and developers often work in silos, leading to misalignment
3. **Hard to maintain continuity** - Work across multiple sessions and phases is difficult to track
4. **Manual UI generation is time-consuming** - Creating mockups takes hours of back-and-forth

### Our Solution

IdeaStitch provides a structured 5-phase workflow that bridges the gap between idea and implementation:

| Phase | Command | Purpose |
|-------|---------|---------|
| **Phase 1** | `/prd-highlevel` | Collect high-level requirements |
| **Phase 2** | `/prd-detailed` | Detailed PRD design |
| **Phase 3** | `/prd-ui-prompts` | Generate Stitch prompts |
| **Phase 4** | `/prd-ui-generate` | Auto-generate UI via Stitch |
| **Phase 5** | `/prd-finalize` | Finalize documentation |

---

## Core Features

- **Role-Driven Process**: Marcus (Product Manager) guides you through the entire journey
- **Full Workflow Tracking**: Independent `_tracker.md` tracks P1-P5 progress in real-time
- **Automated Generation**: Phase 4 automatically calls Stitch MCP to generate UI and downloads assets
- **Closed-Loop Iteration**: Phase 2 supports modifying high-level requirements anytime
- **Breakpoint Recovery**: Cross-session, cross-phase work continuation support
- **Systematic Approach**: High-level requirements → Detailed PRD → UI Prompts → Auto-generation → Complete documentation

---

## Quick Start

### Prerequisites

Before using IdeaStitch, you need to set up the following dependencies:

#### 1. AI Coding Tool with Skills Support
IdeaStitch is a **Skill** that works with any AI coding tool supporting the Skills specification.

**Supported Platforms:**
- Claude Code
- Cursor
- Windsurf
- Codex
- Antigravity
- And 17+ other AI coding tools

**Example: Installing with Claude Code**

1. Install Claude Code from: https://claude.com/claude-code

2. Copy the entire `skill-Idea-stitch-prd` folder to your Claude Code skills directory:
   ```
   ~/.claude/skills/idea-stitch/
   ```

3. Restart Claude Code to load the new skill

---

#### 2. Python 3.8+ (Required)
IdeaStitch uses Python scripts for workflow automation (tracker management, Stitch API integration, etc.).

**Installation:**
- **macOS**: `brew install python3` or download from https://www.python.org
- **Linux**: `sudo apt install python3` or `sudo yum install python3`
- **Windows**: Download from https://www.python.org or install via Microsoft Store

**Required Packages:**
```bash
pip install requests
```

---

#### 3. Stitch MCP (Required for Phase 4)
**Google Stitch MCP** enables AI agents to generate UI designs directly from your IDE.

**Official Documentation:**
- **Setup Guide**: https://stitch.withgoogle.com/docs/mcp/setup
- **MCP Guide**: https://stitch.withgoogle.com/docs/mcp/guide/
- **Google Cloud MCP Overview**: https://docs.cloud.google.com/mcp/manage-mcp-servers

---

#### 4. UI UX Pro Max Skill (Required for Phase 1)
**UI UX Pro Max** provides design intelligence for generating design systems.

**Installation:**
Open Claude Code and run:
```
/plugin install ui-ux-pro-max@ui-ux-pro-max-skill
```

More details:
- **GitHub**: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
- **Official Website**: https://ui-ux-pro-max-skill.nextlevelbuilder.io/
- **Plugin Marketplace**: https://www.claudepluginhub.com/plugins/nextlevelbuilder-ui-ux-pro-max

### Usage

#### Quick Install
```bash
npx skills add MarcusYuan/skill-Idea-stitch-prd
```

#### Start Workflow

Start with Phase 1 to capture your idea:

```
/prd-highlevel
```

Then follow the guided workflow through all 5 phases. The skill will track your progress and guide you at each step.

---

## Project Structure

```
project/
├── docs/
│   ├── _tracker.md               # Process tracking (shared state management)
│   ├── {feature}-highlevel.md    # Phase 1 output
│   ├── {feature}-prd.md          # Phase 2/5 output
│   └── {feature}-ui/             # Phase 3/4 output
│       ├── README.md
│       ├── 01-login/
│       │   ├── prompt.md         # P3 output
│       │   ├── screenshot.png    # P4 download
│       │   └── code.html         # P4 download
│       └── ...
└── design-system/
    └── MASTER.md                 # Phase 1 output
```

---

## How to Contribute

### Reporting Issues

If you find bugs or have feature requests:

1. Check if the issue already exists
2. Create a new issue with:
   - Clear description
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Run tests if applicable
5. Submit a pull request with clear description

### Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/skill-Idea-stitch-prd.git

# Create a new branch for your feature
cd skill-Idea-stitch-prd
git checkout -b feature/your-feature
```

---

## License

**MIT License**

Copyright (c) 2025 Marcus.Yuan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

**COMMERCIAL USE NOTICE:**
For any commercial use of this software, you MUST contact the author for permission.

📧 **Contact**: 008byebye@gmail.com

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## Contact

**Author**: Marcus.Yuan  
**Email**: 008byebye@gmail.com

### Community

Join our community to connect with other users and get support:

| Platform | Link |
|----------|------|
| **Discord** | [Join our Discord](https://discord.gg/etwtxPtAu) |
| **WeChat** | ![WeChat QR](./image.png) |

### Support Us

If you find IdeaStitch useful, please consider:
- **Star this repository** ⭐ - Help others discover this project
- **Share it** with your network

Feel free to reach out for:
- Questions about the skill
- Feature requests
- Collaboration opportunities
- Or just to say hi! 👋

---

## Acknowledgments

- [Google Stitch](https://stitch.withgoogle.com) - AI-powered UI generation
- [Claude Code](https://claude.com/claude-code) - AI assistant platform
- All contributors and users who help improve IdeaStitch

---

_Transform your ideas into reality with IdeaStitch! 🚀_

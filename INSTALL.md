# Galgame 女友.skill — 安装指南

仓库占位地址： [https://github.com/Daim7/galgame-girlfriend-skill.git](https://github.com/Daim7/galgame-girlfriend-skill.git)

本 Skill 以 **Markdown 提示词 + 可选 Python 工具** 为主，无需强制安装依赖即可在 AI 对话中使用；工具脚本用于批量写入 `girlfriends/` 与版本号维护。

---

## 1. 通用准备

1. 克隆或下载本仓库到本地任意目录。  
2. 确认目录中包含：`prompts/`、`girlfriends/`、`tools/`、`README.md`。  
3. 若需 Python 工具：安装 **Python 3.10+**，并将仓库路径记下。

```bash
git clone https://github.com/Daim7/galgame-girlfriend-skill.git
cd galgame-girlfriend-skill
```

（可选）

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## 2. Cursor 安装方式

1. 在 Cursor 中打开本仓库文件夹。  
2. 通过 **Rules / Skills / @ 文件** 引用：  
   - 定制角色流程：@ `prompts/intake.md`  
   - 生成人设：@ `prompts/persona_builder.md`  
   - 生成台词：@ `prompts/dialogue_builder.md`  
   - 分析聊天口癖：@ `prompts/chat_style_analyzer.md`  
   - 多源分析：@ `prompts/source_analyzer.md`  
3. 示例角色：@ `girlfriends/example_sakura/persona.md` 与 `dialogue.md`。  
4. 若你在 Cursor 使用 **项目级规则**，可将「先读 intake → 再写 persona → 再写 dialogue」写进 `.cursor/rules`（按你的团队规范自行配置）。

---

## 3. Claude Code 安装方式

1. 将仓库置于 Claude Code 可访问的工作区。  
2. 在会话开始时用 **文件引用** 或 **上传** 方式提供：  
   - 全流程：`prompts/intake.md` + `prompts/persona_builder.md` + `prompts/dialogue_builder.md`  
3. 让助手把生成结果保存到你的项目目录（例如 `girlfriends/my_heroine/`）。  
4. Python 工具可在终端调用（见第 5 节）。

---

## 4. OpenClaw 安装方式

1. 将本仓库作为 **Skill 资源目录** 挂载到 OpenClaw 允许读取的路径。  
2. 在 Agent / Skill 配置中注册：  
   - **名称**：Galgame 女友.skill（自定义即可）  
   - **入口说明**：优先加载 `prompts/intake.md`，按需加载 builder 与 analyzer。  
3. 若 OpenClaw 支持 **多文件打包**，可将 `prompts/` 整体登记为一个 Skill，对话里用短指令切换子模块。  
4. 示例女友 `example_sakura` 可作为 **默认演示实例**。

---

## 5. 命令行工具（可选）

**写入女友文件到 `girlfriends/<slug>/`：**

```bash
python tools/skill_writer.py --name "小樱" --slug example_sakura --persona-file path/to/persona.md --dialogue-file path/to/dialogue.md --meta-file path/to/meta.json
```

**版本管理（依赖各角色目录下的 `meta.json`）：**

```bash
python tools/version_manager.py get example_sakura
python tools/version_manager.py bump example_sakura patch
python tools/version_manager.py note example_sakura "调整吃醋台词甜度"
```

---

## 6. 故障排除

| 现象 | 建议 |
|------|------|
| 助手没有按 Gal 格式输出 | 明确 @ `dialogue_builder.md` 第 5 节格式 |
| persona 口癖过多 | 回到 `persona_builder.md` Layer 2，收紧为 ≤2 标签 |
| `version_manager.py` 报错找不到文件 | 确认 `girlfriends/<slug>/meta.json` 已存在 |

---

## 7. 许可

MIT License — Copyright (c) 2026 Daim7（见仓库根目录 `LICENSE`）。

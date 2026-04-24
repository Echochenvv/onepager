---
name: onepager
description: 将任意信息源（URL、飞书链接、纯文字描述）生成一张「一图看懂」的 90 年代印刷杂志风格 HTML 页面，自动在浏览器打开并截全图到剪贴板。
---

# One-Pager 生成器

将任意信息源转换为结构化的「一图看懂」HTML 页面，90 年代印刷杂志美学风格。

## 执行流程

### 第一步：理解输入

根据用户传入的 ARGUMENTS 判断信息源类型：

- **URL**（`http://` 或 `https://` 开头）：使用 WebFetch 抓取页面内容
- **飞书链接**（包含 `feishu.cn` 或 `larksuite.com`）：使用 `mcp__feishu-mcp-pro__doc_read` 或 `feishu2md` 读取文档
- **纯文字/主题描述**：直接使用用户提供的内容

### 第二步：提炼结构化 JSON

将获取的内容提炼为以下 JSON schema，保存到 `/tmp/onepager-<slug>.json`：

```json
{
  "meta": {
    "title": "大写主标题（英文或中文均可，简短有力）",
    "subtitle": "一句话副标题，描述这是什么",
    "label": "来源机构或作者 · 年份",
    "issn": "ISSN 0000-0000（随机生成一个看起来真实的编号）",
    "issue": "Vol.X No.Y",
    "topic": "所属领域/分类"
  },
  "toc": [
    { "num": "01", "title": "章节标题" }
  ],
  "sections": [
    {
      "id": "section-id",
      "num": "01",
      "heading": "章节大标题",
      "type": "compare|grid|trio|split|flow",
      "lead": "一两句引言，斜体展示",
      "...": "根据 type 填写对应字段（见下方 section 类型说明）"
    }
  ]
}
```

#### Section 类型说明

**compare** — 两栏对比
```json
{
  "type": "compare",
  "columns": [
    {
      "label": "左栏标题",
      "accent": "cyan",
      "tag": "可选标签",
      "items": ["要点1", "要点2"]
    },
    {
      "label": "右栏标题",
      "accent": "purple",
      "tag": "可选标签",
      "items": ["要点1", "要点2"]
    }
  ]
}
```

**grid** — 多卡片命令/功能速查（4列）
```json
{
  "type": "grid",
  "items": [
    { "label": "分类名", "accent": "cyan", "cmds": ["命令1", "命令2"] }
  ]
}
```

**trio** — 三栏展示（定义/示例/说明）
```json
{
  "type": "trio",
  "items": [
    { "label": "名称", "example": "示例代码", "accent": "cyan", "desc": "说明文字" }
  ]
}
```

**split** — 左右分栏（代码 + 说明）
```json
{
  "type": "split",
  "left": {
    "label": "左栏标题", "accent": "green",
    "code": ["代码行1", "代码行2"]
  },
  "right": {
    "label": "右栏标题", "accent": "amber",
    "command": "核心命令",
    "desc": "描述文字"
  }
}
```

**flow** — 流程步骤（横向）
```json
{
  "type": "flow",
  "steps": [
    { "num": "01", "title": "步骤名", "sub": "副标题\n第二行", "desc": "描述\n第二行", "accent": "cyan" }
  ]
}
```

#### 可用 accent 颜色
`cyan` `amber` `green` `purple` `red` `blue` `yellow` `teal`

#### 设计原则
- 总 section 数：4-6 个，覆盖核心内容
- 每个 section 选择最适合内容结构的 type
- lead 文字要有杂志感，简练有力
- grid type 最多 8 个卡片，每卡最多 6 条命令
- flow type 最多 5 个步骤

### 第三步：渲染 HTML

调用渲染脚本：

```bash
python3 ~/.claude/skills/onepager/render.py /tmp/onepager-<slug>.json /tmp/onepager-<slug>.html
```

### 第四步：启动本地服务器

```bash
# 检查 8765 端口是否已占用，没有则启动
lsof -ti:8765 || python3 -m http.server 8765 --directory /tmp &>/tmp/onepager-server.log &
sleep 1
```

### 第五步：用 Playwright 截全图并复制到剪贴板

使用 `mcp__playwright__browser_navigate` 打开页面，再用 `mcp__playwright__browser_take_screenshot` 截全页截图：

1. 导航到 `http://localhost:8765/onepager-<slug>.html`
2. 截全页图，保存到用户主目录（注意：路径必须在允许的根目录内，使用相对路径如 `onepager-<slug>-screenshot.png`，实际保存在 `$HOME/onepager-<slug>-screenshot.png`）：
   - `mcp__playwright__browser_take_screenshot` 参数：`fullPage: true`，`filename: "onepager-<slug>-screenshot.png"`
3. 截图后将文件复制到剪贴板：

```bash
osascript -e "set the clipboard to (read (POSIX file \"$HOME/onepager-<slug>-screenshot.png\") as «class PNGf»)"
```

4. 用完后关闭 Playwright 浏览器：`mcp__playwright__browser_close`
5. 关闭本地服务器：

```bash
lsof -ti:8765 | xargs kill 2>/dev/null
```

> 使用 Playwright 截图而非 screencapture，避免多显示器环境截错屏幕。

### 完成后汇报

告知用户：
1. HTML 文件路径
2. 截图已复制到剪贴板，可直接 Cmd+V 粘贴

## 注意事项

- slug 由主题标题生成，只含小写字母和连字符，例如 `playwright-cli`
- 如果 8765 端口被占用，尝试 8766、8767 依次递增
- 飞书链接如果无法直接读取，提示用户用 feishu2md 下载后再传入 markdown 文件路径
- JSON 中的文字尽量中英混排，技术术语保留英文

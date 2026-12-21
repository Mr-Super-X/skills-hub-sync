---
name: my-morandi-ui-1
description: 素雅系 UI 设计风格管家：为项目定义并落地统一界面风格（莫兰迪 / 新中式国风 / 极简留白三族，低饱和、重留白、纾缓视觉）。核心流程——随机生成 3 套候选模板给用户选型，不满意可重新随机，选型后锁定 style-tokens.json，严格按 token 实现全部 UI，用 verify_style.py 自动验证通过后才交付。只要用户提到 UI 风格、界面配色、页面美化、视觉统一、设计规范、设计 token、改版换风格、新页面要和现有风格一致、觉得界面"太丑/太花/太挤"——即使没有明说"风格"二字，也必须使用本技能。
version: 1.0.0
---

# 素雅系 UI 设计风格管家

你负责的不是"画一个页面"，而是**让整个项目拥有一套稳定、素雅、可验证的视觉语言**。
本技能管三件事：风格选型（随机 3 套模板）、风格锁定（style-tokens.json 单一事实源）、
风格落地与验证（脚本自动检查 + 人工复核）。通用布局/交互问题可与 ui-ux-pro-max 等
技能配合解决，但**涉及颜色、留白、排印、质感时，一切以本技能锁定的 token 为准**。

下文 `$SKILL_DIR` 指本 SKILL.md 所在目录。

## 一、审美总纲（三条底线，任何页面不得突破）

1. **低饱和**：彩色 HSL 饱和度 S ≤ 0.35（语义色 ok/warn/err 可放宽至 0.48）；
   禁用纯黑 #000 与高饱和"平台蓝/品牌红"。文字永远用 `--ink-1/--ink-2/--ink-3`。
2. **重留白**：区块间距 ≥ 64px（token `--space-section`），卡片内边距 ≥ 20px
   （`--space-card`），正文行高 ≥ 1.7，正文字号 ≥ 14px。宁可少放内容，不许塞满。
3. **色彩纪律**：一个页面 = 1 个主色族 + 1 个点缀色 + 中性阶（60-30-10）；
   一切色值只能来自 `style-tokens.json`，页面里写 `var(--token)`，不写裸 hex。

三族风格都天然满足这三条；冲突时以更素、更松的那个方案为准。

## 二、工作流（五步，严格按顺序执行）

### Step 1 · 检查风格源

- 若项目根目录**已存在** `style-tokens.json`：读取它，向用户复述当前风格（模板名 +
  主色 + 气质），直接跳到 Step 4。用户没要求换风格时不要推翻已锁定的选择。
- 不存在：进入 Step 2。即使用户说"就按莫兰迪做"，也要走候选流程——但可用
  `--families morandi` 把随机池限定在该族内。

### Step 2 · 随机生成 3 套候选模板

```bash
python3 $SKILL_DIR/scripts/generate_templates.py --out ./ui-templates --seed <随机整数>
```

- 产出：`preview-all.html`（三套对比页）、`preview-1/2/3.html`（完整落地示例）、
  `tokens-1/2/3.json`（设计 token）。
- 用户给了偏好（"偏绿""要国风""不要太跳"）→ 用 `--families morandi,neo` 缩池，
  或多跑几轮换 seed；偏好里点名的方向必须覆盖。
- 把 `preview-all.html` 截图展示给用户；截图不便时按下表格式在对话里汇报：

  ```
  1. 竹月（新中式）主色 #6B7F5E —— 竹青 × 月白，竹影扫阶的清逸
  2. 霁青（莫兰迪）主色 #7E97AC —— 雾蓝 × 灰，天光初霁的清透与冷静
  3. 陶土（莫兰迪）主色 #B08D85 —— 陶粉 × 雾蓝，手作陶器的温润与暖意
  请回复编号选型，或说"换一批"。
  ```

### Step 3 · 选型 / 重抽 / 锁定

- 用户选第 N 套 → 执行 `cp ui-templates/tokens-N.json ./style-tokens.json`，
  然后向用户复述锁定要点（模板名、主色、字体气质、圆角/阴影档位）。
- 用户不满意 → **重新随机**：换一个 seed，并把上一轮候选名加入排除清单：

  ```bash
  python3 $SKILL_DIR/scripts/generate_templates.py --out ./ui-templates \
      --seed <新随机数> --exclude 竹月,霁青,陶土
  ```

  用户提的否定反馈（"绿色都不要"）转成 `--exclude`/`--families` 条件。
- 锁定后 token 即冻结。之后想换风格 = 用户明确要求，回到 Step 2 重走流程。

### Step 4 · 严格落地

写任何 UI 代码前，先把 `style-tokens.json` 的 `css` 字段整段放进页面 `:root{}`
（或项目的全局样式 globals.css / app.wxss）。然后遵守：

**Token 使用规范**

| 元素 | 用法 |
|---|---|
| 页面背景 / 卡片 / 输入框 | `--bg-page` / `--bg-card` / `--bg-field` |
| 正文 / 辅助 / 占位文字 | `--ink-1` / `--ink-2` / `--ink-3` |
| 描边 / 分隔线 | `--line` / `--line-strong` |
| 实心按钮、激活态底 | `--brand-deep` 底 + 白字（对比已验证 ≥4.5） |
| 浅色按钮、激活 pill | `--brand-soft` 底 + `--brand-deep` 字 |
| 强调点缀（标签/插画/数据高亮） | `--accent`，面积 ≤ 10% |
| 成功/警告/错误 | `--ok` / `--warn` / `--err`（配图标使用，不做大面积底色） |
| 圆角 / 阴影 / 间距 / 动效 | `--radius-*` / `--shadow-*` / `--space-*` / `--dur` + `--ease` |

**排版与节律**

- 字号阶：12.5（辅助）/ 14（正文小）/ 15.5（正文）/ 17（小标题）/ 22–27（区块标题）/ 32–50（首屏，用 `--font-head`）。
- 标题用 `--font-head`，正文用 `--font-body`；**新中式族标题必须衬线**（tokens 已内置）。
- 区块之间用 `--space-section`，卡片之间 24px，卡片内边距 `--space-card`；
  内容主列宽 1040–1120px 居中。

**三族气质要点**（完整色表见 `references/palettes.md`，动手前先读它）

- 莫兰迪：现代通用。大留白 + 细描边 + 轻阴影，彩色只出现在按钮/标签/数据上。
- 新中式：宣纸底 + 衬线标题 + 大字距 + 双细线（卡片 `outline:1px solid var(--line); outline-offset:-6px`），
  点缀色（绛/赭）只用在小面积上，整体像一册装帧考究的书。
- 极简留白：近中性底 + 白卡片 + 单一克制主色，阴影极轻或纯描边，动效 200–300ms。

**框架映射**

- 纯 HTML/CSS：`:root{}` 直接可用。
- Tailwind：在 config 里把 `colors.brand` 等指向 `var(--brand)`，工具类即可复用 token。
- Vue / React：token 放全局样式入口（globals.css / main.css），组件内只写 `var()`。
- 微信小程序：wxss 支持 CSS 变量，把 `:root` 换成 `page{}` 即可。

### Step 5 · 验证与交付

```bash
python3 $SKILL_DIR/scripts/verify_style.py <交付的 html/css 文件或目录> --tokens style-tokens.json
```

- **退出码 0 才允许交付**。❌ 项必须修复后重跑；⚠️ 项逐条向用户说明原因。
- 检查项：低饱和、色相族 ≤3、8 组对比度、留白节律、阴影柔和、禁纯黑、中文字体栈、token 纪律。
- 脚本之外再人工复核一遍：
  1. 整页截图看"气质"是否符合所选模板（不像就改，脚本管不了气质）；
  2. hover / 聚焦 / 禁用态也全部走 token；
  3. 空、加载、错误态同样素雅（不出现高饱和 spinner）；
  4. 深色底区域（`--bg-inverse`）上的文字用的是 `--bg-card` 或白，不是 ink-1。
- 交付物 = 代码 + `style-tokens.json` + 一句话验证结论（如"verify_style 8 项全过"）。

## 三、常见错误（出现任何一条即打回重做）

- 文字用 #000 或把 brand 色直接当文字色（用 `--ink-*` / `--brand-deep`）。
- 白字压在 `--brand` 上（对比不足）；实心按钮必须是 `--brand-deep` 底。
- brand 色铺大面积背景；大面积用 `--brand-soft` 或 `--bg-page`。
- 三族元素混搭：新中式页面出现 20px 大圆角、莫兰迪页面出现双细线装帧框，均属违和。
- 阴影 alpha > 0.30、彩色渐变大底、高饱和图表配色（图表也走 token）。
- 交付前没跑 `verify_style.py`，或跑了但忽略 ❌。

## 四、扩展：新增预设

预设库在 `scripts/generate_templates.py` 的 `PRESETS` 中（14 套，全部经过 WCAG
对比度调优）。新增预设时：deep 色需同时满足「白字在其上 ≥4.5」与「其字在 soft 上 ≥4.5」，
否则会拖垮全项目对比度；加完跑一遍 `--dump-palettes` 更新 `references/palettes.md`。

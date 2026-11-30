# 素雅系色板库（references/palettes.md）

全部 14 套预设已经过程序化调优：`brand-deep` 同时满足「白字在其上 ≥4.5:1」与
「其字落在 brand-soft 上 ≥4.5:1」；`ink-2` 在卡片底上 ≥4.5:1；彩色饱和度 ≤0.35
（语义色 ≤0.48）。**修改任何色值前，先重跑对比度调优脚本
`python3 $SKILL_DIR/scripts/tune_palettes.py`，不要凭手感改。**

本表与 `scripts/generate_templates.py` 内的 `PRESETS` 同源，可用
`python3 scripts/generate_templates.py --dump-palettes` 重新生成核对。

## 一、预设总表

| 模板 | 风格族 | 气质 | brand | brand-deep | brand-soft | accent | 页面底 |
|---|---|---|---|---|---|---|---|
| 雾松 | 莫兰迪 | 灰绿 × 暖灰，雨后松林般的安静与克制 | #87A08E | #576E60 | #E7EEE7 | #A78D9C | #EFEBE5 |
| 霁青 | 莫兰迪 | 雾蓝 × 灰，天光初霁的清透与冷静 | #7E97AC | #4F6A84 | #E5EDF2 | #B08D85 | #ECEEEA |
| 暮山 | 莫兰迪 | 灰紫 × 米灰，暮色山岚的温柔与浪漫 | #958BA6 | #655C7B | #ECE9F1 | #8CA08E | #EFEBE5 |
| 陶土 | 莫兰迪 | 陶粉 × 雾蓝，手作陶器的温润与暖意 | #B08D85 | #7E6159 | #F3E9E6 | #7E97AC | #EFEBE5 |
| 燕麦 | 莫兰迪 | 燕麦米棕 × 暖灰，牛奶咖啡般的松弛日常 | #9C9176 | #665D45 | #EFEADB | #7E97AC | #EFEBE5 |
| 灰桉 | 莫兰迪 | 灰绿青瓷调 × 冷灰，桉树叶的清冽透气 | #84A09B | #4F6E6A | #E4EEEC | #B08D85 | #ECEEEA |
| 黛青 | 新中式 | 宣纸 × 黛青，远山如黛，绛色点印 | #46586E | #35465C | #E5EAEF | #A85751 | #F8F5EC |
| 松烟 | 新中式 | 松绿 × 赭石，松烟墨色里的书房气 | #5D7266 | #42554A | #E6EDE7 | #9A6B4F | #F8F5EC |
| 绛纱 | 新中式 | 绛红 × 黛蓝，一匹绛纱的端庄与热烈 | #A85751 | #7C3E39 | #F2E6E4 | #46586E | #F8F5EC |
| 赭陶 | 新中式 | 赭陶 × 松绿，茶陶器物的温厚朴拙 | #9A6B4F | #6E4A36 | #F1E9E0 | #5D7266 | #F8F5EC |
| 竹月 | 新中式 | 竹青 × 月白，竹影扫阶的清逸 | #6B7F5E | #4C5F40 | #E9EFE3 | #A85751 | #F8F5EC |
| 素笺 | 极简留白 | 纸白 × 灰绿，一页素笺的克制 | #5F6B62 | #45524A | #E8ECE8 | #A78D9C | #F6F6F4 |
| 云灰 | 极简留白 | 纸白 × 云灰蓝，阴天云层的静 | #5E6D7C | #445466 | #E6EBF0 | #B08D85 | #F6F6F4 |
| 宣石 | 极简留白 | 纸白 × 宣石灰，枯山水式的素净 | #7B776C | #57544A | #EFEDE5 | #8CA08E | #F6F6F4 |

## 二、中性底与语义色（按基底选用）

四套中性基底 + 对应语义色已写入脚本，生成 tokens 时自动带上：

| 基底 | 用于 | bg-page | bg-card | bg-field | ink-1 | ink-2 | ink-3 | line | bg-inverse |
|---|---|---|---|---|---|---|---|---|---|
| morandi-warm | 雾松/暮山/陶土/燕麦 | #EFEBE5 | #F8F6F2 | #F3F0EA | #3C403D | #6E7169 | #A5A79F | #E2DDD3 | #43473F |
| morandi-cool | 霁青/灰桉 | #ECEEEA | #F7F8F6 | #F0F2EF | #363C3C | #666D6B | #9FA6A2 | #DDE1DB | #3E4543 |
| neo-rice | 全部新中式 | #F8F5EC | #FCFAF3 | #F3EFE2 | #3A3A35 | #6B6A5E | #A9A697 | #E2DCC8 | #3E4238 |
| minimal | 全部极简 | #F6F6F4 | #FFFFFF | #F1F1EF | #333638 | #66696C | #A3A6A8 | #E4E4E1 | #2E3134 |

line-strong：morandi-warm #CFC8BC · morandi-cool #C8CFC8 · neo-rice #CDC5AC · minimal #CFD0CC。

| 基底 | ok | warn | err |
|---|---|---|---|
| morandi-warm | #5E8168 | #97794B | #A96A60 |
| morandi-cool | #527C6F | #97794B | #A66A62 |
| neo-rice | #5E7D55 | #8F7339 | #A04A42 |
| minimal | #567D68 | #8F7A4E | #A05F55 |

语义色在卡片底上的对比度均 ≥3:1，供状态图标、徽章、粗体小字使用；
成段的错误说明文字仍用 `--ink-1`，错误底色用 `--err` 的低透明度（≤12%）薄染。

## 三、字体栈

- 无衬线（莫兰迪/极简默认）：
  `"PingFang SC","HarmonyOS Sans SC","Source Han Sans SC","Noto Sans SC","Microsoft YaHei",system-ui,-apple-system,sans-serif`
- 衬线（新中式标题与正文）：
  `"Noto Serif SC","Source Han Serif SC","Songti SC","SimSun",serif`
- 莫兰迪族随机到"衬线标题"档时：标题用衬线、正文仍用无衬线，形成编辑感。

## 四、每族工艺细则

### 莫兰迪（6 套）
- 圆角 8–26px 三档，阴影 none/hairline/soft 随机，但同一项目只用一档。
- 彩色只出现在：实心按钮（brand-deep 底）、激活态（brand-soft 底）、标签、图表数据点、插画。
- 大面积背景永远是 bg-page/bg-card；brand-soft 可用于区块薄染（如 hero 侧栏）。
- 适合：SaaS 后台、企业门户、工具类产品、登录页。

### 新中式（5 套）
- 标题必须衬线 + 2–4px 字距；正文衬线，行高 1.8–1.9。
- 卡片双细线：`border:1px solid var(--line); outline:1px solid var(--line); outline-offset:-6px;`
- 圆角 0–10px（庄重），阴影默认 none，用描边分层。
- 点缀色（绛/赭/黛）只作印章式小块：徽标、序号、引用竖线、关键词底纹。
- 区块间距取三族中最大（96–128px），像书籍的章节呼吸。
- 适合：文化/茶/地产/政务品牌站、企业官网、请柬、报告封面。

### 极简留白（3 套）
- 白卡片浮在纸灰底上，阴影极轻或纯描边；信息密度可以更低。
- brand 饱和度刻意压低（S≈0.06–0.14），靠版式与留白立气质，不靠颜色。
- 适合：作品集、文档站、阅读器、设置页等"内容即界面"的场景。

## 五、新增预设的硬约束

1. `brand-deep`：白字对比 ≥4.5 且其字在 `brand-soft` 上 ≥4.5（两条件都卡，取更深者）。
2. 彩色饱和度：brand/accent S ≤0.35；语义色 S ≤0.48 且在卡片底对比 ≥3.0。
3. 同族中性底不可混用（宣纸底配莫兰迪圆角阴影会立刻"出戏"）。
4. 改完跑 `verify_style.py` 对着新模板的 preview 页自检一遍。

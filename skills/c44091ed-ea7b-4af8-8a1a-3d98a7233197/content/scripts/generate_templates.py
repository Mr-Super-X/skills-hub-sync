#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_templates.py — 素雅系 UI 风格模板随机生成器（my-morandi-ui-1 技能配套脚本）

随机生成 3 套候选风格模板（莫兰迪 / 新中式 / 极简留白），输出：
  preview-all.html   三套并排对比页（给用户选型用）
  preview-N.html     每套的完整落地示例页（导航/首屏/色板/卡片/表单/表格/页脚）
  tokens-N.json      每套的设计 token（可直接作为项目 style-tokens.json）

用法：
  python3 generate_templates.py --out ./ui-templates --seed 42
  python3 generate_templates.py --exclude 雾松,霁青      # 重抽时排除上次候选
  python3 generate_templates.py --families morandi,neo   # 只在指定风格族内随机
  python3 generate_templates.py --dump-palettes          # 打印全部预设色板(Markdown)

仅依赖 Python 标准库。
"""
import argparse
import json
import os
import random

# ============================================================
# 一、色板库（已经 tune_palettes.py 按 WCAG 对比度调优）
# ============================================================
NEUTRALS = {
    'morandi-warm': {'bg-page': '#EFEBE5', 'bg-card': '#F8F6F2', 'bg-field': '#F3F0EA',
                     'ink-1': '#3C403D', 'ink-2': '#6E7169', 'ink-3': '#A5A79F',
                     'line': '#E2DDD3', 'line-strong': '#CFC8BC', 'bg-inverse': '#43473F'},
    'morandi-cool': {'bg-page': '#ECEEEA', 'bg-card': '#F7F8F6', 'bg-field': '#F0F2EF',
                     'ink-1': '#363C3C', 'ink-2': '#666D6B', 'ink-3': '#9FA6A2',
                     'line': '#DDE1DB', 'line-strong': '#C8CFC8', 'bg-inverse': '#3E4543'},
    'neo-rice':     {'bg-page': '#F8F5EC', 'bg-card': '#FCFAF3', 'bg-field': '#F3EFE2',
                     'ink-1': '#3A3A35', 'ink-2': '#6B6A5E', 'ink-3': '#A9A697',
                     'line': '#E2DCC8', 'line-strong': '#CDC5AC', 'bg-inverse': '#3E4238'},
    'minimal':      {'bg-page': '#F6F6F4', 'bg-card': '#FFFFFF', 'bg-field': '#F1F1EF',
                     'ink-1': '#333638', 'ink-2': '#66696C', 'ink-3': '#A3A6A8',
                     'line': '#E4E4E1', 'line-strong': '#CFD0CC', 'bg-inverse': '#2E3134'},
}

SEMANTICS = {
    'morandi-warm': {'ok': '#5E8168', 'warn': '#97794B', 'err': '#A96A60'},
    'morandi-cool': {'ok': '#527C6F', 'warn': '#97794B', 'err': '#A66A62'},
    'neo-rice':     {'ok': '#5E7D55', 'warn': '#8F7339', 'err': '#A04A42'},
    'minimal':      {'ok': '#567D68', 'warn': '#8F7A4E', 'err': '#A05F55'},
}

FAMILIES = {
    'morandi': {'label': '莫兰迪', 'blurb': '低饱和灰调彩色，温柔克制，现代通用'},
    'neo':     {'label': '新中式', 'blurb': '宣纸底 × 传统色，宋体排印，疏朗留白'},
    'minimal': {'label': '极简留白', 'blurb': '近中性灰白 + 单一克制主色，安静高级'},
}

PRESETS = {
    # —— 莫兰迪 ——
    '雾松': dict(family='morandi', base='morandi-warm', brand='#87A08E', soft='#E7EEE7', deep='#576E60',
               accent='#A78D9C', accent_soft='#EEE8EC', blurb='灰绿 × 暖灰，雨后松林般的安静与克制'),
    '霁青': dict(family='morandi', base='morandi-cool', brand='#7E97AC', soft='#E5EDF2', deep='#4F6A84',
               accent='#B08D85', accent_soft='#F3E9E6', blurb='雾蓝 × 灰，天光初霁的清透与冷静'),
    '暮山': dict(family='morandi', base='morandi-warm', brand='#958BA6', soft='#ECE9F1', deep='#655C7B',
               accent='#8CA08E', accent_soft='#E7EEE7', blurb='灰紫 × 米灰，暮色山岚的温柔与浪漫'),
    '陶土': dict(family='morandi', base='morandi-warm', brand='#B08D85', soft='#F3E9E6', deep='#7E6159',
               accent='#7E97AC', accent_soft='#E5EDF2', blurb='陶粉 × 雾蓝，手作陶器的温润与暖意'),
    '燕麦': dict(family='morandi', base='morandi-warm', brand='#9C9176', soft='#EFEADB', deep='#665D45',
               accent='#7E97AC', accent_soft='#E5EDF2', blurb='燕麦米棕 × 暖灰，牛奶咖啡般的松弛日常'),
    '灰桉': dict(family='morandi', base='morandi-cool', brand='#84A09B', soft='#E4EEEC', deep='#4F6E6A',
               accent='#B08D85', accent_soft='#F3E9E6', blurb='灰绿青瓷调 × 冷灰，桉树叶的清冽透气'),
    # —— 新中式 ——
    '黛青': dict(family='neo', base='neo-rice', brand='#46586E', soft='#E5EAEF', deep='#35465C',
               accent='#A85751', accent_soft='#F2E6E4', blurb='宣纸 × 黛青，远山如黛，绛色点印'),
    '松烟': dict(family='neo', base='neo-rice', brand='#5D7266', soft='#E6EDE7', deep='#42554A',
               accent='#9A6B4F', accent_soft='#F1E9E0', blurb='松绿 × 赭石，松烟墨色里的书房气'),
    '绛纱': dict(family='neo', base='neo-rice', brand='#A85751', soft='#F2E6E4', deep='#7C3E39',
               accent='#46586E', accent_soft='#E5EAEF', blurb='绛红 × 黛蓝，一匹绛纱的端庄与热烈'),
    '赭陶': dict(family='neo', base='neo-rice', brand='#9A6B4F', soft='#F1E9E0', deep='#6E4A36',
               accent='#5D7266', accent_soft='#E6EDE7', blurb='赭陶 × 松绿，茶陶器物的温厚朴拙'),
    '竹月': dict(family='neo', base='neo-rice', brand='#6B7F5E', soft='#E9EFE3', deep='#4C5F40',
               accent='#A85751', accent_soft='#F2E6E4', blurb='竹青 × 月白，竹影扫阶的清逸'),
    # —— 极简 ——
    '素笺': dict(family='minimal', base='minimal', brand='#5F6B62', soft='#E8ECE8', deep='#45524A',
               accent='#A78D9C', accent_soft='#EEE8EC', blurb='纸白 × 灰绿，一页素笺的克制'),
    '云灰': dict(family='minimal', base='minimal', brand='#5E6D7C', soft='#E6EBF0', deep='#445466',
               accent='#B08D85', accent_soft='#F3E9E6', blurb='纸白 × 云灰蓝，阴天云层的静'),
    '宣石': dict(family='minimal', base='minimal', brand='#7B776C', soft='#EFEDE5', deep='#57544A',
               accent='#8CA08E', accent_soft='#E7EEE7', blurb='纸白 × 宣石灰，枯山水式的素净'),
}

SANS = '"PingFang SC","HarmonyOS Sans SC","Source Han Sans SC","Noto Sans SC","Microsoft YaHei",system-ui,-apple-system,sans-serif'
SERIF = '"Noto Serif SC","Source Han Serif SC","Songti SC","SimSun",serif'

# ============================================================
# 二、随机维度
# ============================================================
DENSITY = {'morandi': [72, 88, 104], 'neo': [96, 112, 128], 'minimal': [104, 120, 136]}
CARD_PAD = {'morandi': [22, 24, 28], 'neo': [24, 28, 32], 'minimal': [22, 26, 30]}
RADII = {'morandi': [(10, 16, 24), (8, 14, 22), (12, 18, 26)],
         'neo': [(0, 2, 6), (2, 4, 8), (2, 6, 10)],
         'minimal': [(6, 12, 20), (4, 10, 16), (8, 14, 22)]}
SHADOWS = {'morandi': ['none', 'hairline', 'soft'],
           'neo': ['none', 'none', 'hairline'],
           'minimal': ['hairline', 'hairline', 'soft']}

TOKEN_ORDER = ['bg-page', 'bg-card', 'bg-field', 'bg-inverse', 'ink-1', 'ink-2', 'ink-3',
               'line', 'line-strong', 'brand', 'brand-deep', 'brand-soft',
               'accent', 'accent-soft', 'ok', 'warn', 'err',
               'font-head', 'font-body', 'radius-sm', 'radius-md', 'radius-lg',
               'shadow-1', 'shadow-2', 'space-2', 'space-3', 'space-4', 'space-5',
               'space-card', 'space-section', 'dur', 'ease']


def shadow_pair(profile, ink):
    if profile == 'none':
        return ('none', '0 10px 26px -18px rgba(%s,.20)' % ink)
    if profile == 'hairline':
        return ('0 1px 2px rgba(%s,.06)' % ink, '0 12px 28px -18px rgba(%s,.22)' % ink)
    return ('0 2px 8px rgba(%s,.06)' % ink, '0 16px 36px -18px rgba(%s,.25)' % ink)


def hex2rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def build_template(name, rng, roll):
    p = PRESETS[name]
    fam = p['family']
    n = dict(NEUTRALS[p['base']])
    sem = SEMANTICS[p['base']]
    section = rng.choice(DENSITY[fam])
    card = rng.choice(CARD_PAD[fam])
    r_sm, r_md, r_lg = rng.choice(RADII[fam])
    shadow = rng.choice(SHADOWS[fam])
    sh1, sh2 = shadow_pair(shadow, '60,63,60')
    if fam == 'neo':
        f_head, f_body = SERIF, SERIF
    elif fam == 'minimal':
        f_head, f_body = SANS, SANS
    else:
        f_head = SERIF if rng.random() < 0.5 else SANS
        f_body = SANS

    tokens = dict(n)
    tokens.update({
        'brand': p['brand'], 'brand-deep': p['deep'], 'brand-soft': p['soft'],
        'accent': p['accent'], 'accent-soft': p['accent_soft'],
        'ok': sem['ok'], 'warn': sem['warn'], 'err': sem['err'],
        'font-head': f_head, 'font-body': f_body,
        'radius-sm': '%dpx' % r_sm, 'radius-md': '%dpx' % r_md, 'radius-lg': '%dpx' % r_lg,
        'shadow-1': sh1, 'shadow-2': sh2,
        'space-2': '8px', 'space-3': '12px', 'space-4': '16px', 'space-5': '24px',
        'space-card': '%dpx' % card, 'space-section': '%dpx' % section,
        'dur': '.28s', 'ease': 'cubic-bezier(.25,.46,.45,.94)',
    })
    return {
        'template': name, 'family': fam, 'family_label': FAMILIES[fam]['label'],
        'blurb': p['blurb'], 'seed': None, 'roll': roll, 'tokens': tokens,
    }


def tokens_css(tokens):
    return '\n'.join('  --%s: %s;' % (k, tokens[k]) for k in TOKEN_ORDER)


def tokens_json(t):
    return json.dumps({
        'template': t['template'], 'family': t['family'], 'family_label': t['family_label'],
        'blurb': t['blurb'], 'seed': t['seed'], 'roll': t['roll'],
        'notes': [
            '本文件是项目唯一风格源：所有 UI 颜色/圆角/阴影/间距一律引用 tokens，禁止自创色值。',
            '实心按钮 = --brand-deep 底 + 白字；浅色按钮 = --brand-soft 底 + --brand-deep 字。',
            '强调色 --accent 只作点缀（标签/插画/数据高亮），面积 ≤ 10%。',
            '正文文字用 --ink-1，辅助说明用 --ink-2；禁用纯黑 #000。',
            '正文字号 ≥ 14px，行高 1.7；卡片内边距 ≥ --space-card；区块间距用 --space-section。',
        ] + (['新中式族：标题一律衬线字体（--font-head），卡片可用双细线（outline 内缩）营造装帧感。']
             if t['family'] == 'neo' else []),
        'tokens': {k: t['tokens'][k] for k in TOKEN_ORDER},
        'css': ':root{\n' + tokens_css(t['tokens']) + '\n}',
    }, ensure_ascii=False, indent=2)


# ============================================================
# 三、预览页构建
# ============================================================
PAGE_CSS = """:root{
__TOKENS__
}
*{margin:0;padding:0;box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{background:var(--bg-page);color:var(--ink-1);font-family:var(--font-body);
     line-height:1.75;font-size:15.5px;-webkit-font-smoothing:antialiased}
a{color:var(--brand-deep)}
.wrap{max-width:1060px;margin:0 auto;padding:0 32px}
.nav{display:flex;align-items:center;gap:28px;padding:22px 0;border-bottom:1px solid var(--line)}
.logo{display:flex;align-items:center;gap:11px;font-family:var(--font-head);font-weight:600;font-size:17px;letter-spacing:1px}
.logo .mark{width:36px;height:36px;border-radius:var(--radius-sm);background:var(--brand-deep);color:#fff;display:grid;place-items:center;font-size:16px}
.nav .links{display:flex;gap:24px;margin-left:auto;font-size:14px}
.nav .links a{color:var(--ink-2);text-decoration:none;transition:color var(--dur) var(--ease)}
.nav .links a:hover{color:var(--brand-deep)}
.nav .mini{background:var(--brand-soft);color:var(--brand-deep);border-radius:var(--radius-sm);padding:7px 16px;font-size:13px;text-decoration:none}
.hero{padding:calc(var(--space-section)*.8) 0 calc(var(--space-section)*.5)}
.kicker{display:inline-flex;align-items:center;gap:8px;font-size:12.5px;letter-spacing:2px;color:var(--brand-deep);background:var(--brand-soft);border-radius:999px;padding:5px 15px}
.hero h1{font-family:var(--font-head);font-size:clamp(32px,4.4vw,50px);line-height:1.34;letter-spacing:1px;margin:24px 0 18px;font-weight:600}
.hero>p{color:var(--ink-2);font-size:16.5px;max-width:30em}
.cta{display:flex;gap:14px;margin-top:36px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;border-radius:var(--radius-md);padding:12px 30px;font-size:15px;cursor:pointer;font-family:var(--font-body);transition:all var(--dur) var(--ease);text-decoration:none;border:1px solid transparent}
.btn-solid{background:var(--brand-deep);color:#fff;border-color:var(--brand-deep)}
.btn-solid:hover{filter:brightness(1.1);transform:translateY(-1px);box-shadow:var(--shadow-2)}
.btn-ghost{background:transparent;color:var(--brand-deep);border-color:var(--line-strong)}
.btn-ghost:hover{border-color:var(--brand);background:var(--brand-soft)}
.chips{display:flex;gap:10px;flex-wrap:wrap;margin-top:32px}
.chip{font-size:12.5px;color:var(--ink-2);border:1px solid var(--line);background:var(--bg-card);border-radius:999px;padding:5px 14px}
.chip b{color:var(--brand-deep);font-weight:600}
.section{padding:calc(var(--space-section)*.42) 0}
.sec-head{margin-bottom:34px}
.eyebrow{font-size:12.5px;letter-spacing:3px;color:var(--brand-deep);font-weight:600}
.sec-head h2{font-family:var(--font-head);font-size:27px;font-weight:600;letter-spacing:1px;margin-top:8px}
.sec-head p{color:var(--ink-2);margin-top:6px;font-size:14.5px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}
.card{background:var(--bg-card);border:1px solid var(--line);border-radius:var(--radius-lg);padding:var(--space-card);transition:all var(--dur) var(--ease)}
.card:hover{transform:translateY(-3px);box-shadow:var(--shadow-2);border-color:var(--line-strong)}
.card .ic{width:42px;height:42px;border-radius:var(--radius-sm);background:var(--brand-soft);color:var(--brand-deep);display:grid;place-items:center;margin-bottom:18px}
.card h3{font-family:var(--font-head);font-size:17px;font-weight:600;margin-bottom:8px}
.card p{font-size:13.8px;color:var(--ink-2)}
.palette{display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:14px}
.sw{border:1px solid var(--line);border-radius:var(--radius-md);overflow:hidden;background:var(--bg-card)}
.sw .c{height:60px}
.sw .m{padding:9px 12px;font-size:11.5px;color:var(--ink-2);line-height:1.5;font-family:ui-monospace,monospace}
.sw .m b{display:block;color:var(--ink-1);font-size:12px;font-weight:600;font-family:var(--font-body)}
.form-card{background:var(--bg-card);border:1px solid var(--line);border-radius:var(--radius-lg);padding:var(--space-card);max-width:660px}
.frow{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.field{margin-bottom:18px}
.field label{display:block;font-size:13px;color:var(--ink-2);margin-bottom:7px}
.field input,.field select,.field textarea{width:100%;background:var(--bg-field);border:1px solid transparent;border-radius:var(--radius-sm);padding:11px 14px;font-size:14px;color:var(--ink-1);font-family:var(--font-body);outline:none;transition:all var(--dur) var(--ease)}
.field input:focus,.field textarea:focus{background:#fff;border-color:var(--brand);box-shadow:0 0 0 4px var(--brand-soft)}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;text-align:center}
.stat .n{font-family:var(--font-head);font-size:42px;font-weight:600;color:var(--brand-deep);line-height:1.2}
.stat .l{font-size:13px;color:var(--ink-2);margin-top:6px}
table{width:100%;border-collapse:collapse;background:var(--bg-card);border:1px solid var(--line);border-radius:var(--radius-md);overflow:hidden;font-size:14px}
th{background:var(--bg-field);text-align:left;padding:12px 18px;font-size:12.5px;color:var(--ink-2);font-weight:600;letter-spacing:1px}
td{padding:13px 18px;border-top:1px solid var(--line)}
.tag{font-size:12px;padding:3px 11px;border-radius:999px;background:var(--brand-soft);color:var(--brand-deep)}
.tag.a{background:var(--accent-soft);color:var(--accent)}
.foot{margin-top:calc(var(--space-section)*.45);background:var(--bg-inverse);color:var(--bg-card);padding:42px 0;font-size:13.5px}
.foot .wrap{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;align-items:center}
.foot a{color:inherit;opacity:.75;text-decoration:none}
.badge{position:fixed;right:18px;bottom:18px;background:var(--bg-inverse);color:var(--bg-card);font-size:12px;padding:8px 15px;border-radius:999px;opacity:.94;z-index:9}
.badge a{color:inherit}
/* 新中式族：双细线装帧感 + 更大字距 */
.fam-neo .card,.fam-neo .form-card{outline:1px solid var(--line);outline-offset:-6px}
.fam-neo .hero h1{letter-spacing:4px}
.fam-neo .sec-head h2{letter-spacing:3px}
.fam-neo .logo{letter-spacing:3px}
@media(max-width:860px){.grid3{grid-template-columns:1fr}.frow{grid-template-columns:1fr}
.nav .links{display:none}.stats{grid-template-columns:1fr;gap:30px}.wrap{padding:0 22px}}"""

SWATCH_KEYS = [('brand', '主色 brand'), ('brand-deep', '深主色 brand-deep'), ('brand-soft', '浅主色 brand-soft'),
               ('accent', '点缀 accent'), ('bg-page', '页面底 bg-page'), ('bg-card', '卡片底 bg-card'),
               ('bg-field', '输入底 bg-field'), ('ink-1', '正文 ink-1'), ('ink-2', '辅助 ink-2'),
               ('line', '描边 line'), ('bg-inverse', '深底 bg-inverse'), ('ok', '成功 ok')]

ICONS = [
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5v5l3 2"/></svg>',
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 4.6-3 7.6-7 9-4-1.4-7-4.4-7-9V6l7-3Z"/><path d="M9.4 12.2l1.9 1.9 3.6-3.7"/></svg>',
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="10" width="16" height="10" rx="2"/><path d="M8 10V7.5a4 4 0 0 1 8 0V10"/></svg>',
]


def build_preview(t, idx, total):
    tk = t['tokens']
    fam_cls = 'fam-neo' if t['family'] == 'neo' else ''
    swatches = '\n'.join(
        '<div class="sw"><div class="c" style="background:%s"></div>'
        '<div class="m"><b>%s</b>%s</div></div>' % (tk[k], label, tk[k])
        for k, label in SWATCH_KEYS)
    rows = ''
    for no, cust, amt, st, cls in [('QY-2081', '林晚科技', '¥12,800', '已完成', ''),
                                   ('QY-2079', '南山文化', '¥3,450', '进行中', 'a'),
                                   ('QY-2076', '北屿设计', '¥880', '待支付', 'a'),
                                   ('QY-2071', '青梧贸易', '¥22,000', '已完成', '')]:
        rows += ('<tr><td>%s</td><td>%s</td><td>%s</td>'
                 '<td><span class="tag %s">%s</span></td></tr>' % (no, cust, amt, cls, st))
    feats = [
        (ICONS[0], '就近接入', '全球 28 个边缘节点自动选路，会话就近终结，平均延迟低至 120ms。'),
        (ICONS[1], '端到端加密', '传输与存储全链路加密，密钥由你掌握，敏感数据分钟级擦除。'),
        (ICONS[2], '细粒度权限', '角色、部门、字段三级授权模型，一次配置，全端生效。'),
    ]
    cards = '\n'.join('<div class="card"><div class="ic">%s</div><h3>%s</h3><p>%s</p></div>'
                      % (ic, h, d) for ic, h, d in feats)
    html_ = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>模板预览 · __NAME__</title>
<style>
__PAGE_CSS__
</style>
</head>
<body class="__FAM__">
<nav class="nav"><div class="wrap" style="display:flex;align-items:center;gap:28px;width:100%">
  <div class="logo"><span class="mark">青</span>青屿 QINGYU</div>
  <div class="links"><a href="#">产品</a><a href="#">方案</a><a href="#">文档</a><a href="#">关于</a></div>
  <a class="mini" href="#">控制台</a>
</div></nav>

<header class="hero"><div class="wrap">
  <span class="kicker">全新 3.0 · 现已发布</span>
  <h1>让每一次协作，<br/>从容不迫</h1>
  <p>面向成长型团队的协作平台。信息有序流转，进度一目了然，团队把时间留给真正重要的事。</p>
  <div class="cta"><a class="btn btn-solid" href="#">立即开始</a><a class="btn btn-ghost" href="#">了解更多</a></div>
  <div class="chips"><span class="chip"><b>28</b> 个边缘节点</span><span class="chip">端到端加密</span><span class="chip"><b>99.99%</b> 可用性</span><span class="chip">30 天免费试用</span></div>
</div></header>

<section class="section"><div class="wrap">
  <div class="sec-head"><span class="eyebrow">PALETTE</span><h2>本模板色板</h2><p>选型通过后，以下 token 即项目唯一配色来源。</p></div>
  <div class="palette">__SWATCHES__</div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head"><span class="eyebrow">FEATURES</span><h2>为认真做事的团队而建</h2><p>三个核心能力，覆盖协作的主要场景。</p></div>
  <div class="grid3">__CARDS__</div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head"><span class="eyebrow">FORM</span><h2>联系我们</h2><p>表单控件在同一套 token 下自动获得统一的观感。</p></div>
  <div class="form-card">
    <div class="frow">
      <div class="field"><label>姓名</label><input placeholder="怎么称呼你"/></div>
      <div class="field"><label>邮箱</label><input placeholder="name@company.com"/></div>
    </div>
    <div class="field"><label>团队规模</label><select><option>1–15 人</option><option>16–60 人</option><option>60 人以上</option></select></div>
    <div class="field"><label>想解决的问题</label><textarea rows="3" placeholder="简单描述你的场景（选填）"></textarea></div>
    <a class="btn btn-solid" href="#">提交</a>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head"><span class="eyebrow">DATA</span><h2>数字与表格</h2><p>数据展示同样遵循低饱和与留白节律。</p></div>
  <div class="stats">
    <div class="stat"><div class="n">99.99%</div><div class="l">全年可用性</div></div>
    <div class="stat"><div class="n">120ms</div><div class="l">平均响应延迟</div></div>
    <div class="stat"><div class="n">300万+</div><div class="l">开发者选择</div></div>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head"><span class="eyebrow">TABLE</span><h2>最近订单</h2></div>
  <table><thead><tr><th>订单号</th><th>客户</th><th>金额</th><th>状态</th></tr></thead><tbody>__ROWS__</tbody></table>
</div></section>

<footer class="foot"><div class="wrap">
  <span>© 2026 青屿 QINGYU · 让协作从容不迫</span>
  <span><a href="#">隐私政策</a> · <a href="#">服务条款</a> · <a href="#">帮助中心</a></span>
</div></footer>

<div class="badge">模板 __IDX__/__TOTAL__ · __NAME__ · <a href="preview-all.html">返回对比</a></div>
</body></html>"""
    html_ = (html_.replace('__PAGE_CSS__', PAGE_CSS.replace('__TOKENS__', tokens_css(tk)))
             .replace('__FAM__', fam_cls).replace('__SWATCHES__', swatches)
             .replace('__CARDS__', cards).replace('__ROWS__', rows)
             .replace('__NAME__', t['template']).replace('__IDX__', str(idx))
             .replace('__TOTAL__', str(total)))
    return html_


def build_all_previews(templates):
    cards = []
    for i, t in enumerate(templates, 1):
        tk = t['tokens']
        dots = ''.join('<span style="width:26px;height:26px;border-radius:50%%;display:inline-block;'
                       'background:%s;border:1px solid rgba(0,0,0,.08)"></span>' % tk[k]
                       for k in ('brand', 'brand-deep', 'accent', 'brand-soft'))
        cards.append("""
      <a class="cand" href="preview-%d.html" style="text-decoration:none">
        <div class="idx">%02d</div>
        <div class="nm">%s</div>
        <div class="fam">%s · %s</div>
        <p class="blurb">%s</p>
        <div class="dots">%s</div>
        <div class="mini">
          <span class="b1" style="background:%s;color:#fff">主按钮</span>
          <span class="b2" style="background:%s;color:%s;border:1px solid %s">次按钮</span>
          <span class="inp" style="background:%s;color:%s">输入框占位…</span>
          <span class="tg" style="background:%s;color:%s">标签</span>
        </div>
        <div class="go">查看完整预览 →</div>
      </a>""" % (
            i, i, t['template'], t['family_label'], t['template'], t['blurb'], dots,
            tk['brand-deep'], tk['brand-soft'], tk['brand-deep'], tk['line'],
            tk['bg-field'], tk['ink-3'], tk['accent-soft'], tk['accent']))
    return ("""<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>三套候选风格 · 请选型</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
:root{--bg-page:#F1EFEA;--bg-card:#FBFAF7;--bg-field:#E7E3DA;--ink-1:#3A3D3B;--ink-2:#6B6E66;--ink-3:#84877F;
--line:#E2DDD2;--line-strong:#CBC4B4;--brand:#4A4E48;--brand-deep:#3A3D3B;--brand-soft:#E9E6DE;
--accent:#84877F;--accent-soft:#ECEAE3;--ok:#5E8168;--warn:#97794B;--err:#A96A60;
--font-head:%s;--font-body:%s;--radius-sm:8px;--radius-md:12px;--radius-lg:18px;
--shadow-1:0 1px 2px rgba(58,61,59,.05);--shadow-2:0 16px 34px -20px rgba(58,61,59,.24);
--space-section:88px;--space-card:26px;--dur:.25s;--ease:cubic-bezier(.25,.46,.45,.94)}
body{background:var(--bg-page);color:var(--ink-1);font-family:var(--font-body);line-height:1.7;padding:48px 28px 64px}
.head{max-width:1080px;margin:0 auto 34px}
.head h1{font-size:26px;letter-spacing:1px}
.head p{color:var(--ink-2);font-size:14px;margin-top:8px}
.head code{background:var(--bg-field);border-radius:6px;padding:2px 8px;font-size:12.5px;color:var(--ink-1)}
.grid{max-width:1080px;margin:0 auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:22px}
.cand{background:var(--bg-card);border:1px solid var(--line);border-radius:var(--radius-lg);padding:26px 24px;display:block;transition:all var(--dur) var(--ease)}
.cand:hover{transform:translateY(-4px);box-shadow:0 18px 40px -22px rgba(58,61,59,.26);border-color:#CBC4B4}
.idx{font-size:12px;letter-spacing:3px;color:var(--ink-3)}
.nm{font-size:26px;font-weight:600;margin-top:6px;letter-spacing:2px;color:var(--ink-1)}
.fam{font-size:13px;color:var(--ink-2);margin-top:3px}
.blurb{font-size:13.5px;color:var(--ink-2);margin-top:10px;min-height:44px}
.dots{display:flex;gap:8px;margin:14px 0 18px}
.mini{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:12.5px}
.mini span{border-radius:8px;padding:6px 13px}
.inp{border:1px solid #E2DDD2;flex:1;min-width:120px}
.go{margin-top:18px;font-size:13.5px;color:var(--ink-1);font-weight:600}
.foot{max-width:1080px;margin:30px auto 0;font-size:13px;color:var(--ink-2)}
</style></head>
<body>
<div class="head">
  <h1>三套候选风格 · 请选型</h1>
  <p>随机种子 <code>__SEED__</code> · 本次候选：%s 　点击卡片查看完整预览；不满意可让助手「重新随机」，将自动排除本轮候选。</p>
</div>
<div class="grid">%s</div>
<p class="foot">选型回复示例：「选 2 · 霁青」或「都不满意，换一批（不要再出绿色系）」。</p>
</body></html>""" % (
        SANS, SANS, ' / '.join('%s（%s）' % (t['template'], t['family_label']) for t in templates),
        '\n'.join(cards))).replace('__SEED__', str(templates[0]['seed']))


# ============================================================
# 四、CLI
# ============================================================
def main():
    ap = argparse.ArgumentParser(description='素雅系 UI 风格模板随机生成器')
    ap.add_argument('--out', default='./ui-templates', help='输出目录')
    ap.add_argument('--seed', type=int, default=None, help='随机种子（重抽时换一个）')
    ap.add_argument('--count', type=int, default=3, help='生成模板数量（默认 3）')
    ap.add_argument('--families', default='', help='限定风格族，逗号分隔：morandi,neo,minimal')
    ap.add_argument('--exclude', default='', help='排除的模板名，逗号分隔（重抽时排除上一轮候选）')
    ap.add_argument('--dump-palettes', action='store_true', help='打印全部预设色板（Markdown）并退出')
    args = ap.parse_args()

    if args.dump_palettes:
        print('| 模板 | 风格族 | 气质 | brand | brand-deep | brand-soft | accent | 页面底 |')
        print('|---|---|---|---|---|---|---|---|')
        for n, p in PRESETS.items():
            t = build_template(n, random.Random(0), 1)
            tk = t['tokens']
            print('| %s | %s | %s | %s | %s | %s | %s | %s |' % (
                n, FAMILIES[p['family']]['label'], p['blurb'],
                tk['brand'], tk['brand-deep'], tk['brand-soft'], tk['accent'], tk['bg-page']))
        return

    seed = args.seed if args.seed is not None else random.randint(1, 99999)
    rng = random.Random(seed)
    fams = [f.strip() for f in args.families.split(',') if f.strip()] or list(FAMILIES)
    for f in fams:
        if f not in FAMILIES:
            raise SystemExit('未知风格族: %s（可选 morandi / neo / minimal）' % f)
    excl = [e.strip() for e in args.exclude.split(',') if e.strip()]
    pool = [n for n, p in PRESETS.items() if p['family'] in fams and n not in excl]
    if len(pool) < args.count:
        raise SystemExit('可用候选不足 %d 套（排除后仅剩 %s），请放宽 --exclude / --families。' % (args.count, pool))

    chosen = rng.sample(pool, args.count)
    templates = [build_template(n, rng, i + 1) for i, n in enumerate(chosen)]
    for t in templates:
        t['seed'] = seed

    os.makedirs(args.out, exist_ok=True)
    for i, t in enumerate(templates, 1):
        with open(os.path.join(args.out, 'preview-%d.html' % i), 'w', encoding='utf-8') as f:
            f.write(build_preview(t, i, len(templates)))
        with open(os.path.join(args.out, 'tokens-%d.json' % i), 'w', encoding='utf-8') as f:
            f.write(tokens_json(t))
    with open(os.path.join(args.out, 'preview-all.html'), 'w', encoding='utf-8') as f:
        f.write(build_all_previews(templates))

    print('已生成 %d 套候选风格 → %s' % (len(templates), os.path.abspath(args.out)))
    print('随机种子: %d（重抽时可换 seed 或用 --exclude 排除本轮候选）' % seed)
    print('-' * 72)
    for i, t in enumerate(templates, 1):
        tk = t['tokens']
        print(' %d. %s（%s · %s）主色 %s / 深色 %s | 圆角 %s | 区距 %s | 阴影 %s' % (
            i, t['template'], t['family_label'], t['template'], tk['brand'], tk['brand-deep'],
            tk['radius-md'], tk['space-section'],
            '无' if tk['shadow-1'] == 'none' else ('细影' if '1px' in tk['shadow-1'] else '软影')))
        print('    %s' % t['blurb'])
    print('-' * 72)
    print('请用户打开 preview-all.html 选型；选定后执行：')
    print('  cp tokens-N.json <项目>/style-tokens.json   # N 为用户选中的编号')


if __name__ == '__main__':
    main()

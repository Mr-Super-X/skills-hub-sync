# -*- coding: utf-8 -*-
"""tune_palettes.py — 调优 my-morandi-ui-1 技能的三族色板。
对每个预设检查 WCAG 对比度硬指标，不达标自动加深 deep/ink 直到通过，
最终打印可直接固化进 generate_templates.py 的色板数据。"""
import colorsys, json

def hex2rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))

def rgb2hex(rgb):
    return '#' + ''.join('%02X' % round(c * 255) for c in rgb)

def lum(h):
    r, g, b = hex2rgb(h)
    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)

def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def darken(h, ratio):
    r, g, b = hex2rgb(h)
    return rgb2hex((r * (1 - ratio), g * (1 - ratio), b * (1 - ratio)))

def hsl(h):
    r, g, b = hex2rgb(h)
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    return round(hh * 360), round(ss, 3), round(ll, 3)

def fix(fg, bg, target=4.5, name=''):
    """fg 不达标则按 4% 步长加深，返回 (final_hex, passed, contrast)"""
    c = contrast(fg, bg)
    cur = fg
    for _ in range(15):
        if contrast(cur, bg) >= target:
            return cur, True, contrast(cur, bg)
        cur = darken(cur, 0.04)
    return cur, contrast(cur, bg) >= target, contrast(cur, bg)

# ---------------- 中性底（各族共用基底） ----------------
NEUTRALS = {
    'morandi-warm': {'bg-page':'#EFEBE5','bg-card':'#F8F6F2','bg-field':'#F3F0EA',
                     'ink-1':'#3C403D','ink-2':'#6E7169','ink-3':'#A5A79F',
                     'line':'#E2DDD3','line-strong':'#CFC8BC','bg-inverse':'#43473F'},
    'morandi-cool': {'bg-page':'#ECEEEA','bg-card':'#F7F8F6','bg-field':'#F0F2EF',
                     'ink-1':'#363C3C','ink-2':'#666D6B','ink-3':'#9FA6A2',
                     'line':'#DDE1DB','line-strong':'#C8CFC8','bg-inverse':'#3E4543'},
    'neo-rice':     {'bg-page':'#F8F5EC','bg-card':'#FCFAF3','bg-field':'#F3EFE2',
                     'ink-1':'#3A3A35','ink-2':'#6B6A5E','ink-3':'#A9A697',
                     'line':'#E2DCC8','line-strong':'#CDC5AC','bg-inverse':'#3E4238'},
    'minimal':      {'bg-page':'#F6F6F4','bg-card':'#FFFFFF','bg-field':'#F1F1EF',
                     'ink-1':'#333638','ink-2':'#66696C','ink-3':'#A3A6A8',
                     'line':'#E4E4E1','line-strong':'#CFD0CC','bg-inverse':'#2E3134'},
}

# ---------------- 彩色预设（brand / soft / deep / accent / accent-soft） ----------------
PRESETS = {
    # —— 莫兰迪 ——
    '雾松':  dict(base='morandi-warm', brand='#87A08E', soft='#E7EEE7', deep='#5F7868', accent='#A78D9C', accent_soft='#EEE8EC'),
    '霁青':  dict(base='morandi-cool', brand='#7E97AC', soft='#E5EDF2', deep='#4F6A84', accent='#B08D85', accent_soft='#F3E9E6'),
    '暮山':  dict(base='morandi-warm', brand='#958BA6', soft='#ECE9F1', deep='#655C7B', accent='#8CA08E', accent_soft='#E7EEE7'),
    '陶土':  dict(base='morandi-warm', brand='#B08D85', soft='#F3E9E6', deep='#7E6159', accent='#7E97AC', accent_soft='#E5EDF2'),
    '燕麦':  dict(base='morandi-warm', brand='#9C9176', soft='#EFEADB', deep='#665D45', accent='#7E97AC', accent_soft='#E5EDF2'),
    '灰桉':  dict(base='morandi-cool', brand='#84A09B', soft='#E4EEEC', deep='#52736E', accent='#B08D85', accent_soft='#F3E9E6'),
    # —— 新中式 ——
    '黛青':  dict(base='neo-rice', brand='#46586E', soft='#E5EAEF', deep='#35465C', accent='#A85751', accent_soft='#F2E6E4'),
    '松烟':  dict(base='neo-rice', brand='#5D7266', soft='#E6EDE7', deep='#42554A', accent='#9A6B4F', accent_soft='#F1E9E0'),
    '绛纱':  dict(base='neo-rice', brand='#A85751', soft='#F2E6E4', deep='#7C3E39', accent='#46586E', accent_soft='#E5EAEF'),
    '赭陶':  dict(base='neo-rice', brand='#9A6B4F', soft='#F1E9E0', deep='#6E4A36', accent='#5D7266', accent_soft='#E6EDE7'),
    '竹月':  dict(base='neo-rice', brand='#6B7F5E', soft='#E9EFE3', deep='#4C5F40', accent='#A85751', accent_soft='#F2E6E4'),
    # —— 极简 ——
    '素笺':  dict(base='minimal', brand='#5F6B62', soft='#E8ECE8', deep='#45524A', accent='#A78D9C', accent_soft='#EEE8EC'),
    '云灰':  dict(base='minimal', brand='#5E6D7C', soft='#E6EBF0', deep='#445466', accent='#B08D85', accent_soft='#F3E9E6'),
    '宣石':  dict(base='minimal', brand='#7B776C', soft='#EFEDE5', deep='#57544A', accent='#8CA08E', accent_soft='#E7EEE7'),
}

print('=' * 100)
results = {}
for name, p in PRESETS.items():
    n = dict(NEUTRALS[p['base']])
    brand, soft, deep = p['brand'], p['soft'], p['deep']
    # deep 只需满足两个真实使用场景，避免过度加深丢失色相感：
    # (a) deep 文字落在 soft 底（链接/激活态）≥4.5  (b) 白字落在 deep 底（实心按钮）≥4.5
    deep, ok1, c1 = fix(deep, soft, 4.5)
    while contrast('#FFFFFF', deep) < 4.5:
        deep = darken(deep, 0.04)
    # ink-2 兜底
    ink2, ok4, c4 = fix(n['ink-2'], n['bg-card'], 4.5)
    n['ink-2'] = ink2
    # 关键只读检查
    checks = {
        'ink1/page':    contrast(n['ink-1'], n['bg-page']),
        'ink1/card':    contrast(n['ink-1'], n['bg-card']),
        'ink2/card':    c4,
        'white/deep':   contrast('#FFFFFF', deep),
        'deep/soft':    contrast(deep, soft),
        'card/inverse': contrast(n['bg-card'], n['bg-inverse']),
    }
    info = {
        'deep/brand':  contrast(deep, brand),
        'white/brand': contrast('#FFFFFF', brand),   # <3 则实心 brand 按钮禁用白字，改用 deep 底
    }
    hard_fails = []
    if checks['ink1/page'] < 4.5: hard_fails.append('ink1/page')
    if checks['ink2/card'] < 4.5: hard_fails.append('ink2/card')
    if checks['white/deep'] < 4.5: hard_fails.append('white/deep')
    if checks['deep/soft'] < 4.5: hard_fails.append('deep/soft')
    sb, sa = hsl(brand)[1], hsl(p['accent'])[1]
    sat_warn = sb > 0.35 or sa > 0.35
    results[name] = dict(p, base_tokens=n, deep=deep, checks=checks,
                         brand_sat=sb, accent_sat=sa)
    flag = '✅' if not hard_fails else '❌ ' + ','.join(hard_fails)
    if sat_warn: flag += ' ⚠️sat'
    print(f"{name:.<4} {flag}  brand S={sb} accent S={sa} | " +
          ' '.join(f"{k}={v:.2f}" for k, v in checks.items()) +
          '  [info] ' + ' '.join(f"{k}={v:.2f}" for k, v in info.items()))
    if deep != p['deep']:
        print(f"      deep 自动加深: {p['deep']} → {deep}")
    if ink2 != NEUTRALS[p['base']]['ink-2']:
        print(f"      ink-2 自动加深 → {ink2}")

print('=' * 100)
out = {}
for name, r in results.items():
    t = dict(r['base_tokens'])
    t.update({'brand': r['brand'], 'brand-deep': r['deep'], 'brand-soft': r['soft'],
              'accent': r['accent'], 'accent-soft': r['accent_soft']})
    out[name] = t
print(json.dumps(out, ensure_ascii=False, indent=1))

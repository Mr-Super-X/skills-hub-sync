#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_style.py — 素雅系 UI 风格落地验证器（my-morandi-ui-1 技能配套脚本）

对交付物（HTML / CSS 文件或目录）逐文件做八项自动检查：
  1 低饱和     彩色（中亮度区）S≤0.35 通过，0.35–0.45 警告，>0.45 不通过
  2 色相族     排除语义色后彩色色相族 ≤3（60-30-10 法则）
  3 对比度     ink/背景 ≥4.5、白字/brand-deep ≥4.5、brand-deep/soft ≥4.5、语义色 ≥3.0
  4 留白节律   --space-section ≥64px、--space-card ≥20px
  5 阴影柔和   box-shadow 透明度 ≤0.30
  6 禁纯黑     不允许 #000 实色（低透明度遮罩除外）
  7 中文字体栈 font token 含 PingFang / Noto / Source Han / YaHei / Songti / SimSun 之一
  8 token 纪律 样式表中 :root 之外的裸色值 ≤20 处

说明：
  · 每个文件独立验证（每个页面应自带一套 :root token）；
    目录里含多套候选模板时，每套必须各自达标。
  · 项目落地场景：CSS 全用 var() 引用时，用 --tokens style-tokens.json 提供颜色来源。
  · 退出码：0 通过（允许警告）；1 存在不通过项。
"""
import argparse
import colorsys
import json
import os
import re
import sys

HEX_RE = re.compile(r'#([0-9a-fA-F]{3,8})\b')
COLOR_RE = re.compile(r'(#[0-9a-fA-F]{3,8}\b|rgba?\([^)]+\)|hsla?\([^)]+\))')
RGBA_RE = re.compile(r'rgba?\(([^)]+)\)')
HSLA_RE = re.compile(r'hsla?\(([^)]+)\)')
ROOT_RE = re.compile(r'(:root\s*\{[^}]*\})', re.S)
VAR_RE = re.compile(r'--([a-zA-Z0-9-]+)\s*:\s*([^;}]+)')
SHADOW_RE = re.compile(r'box-shadow\s*:\s*([^;}]+)')
STYLE_TAG_RE = re.compile(r'<style\b[^>]*>(.*?)</style>', re.S | re.I)
STYLE_ATTR_RE = re.compile(r'\sstyle="[^"]*"')
TAG_RE = re.compile(r'<[^>]+>')
CJK_FONT = re.compile(r'PingFang|HarmonyOS|Source Han|Noto (Sans|Serif) SC|Microsoft YaHei|Songti|SimSun|STSong|WenQuanYi', re.I)


# ---------- 颜色工具 ----------
def _clip(x):
    return max(0.0, min(1.0, x))


def to_rgb(token):
    token = token.strip()
    m = re.match(r'^#[0-9a-fA-F]{3,8}$', token)
    if m:
        h = token[1:]
        if len(h) in (3, 4):
            h = ''.join(c * 2 for c in h[:3])
        if len(h) not in (6, 8):
            return None
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    m = RGBA_RE.match(token)
    if m:
        parts = [p.strip() for p in m.group(1).split(',')]
        if len(parts) >= 3:
            try:
                nums = []
                for p in parts[:3]:
                    nums.append(float(p) / 100 if p.endswith('%') else float(p) / 255)
                return tuple(_clip(x) for x in nums)
            except ValueError:
                return None
    m = HSLA_RE.match(token)
    if m:
        parts = [p.strip() for p in m.group(1).replace('%', '').split(',')]
        if len(parts) >= 3:
            try:
                h = float(parts[0]) % 360 / 360
                s = _clip(float(parts[1]) / 100)
                l = _clip(float(parts[2]) / 100)
                return colorsys.hls_to_rgb(h, l, s)
            except ValueError:
                return None
    return None


def rgb2hex(rgb):
    return '#%02X%02X%02X' % tuple(round(_clip(c) * 255) for c in rgb)


def hsl_of(rgb):
    h, l, s = colorsys.rgb_to_hls(*rgb)
    return h * 360, s, l


def lum(rgb):
    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def alpha_of(token):
    m = RGBA_RE.match(token.strip())
    if m and len(m.group(1).split(',')) == 4:
        try:
            return float(m.group(1).split(',')[3])
        except ValueError:
            return 1.0
    return 1.0


# ---------- 文本处理 ----------
def collect_files(paths):
    files = []
    for p in paths:
        if os.path.isfile(p):
            files.append(p)
        elif os.path.isdir(p):
            for root, _dirs, names in os.walk(p):
                for n in sorted(names):
                    if n.lower().endswith(('.html', '.htm', '.css')):
                        files.append(os.path.join(root, n))
    return files


def norm_value(v):
    return ' '.join(v.split())


def extract_tokens(text):
    tokens = {}
    for block in ROOT_RE.findall(text):
        for k, v in VAR_RE.findall(block):
            tokens[k] = norm_value(v)
    return tokens


def stylesheet_of(fname, text):
    """取样式表内容：css 文件取全文；html 取 <style> 块并去掉行内 style 属性与标签文本"""
    if fname.lower().endswith('.css'):
        return text
    css = '\n'.join(STYLE_TAG_RE.findall(text))
    return css


def html_inline_count(text):
    """HTML 行内 style / 正文里出现的裸色值（信息项）"""
    body = STYLE_TAG_RE.sub('', text)
    body = STYLE_ATTR_RE.sub(' ', body)
    body = TAG_RE.sub(' ', body)
    return len(COLOR_RE.findall(body))


# ---------- 检查 ----------
def hue_family(hue):
    return int(((hue % 360) + 15) // 30) * 30 % 360


def semantic_like(h, s, l, tokens):
    for k in ('ok', 'warn', 'err'):
        v = tokens.get(k)
        if not v:
            continue
        rgb = to_rgb(v)
        if rgb is None:
            continue
        h2, s2, l2 = hsl_of(rgb)
        dh = min(abs(h - h2), 360 - abs(h - h2))
        if dh <= 25 and abs(s - s2) <= 0.18 and abs(l - l2) <= 0.25:
            return True
    return False


def px(v):
    m = re.match(r'^([\d.]+)px$', (v or '').strip())
    return float(m.group(1)) if m else None


def check_file(fname, text, global_tokens):
    tokens = extract_tokens(text)
    for k, v in (global_tokens or {}).items():
        tokens.setdefault(k, v)
    css = stylesheet_of(fname, text)
    roots_stripped = ROOT_RE.sub('', css)

    colors, bare = {}, 0
    for m in COLOR_RE.finditer(css):
        token = m.group(0)
        if token.lower() == 'transparent':
            continue
        if alpha_of(token) < 0.15:
            continue
        rgb = to_rgb(token)
        if rgb is not None:
            colors[rgb2hex(rgb)] = True
    for m in COLOR_RE.finditer(roots_stripped):
        token = m.group(0)
        if token.lower() != 'transparent' and alpha_of(token) >= 0.15 and to_rgb(token):
            bare += 1

    lines, fail, warn = [], 0, 0

    def add(mark, msg):
        nonlocal fail, warn
        lines.append('  %s %s' % (mark, msg))
        if mark == '❌':
            fail += 1
        elif mark == '⚠️':
            warn += 1

    # [1] 低饱和（近白/近黑低色度天然豁免；语义色按功能放宽至 0.48）
    chroma, sem_set = {}, set()
    for hx in colors:
        rgb = to_rgb(hx)
        h, s, l = hsl_of(rgb)
        c_diff = max(rgb) - min(rgb)
        if s > 0.12 and c_diff > 0.08 and 0.10 <= l <= 0.92:
            chroma[hx] = (h, s, l)
            if semantic_like(h, s, l, tokens):
                sem_set.add(hx)
    worst = sorted(chroma.items(), key=lambda kv: -kv[1][1])
    bad, wn = [], []
    for hx, (h, s, l) in worst:
        cap = 0.48 if hx in sem_set else 0.35
        if s > cap + 0.10:
            bad.append((hx, s))
        elif s > cap:
            wn.append((hx, s))
    if bad:
        add('❌', '低饱和：S 超上限 → %s' % ', '.join('%s(%.2f)' % (a, b) for a, b in bad[:6]))
    elif wn:
        add('⚠️', '低饱和：略超常规上限（建议降饱和）→ %s' % ', '.join('%s(%.2f)' % (a, b) for a, b in wn[:6]))
    else:
        add('✅', '低饱和：彩色 %d 个全部达标%s' % (
            len(chroma), '，最高 %s(%.2f)' % (worst[0][0], worst[0][1][1]) if worst else ''))

    # [2] 色相族
    fams = {}
    for hx, (h, s, l) in chroma.items():
        if semantic_like(h, s, l, tokens):
            continue
        fams.setdefault(hue_family(h), []).append(hx)
    nf = len(fams)
    detail = ' '.join('%d°×%d' % (d, len(v)) for d, v in sorted(fams.items()))
    if nf <= 3:
        add('✅', '色相族：%d 族（%s）' % (nf, detail or '纯中性'))
    elif nf == 4:
        add('⚠️', '色相族：4 族（%s）— 建议收敛到 3 族以内' % detail)
    else:
        add('❌', '色相族：%d 族（%s）— 明显过杂' % (nf, detail))

    # [3] 对比度
    need = [
        ('ink-1', 'bg-page', 4.5, '正文/页面底'), ('ink-1', 'bg-card', 4.5, '正文/卡片底'),
        ('ink-2', 'bg-card', 4.5, '辅助字/卡片底'),
        ('brand-deep', '#FFFFFF', 4.5, '白字/实心按钮'), ('brand-deep', 'brand-soft', 4.5, '深主字/浅主底'),
        ('ok', 'bg-card', 3.0, 'ok/卡片底'), ('warn', 'bg-card', 3.0, 'warn/卡片底'), ('err', 'bg-card', 3.0, 'err/卡片底'),
    ]
    lows, done = [], 0
    for fk, bk, target, label in need:
        fv = tokens.get(fk) or (fk if fk.startswith('#') else None)
        bv = tokens.get(bk) or (bk if bk.startswith('#') else None)
        if not fv or not bv:
            continue
        fa, ba = to_rgb(fv), to_rgb(bv)
        if fa is None or ba is None or alpha_of(fv) < 1 or alpha_of(bv) < 1:
            continue
        done += 1
        c = contrast(fa, ba)
        if c < target:
            lows.append('%s=%.2f(<%.1f)' % (label, c, target))
    if done == 0:
        add('⚠️', '对比度：token 不足，跳过（可用 --tokens 提供）')
    elif lows:
        add('❌', '对比度：' + '，'.join(lows))
    else:
        add('✅', '对比度：%d 组组合全部达标' % done)

    # [4] 留白节律
    sp, cp = px(tokens.get('space-section')), px(tokens.get('space-card'))
    if sp is None and cp is None:
        add('⚠️', '留白：未发现 --space-section / --space-card')
    else:
        msgs, hard = [], False
        if sp is not None:
            if sp >= 64:
                msgs.append('--space-section=%dpx' % sp)
            else:
                msgs.append('--space-section=%dpx<64' % sp)
                hard = hard or sp < 48
        if cp is not None:
            if cp >= 20:
                msgs.append('--space-card=%dpx' % cp)
            else:
                msgs.append('--space-card=%dpx<20' % cp)
                hard = hard or cp < 16
        if hard:
            add('❌', '留白节律：' + '，'.join(msgs))
        elif any('<' in m for m in msgs):
            add('⚠️', '留白节律：' + '，'.join(msgs))
        else:
            add('✅', '留白节律：' + '，'.join(msgs))

    # [5] 阴影柔和
    max_a = 0.0
    for m in SHADOW_RE.finditer(css):
        for c in RGBA_RE.findall(m.group(1)):
            parts = c.split(',')
            if len(parts) == 4:
                try:
                    max_a = max(max_a, float(parts[3].strip()))
                except ValueError:
                    pass
    if max_a == 0:
        add('✅', '阴影柔和：未用阴影或纯描边风格')
    elif max_a <= 0.30:
        add('✅', '阴影柔和：最大透明度 %.2f' % max_a)
    else:
        add('❌', '阴影柔和：box-shadow 透明度 %.2f>0.30' % max_a)

    # [6] 禁纯黑
    if any(hx.upper() in ('#000000', '#000') for hx in colors):
        add('❌', '禁纯黑：发现实色 #000（应使用 --ink-1 暖黑）')
    else:
        add('✅', '禁纯黑：无实色 #000')

    # [7] 中文字体栈
    fh = tokens.get('font-head', '') + tokens.get('font-body', '')
    if not fh:
        add('⚠️', '字体：未找到 font token')
    elif CJK_FONT.search(fh):
        add('✅', '中文字体栈：含中文优先字体')
    else:
        add('❌', '字体：font token 缺少中文字体族')

    # [8] token 纪律
    inline_n = html_inline_count(text) if fname.lower().endswith(('.html', '.htm')) else 0
    if bare > 20:
        add('⚠️', 'token 纪律：样式表 :root 之外裸色值 %d 处（>20），建议收敛为 var()' % bare)
    else:
        add('✅', 'token 纪律：样式表裸色值 %d 处%s' % (
            bare, ('；行内/文本 %d 处（信息项）' % inline_n) if inline_n else ''))

    return lines, fail, warn


def main():
    ap = argparse.ArgumentParser(description='素雅系 UI 风格落地验证器')
    ap.add_argument('paths', nargs='+', help='要验证的 HTML/CSS 文件或目录')
    ap.add_argument('--tokens', default='', help='style-tokens.json（项目 var() 化后的颜色来源）')
    args = ap.parse_args()

    files = collect_files(args.paths)
    if not files:
        print('未找到可验证的 .html / .css 文件')
        sys.exit(1)

    global_tokens = {}
    if args.tokens and os.path.isfile(args.tokens):
        data = json.load(open(args.tokens, encoding='utf-8'))
        raw = data.get('tokens', data)
        global_tokens = {k.lstrip('-'): norm_value(str(v)) for k, v in raw.items()}

    print('=' * 74)
    print('my-morandi-ui-1 落地验证报告（逐文件）')
    print('=' * 74)
    total_fail = total_warn = 0
    for f in files:
        text = open(f, encoding='utf-8', errors='ignore').read()
        lines, fail, warn = check_file(f, text, global_tokens)
        total_fail += fail
        total_warn += warn
        print('◆ %s（%s）' % (os.path.relpath(f), '❌' if fail else ('⚠️' if warn else '✅')))
        print('\n'.join(lines))
        print('-' * 74)

    if total_fail:
        print('交付判定：❌ 未通过（%d 项不通过，%d 项警告）— 修复后重新验证' % (total_fail, total_warn))
        sys.exit(1)
    if total_warn:
        print('交付判定：⚠️ 有条件通过（0 项不通过，%d 项警告）— 请人工确认警告项' % total_warn)
    else:
        print('交付判定：✅ 通过 — 风格落地符合素雅系规范，可交付')
    sys.exit(0)


if __name__ == '__main__':
    main()

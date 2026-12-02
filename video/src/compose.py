"""Compose the ZZ Scent 'cara join Telegram' tutorial video (1080x1920, 30fps)."""
import math, re, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from timeline import *

FD = '/usr/share/fonts/opentype/inter/'
def F(name, size): return ImageFont.truetype(FD + name, size)
BLACK = lambda s: F('InterDisplay-Black.otf', s)
XB = lambda s: F('InterDisplay-ExtraBold.otf', s)
BOLD = lambda s: F('Inter-Bold.otf', s)
SEMI = lambda s: F('Inter-SemiBold.otf', s)
MED = lambda s: F('Inter-Medium.otf', s)

GOLD = (212, 175, 106)
GOLD2 = (243, 223, 176)
HL = (255, 214, 10)          # highlight yellow
INK = (16, 13, 10)

TIKTOK = Image.open('/root/.claude/uploads/86ab032b-c177-56e9-90c5-4fe973f0f62f/a2773698-image.jpg').convert('RGB')
CLAUDE = Image.open('shots/claude.png').convert('RGB')
TGMAIN = Image.open('shots/tgmain.png').convert('RGB')


def px(v): return v * DSF


def wrap(text, font, maxw):
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split(' '):
            cand = (line + ' ' + w).strip()
            if font.getlength(cand) <= maxw or not line:
                line = cand
            else:
                out.append(line); line = w
        out.append(line)
    return out


def fade(t, t0, t1, fin=0.25, fout=0.2):
    if t < t0 or t > t1: return 0.0
    a = ease((t - t0) / fin) if fin else 1
    b = ease((t1 - t) / fout) if fout else 1
    return min(a, b)


def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def comp(base, lay, a=1.0):
    if a <= 0: return base
    if a < 1:
        r, g, b, al = lay.split()
        al = al.point(lambda v: int(v * a))
        lay = Image.merge('RGBA', (r, g, b, al))
    return Image.alpha_composite(base, lay)


# ---------- browser chrome ----------
@lru_cache(None)
def url_bar(host, path):
    im = Image.new('RGBA', (W, BAR), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 16, W - 120, BAR - 16), 34, fill=(238, 240, 243))
    # lock
    d.rounded_rectangle((52, 46, 76, 66), 4, fill=(60, 64, 67))
    d.arc((55, 32, 73, 54), 180, 360, fill=(60, 64, 67), width=4)
    f1, f2 = SEMI(34), MED(34)
    d.text((96, 50), host, font=f1, fill=(32, 33, 36), anchor='lm')
    d.text((96 + f1.getlength(host), 50), path, font=f2, fill=(110, 114, 120), anchor='lm')
    # tabs + menu icons
    d.rounded_rectangle((W - 96, 34, W - 64, 66), 6, outline=(60, 64, 67), width=4)
    for i in range(3): d.ellipse((W - 40, 34 + i * 13, W - 32, 42 + i * 13), fill=(60, 64, 67))
    d.line((0, BAR - 1, W, BAR - 1), fill=(218, 220, 224), width=2)
    return im


def browser(host, path, page):
    im = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    im.paste(page.crop((0, 0, W, H - BAR)), (0, BAR))
    im.alpha_composite(url_bar(host, path), (0, 0))
    return im


# ---------- overlays ----------
def spotlight(base, rect, a, t, dim=0.58, radius=26):
    if a <= 0: return base
    x0, y0, x1, y1 = rect
    lay = layer(); d = ImageDraw.Draw(lay)
    if dim:
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, int(255 * dim)))
        d.rounded_rectangle(rect, radius, fill=(0, 0, 0, 0))
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.4)
    g = int(10 + 14 * pulse)
    for i in range(g, 0, -3):
        d.rounded_rectangle((x0 - i, y0 - i, x1 + i, y1 + i), radius + i, outline=HL + (int(70 * (1 - i / g) ** 2),), width=3)
    d.rounded_rectangle(rect, radius, outline=HL + (255,), width=8)
    return comp(base, lay, a)


def bubble(base, lines, anchor, a, side='below', align='center', big=None):
    """Yellow callout with pointer. lines: list of (text, font). anchor: pointer tip (x,y)."""
    if a <= 0: return base
    pad, gap = 34, 10
    ws = [f.getlength(s) for s, f in lines]
    hs = [f.size * 1.18 for s, f in lines]
    bw = max(ws) + 2 * pad
    bh = sum(hs) + gap * (len(lines) - 1) + 2 * pad - 8
    ax, ay = anchor
    if align == 'center': bx = ax - bw / 2
    elif align == 'right': bx = ax - bw + 90
    else: bx = ax - 90
    bx = max(30, min(W - 30 - bw, bx))
    slide = (1 - a) * 30
    if side == 'below': by = ay + 30 + slide
    else: by = ay - 30 - bh - slide
    lay = layer(); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((bx + 6, by + 10, bx + bw + 6, by + bh + 10), 28, fill=(0, 0, 0, 90))
    d.rounded_rectangle((bx, by, bx + bw, by + bh), 28, fill=HL + (255,))
    tip = (ax, ay + slide if side == 'below' else ay - slide)
    if side == 'below':
        d.polygon([(ax - 26, by + 2), (ax + 26, by + 2), tip], fill=HL + (255,))
    else:
        d.polygon([(ax - 26, by + bh - 2), (ax + 26, by + bh - 2), tip], fill=HL + (255,))
    y = by + pad - 4
    for (s, f), h in zip(lines, hs):
        d.text((bx + bw / 2, y), s, font=f, fill=INK + (255,), anchor='mt')
        y += h + gap
    return comp(base, lay, a)


def caption(base, step, title, sub, a, pos='bottom', top_y=None):
    if a <= 0: return base
    x0, x1 = 36, W - 36
    tw = x1 - x0 - 2 * 44
    ft, fs, fp = BLACK(64), MED(38), BLACK(30)
    tl = wrap(title, ft, tw)
    sl = wrap(sub, fs, tw) if sub else []
    h = 44 + 54 + 26 + len(tl) * 76 + (18 + len(sl) * 50 if sl else 0) + 40
    slide = (1 - a) * 50
    if pos == 'bottom':
        y0 = H - 46 - h + slide
    else:
        y0 = (top_y or BAR + 22) - slide
    lay = layer(); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0 + 4, y0 + 12, x1 + 4, y0 + h + 12), 40, fill=(0, 0, 0, 110))
    d.rounded_rectangle((x0, y0, x1, y0 + h), 40, fill=(18, 15, 11, 240), outline=GOLD + (255,), width=4)
    y = y0 + 44
    pw = fp.getlength(step) + 52
    d.rounded_rectangle((x0 + 44, y, x0 + 44 + pw, y + 54), 27, fill=GOLD + (255,))
    d.text((x0 + 44 + pw / 2, y + 28), step, font=fp, fill=INK + (255,), anchor='mm')
    y += 54 + 26
    for s in tl:
        d.text((x0 + 44, y), s, font=ft, fill=(255, 255, 255, 255)); y += 76
    if sl:
        y += 18
        for s in sl:
            d.text((x0 + 44, y), s, font=fs, fill=GOLD2 + (255,)); y += 50
    return comp(base, lay, a)


def tap(base, x, y, t, t_tap):
    """Touch indicator: finger dot appears, presses, ripples."""
    r = t - t_tap
    if r < -0.45 or r > 0.75: return base
    lay = layer(); d = ImageDraw.Draw(lay)
    appear = ease((r + 0.45) / 0.3)
    press = 1 - 0.18 * math.exp(-((r) / 0.12) ** 2)
    out = 1 - ease((r - 0.45) / 0.3) if r > 0.45 else 1
    rad = 50 * press
    al = int(230 * appear * out)
    if r >= 0:
        for k in range(2):
            rr = r - k * 0.15
            if 0 <= rr <= 0.6:
                R = 50 + 170 * ease(rr / 0.6)
                d.ellipse((x - R, y - R, x + R, y + R), outline=(255, 255, 255, int(220 * (1 - rr / 0.6))), width=10)
    d.ellipse((x - rad - 6, y - rad - 6, x + rad + 6, y + rad + 6), fill=(0, 0, 0, int(al * 0.35)))
    d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(255, 255, 255, al), outline=(40, 40, 40, al), width=4)
    return Image.alpha_composite(base, lay)


def pad(rect, p):
    x0, y0, x1, y1 = rect
    return (x0 - p, y0 - p, x1 + p, y1 + p)


# ---------- scenes ----------
@lru_cache(None)
def title_bg():
    im = TIKTOK.crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(14))
    im = ImageEnhance.Brightness(im).enhance(0.28).convert('RGBA')
    lay = layer(); d = ImageDraw.Draw(lay)
    for i in range(60):
        rr = 900 - i * 12
        d.ellipse((W / 2 - rr, 560 - rr * 0.6, W / 2 + rr, 560 + rr * 0.6), fill=GOLD + (3,))
    return Image.alpha_composite(im, lay)


def scene_title(t):
    im = title_bg().copy()
    a = ease(t / 0.5)
    lay = layer(); d = ImageDraw.Draw(lay)
    cy = 640 + (1 - a) * 40
    fp = BLACK(34)
    s = 'TUTORIAL  ·  5 LANGKAH MUDAH'
    pw = fp.getlength(s) + 60
    d.rounded_rectangle((W / 2 - pw / 2, cy, W / 2 + pw / 2, cy + 66), 33, fill=GOLD + (255,))
    d.text((W / 2, cy + 34), s, font=fp, fill=INK + (255,), anchor='mm')
    y = cy + 130
    for s, f, c in [('CARA JOIN', BLACK(118), (255, 255, 255)), ('GROUP TELEGRAM', BLACK(104), HL), ('ZZ SCENT', BLACK(118), GOLD2)]:
        d.text((W / 2, y), s, font=f, fill=c + (255,), anchor='mt'); y += f.size * 1.12
    y += 40
    for s in ['& tengok harga perfume terkini', 'guna link Claude AI kat bio TikTok kami']:
        d.text((W / 2, y), s, font=MED(44), fill=(235, 228, 214, 255), anchor='mt'); y += 62
    im = comp(im, lay, a)
    return im


TT_LINK = (46, 672, 786, 712)       # link rect in screenshot px


def tiktok_view(t):
    z = ease((t - 0.1) / 1.1)
    s = 1 + 0.32 * z
    cw, ch = W / s, H / s
    cx, cy = 416, 692
    x0 = max(0, min(W - cw, cx - cw / 2)) * z
    y0 = max(0, (cy - 0.40 * ch)) * z
    im = TIKTOK.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    def m(x, y): return ((x - int(x0)) * W / int(cw), (y - int(y0)) * H / int(ch))
    return im.convert('RGBA'), m


def scene_tiktok(t):
    lt = t - S_TIKTOK[0]
    im, m = tiktok_view(lt)
    x0, y0 = m(TT_LINK[0], TT_LINK[1]); x1, y1 = m(TT_LINK[2], TT_LINK[3])
    rect = pad((x0, y0, x1, y1), 20)
    im = spotlight(im, rect, fade(lt, 1.2, 9, 0.4), lt)
    im = bubble(im, [('INI LINK CLAUDE AI', BLACK(44)), ('Page rasmi ZZ Scent. Selamat, tekan je!', SEMI(34))],
                ((x0 + x1) / 2, rect[3] + 4), fade(lt, 1.7, 9, 0.35), 'below')
    im = caption(im, 'LANGKAH 1', 'Buka profile TikTok kami @zz.scentempire',
                 "Tekan link claude.ai kat bio (bawah tulisan 'authentic perfume sahaja')",
                 fade(lt, 0.5, 9, 0.35), 'bottom')
    im = tap(im, (x0 + x1) / 2 - 80, (y0 + y1) / 2, lt, 5.7)
    return im


def scene_claude(t):
    lt = t - S_CLAUDE[0]
    im = browser('claude.ai', '/artifact/231pz4fndysRD…', CLAUDE)
    # part A: explain the Claude AI page
    a = fade(lt, 0.3, 4.9, 0.35, 0.3)
    hdr = (10, 8, W - 10, BAR + px(40) + 4)
    im = spotlight(im, hdr, a, lt, radius=20)
    im = bubble(im, [('LINK CLAUDE AI = PAGE ZZ SCENT', BLACK(40)), ("Tulisan 'user-generated' tu normal je", SEMI(33))],
                (W / 2, hdr[3] + 4), fade(lt, 0.6, 4.9, 0.35, 0.3), 'below')
    im = caption(im, 'PERHATIAN', 'Link tu akan buka page claude.ai macam ni',
                 'Page ni ZZ Scent buat sendiri guna Claude AI. Semua link order & group ada sini. Jangan risau, selamat!',
                 a, 'bottom')
    # part B: tap Join Group Telegram
    b = L['art']['tgBtn']
    rect = pad((px(b['x']), BAR + px(b['y']), px(b['x'] + b['width']), BAR + px(b['y'] + b['height'])), 10)
    bb = fade(lt, 5.0, 20, 0.35)
    im = spotlight(im, rect, bb, lt)
    im = bubble(im, [('TEKAN SINI', BLACK(44))], ((rect[0] + rect[2]) / 2 + 200, rect[3] + 4), fade(lt, 5.4, 20, 0.3), 'below')
    im = caption(im, 'LANGKAH 2', "Tekan 'Join Group Telegram'",
                 'Promo eksklusif & stok baru keluar dulu kat group',
                 bb, 'top', top_y=BAR + 150)
    im = tap(im, (rect[0] + rect[2]) / 2 - 60, (rect[1] + rect[3]) / 2, lt, 9.6)
    return im


def scene_tgmain(t):
    lt = t - S_TGMAIN[0]
    im = browser('t.me', '/ZzscentFrag', TGMAIN)
    p = L['tgmain']['preview']
    rect = pad((px(p['x']), BAR + px(p['y']), px(p['x'] + p['width']), BAR + px(p['y'] + p['height'])), 26)
    a = fade(lt, 0.4, 9, 0.35)
    im = spotlight(im, rect, a, lt)
    im = bubble(im, [('TENGOK DULU', BLACK(44))], ((rect[0] + rect[2]) / 2, rect[3] + 4), fade(lt, 0.8, 9, 0.3), 'below')
    im = caption(im, 'LANGKAH 3', "Tekan 'Preview channel'",
                 'Boleh tengok semua post & harga dulu. (Dah ada app Telegram? Tekan VIEW IN TELEGRAM terus.)',
                 a, 'bottom')
    im = tap(im, (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2, lt, 5.5)
    return im


@lru_cache(maxsize=8)
def tgs_shot(y):
    if isinstance(y, float) and y.is_integer(): y = int(y)
    return Image.open(f'shots/tgs/{y}.jpg').convert('RGB')


def price_parts(text):
    first = text.split('\n')[0].strip()
    m = re.match(r'Rm\s?(\d+)\s*(.*)', first, re.I)
    return ('RM' + m.group(1), m.group(2)) if m else (first, '')


TG_JOIN = L['tgs']['join']


def scene_tgs(t):
    sy = tgs_scroll(t)
    im = browser('t.me', '/s/ZzscentFrag', tgs_shot(sy))
    lt = t - S_TGS[0]
    for i, t0, t1 in PRICE_WINDOWS:
        a = fade(t, t0, t1, 0.3, 0.25)
        if a <= 0: continue
        mg = MSGS[i]
        y = BAR + px(mg['ty'] - sy)
        rect = (px(mg['tx']) - 18, y - 14, px(mg['tx'] + mg['tw']) + 18, y + px(25) + 6)
        im = spotlight(im, rect, a, t, dim=0, radius=18)
        big, rest = price_parts(mg['text'])
        im = bubble(im, [(big, BLACK(78)), (rest, BOLD(36))], (rect[0] + 260, rect[1] - 6), a, 'above', 'left')
    im = caption(im, 'LANGKAH 4', 'Scroll & tengok harga terkini',
                 'Gambar betul + harga, semua stok update kat sini', fade(lt, 0.2, 12.4, 0.35, 0.3), 'top', top_y=BAR + 150)
    # step 5: JOIN
    j = TG_JOIN
    rect = pad((px(j['x']), BAR + px(j['y']), px(j['x'] + j['w']), BAR + px(j['y'] + j['h'])), 14)
    a = fade(lt, 12.6, 30, 0.35)
    im = spotlight(im, rect, a, t)
    im = bubble(im, [('TEKAN JOIN', BLACK(44))], ((rect[0] + rect[2]) / 2, rect[3] + 4), fade(lt, 12.9, 30, 0.3), 'below', 'right')
    im = caption(im, 'LANGKAH 5', 'Berkenan? Tekan JOIN!',
                 'Dapat promo eksklusif & stok baru dulu. Nak order, terus WhatsApp kami.', a, 'bottom')
    im = tap(im, (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2, lt, 14.8)
    return im


@lru_cache(None)
def end_bg():
    im = Image.new('RGBA', (W, H), (12, 10, 8, 255))
    lay = layer(); d = ImageDraw.Draw(lay)
    for i in range(70):
        rr = 1100 - i * 14
        d.ellipse((W / 2 - rr, -200 - rr * 0.5, W / 2 + rr, -200 + rr * 0.9), fill=GOLD + (3,))
    im = Image.alpha_composite(im, lay)
    # avatar from the TikTok screenshot
    cx, cy, r = 885, 435, 95
    av = TIKTOK.crop((cx - r, cy - r, cx + r, cy + r)).resize((360, 360), Image.LANCZOS)
    mask = Image.new('L', (360, 360), 0); ImageDraw.Draw(mask).ellipse((0, 0, 359, 359), fill=255)
    d = ImageDraw.Draw(im)
    d.ellipse((W / 2 - 192, 230 - 12, W / 2 + 192, 230 + 372), outline=GOLD + (255,), width=6)
    im.paste(av, (int(W / 2 - 180), 230), mask)
    return im


def scene_end(t):
    lt = t - S_END[0]
    im = end_bg().copy()
    lay = layer(); d = ImageDraw.Draw(lay)
    y = 680
    d.text((W / 2, y), 'ZZ SCENT EMPIRE', font=BLACK(92), fill=GOLD2 + (255,), anchor='mt'); y += 120
    d.text((W / 2, y), 'Authentic perfume sahaja', font=MED(44), fill=(220, 210, 190, 255), anchor='mt'); y += 120
    steps = [('1', 'Tekan link claude.ai kat bio TikTok'), ('2', "Tekan 'Join Group Telegram'"),
             ('3', 'Tengok harga, tekan JOIN'), ('4', 'Order terus via WhatsApp')]
    for i, (n, s) in enumerate(steps):
        a = ease((lt - 0.3 - i * 0.25) / 0.35)
        if a <= 0: continue
        x = 120 + (1 - a) * 40
        al = int(255 * a)
        d.rounded_rectangle((90, y - 8, W - 90, y + 104), 30, fill=(30, 25, 18, al), outline=GOLD + (int(150 * a),), width=3)
        d.ellipse((x, y + 12, x + 72, y + 84), fill=GOLD + (al,))
        d.text((x + 36, y + 49), n, font=BLACK(40), fill=INK + (al,), anchor='mm')
        d.text((x + 100, y + 48), s, font=SEMI(42), fill=(255, 255, 255, al), anchor='lm')
        y += 136
    y += 50
    d.text((W / 2, y), '@zz.scentempire', font=BOLD(48), fill=HL + (255,), anchor='mt'); y += 80
    d.text((W / 2, y), 'WhatsApp: 018-287 2988', font=MED(40), fill=(220, 210, 190, 255), anchor='mt')
    im = comp(im, lay, ease(lt / 0.4))
    return im


SCENES = [(S_TITLE, scene_title), (S_TIKTOK, scene_tiktok), (S_CLAUDE, scene_claude),
          (S_TGMAIN, scene_tgmain), (S_TGS, scene_tgs), (S_END, scene_end)]


def render(t):
    for k, ((t0, t1), fn) in enumerate(SCENES):
        if t0 <= t < t1 or k == len(SCENES) - 1:
            im = fn(t)
            if k and t - t0 < XFADE:
                prev = SCENES[k - 1][1](t)
                im = Image.blend(prev, im, ease((t - t0) / XFADE))
            return im.convert('RGB')


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for s in sys.argv[2:]:
            render(float(s)).save(f'still_{s}.png')
        sys.exit()
    out = sys.argv[1] if len(sys.argv) > 1 else 'out.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo',
                           '-shortest', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    fr = frames()
    for i, t in enumerate(fr):
        ff.stdin.write(render(t).tobytes())
        if i % 150 == 0: print(f'{i}/{len(fr)}', flush=True)
    ff.stdin.close(); ff.wait()
    print('done', out)

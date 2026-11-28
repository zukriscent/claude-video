"""Shared timeline for the ZZ Scent 'join Telegram' tutorial video."""
import json, math

FPS = 30
W, H = 1080, 1920
DSF = 2.5          # css px -> video px
BAR = 100          # fake browser URL bar height (px)
VIEW_H = 728       # page viewport height (css)

L = json.load(open('layout.json'))
MSGS = L['tgs']['msgs']

# scene boundaries (seconds)
S_TITLE = (0.0, 2.8)
S_TIKTOK = (2.8, 9.4)
S_CLAUDE = (9.4, 20.0)
S_TGMAIN = (20.0, 26.4)
S_TGS = (26.4, 42.0)
S_END = (42.0, 46.5)
TOTAL = S_END[1]
XFADE = 0.35


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def msg_scroll(i):
    return MSGS[i]['y'] - 48


# (time, scrollY) keyframes for the telegram preview page; holds between moves
PRICE_STOPS = [19, 17, 15, 10]
TGS_KEYS = [
    (26.4, msg_scroll(19)),
    (29.4, msg_scroll(19)), (30.6, msg_scroll(17)),
    (33.0, msg_scroll(17)), (34.2, msg_scroll(15)),
    (36.6, msg_scroll(15)), (37.6, msg_scroll(10)),
]
# when each price stop is "settled" (shows callout)
PRICE_WINDOWS = [
    (19, 26.6, 29.4),
    (17, 30.7, 33.0),
    (15, 34.3, 36.6),
    (10, 37.7, 39.0),
]


def tgs_scroll(t):
    k = TGS_KEYS
    if t <= k[0][0]:
        return k[0][1]
    for (t0, y0), (t1, y1) in zip(k, k[1:]):
        if t0 <= t <= t1:
            return round(y0 + (y1 - y0) * ease((t - t0) / (t1 - t0))) if t1 > t0 else y1
    return k[-1][1]


def frames():
    n = int(round(TOTAL * FPS))
    return [i / FPS for i in range(n)]


if __name__ == '__main__':
    ys = sorted({tgs_scroll(t) for t in frames() if S_TGS[0] - XFADE <= t <= S_END[0] + XFADE})
    json.dump(ys, open('scrolls.json', 'w'))
    print(len(ys), 'unique scroll positions', ys[0], ys[-1])

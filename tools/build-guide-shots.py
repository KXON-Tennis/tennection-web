# 官網「你平常怎麼打球？」入口頁的示意圖（12-03）。手機框照 shot-team-share.svg；名字是假的。
# 人物照官網短片封面（Mia 那套）：不畫五官，用髮型、膚色、上衣顏色分人。球拍是 App 的球拍圖示
# （tns_diary_app/assets/icons/racket.png）用 vtracer 描成的 tools/racket-icon.svg。
# 用法：python3 tools/build-guide-shots.py .   （在 repo 根目錄，輸出 shot-*.svg）
import os, sys
OUT = sys.argv[1]
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang TC', 'Noto Sans TC', 'Helvetica Neue', Arial, sans-serif"
INK, INK2, INK3, ACC, BORDER, BG = "#2B3A33", "#6E776F", "#9BA29B", "#007C72", "#ECEAE2", "#FBFAF6"

def frame(h, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 {h}" font-family="{FONT}">
  <rect x="4" y="4" width="352" height="{h-8}" rx="34" fill="#DEDACE"/>
  <rect x="8" y="8" width="344" height="{h-16}" rx="30" fill="{BG}"/>
  <rect x="154" y="20" width="52" height="5" rx="2.5" fill="#C9C5B8"/>
{body}
</svg>
'''

def avatar(x, y, r, ch, fill="#E3EFEC", fg=ACC):
    return (f'  <circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>\n'
            f'  <text x="{x}" y="{y + r*0.36:.1f}" font-size="{r:.0f}" fill="{fg}" font-weight="700" text-anchor="middle">{ch}</text>\n')

def text(x, y, s, size=13, fill=INK, weight=500, anchor="start"):
    return f'  <text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>\n'

def chip(x, y, w, s, filled=False):
    fill, stroke, fg = (ACC, ACC, "#FFFFFF") if filled else ("#FFFFFF", BORDER, INK2)
    return (f'  <rect x="{x}" y="{y}" width="{w}" height="28" rx="14" fill="{fill}" stroke="{stroke}"/>\n'
            + text(x + w/2, y + 18.5, s, 12, fg, 600, "middle"))


# ── 人物：照官網短片封面（Mia 那套）：不畫五官，用髮型、膚色、上衣顏色分人 ──
SKIN = {"light": "#EDBF9B", "tan": "#C99069", "dark": "#8C5A3C"}
HAIR = "#2A2522"
TOP = {"lime": "#BFE163", "amber": "#F0B03F", "coral": "#E7714E", "lavender": "#B07FE0", "teal": "#3FA79C"}
_uid = [0]

def face(cx, cy, r, skin, top, hair="short"):
    """圓形頭像：淡綠底，頭、頸、肩，加一種髮型。"""
    _uid[0] += 1
    cid = f"fc{_uid[0]}"
    sk, tp = SKIN[skin], TOP[top]
    o = f'  <clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>\n'
    o += f'  <circle cx="{cx}" cy="{cy}" r="{r}" fill="#E9F1E4" stroke="#DCE8D3" stroke-width="1.5"/>\n'
    o += f'  <g clip-path="url(#{cid})">\n'
    if hair == "ponytail":
        o += f'    <circle cx="{cx + r*0.42:.1f}" cy="{cy - r*0.28:.1f}" r="{r*0.2:.1f}" fill="{HAIR}"/>\n'
    o += f'    <rect x="{cx - r*0.75:.1f}" y="{cy + r*0.48:.1f}" width="{r*1.5:.1f}" height="{r:.1f}" rx="{r*0.45:.1f}" fill="{tp}"/>\n'
    o += f'    <rect x="{cx - r*0.14:.1f}" y="{cy + r*0.12:.1f}" width="{r*0.28:.1f}" height="{r*0.42:.1f}" fill="{sk}"/>\n'
    o += f'    <ellipse cx="{cx}" cy="{cy - r*0.1:.1f}" rx="{r*0.34:.1f}" ry="{r*0.4:.1f}" fill="{sk}"/>\n'
    if hair == "curly":
        for dx, dy in ((-0.3, -0.36), (-0.12, -0.5), (0.1, -0.5), (0.28, -0.38), (-0.36, -0.16), (0.36, -0.18)):
            o += f'    <circle cx="{cx + r*dx:.1f}" cy="{cy + r*dy:.1f}" r="{r*0.16:.1f}" fill="{HAIR}"/>\n'
    else:
        o += f'    <path d="M{cx - r*0.35:.1f} {cy - r*0.12:.1f} Q{cx - r*0.36:.1f} {cy - r*0.56:.1f} {cx:.1f} {cy - r*0.56:.1f} Q{cx + r*0.36:.1f} {cy - r*0.56:.1f} {cx + r*0.35:.1f} {cy - r*0.18:.1f} Q{cx + r*0.1:.1f} {cy - r*0.36:.1f} {cx - r*0.35:.1f} {cy - r*0.12:.1f} Z" fill="{HAIR}"/>\n'
    o += '  </g>\n'
    return o

# 球拍：App 的球拍圖示（assets/icons/racket.png）用 vtracer 描成的路徑，
# 三段＝外框、拍面內圈、拍喉空洞。圖示是 45 度斜放，握把在左下。
import re as _re
_RK = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "racket-icon.svg")).read()
_RK_D = _re.search(r' d="([^"]+)"', _RK).group(1)
_RK_HEAD = ["M" + q for q in _RK_D.split("M") if q.strip()][1]
_RK_GRIP = (69, 443)      # 手握的位置（握把，離尾端約一成五）
_RK_LEN = 478             # 尾端到拍頭頂的長度（圖示單位）

def racket(hx, hy, L, angle, skin=None):
    """握在 (hx, hy) 的那隻手上，拍頭朝上、往外斜 angle 度；L＝整支拍的長度。"""
    _uid[0] += 1
    cid = f"rk{_uid[0]}"
    sc = L / _RK_LEN
    o = f'  <g transform="translate({hx:.1f} {hy:.1f}) rotate({-45 + angle}) scale({sc:.4f}) translate({-_RK_GRIP[0]} {-_RK_GRIP[1]})">\n'
    o += f'    <clipPath id="{cid}"><path d="{_RK_HEAD}"/></clipPath>\n'
    o += f'    <path d="{_RK_HEAD}" fill="#F4F1E8" fill-opacity=".6"/>\n'
    o += f'    <g clip-path="url(#{cid})" stroke="#2B3A33" stroke-opacity=".32" stroke-width="5">\n'
    cx, cy = 352, 160                      # 拍面中心
    ax, ay, px, py = 0.7071, -0.7071, 0.7071, 0.7071   # 拍子軸向、垂直方向
    for i in range(-7, 8):                 # 直線（順著拍子）
        bx, by = cx + i * 20 * px, cy + i * 20 * py
        o += f'      <line x1="{bx - 230*ax:.0f}" y1="{by - 230*ay:.0f}" x2="{bx + 230*ax:.0f}" y2="{by + 230*ay:.0f}"/>\n'
    for j in range(-9, 10):                # 橫線
        bx, by = cx + j * 20 * ax, cy + j * 20 * ay
        o += f'      <line x1="{bx - 200*px:.0f}" y1="{by - 200*py:.0f}" x2="{bx + 200*px:.0f}" y2="{by + 200*py:.0f}"/>\n'
    o += '    </g>\n'
    o += f'    <path d="{_RK_D}" fill="#2B3A33"/>\n'
    o += '  </g>\n'
    if skin:                               # 手疊在握把上，看起來是真的握著
        o += f'  <ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{L*0.05:.1f}" ry="{L*0.062:.1f}" fill="{skin}"/>\n'
    return o


def _limb(points, width, color):
    """一段手臂或腿：圓頭、圓角的粗折線（關節可以彎）。"""
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in points)
    return (f'  <path d="{d}" stroke="{color}" stroke-width="{width:.1f}" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"/>\n')


def _shoe(ax, foot, h, side):
    """球鞋：腳跟在腳踝下，腳尖朝外（正面看兩腳微微外八），圓頭，底下一條鞋底。"""
    heel, toe = ax - side * h * 0.02, ax + side * h * 0.065
    top = foot - h * 0.04
    o = (f'  <path d="M{heel:.1f} {foot:.1f} L{heel:.1f} {top + h*0.008:.1f} '
         f'Q{heel:.1f} {top:.1f} {ax:.1f} {top:.1f} '
         f'Q{toe - side*h*0.012:.1f} {top + h*0.008:.1f} {toe:.1f} {foot - h*0.014:.1f} '
         f'Q{toe + side*h*0.004:.1f} {foot:.1f} {toe - side*h*0.01:.1f} {foot:.1f} Z" fill="#F2F5F0"/>\n')
    lo, hi = min(heel, toe), max(heel, toe)
    o += f'  <rect x="{lo:.1f}" y="{foot - h*0.009:.1f}" width="{hi - lo:.1f}" height="{h*0.009:.1f}" rx="{h*0.004:.1f}" fill="#C3CEC6"/>\n'
    return o


def person(x, foot, h, skin, top, hair="short", sleeve="short",
           arms=("relaxed", "relaxed"), weight=1, racket_angle=14):
    """正面站著的人，照官網短片：修長、不畫臉、扁平；拍團體照那種放鬆的站法。

    weight：重心在哪隻腳（-1 左、1 右）。那隻腳直、在髖下面；另一隻往外跨、膝蓋微彎，
    髖往重心那邊偏一點。arms：(左, 右)，各是 relaxed（自然垂下微彎）、hip（叉腰）、
    racket（拿拍，拍頭朝上往外斜）。
    """
    sk, tp = SKIN[skin], TOP[top]
    navy = "#2E3B52"
    lean = weight * h * 0.018
    hip_x, hip_y = x + lean, foot - h * 0.47
    sh_x, ys = x + lean * 0.25, foot - h * 0.80
    hry, hrx = h * 0.072, h * 0.06
    head_x, hy = sh_x - lean * 0.3, foot - h + hry
    o = f'  <ellipse cx="{x}" cy="{foot + 1.5:.1f}" rx="{h*0.19:.1f}" ry="{h*0.028:.1f}" fill="#000" fill-opacity=".13"/>\n'

    # 腿：重心腳直、在髖下；另一隻往外、膝蓋微彎
    legs = []
    for side in (-1, 1):
        jx = hip_x + side * h * 0.048
        if side == weight:
            ax, kx = jx + side * h * 0.004, jx + side * h * 0.002
        else:
            ax, kx = jx + side * h * 0.075, jx + side * h * 0.05
        ky = foot - h * 0.23
        legs.append((side, jx, kx, ky, ax))
        o += _limb([(jx, hip_y + h*0.04), (kx, ky)], h * 0.068, sk)
        o += _limb([(kx, ky), (ax, foot - h * 0.035)], h * 0.056, sk)
    for side, jx, kx, ky, ax in legs:
        o += _shoe(ax, foot, h, side)

    # 短褲（跟著兩條大腿張開）
    lt = [l for l in legs if l[0] == -1][0]
    rt = [l for l in legs if l[0] == 1][0]
    hem = foot - h * 0.35
    def at(leg, y):   # 大腿在 y 這個高度的 x
        _, jx, kx, ky, _ = leg
        t = (y - (hip_y + h*0.04)) / (ky - (hip_y + h*0.04))
        return jx + (kx - jx) * t
    o += (f'  <path d="M{hip_x - h*0.098:.1f} {hip_y - h*0.02:.1f} L{hip_x + h*0.098:.1f} {hip_y - h*0.02:.1f} '
          f'L{at(rt, hem) + h*0.046:.1f} {hem:.1f} L{at(rt, hem) - h*0.03:.1f} {hem:.1f} '
          f'L{hip_x:.1f} {hip_y + h*0.075:.1f} '
          f'L{at(lt, hem) + h*0.03:.1f} {hem:.1f} L{at(lt, hem) - h*0.046:.1f} {hem:.1f} Z" fill="{navy}"/>\n')

    # 手臂：肩 → 肘 → 手
    hands = {}
    arm_paths = []
    for side, pose in zip((-1, 1), arms):
        sx, sy = sh_x + side * h * 0.105, ys + h * 0.035
        if pose == "hip":
            el = (sx + side * h * 0.10, ys + h * 0.17)
            hd = (hip_x + side * h * 0.10, hip_y - h * 0.015)
        elif pose == "racket":
            el = (sx + side * h * 0.03, ys + h * 0.17)
            hd = (sx + side * h * 0.045, ys + h * 0.31)
        elif pose == "raise":     # 拍子舉高：手臂舉過頭
            el = (sx + side * h * 0.085, ys - h * 0.07)
            hd = (sx + side * h * 0.06, ys - h * 0.21)
        elif pose == "hug":       # 抱拍：左手握腰前的握把，右手扶胸前的拍框
            if side < 0:
                el = (sh_x - h * 0.13, ys + h * 0.27)
                hd = (sh_x - h * 0.004, ys + h * 0.40)
            else:
                el = (sh_x + h * 0.14, ys + h * 0.23)
                hd = (sh_x + h * 0.012, ys + h * 0.21)
        else:
            el = (sx + side * h * 0.022, ys + h * 0.17)
            hd = (sx + side * h * 0.012, ys + h * 0.33)
        hands[side] = (pose, hd)
        arm_paths.append((side, (sx, sy), el, hd))
    hug_arms = ""
    for side, sp, el, hd in arm_paths:
        if hands[side][0] == "hug":
            # 上臂和袖子在身體兩側、拍子後面；只有前臂和手抱在拍子前面
            o += _limb([sp, el], h * 0.05, tp if sleeve == "long" else sk)
            if sleeve == "short":
                mx, my = sp[0] + (el[0] - sp[0]) * 0.45, sp[1] + (el[1] - sp[1]) * 0.45
                o += _limb([sp, (mx, my)], h * 0.066, tp)
            a = _limb([el, hd], h * 0.044, tp if sleeve == "long" else sk)
            a += f'  <ellipse cx="{hd[0]:.1f}" cy="{hd[1] + h*0.008:.1f}" rx="{h*0.021:.1f}" ry="{h*0.025:.1f}" fill="{sk}"/>\n'
            hug_arms += a
            continue
        o += _limb([sp, el], h * 0.05, tp if sleeve == "long" else sk)
        o += _limb([el, hd], h * 0.044, tp if sleeve == "long" else sk)
        if sleeve == "short":  # 短袖蓋住上臂上半段
            mx, my = sp[0] + (el[0] - sp[0]) * 0.45, sp[1] + (el[1] - sp[1]) * 0.45
            o += _limb([sp, (mx, my)], h * 0.066, tp)
        o += f'  <ellipse cx="{hd[0]:.1f}" cy="{hd[1] + h*0.008:.1f}" rx="{h*0.021:.1f}" ry="{h*0.025:.1f}" fill="{sk}"/>\n'

    # 上衣：圓肩，下擺跟著髖偏一點
    sw = h * 0.118
    o += (f'  <path d="M{sh_x - sw:.1f} {ys + h*0.035:.1f} Q{sh_x - sw:.1f} {ys:.1f} {sh_x - sw + h*0.04:.1f} {ys - h*0.004:.1f} '
          f'L{sh_x + sw - h*0.04:.1f} {ys - h*0.004:.1f} Q{sh_x + sw:.1f} {ys:.1f} {sh_x + sw:.1f} {ys + h*0.035:.1f} '
          f'L{hip_x + h*0.098:.1f} {hip_y - h*0.005:.1f} Q{hip_x:.1f} {hip_y + h*0.013:.1f} {hip_x - h*0.098:.1f} {hip_y - h*0.005:.1f} Z" fill="{tp}"/>\n')
    # 抱拍：拍子立在身體前面，拍頭停在胸前、下巴以下；手臂在拍子前面
    if hug_arms:
        gx, gy = hands[-1][1]
        o += racket(gx, gy + h * 0.008, h * 0.38, -8)
        o += hug_arms
    # 叉腰的手在上衣前面
    for side, (pose, hd) in hands.items():
        if pose == "hip":
            o += f'  <ellipse cx="{hd[0]:.1f}" cy="{hd[1] + h*0.008:.1f}" rx="{h*0.021:.1f}" ry="{h*0.025:.1f}" fill="{sk}"/>\n'

    # 頸、頭髮（後）、頭、頭髮（前）——頭稍微往重心反方向
    o += f'  <rect x="{head_x - h*0.018:.1f}" y="{hy + hry*0.8:.1f}" width="{h*0.036:.1f}" height="{h*0.05:.1f}" fill="{sk}"/>\n'
    if hair == "ponytail":
        o += (f'  <path d="M{head_x + hrx*0.7:.1f} {hy - hry*0.5:.1f} Q{head_x + hrx*1.9:.1f} {hy - hry*0.4:.1f} '
              f'{head_x + hrx*1.6:.1f} {hy + hry*0.9:.1f} Q{head_x + hrx*1.25:.1f} {hy + hry*0.3:.1f} {head_x + hrx*0.6:.1f} {hy:.1f} Z" fill="{HAIR}"/>\n')
        o += f'  <circle cx="{head_x + hrx*1.0:.1f}" cy="{hy - hry*0.48:.1f}" r="{hrx*0.22:.1f}" fill="{TOP["teal"]}"/>\n'
    o += f'  <ellipse cx="{head_x:.1f}" cy="{hy:.1f}" rx="{hrx:.1f}" ry="{hry:.1f}" fill="{sk}"/>\n'
    if hair == "curly":
        for dx, dy in ((-0.75, -0.5), (-0.35, -0.95), (0.15, -1.0), (0.6, -0.7), (-0.95, 0.0), (0.92, -0.1), (0.0, -0.75)):
            o += f'  <circle cx="{head_x + hrx*dx:.1f}" cy="{hy + hry*dy:.1f}" r="{hrx*0.45:.1f}" fill="{HAIR}"/>\n'
    else:
        o += (f'  <path d="M{head_x - hrx*1.02:.1f} {hy + hry*0.1:.1f} Q{head_x - hrx*1.05:.1f} {hy - hry*1.18:.1f} {head_x:.1f} {hy - hry*1.12:.1f} '
              f'Q{head_x + hrx*1.05:.1f} {hy - hry*1.18:.1f} {head_x + hrx*1.02:.1f} {hy:.1f} Q{head_x + hrx*0.3:.1f} {hy - hry*0.62:.1f} '
              f'{head_x - hrx*1.02:.1f} {hy + hry*0.1:.1f} Z" fill="{HAIR}"/>\n')

    # 球拍（手疊在握把上）：先收著，整群人畫完再由 rackets_on_top() 疊上去
    for side, (pose, hd) in hands.items():
        if pose == "racket":
            _RACKETS.append(racket(hd[0], hd[1] + h * 0.008, h * 0.38, side * racket_angle, sk))
        elif pose == "raise":
            _RACKETS.append(racket(hd[0], hd[1] + h * 0.008, h * 0.38, -side * 22, sk))
    return o


_RACKETS = []


def rackets_on_top():
    out = "".join(_RACKETS)
    _RACKETS.clear()
    return out

shots = {}

# 1. 練習標記：對方收到、按「有，算我一份」
b = text(32, 62, "好友標記你一起練習", 15, INK, 800)
b += f'  <rect x="24" y="80" width="312" height="150" rx="16" fill="#FFFFFF" stroke="{BORDER}"/>\n'
b += face(58, 116, 20, "tan", "amber")
b += text(86, 112, "阿傑 記錄了跟你一起練習", 13.5, INK, 700)
b += text(86, 131, "12/3（三）· 青年公園網球場 · 1 小時", 11.5, INK3, 500)
b += f'  <rect x="40" y="154" width="280" height="1" fill="{BORDER}"/>\n'
b += chip(40, 178, 120, "不是我")
b += chip(172, 178, 148, "有，算我一份", True)
b += f'  <rect x="24" y="246" width="312" height="44" rx="12" fill="#EEF6F4"/>\n'
b += text(180, 273, "✓ 已加進你的紀錄", 13, ACC, 700, "middle")
shots["shot-practice-tagged.svg"] = frame(312, b)

# 2. 球隊貼紙：打完拍團體照
b = '''  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#9CC7D6"/><stop offset="1" stop-color="#C9DDD2"/>
    </linearGradient>
  </defs>
  <rect x="24" y="44" width="312" height="300" rx="16" fill="url(#sky)"/>
  <path d="M24 250 L336 250 L336 328 Q336 344 320 344 L40 344 Q24 344 24 328 Z" fill="#3F7D5C"/>
  <path d="M60 344 L120 250 M300 344 L240 250 M24 300 L336 300" stroke="#FFFFFF" stroke-opacity=".7" stroke-width="2" fill="none"/>
'''
b += person(86, 304, 120, 'tan', 'amber', arms=('racket', 'relaxed'), weight=1)
b += person(134, 300, 128, 'dark', 'lavender', 'curly', arms=('hug', 'hug'), weight=-1)
b += person(182, 306, 116, 'light', 'lime', 'ponytail', 'long', arms=('relaxed', 'racket'), weight=-1, racket_angle=10)
b += person(232, 300, 130, 'light', 'coral', arms=('relaxed', 'hip'), weight=1)
b += person(280, 304, 120, 'tan', 'teal', arms=('relaxed', 'raise'), weight=-1)
b += rackets_on_top()
b += '''  <rect x="48" y="62" width="200" height="104" rx="14" fill="#FFFFFF" fill-opacity=".92"/>
'''
b += text(64, 84, "TEAM", 10, ACC, 800)
b += text(64, 118, "5", 34, INK, 800)
b += text(94, 118, "PLAYERS", 13, INK2, 700)
b += text(64, 138, "週三夜貓隊 · 青年公園網球場", 11.5, ACC, 700)
b += text(64, 156, "這個月一起打了 9 次", 11.5, INK2, 600)
shots["shot-team-sticker.svg"] = frame(368, b)

# 3. 球隊對話：約下週、比分板照片、表情回應
b = text(180, 62, "週三夜貓隊", 15, INK, 800, "middle")
b += f'  <rect x="8" y="76" width="344" height="1" fill="{BORDER}"/>\n'
b += face(40, 106, 15, "light", "lime", "ponytail")
b += text(62, 98, "小美", 10.5, INK3, 600)
b += f'  <rect x="62" y="104" width="150" height="34" rx="14" fill="#FFFFFF" stroke="{BORDER}"/>\n'
b += text(76, 126, "下週三一樣七點？", 13, INK)
b += f'  <rect x="68" y="134" width="46" height="22" rx="11" fill="#FFFFFF" stroke="{BORDER}"/>\n'
b += text(91, 149, "👍 3", 11, INK2, 600, "middle")
b += f'  <rect x="210" y="168" width="126" height="34" rx="14" fill="#D5E7E3"/>\n'
b += text(273, 190, "可以，我來訂場", 13, INK, 500, "middle")
b += face(40, 230, 15, "dark", "lavender", "curly")
b += text(62, 222, "阿凱", 10.5, INK3, 600)
b += f'  <rect x="62" y="228" width="168" height="104" rx="14" fill="#1F2A26"/>\n'
b += f'  <rect x="78" y="244" width="136" height="56" rx="6" fill="#0E1512"/>\n'
b += text(112, 286, "6", 34, "#F2C94C", 800, "middle")
b += text(146, 284, ":", 26, "#F2C94C", 800, "middle")
b += text(180, 286, "4", 34, "#F2C94C", 800, "middle")
b += text(146, 320, "週三夜貓隊 vs 週六早鳥", 10, "#C9D3CE", 500, "middle")
b += f'  <rect x="68" y="326" width="58" height="22" rx="11" fill="#FFFFFF" stroke="{BORDER}"/>\n'
b += text(97, 341, "🔥 5", 11, INK2, 600, "middle")
b += f'  <rect x="8" y="362" width="344" height="1" fill="{BORDER}"/>\n'
b += f'  <circle cx="38" cy="392" r="12" fill="none" stroke="{ACC}" stroke-width="2"/>\n'
b += f'  <circle cx="34" cy="389" r="1.6" fill="{ACC}"/><circle cx="42" cy="389" r="1.6" fill="{ACC}"/>\n'
b += f'  <path d="M32 395 Q38 401 44 395" stroke="{ACC}" stroke-width="2" fill="none" stroke-linecap="round"/>\n'
b += f'  <rect x="62" y="383" width="22" height="17" rx="4" fill="none" stroke="{ACC}" stroke-width="2"/>\n'
b += f'  <circle cx="73" cy="391.5" r="4.5" fill="none" stroke="{ACC}" stroke-width="2"/>\n'
b += f'  <rect x="98" y="376" width="172" height="34" rx="12" fill="#FFFFFF" stroke="{BORDER}"/>\n'
b += text(112, 398, "跟隊友說點什麼", 12.5, INK3)
b += f'  <rect x="278" y="376" width="58" height="34" rx="12" fill="{ACC}"/>\n'
b += text(307, 398, "送出", 13, "#FFFFFF", 700, "middle")
shots["shot-team-chat-photo.svg"] = frame(428, b)

# 4. 首頁球友動態：加油、留言
b = text(32, 62, "球友動態", 13, INK3, 700)
b += text(328, 62, "全部 ›", 13, ACC, 700, "end")
def row(y, ch, name, what, where, cheer, comment):
    s = face(48, y + 18, 19, *ch)
    s += text(76, y + 14, name, 14, INK, 700)
    s += text(76 + len(name)*14 + 8, y + 14, what, 12.5, INK2, 500)
    s += text(76, y + 34, where, 11.5, INK3, 500)
    s += chip(76, y + 48, 84, cheer)
    s += chip(170, y + 48, 84, comment)
    return s
b += row(80, ("tan", "amber"), "阿傑", "練習 1h", "青年公園網球場 · 昨天", "👏 加油 3", "💬 留言 1")
b += f'  <rect x="32" y="172" width="296" height="1" fill="{BORDER}"/>\n'
b += row(186, ("light", "lime", "ponytail"), "小美", "練習 1.5h", "鎮海網球場 · 2 天前", "👏 加油", "💬 留言")
shots["shot-cheer.svg"] = frame(296, b)

# 5. 對抽挑戰：下一關 30 顆
b = text(32, 62, "挑戰", 13, INK3, 700)
b += f'  <rect x="24" y="78" width="312" height="196" rx="16" fill="#FFFFFF" stroke="{BORDER}"/>\n'
b += text(44, 110, "對抽", 15, INK2, 800)
b += text(44, 156, "30", 40, INK, 700)
b += text(102, 156, "顆", 15, INK2, 600)
b += text(132, 156, "下一關 · 中級", 13, INK3, 500)
xs = [56, 118, 180, 242, 304]
b += f'  <rect x="56" y="186" width="248" height="2" fill="{ACC}" fill-opacity=".25"/>\n'
b += f'  <rect x="56" y="186" width="124" height="2" fill="{ACC}"/>\n'
for i, x in enumerate(xs):
    if i < 2:
        b += f'  <circle cx="{x}" cy="187" r="7" fill="{ACC}"/>\n'
    elif i == 2:
        b += f'  <circle cx="{x}" cy="187" r="7" fill="#FFFFFF" stroke="{ACC}" stroke-width="2.5"/>\n'
    else:
        b += f'  <circle cx="{x}" cy="187" r="4" fill="#C9D3CE"/>\n'
    b += text(x, 214, str((i+1)*10), 12, INK if i == 2 else INK3, 700 if i == 2 else 500, "middle")
b += text(44, 248, "標一起打的夥伴確認，或附上一段影片", 11.5, INK2, 500)
shots["shot-rally-challenge.svg"] = frame(296, b)

for name, svg in shots.items():
    with open(os.path.join(OUT, name), "w") as f:
        f.write(svg)
    print("wrote", name)

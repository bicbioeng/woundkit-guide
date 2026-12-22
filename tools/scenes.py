"""
Animated action scenes (SVG + SMIL) and colour illustrations of kit materials.

Everything is drawn in code so it is crisp on phones, needs no downloads, and has no
licensing questions. Scenes loop gently (2-4 s) and are paused by the page when the viewer
prefers reduced motion. viewBox for scenes: 0 0 400 300. Items: 0 0 200 200.
"""

SKIN, SKIN_D, SKIN_L = "#e9b896", "#cf9a77", "#f3cdb2"
GLOVE, GLOVE_D = "#6fa8e6", "#4f86c6"
RED, RED_D, RED_L = "#c8473b", "#9e3128", "#ec9c8c"
GAUZE, GAUZE_L = "#fbfbf6", "#dedfd5"
BG = "#e4f0f0"

DEFS = f"""<defs>
<pattern id="wk-gz" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="{GAUZE}"/><path d="M0 4h8M4 0v8" stroke="{GAUZE_L}" stroke-width="1"/></pattern>
<linearGradient id="wk-water" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#9fd3f0"/><stop offset="1" stop-color="#5fb0e0"/></linearGradient>
<linearGradient id="wk-metal" x1="0" x2="1"><stop offset="0" stop-color="#e8ecef"/><stop offset=".5" stop-color="#aab4bc"/><stop offset="1" stop-color="#dfe4e8"/></linearGradient>
<radialGradient id="wk-shadow"><stop offset="0" stop-color="#000" stop-opacity=".18"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
</defs>"""


def svg(body: str, vb: str = "0 0 400 300", bg: bool = True) -> str:
    back = f'<rect width="400" height="300" rx="28" fill="{BG}"/><ellipse cx="200" cy="268" rx="170" ry="16" fill="url(#wk-shadow)"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img">{DEFS}{back}{body}</svg>'


# ---------- reusable parts ----------
def arm(y: int = 0, wound: str = "scrape") -> str:
    """Forearm lying left->right with the hand at the right; wound centred near x=165."""
    w = {
        "scrape": f'<ellipse cx="165" cy="{172+y}" rx="30" ry="11" fill="{RED_L}"/><ellipse cx="165" cy="{172+y}" rx="22" ry="7" fill="{RED}"/>'
                  f'<path d="M148 {170+y}l30 -3M150 {175+y}l26 -2" stroke="{RED_D}" stroke-width="1.5"/>',
        "cut": f'<path d="M140 {176+y} q25 -9 52 -6" stroke="{RED}" stroke-width="4" fill="none" stroke-linecap="round"/>'
               f'<path d="M140 {176+y} q25 -9 52 -6" stroke="{RED_L}" stroke-width="10" fill="none" stroke-linecap="round" opacity=".45"/>',
        "burn": f'<ellipse cx="165" cy="{172+y}" rx="34" ry="15" fill="#f0a08e" opacity=".9"/><ellipse cx="160" cy="{170+y}" rx="18" ry="8" fill="#e46f5c"/>'
                f'<circle cx="176" cy="{174+y}" r="5" fill="#fbe3d6" stroke="#e9a28f"/>',
        "none": "",
    }[wound]
    return (f'<g><path d="M-20 {145+y} C60 {140+y} 200 {140+y} 290 {146+y} L295 {204+y} C200 {208+y} 60 {208+y} -20 {204+y} Z" fill="{SKIN}"/>'
            f'<path d="M-20 {196+y} C60 {200+y} 200 {200+y} 292 {196+y} L295 {204+y} C200 {208+y} 60 {208+y} -20 {204+y} Z" fill="{SKIN_D}" opacity=".55"/>'
            f'<ellipse cx="318" cy="{175+y}" rx="44" ry="33" fill="{SKIN}"/>'
            f'<rect x="338" y="{148+y}" width="46" height="13" rx="6.5" fill="{SKIN}"/><rect x="342" y="{162+y}" width="48" height="13" rx="6.5" fill="{SKIN}"/>'
            f'<rect x="340" y="{176+y}" width="45" height="13" rx="6.5" fill="{SKIN}"/><rect x="334" y="{190+y}" width="38" height="12" rx="6" fill="{SKIN}"/>'
            f'<path d="M300 {150+y} q22 -22 44 -16" stroke="{SKIN}" stroke-width="15" stroke-linecap="round" fill="none"/>'
            f'{w}</g>')


def gloved_hand_down(x: int, y: int) -> str:
    """A gloved hand seen from above, palm pressing down; (x, y) = fingertip centre."""
    return (f'<g transform="translate({x-50} {y-120})"><rect x="22" y="-60" width="56" height="80" rx="10" fill="#8fb8a6"/>'
            f'<rect x="10" y="12" width="80" height="62" rx="24" fill="{GLOVE}"/>'
            f'<rect x="12" y="62" width="16" height="50" rx="8" fill="{GLOVE}"/><rect x="31" y="66" width="16" height="54" rx="8" fill="{GLOVE}"/>'
            f'<rect x="50" y="66" width="16" height="54" rx="8" fill="{GLOVE}"/><rect x="69" y="62" width="16" height="48" rx="8" fill="{GLOVE}"/>'
            f'<path d="M18 30 q30 -8 64 0" stroke="{GLOVE_D}" stroke-width="3" fill="none" opacity=".5"/></g>')


def gauze(x: int, y: int, w: int = 70, h: int = 56) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="url(#wk-gz)" stroke="{GAUZE_L}" stroke-width="2"/>'


def faucet(cx: int, cool: bool = False) -> str:
    col = "#7cc4f2" if cool else "url(#wk-water)"
    return (f'<path d="M{cx-70} 20 h70 q18 0 18 18 v18" stroke="#9aa6ae" stroke-width="16" fill="none" stroke-linecap="round"/>'
            f'<rect x="{cx-9}" y="52" width="18" height="10" rx="3" fill="#7d8a93"/>'
            f'<rect x="{cx-7}" y="62" width="14" height="100" fill="{col}" opacity=".75"/>'
            f'<path d="M{cx} 62 v100" stroke="#fff" stroke-width="3" stroke-dasharray="8 12" opacity=".8">'
            f'<animate attributeName="stroke-dashoffset" from="0" to="-40" dur=".6s" repeatCount="indefinite"/></path>')


def drops(cx: int, top: int, n: int = 3) -> str:
    out = ""
    for i in range(n):
        dx = (i - 1) * 16
        out += (f'<circle cx="{cx+dx}" cy="{top}" r="4" fill="#6fb9e6"><animate attributeName="cy" values="{top};{top+60}" dur="1.2s" begin="{i*.35}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="1;0" dur="1.2s" begin="{i*.35}s" repeatCount="indefinite"/></circle>')
    return out


def hold(dur: float, kt: str, vals: str, attr: str = "transform", typ: str = "translate") -> str:
    return f'<animateTransform attributeName="{attr}" type="{typ}" values="{vals}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite" calcMode="spline" keySplines="{";".join([".4 0 .2 1"]*(len(kt.split(";"))-1))}"/>'


# ---------- action scenes ----------
S = {}

def hand_side(cx, cy, rot, col, flip=1):
    """A hand seen from the side, fingers pointing toward the centre."""
    f = "".join(f'<rect x="{18}" y="{-26+i*13}" width="{52-abs(i-1.5)*8:.0f}" height="12" rx="6" fill="{col}"/>' for i in range(4))
    return (f'<g transform="translate({cx} {cy}) rotate({rot}) scale({flip} 1)"><rect x="-70" y="-18" width="50" height="44" rx="16" fill="{col}"/>'
            f'<rect x="-34" y="-30" width="58" height="60" rx="22" fill="{col}"/>{f}'
            f'<rect x="-22" y="-40" width="40" height="14" rx="7" fill="{col}" transform="rotate(-28 -22 -33)"/></g>')

S["wash_hands"] = svg(
    f'<ellipse cx="200" cy="250" rx="130" ry="26" fill="#d7e3ea"/><ellipse cx="200" cy="246" rx="112" ry="18" fill="#c3d3dd"/>'
    + faucet(200)
    + f'<g>{hold(1.2, "0;.5;1", "0 -6;0 6;0 -6")}' + hand_side(150, 190, 8, SKIN_D) + '</g>'
    + f'<g>{hold(1.2, "0;.5;1", "0 6;0 -6;0 6")}' + hand_side(250, 194, -8, SKIN, -1) + '</g>'
    + "".join(f'<circle cx="{150+i*25}" cy="200" r="{5+i%3*2}" fill="#fff" stroke="#cfe6f4" stroke-width="2">'
              f'<animate attributeName="cy" values="205;140" dur="2s" begin="{i*.4}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0;1;0" dur="2s" begin="{i*.4}s" repeatCount="indefinite"/></circle>' for i in range(5)))

S["gloves"] = svg(
    f'<g transform="translate(140 30)"><rect x="40" y="190" width="70" height="80" rx="10" fill="{SKIN_D}"/>'
    f'<rect x="22" y="110" width="104" height="96" rx="34" fill="{SKIN}"/>'
    + "".join(f'<rect x="{24+i*26}" y="{40+abs(1.5-i)*14}" width="22" height="92" rx="11" fill="{SKIN}"/>' for i in range(4))
    + f'<rect x="-4" y="128" width="22" height="64" rx="11" fill="{SKIN}" transform="rotate(-30 7 160)"/>'
    f'<g>{hold(3, "0;.45;.8;1", "0 150;0 0;0 0;0 150")}<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.3;.85;1" dur="3s" repeatCount="indefinite"/>'
    f'<rect x="18" y="106" width="112" height="104" rx="36" fill="{GLOVE}"/>'
    + "".join(f'<rect x="{20+i*26}" y="{36+abs(1.5-i)*14}" width="26" height="98" rx="13" fill="{GLOVE}"/>' for i in range(4))
    + f'<rect x="-8" y="124" width="26" height="70" rx="13" fill="{GLOVE}" transform="rotate(-30 5 159)"/>'
    f'<rect x="30" y="200" width="88" height="22" rx="8" fill="{GLOVE_D}"/></g></g>')

S["pressure"] = svg(
    arm() + gauze(130, 140)
    + f'<g>{hold(1.6, "0;.5;1", "0 0;0 10;0 0")}' + gloved_hand_down(165, 150) + '</g>'
    + "".join(f'<path d="M{x} 70 v26 m-8 -8 l8 8 8 -8" stroke="#1d6b73" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7">'
              f'<animate attributeName="opacity" values=".15;.8;.15" dur="1.6s" repeatCount="indefinite"/></path>' for x in (80, 250)))

S["elevate"] = svg(
    f'<path d="M95 150 q0 -18 18 -18 q18 0 18 18 q0 22 -36 42 q-36 -20 -36 -42 q0 -18 18 -18 q18 0 18 18z" fill="#e0726a" opacity=".85" transform="translate(-30 40) scale(.9)"/>'
    f'<path d="M40 150 H360" stroke="#1d6b73" stroke-width="3" stroke-dasharray="8 8" opacity=".5"/>'
    f'<text x="356" y="142" text-anchor="end" font-family="Figtree,sans-serif" font-size="15" fill="#1d6b73" font-weight="600">above the heart</text>'
    f'<g>{hold(3.2, "0;.35;.8;1", "0 70 250;-58 70 250;-58 70 250;0 70 250", typ="rotate")}'
    f'<g transform="translate(70 250) scale(.8) translate(-10 -175)">' + arm(0, "none") + gauze(140, 145, 60, 52) + '</g></g>')

S["rinse"] = svg(arm(0) + faucet(165) + drops(170, 212))

S["cool_burn"] = svg(arm(0, "burn") + faucet(165, cool=True) + drops(170, 212)
    + '<g transform="translate(300 30)"><circle cx="36" cy="36" r="32" fill="#fff"/><circle cx="36" cy="36" r="26" fill="none" stroke="#2a858e" stroke-width="5" stroke-dasharray="163" stroke-dashoffset="163">'
      '<animate attributeName="stroke-dashoffset" values="163;0" dur="4s" repeatCount="indefinite"/></circle>'
      '<text x="36" y="42" text-anchor="middle" font-family="Figtree,sans-serif" font-size="16" font-weight="700" fill="#1b2b33">20m</text></g>')

S["clean"] = svg(
    arm()
    + "".join(f'<path d="M{165+dx*40} {172+dy*30} l{dx*22} {dy*16}" stroke="#2a858e" stroke-width="3" stroke-linecap="round" opacity=".5" marker-end=""/>' for dx, dy in ((1,-1),(-1,-1),(1,1),(-1,1)))
    + f'<g><animateMotion dur="3s" repeatCount="indefinite" path="M165 120 a62 50 0 1 1 -1 0" rotate="0"/>'
      f'<rect x="-22" y="-16" width="44" height="32" rx="6" fill="#fff" stroke="#c7d6e6" stroke-width="2"/>'
      f'<rect x="-22" y="-16" width="44" height="9" rx="4" fill="#5b8fd6"/></g>')

S["remove_debris"] = svg(
    arm() + '<circle cx="172" cy="170" r="3.5" fill="#5a4a3a"/>'
    + f'<g>{hold(2.4, "0;.4;.55;1", "0 -60;0 0;0 0;0 -60")}'
      f'<path d="M172 166 L120 40 M178 166 L150 38" stroke="url(#wk-metal)" stroke-width="7" stroke-linecap="round"/>'
      f'<circle cx="175" cy="166" r="3.5" fill="#5a4a3a" opacity="0"><animate attributeName="opacity" values="0;0;1;1" keyTimes="0;.5;.55;1" dur="2.4s" repeatCount="indefinite"/></circle></g>')

S["dry"] = svg(arm() + f'<g>{hold(1, "0;.5;1", "0 -26;0 0;0 -26")}' + gauze(128, 140, 74, 60) + '</g>')

S["ointment"] = svg(
    arm()
    + '<path d="M142 168 q24 -6 48 -2" stroke="#fff8e6" stroke-width="7" fill="none" stroke-linecap="round" stroke-dasharray="60" stroke-dashoffset="60">'
      '<animate attributeName="stroke-dashoffset" values="60;0;0" keyTimes="0;.7;1" dur="2.6s" repeatCount="indefinite"/></path>'
    + f'<g>{hold(2.6, "0;.7;1", "0 0;48 -4;48 -4")}'
      '<g transform="translate(140 166) rotate(-38)"><path d="M0 0 l10 -6 h74 l6 6 l-6 6 h-74z" fill="#fff" stroke="#c9ced3" stroke-width="2"/>'
      '<rect x="80" y="-8" width="20" height="16" rx="3" fill="#d6463a"/><rect x="34" y="-5" width="30" height="10" rx="2" fill="#5b8fd6"/></g></g>')

S["close_edges"] = svg(
    arm(0, "cut")
    + "".join(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{.15+i*.18:.2f};{.25+i*.18:.2f};.9;1" dur="3.4s" repeatCount="indefinite"/>'
              f'<animateTransform attributeName="transform" type="translate" values="0 -20;0 -20;0 0;0 0;0 0" keyTimes="0;{.15+i*.18:.2f};{.25+i*.18:.2f};.9;1" dur="3.4s" repeatCount="indefinite"/>'
              f'<rect x="{148+i*15}" y="150" width="9" height="46" rx="2" fill="#fff" stroke="#d9d9cf"/></g>' for i in range(3)))

S["cover"] = svg(
    arm()
    + f'<g>{hold(2.8, "0;.35;.85;1", "0 -90;0 0;0 0;0 -90")}<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.25;.9;1" dur="2.8s" repeatCount="indefinite"/>'
      f'<rect x="105" y="150" width="120" height="44" rx="20" fill="#e2b48c"/><rect x="140" y="153" width="50" height="38" rx="5" fill="#fbf8f2" stroke="#e6d5c0"/>'
      + "".join(f'<circle cx="{115+j*9}" cy="{166+k*12}" r="1.4" fill="#c99a72"/>' for j in range(3) for k in range(2))
      + "".join(f'<circle cx="{198+j*9}" cy="{166+k*12}" r="1.4" fill="#c99a72"/>' for j in range(3) for k in range(2)) + '</g>')

S["wrap"] = svg(
    arm() + gauze(132, 146, 66, 52)
    + "".join(f'<path d="M{92+i*26} 140 l20 70" stroke="#fbfbf6" stroke-width="20" opacity="0">'
              f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{.1+i*.13:.2f};{.14+i*.13:.2f};.92;1" dur="3.6s" repeatCount="indefinite"/></path>' for i in range(6))
    + f'<g>{hold(3.6, "0;.92;1", "80 0;250 0;250 0")}<circle cx="20" cy="120" r="20" fill="#fbfbf6" stroke="#dedfd5" stroke-width="3"/><circle cx="20" cy="120" r="7" fill="#e7e7df"/></g>')

S["secure"] = svg(
    arm() + gauze(128, 142, 74, 60)
    + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#f4f1ea" stroke="#d8d2c4" opacity="0">'
              f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{.1+i*.18:.2f};{.18+i*.18:.2f};.9;1" dur="3.2s" repeatCount="indefinite"/></rect>'
              for i, (x, y, w, h) in enumerate(((116, 136, 98, 14), (116, 192, 98, 14), (120, 136, 14, 70), (196, 136, 14, 70)))))

S["monitor"] = svg(
    arm() + gauze(128, 142, 74, 60)
    + f'<g>{hold(3, "0;.5;1", "-30 0;30 0;-30 0")}<circle cx="165" cy="120" r="34" fill="#fff" fill-opacity=".35" stroke="#1d6b73" stroke-width="8"/>'
      f'<path d="M190 145 l30 30" stroke="#1d6b73" stroke-width="12" stroke-linecap="round"/></g>'
    + '<g transform="translate(300 30)"><rect width="76" height="70" rx="12" fill="#fff"/><rect width="76" height="20" rx="10" fill="#2a858e"/>'
      '<text x="38" y="54" text-anchor="middle" font-family="Figtree,sans-serif" font-size="20" font-weight="700" fill="#1b2b33">24h</text></g>')

S["seek_care"] = svg(
    '<rect x="110" y="90" width="180" height="150" rx="10" fill="#fff"/><path d="M96 96 L200 40 L304 96" fill="#cfe4e4" stroke="#fff" stroke-width="6" stroke-linejoin="round"/>'
    '<rect x="180" y="180" width="40" height="60" rx="4" fill="#9fc6c8"/>'
    + "".join(f'<rect x="{128+i*104}" y="112" width="40" height="34" rx="4" fill="#d6ebf5"/>' for i in range(2))
    + '<g><animateTransform attributeName="transform" type="scale" values="1;1.08;1" dur="1.8s" repeatCount="indefinite" additive="sum"/>'
      '<circle cx="200" cy="128" r="26" fill="#d6463a" transform="translate(0 0)"/><path d="M200 114v28M186 128h28" stroke="#fff" stroke-width="8" stroke-linecap="round"/></g>')

S["other"] = svg(
    '<rect x="110" y="120" width="180" height="120" rx="16" fill="#d6463a"/><rect x="110" y="120" width="180" height="26" fill="#b8372d"/>'
    '<path d="M200 158v52M174 184h52" stroke="#fff" stroke-width="14" stroke-linecap="round"/>'
    '<g><animateTransform attributeName="transform" type="rotate" values="0 110 120;-28 110 120;-28 110 120;0 110 120" keyTimes="0;.3;.8;1" dur="3s" repeatCount="indefinite"/>'
    '<rect x="104" y="96" width="192" height="30" rx="10" fill="#e0574a"/><rect x="176" y="84" width="48" height="16" rx="6" fill="#9e2e25"/></g>')

S["call"] = svg(
    '<rect x="160" y="50" width="80" height="160" rx="16" fill="#1b2b33"/><rect x="168" y="66" width="64" height="120" rx="6" fill="#e7f2f2"/>'
    '<text x="200" y="134" text-anchor="middle" font-family="Figtree,sans-serif" font-size="24" font-weight="700" fill="#b3261e">911</text>'
    + "".join(f'<path d="M{250+i*16} {110-i*8} q{16+i*6} {20+i*8} 0 {40+i*16}" stroke="#b3261e" stroke-width="5" fill="none" stroke-linecap="round">'
              f'<animate attributeName="opacity" values="0;1;0" dur="1.5s" begin="{i*.25}s" repeatCount="indefinite"/></path>' for i in range(3)))

ACTION_SCENES = S


# ---------- material illustrations (static, 200x200) ----------
def it(body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img">{DEFS}'
            f'<rect width="200" height="200" fill="#f4f8f8"/><ellipse cx="100" cy="176" rx="76" ry="10" fill="url(#wk-shadow)"/>{body}</svg>')

def packet(x, y, w, h, col, band, mark="", r=8):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{col}" stroke="#00000014"/>'
            f'<path d="M{x} {y+10} h{w}" stroke="#ffffff66" stroke-width="2" stroke-dasharray="3 3"/>'
            f'<rect x="{x+10}" y="{y+h*0.38}" width="{w-20}" height="{h*0.26}" rx="4" fill="{band}"/>{mark}')

I = {}
I["gloves"] = it(
    "".join(f'<g transform="translate({dx} {dy}) rotate({r} 100 100)"><rect x="66" y="84" width="68" height="70" rx="26" fill="{c}"/>'
            + "".join(f'<rect x="{66+k*17}" y="{34+abs(1.5-k)*9}" width="15" height="62" rx="7.5" fill="{c}"/>' for k in range(4))
            + f'<rect x="48" y="96" width="15" height="44" rx="7.5" fill="{c}" transform="rotate(-30 55 118)"/><rect x="70" y="146" width="60" height="18" rx="6" fill="{d}"/></g>'
            for dx, dy, r, c, d in ((-20, 4, -12, GLOVE_D, "#3e6fa8"), (18, 0, 10, GLOVE, GLOVE_D))))
I["adhesive-bandages"] = it(
    "".join(f'<g transform="rotate({r} 100 100) translate(0 {dy})"><rect x="34" y="84" width="132" height="34" rx="17" fill="#e2b48c" stroke="#c99a72"/>'
            f'<rect x="80" y="87" width="40" height="28" rx="4" fill="#fbf8f2"/>'
            + "".join(f'<circle cx="{48+j*9}" cy="{95+k*12}" r="1.4" fill="#c99a72"/><circle cx="{134+j*9}" cy="{95+k*12}" r="1.4" fill="#c99a72"/>' for j in range(3) for k in range(2)) + '</g>'
            for r, dy in ((-24, -28), (8, 6), (-6, 40))))
I["antiseptic-wipes"] = it(
    packet(30, 40, 96, 96, "#ffffff", "#4f86c6", '<path d="M78 76v24M66 88h24" stroke="#fff" stroke-width="5"/>', 6).replace('x="40"', 'x="40"')
    + f'<g transform="rotate(12 130 110)">' + packet(84, 62, 96, 96, "#f7fafc", "#4f86c6", '<path d="M132 98v24M120 110h24" stroke="#fff" stroke-width="5"/>', 6) + '</g>')
I["ointment"] = it(
    '<g transform="rotate(-20 100 100)"><path d="M28 100 l14 -20 h104 l10 20 l-10 20 h-104z" fill="#fff" stroke="#c9ced3" stroke-width="2"/>'
    '<path d="M42 80 v40" stroke="#c9ced3" stroke-width="2"/><rect x="156" y="88" width="24" height="24" rx="4" fill="#d6463a"/>'
    '<rect x="74" y="90" width="56" height="20" rx="3" fill="#d6463a"/><rect x="80" y="96" width="44" height="3" fill="#fff"/><rect x="80" y="102" width="30" height="3" fill="#fff"/></g>')
I["gauze-pads"] = it(
    f'<g transform="rotate(-8 100 100)"><rect x="44" y="54" width="96" height="96" rx="4" fill="url(#wk-gz)" stroke="{GAUZE_L}" stroke-width="2"/></g>'
    f'<rect x="64" y="40" width="96" height="96" rx="4" fill="url(#wk-gz)" stroke="{GAUZE_L}" stroke-width="2"/>'
    f'<g transform="rotate(10 120 140)"><rect x="92" y="104" width="80" height="60" rx="6" fill="#fff" stroke="#d8dde2" stroke-width="2"/><path d="M92 120 h80" stroke="#4f86c6" stroke-width="6"/></g>')
I["tape"] = it(
    '<circle cx="96" cy="100" r="56" fill="#f4f1ea" stroke="#d8d2c4" stroke-width="3"/><circle cx="96" cy="100" r="40" fill="#ebe5d8"/>'
    '<circle cx="96" cy="100" r="28" fill="#cfd8dc" stroke="#aeb9bf" stroke-width="3"/><circle cx="96" cy="100" r="20" fill="#f4f8f8"/>'
    '<path d="M150 116 q20 10 30 34 l-14 6 q-8 -18 -24 -26z" fill="#f4f1ea" stroke="#d8d2c4" stroke-width="2"/>')
I["tweezers"] = it('<path d="M36 164 L150 40 M48 172 L162 52" stroke="url(#wk-metal)" stroke-width="9" stroke-linecap="round"/>'
                   '<path d="M36 164 L48 172" stroke="#9aa6ae" stroke-width="10" stroke-linecap="round"/>')
I["compress-dressing"] = it(
    packet(22, 36, 156, 124, "#ffffff", "#2a858e", "", 10)
    + f'<rect x="44" y="96" width="112" height="44" rx="4" fill="url(#wk-gz)" opacity=".9"/>'
    + '<text x="100" y="80" text-anchor="middle" font-family="Figtree,sans-serif" font-size="13" font-weight="700" fill="#fff">5 × 9 in</text>')
I["roller-bandage"] = it(
    f'<path d="M100 126 h80 v36 h-80z" fill="url(#wk-gz)" stroke="{GAUZE_L}"/>'
    f'<ellipse cx="80" cy="96" rx="46" ry="58" fill="{GAUZE}" stroke="{GAUZE_L}" stroke-width="3"/>'
    f'<ellipse cx="80" cy="96" rx="34" ry="44" fill="url(#wk-gz)"/><ellipse cx="80" cy="96" rx="12" ry="16" fill="#e7e7df"/>')
I["triangular-bandage"] = it('<path d="M20 60 H180 L100 160 Z" fill="#f1e7d2" stroke="#d8c9a8" stroke-width="3" stroke-linejoin="round"/>'
                             '<path d="M60 60 L100 112 L140 60" stroke="#d8c9a8" stroke-width="2" fill="none" stroke-dasharray="5 5"/>')
I["cold-pack"] = it('<rect x="36" y="30" width="128" height="140" rx="20" fill="#7fb7ea" stroke="#5a94cf" stroke-width="3"/>'
                    '<rect x="36" y="30" width="128" height="22" rx="10" fill="#5a94cf"/>'
                    '<path d="M100 72v70M70 89l60 36M130 89l-60 36" stroke="#fff" stroke-width="7" stroke-linecap="round"/>')
I["foil-blanket"] = it('<rect x="34" y="40" width="132" height="120" rx="6" fill="#d9a634"/>'
                       '<path d="M34 40 L166 160 M166 40 L34 160 M100 40 V160 M34 100 H166" stroke="#f3d27a" stroke-width="3"/>'
                       '<path d="M34 40 h132 v40 L34 120z" fill="#c9ced6" opacity=".9"/><path d="M34 40 L120 120 M80 40 L34 80" stroke="#eef1f4" stroke-width="3"/>')
I["saline"] = it('<rect x="40" y="58" width="70" height="108" rx="16" fill="#e6f3fb" stroke="#a9cde6" stroke-width="3"/><rect x="58" y="36" width="34" height="26" rx="6" fill="#4f86c6"/>'
                 '<rect x="40" y="110" width="70" height="56" rx="0" fill="#bfe0f4" opacity=".6"/><rect x="50" y="84" width="50" height="22" rx="4" fill="#fff"/>'
                 '<g transform="rotate(25 140 110)"><rect x="128" y="52" width="26" height="100" rx="5" fill="#fff" stroke="#c9ced3" stroke-width="2"/>'
                 '<rect x="134" y="30" width="14" height="24" fill="#c9ced3"/><rect x="124" y="26" width="34" height="8" rx="3" fill="#9aa6ae"/><rect x="138" y="152" width="6" height="18" fill="#c9ced3"/></g>')
I["closure-strips"] = it('<rect x="30" y="44" width="140" height="112" rx="10" fill="#ffffff" stroke="#d8dde2" stroke-width="2"/>'
                         + "".join(f'<rect x="{46+i*22}" y="58" width="14" height="84" rx="2" fill="#f7f3ea" stroke="#e2dccd"/>' for i in range(6)))
I["nonstick-pad"] = it('<rect x="36" y="44" width="128" height="112" rx="6" fill="#fdfdfb" stroke="#dcdcd2" stroke-width="2"/>'
                       '<path d="M36 44 L164 156" stroke="#eef2f6" stroke-width="22" opacity=".9"/><rect x="36" y="44" width="128" height="112" rx="6" fill="none" stroke="#c7ccd2" stroke-width="2" stroke-dasharray="4 4"/>')
I["burn-gel"] = it(packet(34, 36, 132, 128, "#4f86c6", "#ffffff", '<path d="M100 74c14 18 20 28 20 36a20 20 0 0 1-40 0c0-8 6-18 20-36z" fill="#9fd3f0" stroke="#fff" stroke-width="3"/>', 12))
I["elastic-wrap"] = it('<ellipse cx="86" cy="100" rx="48" ry="60" fill="#e8c9a3" stroke="#c9a57c" stroke-width="3"/><ellipse cx="86" cy="100" rx="14" ry="18" fill="#f4f8f8"/>'
                       + "".join(f'<path d="M{50+i*8} {54+i*3} q6 46 0 92" stroke="#cfae86" stroke-width="2" fill="none"/>' for i in range(4))
                       + '<path d="M132 120 h44 v30 h-44z" fill="#e8c9a3"/><path d="M160 116 l14 -6 v14z M160 154 l14 6 v-14z" fill="#9aa6ae"/>')
I["trauma-shears"] = it(
    '<g transform="rotate(-35 100 100)">'
    '<path d="M100 92 L186 84 Q192 86 186 90 L104 102 Z" fill="url(#wk-metal)" stroke="#8d989f" stroke-width="1.5"/>'
    '<path d="M100 108 L180 112 Q186 116 180 118 L102 116 Z" fill="#c4ccd2" stroke="#8d989f" stroke-width="1.5"/>'
    '<circle cx="102" cy="100" r="6" fill="#7d8a93"/>'
    '<path d="M98 94 C70 84 52 60 36 64 C18 68 18 92 40 92 C58 92 76 96 96 100 Z" fill="#2a6fb0"/><ellipse cx="44" cy="78" rx="10" ry="8" fill="#f4f8f8"/>'
    '<path d="M98 106 C76 118 62 140 44 140 C24 140 24 116 44 112 C62 108 80 106 98 104 Z" fill="#2a6fb0"/><ellipse cx="46" cy="126" rx="10" ry="8" fill="#f4f8f8"/>'
    '</g>')
I["splint"] = it('<g transform="rotate(-30 100 100)"><rect x="70" y="16" width="60" height="168" rx="12" fill="#ff8a3d"/><rect x="76" y="16" width="48" height="168" rx="10" fill="#2f6fd0" opacity=".25"/>'
                 + "".join(f'<path d="M74 {40+k*30} h52" stroke="#fff" stroke-width="2" opacity=".6"/>' for k in range(5)) + '</g>')
I["eye-pad"] = it('<ellipse cx="100" cy="100" rx="66" ry="46" fill="#fff" stroke="#dcdcd2" stroke-width="3"/><ellipse cx="100" cy="100" rx="50" ry="32" fill="url(#wk-gz)"/>')
I["tourniquet"] = it('<path d="M30 130 C30 60 170 60 170 130" stroke="#1b2b33" stroke-width="22" fill="none" stroke-linecap="round"/>'
                     '<rect x="74" y="46" width="52" height="34" rx="6" fill="#33424b"/><rect x="40" y="56" width="120" height="12" rx="6" fill="#1b2b33"/>'
                     '<rect x="150" y="120" width="30" height="24" rx="4" fill="#d6463a"/><path d="M60 50 l-10 -10 M140 50 l10 -10" stroke="#33424b" stroke-width="6" stroke-linecap="round"/>')
I["compressed-gauze"] = it(packet(40, 50, 120, 100, "#e8eef3", "#2a858e", '<path d="M60 70 h80 M60 130 h80" stroke="#c4d0d8" stroke-width="3"/>', 14))
I["hemostatic-gauze"] = it(packet(34, 40, 132, 120, "#7a8a3f", "#f0e6c8", '<text x="100" y="112" text-anchor="middle" font-family="Figtree,sans-serif" font-size="14" font-weight="700" fill="#4b5523">HEMOSTATIC</text>', 12))
I["pressure-dressing"] = it('<rect x="20" y="64" width="160" height="72" rx="14" fill="#8a9a6a"/><rect x="64" y="70" width="72" height="60" rx="6" fill="url(#wk-gz)"/>'
                            '<rect x="150" y="76" width="22" height="48" rx="4" fill="#5a6a3e"/><path d="M20 100 h44 M136 100 h14" stroke="#6f7f52" stroke-width="4"/>')
I["marker"] = it('<g transform="rotate(-35 100 100)"><rect x="30" y="86" width="120" height="28" rx="10" fill="#1b2b33"/><rect x="150" y="90" width="22" height="20" rx="6" fill="#33424b"/>'
                 '<path d="M172 96 l14 4 -14 4z" fill="#1b2b33"/><rect x="40" y="92" width="60" height="16" rx="3" fill="#fff"/></g>')

ITEM_ART = I

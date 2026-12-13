"""Build fizzbuzz.ttf: a font whose shaping engine computes FizzBuzz.

Type a number, the font renders the number. Type a multiple of 3, it renders
"Fizz". No code runs: the answer is computed by OpenType GSUB lookups inside
the text shaper (HarfBuzz in Chrome/Firefox/Android, CoreText on Apple).

  Pass 1 (forward, chain-contextual): walk the digits left to right, rewriting
    each digit d into d.sK, where K is the running digit sum mod 3. The
    backtrack context sees the glyph we already rewrote, so the state carries.
  Pass 2 (reverse-chaining, right to left): the last digit of a run knows the
    whole answer: K==0 means divisible by 3, d in {0,5} means divisible by 5.
    It becomes the verdict glyph, and the verdict flows leftward through the
    run, hiding every digit before it (or restoring it, if the verdict is "no").
"""
import sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

PX, ADV, UPM = 100, 600, 1000  # 5x7 pixel cells, 1 px gap

BITMAPS = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "i": ["00100", "00000", "01100", "00100", "00100", "00100", "01110"],
    "z": ["00000", "00000", "11111", "00010", "00100", "01000", "11111"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "u": ["00000", "00000", "10001", "10001", "10001", "10011", "01101"],
}
NAMES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]


def draw(text):
    """Pixel outline for a string; returns (glyph, advance)."""
    pen = TTGlyphPen(None)
    for ci, ch in enumerate(text):
        for row, bits in enumerate(BITMAPS[ch]):
            for col, b in enumerate(bits):
                if b == "1":
                    x, y = ci * ADV + col * PX + 50, (6 - row) * PX
                    pen.moveTo((x, y)); pen.lineTo((x, y + PX))
                    pen.lineTo((x + PX, y + PX)); pen.lineTo((x + PX, y))
                    pen.closePath()
    return pen.glyph(), len(text) * ADV


glyphs, metrics = {}, {}
def add(name, text):
    if text:
        g, adv = draw(text)
    else:
        g, adv = TTGlyphPen(None).glyph(), 0
    glyphs[name], metrics[name] = g, (adv, 0)

add(".notdef", "")
glyphs[".notdef"], metrics[".notdef"] = TTGlyphPen(None).glyph(), (ADV, 0)
glyphs["space"], metrics["space"] = TTGlyphPen(None).glyph(), (ADV, 0)
for d, n in enumerate(NAMES):
    add(n, str(d))                      # what you type
    add(f"{n}.n", str(d))               # inner digit of a non-answer: shown
    add(f"{n}.tN", str(d))              # last digit of a non-answer: shown
    for k in range(3):
        add(f"{n}.s{k}", str(d))        # pass-1 state: running sum mod 3 = k
for v in ("F", "B", "FB"):
    add(f"hide.{v}", "")                # inner digit of an answer: vanishes
add("t.F", "Fizz")
add("t.B", "Buzz")
add("t.FB", "FizzBuzz")

S = [[f"{n}.s{k}" for n in NAMES] for k in range(3)]
ALL_S = [g for row in S for g in row]

def verdict(d, k):
    three, five = k == 0, d in (0, 5)
    return "t.FB" if three and five else "t.F" if three else "t.B" if five else f"{NAMES[d]}.tN"

cls = lambda gs: "[" + " ".join(gs) + "]"
fea = []
for k in range(3):
    fea.append(f"lookup ADD{k} {{")
    for d, n in enumerate(NAMES):
        fea.append(f"  sub {n} by {NAMES[d]}.s{(k + d) % 3};")
    fea.append(f"}} ADD{k};")

fea.append("lookup FORWARD {")
for k in range(3):
    fea.append(f"  sub {cls(S[k])} {cls(NAMES)}' lookup ADD{k};")
fea.append(f"  sub {cls(NAMES)}' lookup ADD0;")
fea.append("} FORWARD;")

XN = [f"{n}.n" for n in NAMES] + [f"{n}.tN" for n in NAMES]
fea.append("lookup BACKWARD {")
fea.append(f"  rsub {cls(ALL_S)}' {cls(XN)} by {cls([g.split('.')[0] + '.n' for g in ALL_S])};")
for v in ("F", "B", "FB"):
    fea.append(f"  rsub {cls(ALL_S)}' [hide.{v} t.{v}] by {cls(['hide.' + v] * len(ALL_S))};")
fea.append(f"  rsub {cls(ALL_S)}' by {cls([verdict(d, k) for k in range(3) for d in range(10)])};")
fea.append("} BACKWARD;")

fea.append("feature calt { lookup FORWARD; lookup BACKWARD; } calt;")
fea.append("feature liga { lookup FORWARD; lookup BACKWARD; } liga;")
fea_src = "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n" + "\n".join(fea)

order = list(glyphs)
fb = FontBuilder(UPM, isTTF=True)
fb.setupGlyphOrder(order)
fb.setupCharacterMap({0x20: "space", **{0x30 + d: n for d, n in enumerate(NAMES)}})
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=900, descent=-200)
fb.setupNameTable({"familyName": "Seidr FizzBuzz", "styleName": "Regular"})
fb.setupOS2(sTypoAscender=900, sTypoDescender=-200, usWinAscent=900, usWinDescent=200)
fb.setupPost()
addOpenTypeFeaturesFromString(fb.font, fea_src)
out = sys.argv[1] if len(sys.argv) > 1 else "fizzbuzz.ttf"
fb.save(out)
open(out.replace(".ttf", ".fea"), "w").write(fea_src)
print("wrote", out, len(order), "glyphs")

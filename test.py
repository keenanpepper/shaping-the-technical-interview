"""Shape numbers with HarfBuzz and check what the font renders against real FizzBuzz."""
import sys
import uharfbuzz as hb

blob = hb.Blob.from_file_path(sys.argv[1] if len(sys.argv) > 1 else "fizzbuzz.ttf")
font = hb.Font(hb.Face(blob))
WORD = {"t.F": "Fizz", "t.B": "Buzz", "t.FB": "FizzBuzz"}

def render(text):
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {})
    out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = font.glyph_to_string(info.codepoint)
        if name.startswith("hide."):
            assert pos.x_advance == 0
            continue
        out.append(WORD.get(name) or (" " if name == "space" else str("zero one two three four five six seven eight nine".split().index(name.split(".")[0]))))
    return "".join(out)

def fizzbuzz(n):
    return "FizzBuzz" if n % 15 == 0 else "Fizz" if n % 3 == 0 else "Buzz" if n % 5 == 0 else str(n)

N = 100_000
bad = [n for n in range(N) if render(str(n)) != fizzbuzz(n)]
line = " ".join(str(n) for n in range(1, 101))
whole = render(line) == " ".join(fizzbuzz(n) for n in range(1, 101))
big = 10**60 + 5  # sum of digits 6, ends in 5
print(f"{N - len(bad)}/{N} single numbers correct; first failures: {bad[:5]}")
print("1..100 on one line correct:", whole)
print(f"{big} ->", render(str(big)))
print(render(line)[:120])

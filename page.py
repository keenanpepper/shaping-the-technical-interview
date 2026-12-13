"""Write index.html with the font embedded. The page itself has no JavaScript."""
import base64, html

font = base64.b64encode(open("fizzbuzz.ttf", "rb").read()).decode()
fea = html.escape(open("fizzbuzz.fea").read())
nums = " ".join(str(n) for n in range(1, 101))

page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shaping the technical interview</title>
<meta name="claude:search" content="A working FizzBuzz computed entirely by a font's OpenType substitution rules, with no JavaScript. Type numbers into the box and the text shaper renders Fizz, Buzz or FizzBuzz in a blocky pixel typeface. A dark page in the style of a programming joke story, with the font's feature source code below.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=IBM+Plex+Sans:wght@400;600&family=IBM+Plex+Mono&display=swap" rel="stylesheet">
<style>
@font-face{{font-family:Seidr;src:url(data:font/ttf;base64,{font}) format("truetype")}}
:root{{color-scheme:light dark;--bg:light-dark(#ebe5d8,#15181c);--ink:light-dark(#17191c,#ece6da);--dim:light-dark(#5b5a55,#a29d93);--ac:light-dark(#b3241d,#ff5a47);--well:light-dark(#17191c,#0b0d10);--wink:#ece6da}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.6 "IBM Plex Sans",system-ui,sans-serif;overflow-x:clip}}
main{{max-width:1240px;margin:0 auto;padding:40px 20px 64px}}
h1{{font:800 clamp(32px,5.4vw,52px)/1.05 Syne,sans-serif;margin:0 0 12px}}
h2{{font:700 26px/1.15 Syne,sans-serif;margin:48px 0 10px}}
p{{max-width:68ch}}
.lede{{font-size:18px;color:var(--dim);margin:0 0 24px}}
.well{{background:var(--well);color:var(--wink);border-radius:6px;padding:20px 22px 14px}}
textarea{{display:block;width:100%;min-height:46vh;resize:vertical;background:transparent;color:var(--wink);border:0;outline:0;
  font:clamp(22px,3.2vw,34px)/1.5 Seidr,"IBM Plex Mono",monospace;letter-spacing:0;font-feature-settings:"calt" 1,"liga" 1;caret-color:var(--ac)}}
textarea:focus-visible{{box-shadow:inset 0 -2px 0 var(--ac)}}
.note{{font-size:14px;color:#a29d93;margin:10px 0 0}}
.steps{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:20px;margin-top:8px}}
.steps div{{border-top:3px solid var(--ac);padding-top:12px}}
.steps b{{display:block;font:700 19px/1.2 Syne,sans-serif;margin-bottom:6px}}
code,pre{{font-family:"IBM Plex Mono",monospace;font-size:14px}}
pre{{overflow-x:auto;background:var(--well);color:var(--wink);padding:16px;border-radius:6px}}
summary{{cursor:pointer;font-weight:600;min-height:44px;display:flex;align-items:center}}
.story p{{font-size:17px}}
.story em{{color:var(--ac);font-style:normal;font-weight:600}}
</style></head><body><main>
<h1>Shaping the technical interview</h1>
<p class="lede">FizzBuzz, computed by a font. Type into the box: there is no JavaScript on this page.</p>
<div class="well">
<label for="fb" class="note" style="margin:0 0 6px;display:block">Edit freely: add numbers, delete digits, paste a 60-digit one</label>
<textarea id="fb" spellcheck="false" autocomplete="off">{nums}</textarea>
<p class="note">Your browser asks the font to draw the digits you typed. The font's own substitution tables decide to draw Fizz instead.</p>
</div>

<h2>How the font does it</h2>
<div class="steps">
<div><b>1. Walk left to right</b>A chain-contextual lookup rewrites each digit into one of three twins: the digit, tagged with the running digit sum mod 3. Each rule looks back at the twin it just wrote, so the state carries along the number.</div>
<div><b>2. Judge at the last digit</b>The final digit now knows everything. Tagged 0 means divisible by 3. A 0 or 5 means divisible by 5. It turns into the glyph Fizz, Buzz, FizzBuzz or plain itself.</div>
<div><b>3. Walk back right to left</b>A reverse-chaining lookup carries the verdict leftward. Ahead of Fizz, every digit becomes a zero-width blank. Ahead of a plain digit, each one is restored.</div>
</div>
<p>68 glyphs, 2 working lookups, 14.6 KB. It was checked in HarfBuzz against real FizzBuzz for every number from 0 to 99,999, plus the 61-digit 10<sup>60</sup>+5. Chrome, Firefox and Android all shape text with HarfBuzz. Safari uses CoreText.</p>

<details><summary>The font's feature source (OpenType .fea)</summary><pre>{fea}</pre></details>

<h2>Transcript</h2>
<div class="story">
<p>"Write FizzBuzz," says the interviewer, and slides the laptop over. "Any language."</p>
<p>You open a text editor and type <em>1 2 3</em>. It says <em>1 2 Fizz</em>.</p>
<p>"You haven't written anything," he says. You agree. You haven't written a program. You have cut a typeface, and taught each digit to look over its shoulder at the one before it, and taught the last one to speak for the rest. The old ones carved runes for this. A rune is only a glyph that has decided what it means.</p>
<p>"But where does it run?" Everywhere text runs, you tell him. In his browser and his phone. In the address bar, if he lets it.</p>
<p>He types 15. It says FizzBuzz. He deletes the 5. It says 1. He looks at the 1 for a long time.</p>
</div>
</main></body></html>
"""
open("index.html", "w").write(page)
print("index.html", len(page), "bytes")

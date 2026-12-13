# Shaping the technical interview

FizzBuzz, computed by a font. Type `15` in this typeface and it renders `FizzBuzz`.
Nothing executes: the answer is worked out by the font's OpenType substitution
tables (GSUB), inside whatever text shaper draws it (HarfBuzz in Chrome, Firefox
and Android).

## How it works

A number is divisible by 3 when its digit sum is, and by 5 when it ends in 0 or 5.

1. **Forward pass** (chain-contextual lookup, left to right): each digit `d` is
   rewritten to `d.sK`, where `K` is the running digit sum mod 3. The rule's
   backtrack context matches the glyph it just rewrote, so the state carries.
2. **Verdict** (at the last digit): `K == 0` means Fizz, `d in {0,5}` means Buzz.
   The last digit becomes the `Fizz`, `Buzz` or `FizzBuzz` glyph, or stays itself.
3. **Backward pass** (reverse-chaining lookup, right to left): the verdict flows
   leftward. Ahead of an answer glyph, every digit becomes a zero-width blank;
   ahead of a plain digit, each digit is restored.

68 glyphs, 2 working lookups, about 15 KB.

## Files

- `build.py`: builds `fizzbuzz.ttf` (and `fizzbuzz.fea`, the feature source) with fontTools
- `test.py`: shapes 0–99,999, all of 1..100 on one line, and 10^60+5 with HarfBuzz and checks each against real FizzBuzz
- `page.py`: writes `index.html`, a demo page with the font embedded and no JavaScript

```sh
pip install fonttools uharfbuzz
python3 build.py && python3 test.py && python3 page.py
```

Inspired by Aphyr's "… the technical interview" stories.

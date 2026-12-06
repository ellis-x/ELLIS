"""Draw the quick start as a terminal that prints exactly what the example prints.

  .venv/bin/ellis run examples/golf > run.out 2>&1          (in a fresh checkout)
  python3 docs/images/quickstart.source.py run.out docs/images

Every line of the output is shown, in order and unaltered, in the terminal's one colour; a line longer than
the window wraps as a terminal wraps it, and the window scrolls when it is full.
"""
import html
import sys
from pathlib import Path

run_out, out = Path(sys.argv[1]), Path(sys.argv[2])
COMMAND = ".venv/bin/ellis run examples/golf"
COLS, ROWS = 100, 16                 # the window: 100 columns, 16 rows
W, PAD, FS, LH = 820, 22, 12.5, 19
CHAR = FS * 0.6
TOP = 34 + 22                        # under the title bar: baseline of the first row
H = TOP + LH * (ROWS - 1) + 16
LOOP, TYPE_END, STEP, HOLD = 17.0, 1.6, 0.3, 93.0   # seconds, seconds, seconds per row, percent

rows = []                            # (kind, text): the command, then the output wrapped at COLS
for line in run_out.read_text().splitlines():
    rows += [line[i:i + COLS] for i in range(0, max(len(line), 1), COLS)]
N = 1 + len(rows) + 1                # the command, the output, the prompt that comes back


def percent(seconds: float) -> float:
    return seconds / LOOP * 100


def shown_at(index: int) -> float:
    """When row `index` appears: the command is typed first, then a row every STEP."""
    return TYPE_END + 0.4 + STEP * (index - 1)


css, body = [], []
width = len(COMMAND) * CHAR + 2
css.append(f"@keyframes type {{ 0%,2% {{ width:0 }} {percent(TYPE_END):.2f}%,100% {{ width:{width:.0f}px }} }}")
body.append(f'<clipPath id="typed"><rect x="{PAD + 16}" y="{TOP - 14}" height="20" width="{width:.0f}" class="typed"/></clipPath>')
body.append(f'<text x="{PAD}" y="{TOP}" class="prompt">$</text>')
body.append(f'<text x="{PAD + 16}" y="{TOP}" class="cmd" clip-path="url(#typed)">{html.escape(COMMAND)}</text>')
for index, text in enumerate(rows, start=1):
    at = percent(shown_at(index))
    css.append(f"@keyframes r{index} {{ 0%,{at:.2f}% {{ opacity:0 }} {at + 0.05:.2f}%,{HOLD}% {{ opacity:1 }} 100% {{ opacity:0 }} }}")
    body.append(f'<text x="{PAD}" y="{TOP + LH * index}" style="animation:r{index} {LOOP}s linear infinite">{html.escape(text)}</text>')
last = N - 1
at = percent(shown_at(last))
css.append(f"@keyframes r{last} {{ 0%,{at:.2f}% {{ opacity:0 }} {at + 0.05:.2f}%,{HOLD}% {{ opacity:1 }} 100% {{ opacity:0 }} }}")
css.append("@keyframes blink { 0%,49% { opacity:1 } 50%,100% { opacity:0 } }")
body.append(f'<g style="animation:r{last} {LOOP}s linear infinite"><text x="{PAD}" y="{TOP + LH * last}" class="prompt">$</text>'
            f'<rect x="{PAD + 16}" y="{TOP + LH * last - 11}" width="{CHAR:.1f}" height="14" fill="#c9d1d9" style="animation:blink 1.1s steps(1) infinite"/></g>')

# the window scrolls one row up each time a row would fall under its last line
stops, shift = ["0% { transform: translateY(0px) }"], 0
for index in range(ROWS, N):
    at = percent(shown_at(index))
    stops.append(f"{at - 0.01:.2f}% {{ transform: translateY({-shift}px) }}")
    shift = (index - ROWS + 1) * LH
    stops.append(f"{at:.2f}% {{ transform: translateY({-shift}px) }}")
stops.append(f"100% {{ transform: translateY({-shift}px) }}")
css.append("@keyframes scroll { " + " ".join(stops) + " }")

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="A terminal running .venv/bin/ellis run examples/golf and printing its output: the baseline is scored at 466 bytes, each session starts from the best one so far and is archived with its value, down to 163 bytes; the run stops when three sessions bring no gain and prints the summary table.">
<style>
text {{ font: {FS}px ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace; fill: #c9d1d9; white-space: pre; }}
.title {{ font: 600 12px -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; fill: #8b949e; text-anchor: middle; }}
.prompt {{ fill: #7ee787; }}
.cmd {{ fill: #f0f6fc; }}
.typed {{ animation: type {LOOP}s steps({len(COMMAND)}, end) infinite; }}
.scroll {{ transform: translateY({-shift}px); animation: scroll {LOOP}s linear infinite; }}
{chr(10).join(css)}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="10" fill="#161b22" stroke="#30363d"/>
<path d="M0.5 32.5 H{W - 0.5}" stroke="#30363d"/>
<circle cx="20" cy="16.5" r="5.5" fill="#ff5f57"/><circle cx="38" cy="16.5" r="5.5" fill="#febc2e"/><circle cx="56" cy="16.5" r="5.5" fill="#28c840"/>
<text x="{W / 2}" y="20.5" class="title">ELLIS</text>
<clipPath id="window"><rect x="1" y="{TOP - 14}" width="{W - 2}" height="{LH * ROWS}"/></clipPath>
<g clip-path="url(#window)"><g class="scroll">
{chr(10).join(body)}
</g></g>
</svg>
"""
(out / "quickstart.svg").write_text(svg)
print(f"wrote quickstart.svg: {len(rows)} rows of output, {N} rows in all, window of {ROWS}; loop {LOOP}s")

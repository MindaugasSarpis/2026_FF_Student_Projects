"""Make the project video (video/project_video.mp4, under 30 s): the code running.

Not part of the analysis pipeline. Run it from Git Bash with the environment active:

    conda activate food-claims
    python video/make_video.py [readme.png]

The script really runs every command shown in the terminal (it DELETES results/ and
data/processed/ and rebuilds them with scripts/rebuild.sh), keeps the real output and
draws it, typed out, in a terminal window; then it shows a fresh figure and the README.
readme.png is optional: a screenshot of the README page on GitHub taken 1280 px wide.
Needs ffmpeg on the PATH (https://ffmpeg.org).
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "video" / "project_video.mp4"
W, H, FPS = 1920, 1080, 30
TYPE_SPEED = 28                                       # characters per second when "typing"

FONT_DIR = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
MONO = ImageFont.truetype(str(FONT_DIR / "DejaVuSansMono.ttf"), 20)
SANS = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 18)
SANS_BOLD = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 30)

DESK, TERM_BG, TERM_BAR, TERM_TXT = (222, 226, 232), (30, 30, 30), (52, 52, 52), (225, 225, 225)
GREEN, ORANGE, INK = (80, 200, 120), (244, 114, 48), (25, 25, 25)
PROMPT = "~/Ervinas_Trusilo$ "

# terminal window geometry
TX, TY, TW, TH, BAR = 50, 40, 1240, 990, 38
CHAR_W, LINE_H, PAD = MONO.getlength("M"), 27, 16
COLS = int((TW - 2 * PAD) // CHAR_W)
ROWS = int((TH - BAR - 2 * PAD) // LINE_H)

# what is typed in the terminal and what is really run (ls -C = the column layout ls uses in a terminal)
SCENES = [
    ("1", "The project folder", [("ls", "ls -C"), ("ls scripts results", "ls -C scripts results")]),
    ("2", "All settings in one file", [("head -12 config.json", None)]),
    ("3", "The claim detector I wrote", [("sed -n 45,56p scripts/clean.py", None)]),
    ("4", "Delete the results, rebuild with one command",
     [("rm -rf results data/processed && ls", "rm -rf results data/processed && ls -C"),
      ("bash scripts/rebuild.sh", None)]),
    ("5", "Fresh figures, written by the code", [("ls results", "ls -C results")]),
]
FIGURE = "fig4_light_zero_yogurts.png"


def run(cmd):
    """Run a command in the project folder and return its real output lines."""
    bash = shutil.which("bash")
    env = dict(os.environ, COLUMNS=str(COLS))
    r = subprocess.run([bash, "-c", cmd], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", env=env)
    lines = (r.stdout + r.stderr).replace("\r", "").expandtabs(8).rstrip("\n").split("\n")
    if r.returncode != 0:
        sys.exit(f"command failed: {cmd}\n" + "\n".join(lines))
    return lines


def wrap(segments):
    """Split one logical line (list of (text, colour)) into terminal rows of COLS characters."""
    rows, row, n = [], [], 0
    for text, col in segments:
        while text:
            take = text[:COLS - n]
            row.append((take, col))
            n += len(take)
            text = text[len(take):]
            if n >= COLS:
                rows.append(row)
                row, n = [], 0
    rows.append(row)
    return rows


class Terminal:
    def __init__(self):
        self.lines = []                                 # finished logical lines
        self.current = None                             # line being typed

    def rows(self):
        out = []
        for line in self.lines + ([self.current] if self.current else []):
            out += wrap(line)
        return out[-ROWS:]

    def draw(self, img, cursor):
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([TX + 6, TY + 8, TX + TW + 6, TY + TH + 8], 12, fill=(190, 194, 200))     # shadow
        d.rounded_rectangle([TX, TY, TX + TW, TY + TH], 12, fill=TERM_BG)
        d.rounded_rectangle([TX, TY, TX + TW, TY + BAR], 12, fill=TERM_BAR)
        d.rectangle([TX, TY + BAR - 12, TX + TW, TY + BAR], fill=TERM_BAR)
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([TX + 16 + i * 24, TY + 13, TX + 28 + i * 24, TY + 25], fill=c)
        d.text((TX + TW / 2, TY + BAR / 2), "Git Bash  -  ~/Ervinas_Trusilo", font=SANS, fill=(200, 200, 200), anchor="mm")
        rows = self.rows()
        for r, row in enumerate(rows):
            x, y = TX + PAD, TY + BAR + PAD + r * LINE_H
            for text, col in row:
                d.text((x, y), text, font=MONO, fill=col)
                x += CHAR_W * len(text)
        if cursor and rows:
            last = rows[-1]
            x = TX + PAD + CHAR_W * sum(len(t) for t, _ in last)
            y = TY + BAR + PAD + (len(rows) - 1) * LINE_H
            d.rectangle([x, y + 2, x + CHAR_W - 2, y + LINE_H - 4], fill=TERM_TXT)


def caption(img, number, text):
    d = ImageDraw.Draw(img)
    label = f"{number}   {text}"
    w = SANS_BOLD.getlength(label) + 44
    x1, y1 = W - 50, H - 40
    d.rounded_rectangle([x1 - w, y1 - 62, x1, y1], 10, fill=INK)
    d.text((x1 - w + 22, y1 - 31), number, font=SANS_BOLD, fill=ORANGE, anchor="lm")
    d.text((x1 - w + 22 + SANS_BOLD.getlength(number + "   "), y1 - 31), text, font=SANS_BOLD, fill="white", anchor="lm")


def window(content, title, address=None):
    """A light window (image viewer or browser) around an RGB image."""
    bar = 40 + (44 if address else 0)
    win = Image.new("RGBA", (content.width, content.height + bar), (255, 255, 255, 255))
    d = ImageDraw.Draw(win)
    d.rectangle([0, 0, content.width, 40], fill=(232, 234, 237))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([16 + i * 24, 14, 28 + i * 24, 26], fill=c)
    d.text((100, 20), title, font=SANS, fill=(60, 60, 60), anchor="lm")
    if address:
        d.rounded_rectangle([16, 48, content.width - 16, 78], 15, fill=(241, 243, 244))
        d.text((36, 63), address, font=SANS, fill=(80, 80, 80), anchor="lm")
    win.paste(content, (0, bar))
    return win


def overlay(base, win, xy, alpha):
    if alpha <= 0:
        return base
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([xy[0] + 8, xy[1] + 10, xy[0] + win.width + 8, xy[1] + win.height + 10],
                                     fill=(0, 0, 0, int(45 * alpha)))
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    w = win.copy()
    w.putalpha(Image.eval(win.getchannel("A"), lambda a: int(a * alpha)))
    layer.paste(w, xy)
    return Image.alpha_composite(Image.alpha_composite(base.convert("RGBA"), shadow), layer).convert("RGB")


def main():
    readme_png = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    term = Terminal()
    frames = []          # list of (terminal snapshot, caption, overlay function or None, cursor)

    def snap(n, cap, extra=None, cursor=True):
        rows = [list(r) for r in term.lines], (list(term.current) if term.current else None)
        for i in range(n):
            frames.append((rows, cap, extra, cursor and (len(frames) // 15) % 2 == 0, i, n))

    term.current = [(PROMPT, GREEN)]
    for number, cap_text, commands in SCENES:
        cap = (number, cap_text)
        for shown, real in commands:
            output = run(real or shown)
            for k in range(1, len(shown) + 1):                      # type the command
                term.current = [(PROMPT, GREEN), (shown[:k], TERM_TXT)]
                snap(max(1, round(FPS / TYPE_SPEED)), cap)
            snap(6, cap)
            term.lines.append(term.current)
            if shown.startswith("bash"):                            # long output: let it scroll by
                step = max(1, len(output) // (FPS * 3))
                for i in range(0, len(output), step):
                    term.lines += [[(t, TERM_TXT)] for t in output[i:i + step]]
                    term.current = None
                    snap(1, cap, cursor=False)
            else:
                term.lines += [[(t, TERM_TXT)] for t in output if t]
            term.current = [(PROMPT, GREEN)]
            snap(round(FPS * (1.6 if shown.startswith(("head", "sed", "bash")) else 0.8)), cap)

    # 5: a fresh figure opens over the terminal
    fig = Image.open(ROOT / "results" / FIGURE).convert("RGB")
    fig = fig.resize((1150, round(fig.height * 1150 / fig.width)), Image.LANCZOS)
    fig_win = window(fig, f"results/{FIGURE}")
    fig_xy = (W - fig_win.width - 60, 170)
    n = round(FPS * 2.8)
    for i in range(n):
        a = min(1, (i + 1) / 9)
        frames.append((None, ("5", "Fresh figures, written by the code"),
                       ("fig", a), False, i, n))

    # 6: the README with the results, scrolled in a browser
    if readme_png:
        page = Image.open(readme_png).convert("RGB").crop((330, 340, 1260, 7150))
        page = page.resize((1300, round(page.height * 1300 / page.width)), Image.LANCZOS)
        view_h = 900
        n = round(FPS * 5.5)
        stop = round(page.height * 0.47)                          # scroll down to the yogurt figure
        for i in range(n):
            t = max(0, min(1, (i - 12) / (n - 30)))
            y = round(stop * (3 * t * t - 2 * t * t * t))          # smooth start and stop
            frames.append((None, ("6", "The results in the README"), ("readme", min(1, (i + 1) / 9), y), False, i, n))

    last_term = None
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                           "-pix_fmt", "yuv420p", "-crf", "22", "-movflags", "+faststart", str(OUT)],
                          stdin=subprocess.PIPE)
    for rows, cap, extra, cursor, i, n in frames:
        if rows is not None:
            last_term = rows
        t = Terminal()
        t.lines, t.current = last_term
        img = Image.new("RGB", (W, H), DESK)
        t.draw(img, cursor)
        if extra and extra[0] == "fig":
            img = overlay(img, fig_win, fig_xy, extra[1])
        if extra and extra[0] == "readme":
            img = overlay(img, fig_win, fig_xy, 1)
            view = page.crop((0, extra[2], page.width, extra[2] + view_h))
            win = window(view, "README.md - Ervinas_Trusilo",
                         "github.com/bibchik/2026_FF_Student_Projects/blob/main/Ervinas_Trusilo/README.md")
            img = overlay(img, win, (W - win.width - 40, 40), extra[1])
        caption(img, *cap)
        ff.stdin.write(img.tobytes())
    ff.stdin.close()
    ff.wait()
    print(f"{OUT.name}: {len(frames) / FPS:.1f} s, {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

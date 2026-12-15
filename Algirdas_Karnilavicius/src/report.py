"""One-page report: reads the numbers from results/*.txt and draws results/report.pdf (A4, lab report style)"""
import textwrap
import matplotlib.pyplot as plt
from matplotlib import font_manager
from config import RESULTS_DIR, FIGURES_DIR, EXAMPLE_YEAR


def read_lines(filename):
    """All lines of one results file as a list."""
    with open(RESULTS_DIR / filename, encoding="utf-8") as f:
        return f.read().splitlines()


def after(lines, start):
    """The text after 'start' on the line that begins with it."""
    for line in lines:
        if line.startswith(start):
            return line[len(start):].strip()
    raise ValueError(f"no line starting with {start!r} - run the earlier steps first")


def words(text):
    """Split a result line into its pieces, without commas and brackets."""
    return text.replace(",", "").replace("(", "").replace(")", "").replace("[", "").replace("]", "").split()


numbers = read_lines("numbers.txt")
deadliness = read_lines("deadliness.txt")
trend = read_lines("trend.txt")

# --- pick out each number ---
peak = words(after(numbers, "Evening peak, Weekdays:"))            # ['17.55', '±', '0.30', 'h']
peak_hour, peak_error = float(peak[0]), float(peak[2])
peak_text = f"{int(peak_hour)}:{round(peak_hour % 1 * 60):02d} ± {round(peak_error * 60)} min"

week = [int(n) for n in words(after(numbers, "Crashes Mon-Sun:"))]
friday_vs_sunday = round(100 * (week[4] / week[6] - 1))
chi2_hours = after(numbers, "Chi2 against equal hours:")
chi2_weekdays = after(numbers, "Chi2 against equal weekdays:")

per_day = words(after(numbers, "Crashes per day, All days:"))    # ['153.0', '±', '0.7', 'width', '30.4', '±', '0.5', 'chance', 'alone', '12.4', ...]
width, chance = float(per_day[4]), float(per_day[9])
months = [float(n) for n in words(after(numbers, "Crashes per day Jan-Dec:"))]
season_chi2 = after(numbers, "Season:").split("chi2/ndf = ")[1]
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August",
               "September", "October", "November", "December"]
busiest = months.index(max(months))      # 0 = January
quietest = months.index(min(months))
rounded = words(after(numbers, "Times on :00 or :30:"))[0]

def fatal(name):
    """'12.98 ± 0.16' for one group, and the share as a number."""
    text = after(deadliness, f"Fatal share, {name}:").split(" %")[0]
    return text, float(text.split()[0])

unlit, unlit_value = fatal("Night, unlit")
lit, lit_value = fatal("Night, lit")
daylight, _ = fatal("Daylight")
snow, _ = fatal("Snow or ice road")
dry, _ = fatal("Dry road")
wet, _ = fatal("Wet road")
outside_unlit = words(after(deadliness, "Outside towns, Night, unlit:"))[0]
outside_lit = words(after(deadliness, "Outside towns, Night, lit:"))[0]

slope = words(after(trend, "Without 2020:"))                     # ['-670', '±', '172', 'crashes', ...]
trend_chi2 = after(trend, "Without 2020:").split("chi2/ndf = ")[1]

# --- the report page, A4, drawn with matplotlib ---
installed = [f.name for f in font_manager.fontManager.ttflist]
FONT = "DejaVu Sans"                  # matplotlib's own font, used if none of the others is installed
for name in ["Liberation Sans", "Helvetica", "Arial"]:      # Arial wins on Windows, like the lab template
    if name in installed:
        FONT = name
WIDTH, HEIGHT = 8.27, 11.69          # A4 in inches
LEFT, RIGHT = 0.75, 0.75             # margins in inches
page = plt.figure(figsize=(WIDTH, HEIGHT))
y = HEIGHT - 0.45                     # where the next line goes, in inches from the bottom


def text(x, line, size=10, weight="normal", align="left"):
    """One line of text at height y (inches)."""
    page.text(x / WIDTH, y / HEIGHT, line, fontsize=size, fontweight=weight, ha=align, va="top", fontfamily=FONT)


def paragraph(words_in, size=10, chars=104, bold_start=""):
    """Wrapped paragraph; moves y down. bold_start is printed bold in front of the first line."""
    global y
    lines = textwrap.wrap(words_in, chars - len(bold_start) // 2)
    for i, line in enumerate(lines):
        if i == 0 and bold_start:
            text(LEFT, bold_start, size, "bold")
            text(LEFT + 0.075 * len(bold_start), line, size)
        else:
            text(LEFT, line, size)
        y -= size / 72 * 1.25
    y -= 0.06


def heading(title):
    global y
    y -= 0.08
    text(LEFT, title, 13, "bold")
    y -= 0.3


# title block
text(WIDTH / 2, "WHEN ARE ROAD CRASHES IN FRANCE MOST LIKELY AND MOST DEADLY?", 14, align="center")
y -= 0.34
text(WIDTH / 2, "Algirdas Karnilavičius, Course II", 11, align="center")
y -= 0.2
text(WIDTH / 2, "Light Engineering, Faculty of Physics, Vilnius University", 11, align="center")
y -= 0.32

paragraph(f"to find out when road crashes in France happen most often and when they are most likely to kill someone. "
          f"I used all crashes with injuries from 2019-2025 from the French police database BAAC [1].",
          bold_start="Objective:")

heading("1   Method")
paragraph(f"For counts I used ±√n errors. For the share p of fatal crashes out of n crashes the standard error is")
y -= 0.02
text(WIDTH / 2, r"$\sigma_p = \sqrt{p\,(1-p)\,/\,n}$", 11, align="center")
text(WIDTH - RIGHT, "(1)", 10, align="right")
y -= 0.32
paragraph(f"To check if a pattern is real I compared it with equal bins using χ², and fitted it "
          f"with least squares (Gaussian or parabola for the evening peak, cosine for the season, line for the trend). "
          f"2020 was left out of the season, day-to-day and trend fits because of the lockdown. I only used crash "
          f"times to the hour, since police round them - {rounded} % of times are written at :00 or :30, when it "
          f"should be about 3 %.")

heading("2   Results and discussion")
# two figures side by side
figure_height = 1.75
for x0, box_width, name in [(LEFT, 3.45, "crashes_per_hour.png"), (LEFT + 3.75, 2.95, "fatal_share_lighting.png")]:
    picture = plt.imread(FIGURES_DIR / name)
    box = page.add_axes([x0 / WIDTH, (y - figure_height) / HEIGHT, box_width / WIDTH, figure_height / HEIGHT])
    box.imshow(picture, interpolation="antialiased")
    box.axis("off")
y -= figure_height + 0.08
paragraph("Figure 1: Left: average number of crashes in each hour of a day, Monday-Friday and Saturday-Sunday, "
          "France 2019-2025, dotted line is the fitted evening peak. Right: share of crashes where someone died, "
          "by lighting, dashed line is the share for all crashes.", size=8.5, chars=125)

# results table, caption above it
y -= 0.04
paragraph("Table 1: Main results, France 2019-2025. χ²/ndf compares the data with equal bins (hours, weekdays) "
          "or with the fitted shape (per day: Gaussian, season: cosine, trend: line).", size=8.5, chars=125)
per_day_chi2 = after(numbers, "Crashes per day, All days:").split("chi2/ndf = ")[1]
rows = [("Result", "Value", "χ²/ndf"),
        ("Evening peak on weekdays", peak_text, chi2_hours),
        ("Crashes on Fridays / Sundays", f"{week[4]:,} / {week[6]:,} (+{friday_vs_sunday} %)", chi2_weekdays),
        ("Crashes per day", f"{per_day[0]} ± {per_day[2]}", per_day_chi2),
        ("Spread of days / chance alone", f"{width} ± {per_day[6]} / {chance}", "-"),
        (f"Per day in {MONTH_NAMES[busiest]} / {MONTH_NAMES[quietest]} / August",
         f"{months[busiest]:.0f} / {months[quietest]:.0f} / {months[7]:.0f}", season_chi2),
        ("Fatal share night unlit / lit, %", f"{unlit} / {lit}", "-"),
        ("Fatal share daylight, %", daylight, "-"),
        ("Fatal share dry / wet / snow or ice, %", f"{dry} / {wet} / {snow}", "-"),
        ("Trend without 2020, crashes per year", f"{slope[0]} ± {slope[2]}", trend_chi2)]
# grid table like in my lab reports: every cell boxed, centred on the page
column_widths = [2.35, 2.45, 0.85]                     # inches
table_left = WIDTH / 2 - sum(column_widths) / 2
row_height = 0.16
y -= 0.02
top = y + 0.03
for i, row in enumerate(rows):
    x = table_left
    for column_width, cell in zip(column_widths, row):
        text(x + column_width / 2, cell, 8.5, align="center")
        x += column_width
    y -= row_height
bottom = y + 0.03
for line_y in [top - i * row_height for i in range(len(rows) + 1)]:          # horizontal lines
    page.add_artist(plt.Line2D([table_left / WIDTH, (table_left + sum(column_widths)) / WIDTH],
                               [line_y / HEIGHT] * 2, color="black", lw=0.6))
x = table_left
for column_width in [0] + column_widths:                                     # vertical lines
    x += column_width
    page.add_artist(plt.Line2D([x / WIDTH] * 2, [bottom / HEIGHT, top / HEIGHT], color="black", lw=0.6))
y -= 0.14

paragraph(f"Most crashes happen when people drive to and from work (Figure 1, left). On workdays there is a morning peak "
          f"at 8:00 and a bigger one in the evening, while weekends have no morning peak but more crashes at night. "
          f"Crashes per day vary {width / chance:.1f} times more than random (Poisson) chance would give "
          f"(crashes_per_day.png shows {EXAMPLE_YEAR} day by day), and the cosine fit fails because every August there "
          f"is a big drop, probably holidays. The deadliest crashes are at night on roads without lights (Figure 1, right) "
          f"- {unlit_value / lit_value:.1f} times more often fatal than on lit roads. {outside_unlit} % of these happen "
          f"outside towns (only {outside_lit} % for lit roads), where people drive faster. The data counts crashes, not "
          f"how much people drive, so these reasons are likely but not tested.")

heading("3   Conclusions")
paragraph(f"1. Most crashes on weekday evenings (peak {peak_text}) and Fridays, fewest in winter and August.")
y += 0.05
paragraph(f"2. Night crashes on unlit roads are the deadliest, ({unlit}) % fatal, {unlit_value / lit_value:.1f} times more than on lit roads.")
y += 0.05
paragraph(f"3. The number of crashes goes down slowly, {slope[0].lstrip('-')} ± {slope[2]} per year, but not in a straight line.")

heading("References")
paragraph("[1] Ministère de l'Intérieur, ONISR, Annual Road Traffic Injury Databases - Years 2005 to 2025 (BAAC), "
          "data.europa.eu/data/datasets/53698f4ca3a729239d2036df (2026).", size=8.5, chars=125)

page.savefig(RESULTS_DIR / "report.pdf", dpi=300)       # 300 dpi so the figures stay sharp
plt.close()
print("Saved the report to", RESULTS_DIR / "report.pdf")

import base64
import csv
import html
import math
import sys
import traceback
from pathlib import Path

import numpy as np
import pymupdf
import weasyprint

# A4 portrait with 1.5 cm margins: usable width and the height left for a figure
PAGE_WIDTH_CM = 18.0
FIGURE_HEIGHT_CM = 22.0
ROW_HEIGHT_IN = 4  # height of one row of panels in the replicate figure
PANEL_WIDTH_IN = 5  # width of one panel in the replicate figure

STAT_LABELS = {
    "alignment_length": "Alignment length (columns)",
    "num_sequences": "Number of sequences",
    "pairwise_identity_percent": "Pairwise identity (%)",
    "identical_sites_percent": "Identical sites (%)",
    "max_sequence_length": "Max sequence length",
    "min_sequence_length": "Min sequence length",
}

CSS = """
body { font-family: Arial, "Liberation Sans", Helvetica, sans-serif;
       font-size: 10.5pt; color: #222; line-height: 1.35; }
h1 { font-size: 22pt; margin: 0 0 0.6cm 0; }
h2 { font-size: 16pt; margin: 0.8cm 0 0.3cm 0; border-bottom: 1px solid #999; padding-bottom: 2pt;
     page-break-after: avoid; }
h3 { font-size: 13pt; margin: 0.6cm 0 0.2cm 0; page-break-after: avoid; }
h4 { font-size: 11pt; margin: 0.4cm 0 0.15cm 0; page-break-after: avoid; }
table { border-collapse: collapse; margin: 0.2cm 0 0.4cm 0; font-size: 9.5pt; }
th, td { border: 1px solid #bbb; padding: 3pt 8pt; text-align: left; }
th { background: #eee; }
table.stats th { background: #5a5c7b; color: #fff; }
table.files th, table.files td { border: none; }
table.files th { background: #5a5c7b; color: #fff; border-bottom: 1px solid #999; }
tr { page-break-inside: avoid; }
img { display: block; margin: 0.2cm auto; max-width: 100%; page-break-inside: avoid; }
p.caption { color: #444; font-size: 9.5pt; font-style: italic; }
a { color: #1a4f8b; text-decoration: none; }
code { font-family: inherit; font-size: 9pt; }
code.path { font-family: "Courier New", "Liberation Mono", Courier, monospace; }
@page { size: A4 portrait; margin: 1.5cm;
        @bottom-right { content: counter(page); font-family: Arial, "Liberation Sans", sans-serif;
                        font-size: 9pt; color: #666; } }
@media print { img { max-height: 22cm; } }
@media screen { body { max-width: 1100px; margin: 2rem auto; padding: 0 1.5rem; } }
"""


# ----------------------------------------------------------------------------
# html helpers
# ----------------------------------------------------------------------------
def esc(value):
    return html.escape(str(value))


def table_html(headers, rows, css_class=""):
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{esc(v)}</td>" for v in row) + "</tr>" for row in rows)
    attribute = f' class="{css_class}"' if css_class else ""
    return f"<table{attribute}><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def image_html(png, alt):
    encoded = base64.b64encode(png).decode("ascii")
    return f'<img alt="{esc(alt)}" src="data:image/png;base64,{encoded}">'


def link(text, href, links):
    """A link in the html report; the pdf only gets the text."""
    return f'<a href="{esc(href)}">{esc(text)}</a>' if links else esc(text)

def file_link(text, href, links):
    """Html: a link with the given text. Pdf: the path of the file, as a path."""
    if links:
        return f'<a href="{esc(href)}">{esc(text)}</a>'
    return f"<code class='path'>{esc(href)}</code>"

def relative(path, start):
    from os.path import relpath
    return Path(relpath(path, start)).as_posix()


def stats_rows(csv_path):
    """Alignment statistics: a one-row csv is shown as Metric | Value."""
    with open(csv_path, newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"{csv_path} has no rows")
    if len(rows) == 1:
        return [STAT_LABELS.get(key, key.replace("_", " ")) for key in rows[0]], [list(rows[0].values())]
    return list(rows[0].keys()), [list(row.values()) for row in rows]


# ----------------------------------------------------------------------------
# figures: pdf -> png
# ----------------------------------------------------------------------------
def render(pdf_path, dpi, clip=None):
    """PNG bytes of the first page of a pdf (or of the area clip)."""
    page = pymupdf.open(str(pdf_path))[0]
    zoom = dpi / 72
    return page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False).tobytes("png")


def row_clips(pdf_path, n_rows, rows_per_image):
    """Areas of the page, each with at most rows_per_image rows of panels. The cuts
    are made in the blank space between the rows."""
    page = pymupdf.open(str(pdf_path))[0]
    rect = page.rect
    if n_rows <= rows_per_image:
        return [rect]

    pixmap = page.get_pixmap(matrix=pymupdf.Matrix(60 / 72, 60 / 72), colorspace=pymupdf.csGRAY, alpha=False)
    gray = np.frombuffer(pixmap.samples, dtype=np.uint8).reshape(pixmap.height, pixmap.stride)[:, :pixmap.width]
    blank = (gray >= 250).all(axis=1)
    height = pixmap.height
    row_height = height / n_rows

    cuts = [0]
    for k in range(rows_per_image, n_rows, rows_per_image):
        target = int(round(k * row_height))
        low, high = max(1, int(target - 0.3 * row_height)), min(height - 2, int(target + 0.3 * row_height))
        free = [y for y in range(low, high + 1) if blank[y]]
        if free:
            y = min(free, key=lambda value: abs(value - target))
            top, bottom = y, y
            while top > 0 and blank[top - 1]:
                top -= 1
            while bottom < height - 1 and blank[bottom + 1]:
                bottom += 1
            target = (top + bottom) // 2  # middle of the blank band
        cuts.append(target)
    cuts.append(height)

    factor = rect.height / height
    return [pymupdf.Rect(rect.x0, rect.y0 + a * factor, rect.x1, rect.y0 + b * factor)
            for a, b in zip(cuts, cuts[1:])]


def rows_per_image(columns):
    """How many rows of panels fit on a page at the size the figure gets there."""
    scale = min(1.0, PAGE_WIDTH_CM / (PANEL_WIDTH_IN * columns * 2.54))
    return max(1, int(FIGURE_HEIGHT_CM // (ROW_HEIGHT_IN * 2.54 * scale)))


def count_proteins(csv_path):
    with open(csv_path, newline="") as handle:
        return len({row["protein"] for row in csv.DictReader(handle)})


# ----------------------------------------------------------------------------
# report
# ----------------------------------------------------------------------------
def body_html(title, content, variance, replicates, plddt_threshold, links):
    parts = [f"<h1>{esc(title)}</h1>"]
    if content["rulegraph"]:
        graph = content["rulegraph"]
        parts += [
            "<h2>Workflow</h2>",
            image_html(graph["png"], "Snakemake rule graph"),
            '<p class="caption">Snakemake rule graph of this run: one box for each rule, with arrows '
            "from a rule to the rules that use its results. "
            f"{file_link('Figure as PDF', graph['pdf_link'], links)}.</p>",
        ]
    if content["files"]:
        rows = "".join(
            f"<tr><td>{esc(label)}</td><td><code class='path'>{link(path, path, links)}</code></td></tr>"
            for label, path in content["files"]
        )
        parts += [
            "<h2>Main result files</h2>",
            '<table class="files"><thead><tr><th>Result</th><th>File</th></tr></thead>'
            f"<tbody>{rows}</tbody></table>",
            '<p class="caption">Paths are relative to the folder of this report.</p>',
        ]
    if content["stats"]:
        headers, rows, source, source_link = content["stats"]
        parts += [
            "<h2>Amino acids</h2>", "<h3>Alignment statistics</h3>",
            table_html(headers, rows, "stats"),
            f'<p class="caption"><code class="path">{link(source, source_link, links)}</code></p>',
        ]
        if content["aa_tree"]:
            parts += [
                "<h3>Amino acid tree</h3>",
                image_html(content["aa_tree"]["png"], "amino acid tree"),
                '<p class="caption">Maximum-likelihood tree of the amino acid alignment, midpoint rooted. '
                "Colours are only for orientation. "
                f"{file_link('Figure as PDF', content['aa_tree']['pdf_link'], links)}.</p>",
            ]

    if content["sets"]:
        parts.append("<h2>Structures</h2>")
    for item in content["sets"]:
        hist = item["histogram"]
        parts += [
            f"<h3>{esc(item['name'])}</h3>", "<h4>Average pLDDT of the best structures</h4>",
            image_html(hist["png"], f"average pLDDT of the best structures of {item['name']}"),
            '<p class="caption">The best structure of each protein - AlphaFold3 replicate '
            "with the highest mean pLDDT of the C-alpha atoms. Structures with an average pLDDT below "
            f"{plddt_threshold:g} are named on the right. "
            f"{file_link('Figure pdf file', hist['pdf_link'], links)}, "
            f"{file_link('csv table', hist['csv_link'], links)}.</p>",
        ]

        if item["trees"]:
            tree = item["trees"]
            parts += [f"<h4>{esc(tree['heading'])}</h4>", image_html(tree["png"], tree["heading"]),
                      f'<p class="caption">{esc(tree["caption"])} '
                      f"{file_link('Figure as PDF', tree['pdf_link'], links)}.</p>"]

        if item["variance"]:
            norm = ("H / log2(20)" if variance["entropy_norm"] == "alphabet"
                    else "H / log2(number of residues in the column)")
            parts += [
                "<h4>Average pLDDT and 3Di entropy per alignment position</h4>",
                image_html(item["variance"]["png"], f"pLDDT and 3Di entropy of {item['name']}"),
                '<p class="caption">Average pLDDT of the best structures (dots, left axis) and '
                f"normalised 3Di entropy; "
                f"Columns with fewer than {variance['min_occupancy']:.0%} of the structures "
                f"have no entropy; the black line is a {variance['smooth_window']}-position smoothed "
                f"average. {file_link('Figure as PDF', item['variance']['pdf_link'], links)}.</p>",
            ]

        if item["replicates"]:
            info = item["replicates"]
            parts.append("<h4>Variance between replicates</h4>")
            for k, png in enumerate(info["pngs"], start=1):
                parts.append(image_html(png, f"replicate variance of {item['name']}, part {k}"))
            parts.append(
                '<p class="caption">Each panel is one protein, each dot - one residue position, coloured '
                "by position number. X axis shows the average pLDDT between the replicates and Y axis shows the number of unique "
                "3Di characters among the replicates."
                f"{file_link('Figure as PDF', info['pdf_link'], links)}, "
                f"{file_link('numbers as CSV', info['csv_link'], links)}.</p>"
            )
    return "\n".join(parts)


def document_html(title, body):
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{esc(title)}</title><style>{CSS}</style></head><body>\n{body}\n</body></html>\n")


def main(title, dpi, html_path, pdf_path, rulegraph_pdf,result_labels, result_files, aln_stats, aa_tree_pdfs, tree_3di_pdfs, tanglegram_pdfs,
         sets, histogram_pdfs, histogram_csvs, plddt_threshold, variance_pdfs, replicate_pdfs,
         replicate_csvs, variance, replicates):
    html_path = Path(html_path)
    report_dir = html_path.parent

    content = {"rulegraph": {"png": render(rulegraph_pdf[0], dpi), 
                             "pdf_link": relative(rulegraph_pdf[0], report_dir)} if rulegraph_pdf else None,
               "files": [(label, relative(path, report_dir)) for label, path in zip(result_labels, result_files)],
               "stats": None, "aa_tree": None, "sets": []}
    if aln_stats:
        headers, rows = stats_rows(aln_stats[0])
        content["stats"] = (headers, rows, Path(aln_stats[0]).name, relative(aln_stats[0], report_dir))

    if aa_tree_pdfs:  # only the amino acid tree was made
        content["aa_tree"] = {"png": render(aa_tree_pdfs[0], dpi),
                              "pdf_link": relative(aa_tree_pdfs[0], report_dir)}

    for i, name in enumerate(sets):
        item = {"name": name, "variance": None, "replicates": None, "trees": None,
                "histogram": {"png": render(histogram_pdfs[i], dpi),
                              "pdf_link": relative(histogram_pdfs[i], report_dir),
                              "csv_link": relative(histogram_csvs[i], report_dir)}}
        for pdfs, heading, caption in (
            (tree_3di_pdfs, "3Di tree",
             "3Di tree inferred with IQTREE-3, midpoint rooted. Colours are only for orientation."),
            (tanglegram_pdfs, "Amino acid and 3Di trees",
             "Amino acid tree (left) and 3Di tree (right), both midpoint rooted. Amino acid tree was infered with IQTREE-2 and 3Di tree was inferred with IQTREE-3. Tips with the same "
             "accession are connected by a line. Colours are only for orientation."),
        ):
            if pdfs:
                item["trees"] = {"heading": heading, "caption": caption, "png": render(pdfs[i], dpi),
                                 "pdf_link": relative(pdfs[i], report_dir)}
        if variance_pdfs:
            item["variance"] = {"png": render(variance_pdfs[i], dpi),
                                "pdf_link": relative(variance_pdfs[i], report_dir)}
        if replicate_pdfs:
            columns = replicates["columns"]
            n_rows = math.ceil(count_proteins(replicate_csvs[i]) / columns)
            clips = row_clips(replicate_pdfs[i], n_rows, rows_per_image(columns))
            item["replicates"] = {"pngs": [render(replicate_pdfs[i], dpi, clip=clip) for clip in clips],
                                  "pdf_link": relative(replicate_pdfs[i], report_dir),
                                  "csv_link": relative(replicate_csvs[i], report_dir)}
        content["sets"].append(item)

    # html: self-contained (figures are embedded) with links to the original figures and tables
    html_path.write_text(
        document_html(title, body_html(title, content, variance, replicates, plddt_threshold, links=True)),
        encoding="utf-8",
    )
    # pdf: the same without the links (relative paths mean nothing in a pdf)
    weasyprint.HTML(
        string=document_html(title, body_html(title, content, variance, replicates, plddt_threshold, links=False))
    ).write_pdf(str(pdf_path))
    print(f"Report written: {html_path}, {pdf_path}", file=sys.stderr)


if __name__ == "__main__":
    with open(snakemake.log[0], "w") as log:
        sys.stderr = log
        try:
            main(
                snakemake.params.title,
                snakemake.params.dpi,
                snakemake.output.html,
                snakemake.output.pdf,
                list(snakemake.input.rulegraph_pdf),
                list(snakemake.params.result_labels),
                list(snakemake.input.result_files),
                list(snakemake.input.aln_stats),
                list(snakemake.input.aa_tree_pdfs),
                list(snakemake.input.tree_3di_pdfs),
                list(snakemake.input.tanglegram_pdfs),
                list(snakemake.params.sets),
                list(snakemake.input.histogram_pdfs),
                list(snakemake.input.histogram_csvs),
                snakemake.params.plddt_threshold,
                list(snakemake.input.variance_pdfs),
                list(snakemake.input.replicate_pdfs),
                list(snakemake.input.replicate_csvs),
                dict(snakemake.params.variance),
                dict(snakemake.params.replicates),
            )
        except Exception:
            traceback.print_exc()
            sys.exit(1)
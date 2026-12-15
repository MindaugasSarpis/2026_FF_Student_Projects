import re
import statistics
import sys
import traceback

import matplotlib as mpl
import numpy as np

mpl.use("Agg")
import baltic as bt
import matplotlib.pyplot as plt
from baltic import bt_utils
from cmcrameri import cm

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.weight": 400,
    "pdf.fonttype": 42,
    "text.usetex": False,
})

AA_TITLE = "Amino acid tree"
TDI_TITLE = "3Di tree"
DEFAULT_COLOUR = "silver"  # tips that have no partner in the other tree
TREE_WIDTH_IN = 6.0        # width of one tree (branches only, without the names)
LINK_WIDTH_IN = 1.2        # width of the crossing part of the connecting lines
MAX_FIGURE_WIDTH_IN = 18.0  # the tanglegram gets wider only if the names need it
MIN_FONT, MAX_FONT = 5, 11
TOP_MARGIN_IN = 0.8        # room for the titles


# ----------------------------------------------------------------------------
# names
# ----------------------------------------------------------------------------
def match_key(name):
    """Accession used to match tips: the text before the first pipe and before the
    first dot (AAF69255.1|influenzaA|birds|H9N2 and AAF69255 both give AAF69255)."""
    return name.strip().strip("'\"").split("|")[0].split(".")[0].strip()


def tip_label(name):
    """Text shown at a tip: the full name."""
    return name.strip().strip("'\"").replace("_", " ")


def index_tips(tree, label):
    """Match ID -> tip. Repeated IDs would give wrong links, so it is an error."""
    tips = {}
    for tip in tree.get_external():
        key = match_key(tip.name)
        if key in tips:
            raise ValueError(f"{label}: the accession {key} occurs more than once in the tree")
        tips[key] = tip
    return tips


# ----------------------------------------------------------------------------
# trees
# ----------------------------------------------------------------------------
def load_tree(path):
    tree = bt.load_newick(str(path), "divergence")
    tree.midpoint_root(fixSingletons=True)
    tree.traverse_tree()
    tree.sort_branches()
    return tree


def tips_under(node):
    return [node.name] if node.is_leaf() else [n for c in node.children for n in tips_under(c)]


def untangle(tree_ref, tree_mov):
    """Reorder the branches of tree_mov so that its tips line up with tree_ref."""
    tree_ref.sort_branches()
    ref_y = {match_key(k.name): k.y for k in tree_ref.get_external()}
    tree_mov.traverse_tree()

    def key(node):
        ys = [ref_y[match_key(n)] for n in tips_under(node) if match_key(n) in ref_y]
        # baltic gives the first child the highest y, hence the minus sign
        return -statistics.mean(ys) if ys else 0.0

    tree_mov.sort_branches(sortFxn=key)


def align_tops(*trees):
    """Shift the trees vertically so that their top tips are level."""
    top = max(max(k.y for k in t.get_external()) for t in trees)
    for t in trees:
        shift = top - max(k.y for k in t.get_external())
        for k in t.Objects:
            k.y += shift


def lipari_colours(tree):
    """Key -> colour of every tip of a tree, by position from top to bottom."""
    tips = sorted(tree.get_external(), key=lambda k: -k.y)
    shades = cm.lipari(np.linspace(0.05, 0.85, max(len(tips), 2)))
    return {match_key(k.name): tuple(shades[i]) for i, k in enumerate(tips)}


# ----------------------------------------------------------------------------
# drawing
# ----------------------------------------------------------------------------
def font_size(n_tips):
    return float(min(MAX_FONT, max(MIN_FONT, 440 / max(n_tips, 1))))


def draw_tree(tree, ax, xfun, colours, fontsize, labels, mirrored):
    """Branches, coloured tips and the names of the tips."""
    tree.plot_tree(ax, xCoordinateFxn=xfun, colour="black", width=1.6, autoSort=False,
                   recomputeCoordinates=False, plotClades=False)
    tree.plot_points(ax, targetFxn=lambda k: k.is_leaf(), xCoordinateFxn=xfun,
                     colourFxn=lambda k: colours.get(match_key(k.name), DEFAULT_COLOUR),
                     pointSize=max(8, fontsize * 4.5), outline=True, outlineColour="black",
                     outlineSize=max(14, fontsize * 8), zorder=5, recomputeCoordinates=False)
    for tip in tree.get_external():
        text = labels(tip)
        if text is not None:
            # the name stands above the line that runs to the other tree (if there is one)
            ax.text(xfun(tip) + (-0.06 if mirrored else 0.06), tip.y + labels.lift(tip),
                    text, ha="right" if mirrored else "left", va=labels.va(tip),
                    fontsize=fontsize, color="black")


class Labels:
    """What is written at the tips of one tree and where."""

    def __init__(self, text_fxn, linked, row):
        self.text_fxn, self.linked, self.row = text_fxn, linked, row

    def __call__(self, tip):
        return self.text_fxn(tip)

    def lift(self, tip):
        return 0.12 * self.row if match_key(tip.name) in self.linked else 0.0

    def va(self, tip):
        return "bottom" if match_key(tip.name) in self.linked else "center"


def finish(fig, ax, tips_y, width_in, height_in, titles):
    row_range = (min(tips_y), max(tips_y))
    top_rows = TOP_MARGIN_IN / height_in * (row_range[1] - row_range[0] + 2) * 1.0
    ax.set_xlim(0, width_in)
    ax.set_ylim(row_range[0] - 1, row_range[1] + 1 + top_rows)
    bt_utils.clean_axes(ax, hideSpines=["left", "top", "right", "bottom"], removeTickLabels="both")
    for x, text in titles:
        ax.text(x / width_in, 1 - 0.1 / height_in, text, transform=ax.transAxes,
                ha="center", va="top", fontsize=20, fontweight="bold")


def char_width_in(fontsize):
    return fontsize * 0.58 / 72


def plot_single(path, kind, pdf_path):
    """One tree, tips facing right."""
    tree = load_tree(path)
    tips = index_tips(tree, kind)
    n = len(tips)
    fs = font_size(n)
    row = fs * 1.4 / 72  # height of one tip in inches
    text = (lambda k: tip_label(k.name)) if kind == "aa" else (lambda k: k.name.strip().strip("'\""))
    longest = max(len(text(k)) for k in tips.values())
    width_in = TREE_WIDTH_IN + longest * char_width_in(fs) + 0.5
    height_in = n * row + 0.6 + TOP_MARGIN_IN
    height_in = max(height_in, 3.0)

    fig = plt.figure(figsize=(width_in, height_in))
    ax = fig.add_axes([0, 0, 1, 1])
    height = max(k.height for k in tree.get_external()) or 1.0
    xfun = lambda k: 0.2 + k.height / height * TREE_WIDTH_IN
    labels = Labels(text, set(), (tree.get_external()[0].y - tree.get_external()[-1].y) / max(n - 1, 1) or 1)
    draw_tree(tree, ax, xfun, lipari_colours(tree), fs, labels, mirrored=False)
    finish(fig, ax, [k.y for k in tips.values()], width_in, height_in,
           [(width_in / 2, AA_TITLE if kind == "aa" else TDI_TITLE)])
    fig.savefig(pdf_path, bbox_inches=None)
    plt.close(fig)
    print(f"{kind} tree: {n} tips", file=sys.stderr)


def plot_tanglegram(aa_path, tdi_path, pdf_path):
    """aa tree on the left (tips facing right), 3Di tree on the right (tips facing left)."""
    left, right = load_tree(aa_path), load_tree(tdi_path)
    tips_l, tips_r = index_tips(left, "aa tree"), index_tips(right, "3Di tree")
    shared = tips_l.keys() & tips_r.keys()
    if not shared:
        raise ValueError("No tip of the amino acid tree has the same accession as a tip of the 3Di tree")
    only_l, only_r = tips_l.keys() - shared, tips_r.keys() - shared
    if only_l or only_r:
        print(f"{len(only_l)} tips only in the aa tree, {len(only_r)} only in the 3Di tree "
              f"(no link drawn), e.g. {sorted(only_l | only_r)[:5]}", file=sys.stderr)

    untangle(left, right)
    align_tops(left, right)

    n = max(len(tips_l), len(tips_r))
    fs = font_size(n)
    row = fs * 1.4 / 72
    name_l = max(len(tip_label(k.name)) for k in tips_l.values()) * char_width_in(fs)
    name_r = max(len(k.name.strip().strip("'\"")) for k in tips_r.values()) * char_width_in(fs)

    tree_w = TREE_WIDTH_IN
    needed = 2 * tree_w + name_l + name_r + LINK_WIDTH_IN + 1.0
    width_in = max(MAX_FIGURE_WIDTH_IN, needed)
    tree_w = (width_in - name_l - name_r - LINK_WIDTH_IN - 1.0) / 2  # use all the width
    height_in = max(n * row + 0.6 + TOP_MARGIN_IN, 4.0)

    h_l = max(k.height for k in left.get_external()) or 1.0
    h_r = max(k.height for k in right.get_external()) or 1.0
    x_left_zero = 0.2
    xl = lambda k: x_left_zero + k.height / h_l * tree_w
    xr = lambda k: width_in - 0.2 - k.height / h_r * tree_w

    colours = lipari_colours(left)
    spacing = lambda t: (max(k.y for k in t.get_external()) - min(k.y for k in t.get_external())) / max(len(t.get_external()) - 1, 1) or 1.0
    fig = plt.figure(figsize=(width_in, height_in))
    ax = fig.add_axes([0, 0, 1, 1])
    draw_tree(left, ax, xl, colours, fs,
              Labels(lambda k: tip_label(k.name), shared, spacing(left)), mirrored=False)
    draw_tree(right, ax, xr, colours, fs,
              Labels(lambda k: k.name.strip().strip("'\""), shared, spacing(right)), mirrored=True)

    # connecting lines: from the tip, along the name, crossing in the middle
    mid = x_left_zero + tree_w + name_l + 0.3 + LINK_WIDTH_IN / 2
    for key in shared:
        a, b = tips_l[key], tips_r[key]
        xs = [xl(a), mid - LINK_WIDTH_IN / 2, mid + LINK_WIDTH_IN / 2, xr(b)]
        ax.plot(xs, [a.y, a.y, b.y, b.y], color=colours[key], lw=1.8, alpha=0.6, zorder=1)

    ys = [k.y for k in list(tips_l.values()) + list(tips_r.values())]
    finish(fig, ax, ys, width_in, height_in,
           [(x_left_zero + tree_w / 2 + 0.5, AA_TITLE), (width_in - 0.2 - tree_w / 2 - 0.5, TDI_TITLE)])
    fig.savefig(pdf_path, bbox_inches=None)
    plt.close(fig)
    print(f"tanglegram: {len(shared)} linked tips", file=sys.stderr)


def main(kinds, trees, pdf_path):
    if kinds == ["aa", "3di"]:
        plot_tanglegram(trees[0], trees[1], pdf_path)
    elif kinds in (["aa"], ["3di"]):
        plot_single(trees[0], kinds[0], pdf_path)
    else:
        raise ValueError(f"Unknown trees to draw: {kinds}")


if __name__ == "__main__":
    with open(snakemake.log[0], "w") as log:
        sys.stderr = log
        try:
            main(list(snakemake.params.kinds), list(snakemake.input.trees), snakemake.output.pdf)
        except Exception:
            traceback.print_exc()
            sys.exit(1)
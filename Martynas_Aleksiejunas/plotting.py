import matplotlib.pyplot as plt

def papieskim(data, x_column, y_column, plot_type="scatter", x_label=None, y_label=None, x_scale="linear", y_scale="linear", x_lim=None, y_lim=None):
    """creates a plot from the data"""

    fig, ax = plt.subplots(figsize=(7, 4.5))

    x = data[x_column]
    y = data[y_column]

    if plot_type == "scatter":
        ax.scatter(x, y, marker='o')

    elif plot_type == "line":
        ax.plot(x, y, marker='o', linestyle='-')

    if x_label is None:
        x_label = x_column
    if y_label is None:
        y_label = y_column

    else:
        raise valueError("Kažką pridirbai.")
    

    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)

    ax.set_xscale(x_scale)
    ax.set_yscale(y_scale)


    if x_lim is not None:
        ax.set_xlim(x_lim(0), x_lim(1))

    if y_lim is not None:
        ax.set_ylim(y_lim(0), y_lim(1))

    ax.set_title(f"{y_column} vs {x_column}")

    ax.grid(True, alpha=0.3)
    ax.margins(0.05)
    fig.tight_layout()
    return fig


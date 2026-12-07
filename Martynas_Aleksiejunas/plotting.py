import matplotlib.pyplot as plt

def papieskim(data, x_column, y_column, plot_type="scatter"):
    """creates a plot from the data"""

    fig, ax = plt.subplots(figsize=(7, 4.5))

    x = data[x_column]
    y = data[y_column]

    if plot_type == "scatter":
        ax.scatter(x, y, marker='o')

    elif plot_type == "line":
        ax.plot(x, y, marker='o', linestyle='-')

    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)

    ax.set_title(f"{y_column} vs {x_column}")

    ax.grid(True, alpha=0.3)
    ax.margins(0.05)
    fig.tight_layout()
    return fig

                   
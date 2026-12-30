"""Renderiza as três vistas ortográficas da esfera no diretório figures/."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle
from matplotlib.path import Path as PlotPath
import numpy as np


BLUE = "#2167a4"
ORANGE = "#b54e20"
INK = "#263d52"
SLATE = "#52677c"
PAPER = "#ffffff"

# A mesma câmara ortográfica em todas as vistas. O eixo z fica vertical.
VIEW = np.array([0.50, -0.68, 0.48])
VIEW /= np.linalg.norm(VIEW)
RIGHT = np.cross([0, 0, 1], VIEW)
RIGHT /= np.linalg.norm(RIGHT)
UP = np.cross(VIEW, RIGHT)
SCREEN = np.stack([RIGHT, UP], axis=1)
AXES = np.eye(3)

VIEWS = [
    ("esfera-unitaria-coordenadas.png", "xy", 2, [0.38, 0.40, 0]),
    ("esfera-projecao-yz.png", "yz", 0, [0, 0.48, -0.10]),
    ("esfera-projecao-xz.png", "xz", 1, [0.40, 0, 0.50]),
]


def sphere_surface(axis):
    """A coordenada cartesiana escolhida dá a cor de cada pixel da superfície visível."""
    resolution = 960
    grid = (np.arange(resolution) + 0.5) * (2 / resolution) - 1
    h, v = np.meshgrid(grid, grid)
    square = h * h + v * v
    depth = np.sqrt(np.maximum(0, 1 - square))
    normals = h[..., None] * RIGHT + v[..., None] * UP + depth[..., None] * VIEW
    light = np.clip(normals @ np.array([-0.20, -0.33, 0.60]), -0.15, 0.7)
    strength = 0.44 + 0.17 * (0.70 - light)
    tint = np.where((normals[..., axis] > 0)[..., None], to_rgb(BLUE), to_rgb(ORANGE))
    rgb = 1 + strength[..., None] * (tint - 1)
    edge = np.clip((1 - np.sqrt(square)) * resolution / 2 + 0.5, 0, 1)
    return np.dstack((rgb, edge))


def draw_plane(ax, axis):
    """A interseção do plano coordenado com a esfera é um círculo unitário."""
    u, v = [component for i, component in enumerate(AXES) if i != axis]
    angle = np.linspace(0, 2 * np.pi, 721)
    rim = np.cos(angle)[:, None] * u + np.sin(angle)[:, None] * v
    projected = rim @ SCREEN
    ax.add_patch(Polygon(projected, facecolor="#e6f0fa", alpha=0.30, edgecolor="none", zorder=3))
    # O arco afastado da câmara é tracejado. Assim o disco não sugere
    # uma segunda esfera ou um hemisfério deslocado.
    front = rim @ VIEW >= 0
    for visible, dash in ((front, "-"), (~front, (0, (3.3, 3.2)))):
        arc = np.where(visible[:, None], projected, np.nan)
        ax.plot(*arc.T, color=SLATE, linewidth=1.8, linestyle=dash, zorder=4)


def draw_axes(ax):
    texts = []
    for direction, name in zip(AXES @ SCREEN, "xyz"):
        ax.plot(*np.stack([-1.12 * direction, [0, 0]]).T,
                color=SLATE, alpha=0.58, linewidth=1.4, linestyle=(0, (3, 3)), zorder=5)
        ax.add_patch(FancyArrowPatch((0, 0), 1.19 * direction, arrowstyle="-|>",
                                    mutation_scale=13, linewidth=1.65, color=SLATE, zorder=5))
        x, y = 1.28 * direction
        texts.append(ax.text(x, y, f"${name}$", color=INK, ha="center", va="center",
                             fontsize=26, zorder=8))
    return texts


def draw_points(ax, axis, projection):
    p = np.array(projection, dtype=float)
    assert p[axis] == 0 and p @ p < 1
    height = np.sqrt(1 - p @ p)
    positive, negative = p + height * AXES[axis], p - height * AXES[axis]
    assert np.allclose([positive @ positive, negative @ negative], 1)
    assert np.allclose((positive + negative) / 2, p)
    assert np.allclose(positive - negative, 2 * height * AXES[axis])

    points = np.stack([positive, p, negative]) @ SCREEN
    ax.plot(*points[[0, 2]].T, color=INK, linewidth=2.2,
            linestyle=(0, (4, 3)), zorder=6)
    variables = ["x_0", "y_0", "z_0"]
    captions = []
    for symbol, sign in (("P_+", "+"), ("P'", "0"), ("P_-", "-")):
        coordinates = variables.copy()
        coordinates[axis] = "0" if sign == "0" else sign + variables[axis]
        captions.append((f"${symbol}$", "$(" + ",".join(coordinates) + ")$"))

    colors = [BLUE, INK, ORANGE]
    texts = []
    leaders = []
    # Rótulos em coluna de leitura, ordenados pela altura projetada.
    ordered = sorted(range(len(points)), key=lambda i: points[i][1], reverse=True)
    for i, y in zip(ordered, [0.78, 0.05, -0.68]):
        x0, y0 = points[i]
        label, coords = captions[i]
        color = colors[i]
        leader = [(x0, y0), (1.10, y0), (1.17, y), (1.19, y)]
        leaders.append(leader)
        ax.plot(*np.array(leader).T, color=color, linewidth=1.15, alpha=0.78, zorder=6)
        ax.scatter(x0, y0, s=95, zorder=7, color=color, edgecolor=PAPER, linewidth=1.8)
        texts.append(ax.text(1.22, y + 0.065, label, color=color, fontsize=28,
                             ha="left", va="center", zorder=8))
        texts.append(ax.text(1.22, y - 0.17, coords, color=INK, fontsize=23,
                             ha="left", va="center", zorder=8))
    return texts, leaders


def draw_legend(ax, plane, axis):
    ax.plot([-0.99, 1.98], [-1.105, -1.105], linewidth=0.8, color="#d6e1eb")
    ax.text(-0.96, -1.28, f"Plano ${plane}$", fontsize=23, va="center", color=INK)
    for x, sign, color in ((0.34, ">", BLUE), (1.24, "<", ORANGE)):
        ax.add_patch(Rectangle((x, -1.335), 0.13, 0.115, color=color, linewidth=0))
        ax.text(x + 0.19, -1.28, f"${'xyz'[axis]} {sign} 0$", color=INK,
                fontsize=24, va="center")


def draw(filename, plane, axis, projection):
    plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans"})
    fig = plt.figure(figsize=(8.75, 7.5), dpi=160, facecolor=PAPER)
    ax = fig.add_axes((0.035, 0.035, 0.93, 0.93), facecolor=PAPER)
    ax.set(xlim=(-1.12, 2.19), ylim=(-1.42, 1.29), aspect="equal")
    ax.axis("off")
    ax.imshow(sphere_surface(axis), extent=(-1, 1, -1, 1), origin="lower",
              interpolation="bilinear", zorder=1)
    ax.add_patch(Circle((0, 0), 1, fill=False, edgecolor=SLATE, linewidth=1.7, zorder=2))
    draw_plane(ax, axis)
    texts = draw_axes(ax)
    labels, leaders = draw_points(ax, axis, projection)
    texts.extend(labels)
    draw_legend(ax, plane, axis)

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    boxes = [text.get_window_extent(renderer) for text in texts]
    for i, box in enumerate(boxes):
        assert fig.bbox.contains(box.x0, box.y0) and fig.bbox.contains(box.x1, box.y1), filename
        assert not any(box.overlaps(other) for other in boxes[:i]), filename
    for coordinates in leaders:
        line = PlotPath(ax.transData.transform(coordinates))
        assert not any(line.intersects_bbox(box.expanded(1.06, 1.12), filled=False) for box in boxes), filename
    fig.savefig(Path(__file__).parent / "figures" / filename, dpi=160, facecolor=PAPER)
    plt.close(fig)


if __name__ == "__main__":
    for view in VIEWS:
        draw(*view)

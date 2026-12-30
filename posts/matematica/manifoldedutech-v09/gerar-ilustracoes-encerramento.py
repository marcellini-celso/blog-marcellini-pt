"""Gera os quatro esquemas matemáticos autorais das seções finais."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
import numpy as np
from PIL import Image, ImageDraw

DEST = Path(__file__).parent / "figures"
INK = "#203c59"
MUTED = "#52677b"
BLUE = "#2167a4"
TEAL = "#247d6c"
ORANGE = "#aa4a22"
LIGHT = "#eaf4f8"
SERIES = (BLUE, TEAL, ORANGE)


def canvas(size, xlim, ylim, equal=False):
    fig = plt.figure(figsize=size, dpi=180, facecolor="white")
    ax = fig.add_axes((0.035, 0.035, 0.93, 0.93))
    ax.set(xlim=xlim, ylim=ylim)
    if equal:
        ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def label(ax, x, y, text, size=17, color=INK, align="center", weight="normal"):
    return ax.text(x, y, text, color=color, fontsize=size, ha=align, va="center",
                   fontweight=weight, zorder=8)


def arrow(ax, start, stop, color=INK, lw=2, style="-|>", head=17, **kwargs):
    ax.add_patch(FancyArrowPatch(start, stop, color=color, linewidth=lw,
                                 arrowstyle=style, mutation_scale=head, zorder=5, **kwargs))


def box(ax, x, y, w, h, fill, edge="none", radius=0.13, z=1):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                               boxstyle=f"round,pad=0.015,rounding_size={radius}",
                               facecolor=fill, edgecolor=edge, linewidth=1.1, zorder=z))


def save(fig, filename):
    fig.savefig(DEST / filename, dpi=180, facecolor="white")
    plt.close(fig)


def light_cone():
    fig, ax = canvas((8, 6.0), (-1.60, 1.60), (-1.20, 1.28), equal=True)
    for sign in (-1, 1):
        ax.add_patch(Polygon([(0, 0), (-1.02, sign * 1.02), (1.02, sign * 1.02)],
                             facecolor=LIGHT, edgecolor="none"))
        for side in (-1, 1):
            ax.plot([0, side * 1.04], [0, sign * 1.04], color=TEAL, lw=1.55, zorder=3)
    arrow(ax, (-1.47, 0), (1.52, 0), MUTED, lw=1.05, head=12)
    arrow(ax, (0, -1.11), (0, 1.17), MUTED, lw=1.05, head=12)
    label(ax, 1.46, -0.11, r"$x$", 18)
    label(ax, 0.12, 1.14, r"$ct$", 18)
    label(ax, -0.08, 0.97, "futuro", 13, MUTED, "right")
    label(ax, 0.12, -0.91, "passado", 13, MUTED, "left")

    examples = [(-0.30, 0.73), (0.68, 0.68), (0.91, -0.24)]
    t, n, s = (-v * v + x * x for x, v in examples)
    assert t < 0 and n == 0 and s > 0
    for vector, color in zip(examples, SERIES):
        arrow(ax, (0, 0), vector, color, lw=2.7)
    label(ax, -0.40, 0.81, "temporal", 17, BLUE)
    label(ax, 0.79, 0.61, "luminosa", 17, TEAL, "left")
    label(ax, 0.99, -0.27, "espacial", 17, ORANGE, "left")
    ax.scatter([0], [0], s=33, color=INK, zorder=7)
    label(ax, -0.32, -0.22, "evento", 14, INK, "right")
    save(fig, "encerramento-cone-luz.png")


def capsules():
    fig, ax = canvas((8, 5.65), (-2.75, 2.75), (-0.15, 3.27), equal=True)
    center = np.array([0, -1.3])
    radius = 1.74
    ax.add_patch(Circle(center, radius, color="#deedf4", zorder=1))
    ax.add_patch(Arc(center, 2 * radius, 2 * radius, theta1=0, theta2=180,
                     color=MUTED, linewidth=1.45, zorder=2))
    start_y, end_y = (2.62, 0.82)
    distance = lambda y: 1.35 * (y - center[1]) / (start_y - center[1])
    assert 0 < distance(end_y) < distance(start_y)
    label(ax, 0, 3.03, "Mesma altura inicial", 20, weight="bold")
    for y in (start_y, end_y):
        d = distance(y)
        ax.plot([-d, d], [y, y], color=MUTED, lw=1.65, ls=(0, (4, 3)), zorder=3)
    for sign, color in ((-1, BLUE), (1, ORANGE)):
        begin = (sign * distance(start_y), start_y)
        end = (sign * distance(end_y), end_y)
        assert abs(np.linalg.det(np.stack([np.array(begin) - center, np.array(end) - center]))) < 1e-12
        ax.plot([begin[0], end[0]], [begin[1], end[1]], color=color, lw=2.1, zorder=3)
        middle = (sign * distance(1.93), 1.93)
        later = (sign * distance(1.35), 1.35)
        arrow(ax, middle, later, color, lw=2.7, head=19)
        for x, y in (begin, end):
            box(ax, x - 0.13, y - 0.22, 0.26, 0.44, "white", color, 0.125, z=6)
            ax.add_patch(Circle((x, y + 0.045), 0.059, facecolor=color, zorder=7))
    label(ax, 0, 0.52, "menor separação", 15, MUTED)
    label(ax, 0, 0.16, "Terra", 18, INK, weight="bold")
    save(fig, "encerramento-capsulas.png")


def gray_photo(degrees):
    """Vista ortográfica de dois blocos assimétricos; câmera e luz são fixas."""
    angle = np.deg2rad(degrees)
    rotation = np.array([[np.cos(angle), -np.sin(angle), 0],
                         [np.sin(angle), np.cos(angle), 0], [0, 0, 1]])
    view = np.array([0.56, -0.73, 0.40])
    view /= np.linalg.norm(view)
    h = np.cross([0, 0, 1], view)
    h /= np.linalg.norm(h)
    v = np.cross(view, h)
    light = np.array([0.28, -0.5, 0.72])
    faces = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
    faces_to_draw = []
    for a, b, c, d, e, f in ((-.75, -.42, 0, .67, .48, .36),
                              (-.63, -.33, .36, -.05, .35, 1.12)):
        cube = np.array([[a,b,c],[d,b,c],[d,e,c],[a,e,c],[a,b,f],[d,b,f],[d,e,f],[a,e,f]])
        projected = cube @ rotation.T
        for face in faces:
            pts = projected[list(face)]
            normal = np.cross(pts[1]-pts[0], pts[2]-pts[0])
            normal /= np.linalg.norm(normal)
            if normal @ view > 0:
                color = round(85 + 135 * max(0, normal @ light))
                pixels = list(zip(50 + 42 * (pts @ h), 69 - 42 * (pts @ v)))
                faces_to_draw.append((np.mean(pts @ view), pixels, color))
    img = Image.new("L", (100, 100), 235)
    d = ImageDraw.Draw(img)
    for _, pixels, color in sorted(faces_to_draw, key=lambda face: face[0]):
        d.polygon(pixels, fill=color)
    return np.asarray(img)


def image_space():
    fig, ax = canvas((8, 8.9), (0, 10), (0, 13))
    label(ax, 0.35, 12.72, "Plataforma e câmera fixa", 20, INK, "left", "bold")
    ax.add_patch(Arc((5.14, 10.64), 3.92, 0.93, theta1=0, theta2=360, color=TEAL, lw=2))
    ax.plot([3.19, 3.19, 7.09, 7.09], [10.64, 10.51, 10.51, 10.64],
            color=TEAL, lw=1.4)
    ax.add_patch(Polygon([(4.42, 10.73), (5.52, 10.62), (6.15, 10.82), (5.1, 11.01)],
                         facecolor="#acc3ce", edgecolor=INK, zorder=3))
    ax.add_patch(Polygon([(4.42, 10.73), (5.02, 10.67), (5.02, 11.76), (4.42, 11.82)],
                         facecolor="#687f8e", edgecolor=INK, zorder=3))
    ax.add_patch(Polygon([(5.02, 10.67), (5.48, 10.83), (5.48, 11.92), (5.02, 11.76)],
                         facecolor="#c0d5db", edgecolor=INK, zorder=3))
    arrow(ax, (5.95, 10.15), (4.45, 10.15), TEAL, lw=2.1,
          connectionstyle="arc3,rad=-0.32")
    label(ax, 6.98, 10.17, r"rotação $\theta$", 16, TEAL)
    box(ax, 0.9, 11.25, 0.85, 0.52, INK, radius=0.09)
    ax.add_patch(Polygon([(1.72, 11.37), (2.07, 11.55), (2.07, 11.75), (1.72, 11.69)],
                         facecolor=INK))
    ax.plot([2.19,4.35], [11.59,11.59], color=MUTED, ls="--", lw=1)
    label(ax, 1.50, 10.91, "câmera", 14, MUTED)

    label(ax, 0.35, 9.56, "Fotografias e intensidades", 20, INK, "left", "bold")
    photos = [gray_photo(deg) for deg in (0, 120, 240)]
    assert all(p.shape == (100, 100) for p in photos)
    assert np.array_equal(photos[0], gray_photo(360))
    assert all(np.any(photos[k] != photos[k-1]) for k in range(3))
    for i, (img, angle, color) in enumerate(zip(photos, (0, 120, 240), SERIES)):
        x = 0.87 + 3.1 * i
        ax.imshow(img, extent=(x, x + 2.05, 7.13, 9.02), cmap="gray",
                  interpolation="nearest", vmin=0, vmax=255, aspect="auto")
        ax.add_patch(Rectangle((x, 7.13), 2.05, 1.89, edgecolor=color,
                               facecolor="none", linewidth=2.1))
        name = "ABC"[i]
        label(ax, x + 1.02, 6.82, f"{name} · {angle}°", 17, color, weight="bold")
    box(ax, 0.74, 5.25, 8.52, 1.04, "#f0f5f8")
    label(ax, 5, 5.92, r"Foto A $\longmapsto$ $(I_1,I_2,\ldots,I_{10\,000})$", 18)
    label(ax, 5, 5.55, "uma coordenada por pixel", 15, MUTED)

    label(ax, 0.35, 4.65, "Curva no espaço de imagens", 20, INK, "left", "bold")
    t = np.linspace(0, 2*np.pi, 400)
    curve = lambda t: (4.95 + 3.03*np.cos(t) + .23*np.sin(2*t),
                       2.65 + 1.07*np.sin(t) - .23*np.cos(2*t))
    ax.plot(*curve(t), color=MUTED, lw=1.9)
    for angle, color, offset, i in zip((0, 2*np.pi/3, 4*np.pi/3), SERIES,
                                       ((.21,.06),(-.5,.22),(-.2,-.30)), range(3)):
        x, y = curve(angle)
        ax.scatter(x, y, color=color, s=100, zorder=7)
        label(ax, x + offset[0], y + offset[1], "ABC"[i], 24, color)
    label(ax, 7.90, 1.77, "0° = 360°", 16, BLUE)
    label(ax, 5, 0.68, "Curva esquemática · uma foto inteira em cada ponto", 17, MUTED)
    save(fig, "encerramento-espaco-imagens.png")


def suitcase():
    fig, ax = canvas((8, 5.2), (0, 9.6), (0, 5.65), equal=True)
    ax.plot([.38,9.16], [1.08,1.08], lw=1.25, color=MUTED)
    box(ax, 0.82, 1.34, 2.45, 1.26, "#dbe9f0", INK, .24)
    box(ax, 1.19, 1.48, 1.74, .95, "#eff5f8", "#aec2d1", .16)
    for x in (1.28, 2.83):
        ax.add_patch(Circle((x, 1.23), .15, color=INK, zorder=3))
    ax.plot([3.23, 3.68], [2.16, 2.46], color=INK, lw=2.2)
    ox, oy = (3.68, 2.46)
    fx, fy = (3.38, 2.03)
    theta = np.arctan2(fy, fx)
    assert 0 < theta < np.pi / 2 and np.isclose(fx, np.hypot(fx, fy)*np.cos(theta))
    arrow(ax, (ox, oy), (ox + fx, oy + fy), BLUE, lw=3)
    arrow(ax, (ox, oy), (ox + fx, oy), ORANGE, lw=2.4)
    ax.plot([ox + fx, ox + fx], [oy, oy + fy], color=MUTED, lw=1.4, ls="--")
    ax.add_patch(Arc((ox, oy), 1.8, 1.8, theta1=0, theta2=np.rad2deg(theta),
                     lw=1.6, color=MUTED, zorder=6))
    label(ax, 5.02, 2.83, r"$\theta$", 21, INK)
    label(ax, 7.05, 4.82, r"Força $\vec F$", 20, BLUE)
    label(ax, 7.66, 2.18, r"$F_x=\|\vec F\|\cos\theta$", 20, ORANGE)
    arrow(ax, (3.60,.85), (7.34,.85), TEAL, lw=2.6)
    label(ax, 5.45, .52, r"Deslocamento $\vec d$", 18, TEAL)
    label(ax, 2.36, 4.66, r"$W=\vec F\cdot\vec d$", 24, INK)
    label(ax, 2.36, 4.10, r"$=\|\vec F\|\|\vec d\|\cos\theta$", 21, INK)
    save(fig, "encerramento-mala-trabalho.png")


if __name__ == "__main__":
    plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans"})
    light_cone()
    capsules()
    image_space()
    suitcase()

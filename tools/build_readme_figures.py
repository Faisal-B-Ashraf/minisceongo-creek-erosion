"""
Draws the figures shown in the repository README from the analysis results.

Reads   <ANALYSIS_DIR>/1_Imagery, 1_LiDAR, 2_Scripts, 3_GIS, 4_Results   (default: ../analysis)
        ../docs/frames, ../docs/frames.json                              (for the walk-through preview)
Writes  ../readme/cross_section_station_74.png   the ground across the creek at station 74, 2011 and 2022
        ../readme/map_south_bank.jpg             the south bank on the 2025 state aerial photo, coloured by what it did
        ../readme/movement_by_station.png        bank movement at every station, with the error limit
        ../readme/walkthrough_preview.gif        one frame per step of the walk-through

usage:  python build_readme_figures.py [analysis_dir]
The imagery and lidar inputs are produced by analysis/2_Scripts/01 and 04.
"""
import csv, importlib.util, io, json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, Patch
from PIL import Image, ImageDraw, ImageFont
import rasterio, shapefile
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "analysis")
DOCS = os.path.join(HERE, "..", "docs")
OUT = os.path.join(HERE, "..", "readme")
os.makedirs(OUT, exist_ok=True)

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"      # text, secondary text, grid lines, axis line
RED, BLUE, GREY, PALE, BAND = "#ec4647", "#257de0", "#a9a9a9", "#dedede", "#f1f1f1"
FONTS = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams.update({"font.family": FONTS, "text.color": INK, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.edgecolor": AXIS, "axes.linewidth": 0.8})
SECTIONS = [("West limb", 0, 35), ("First hump", 36, 57), ("Dip", 58, 75), ("Pool / second hump", 76, 99), ("East limb", 100, 127)]
WORST = 74                                                              # station with the largest retreat


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def dem(tag):
    with rasterio.open(os.path.join(A, "1_LiDAR", f"Ground_DEM_{tag}_1ft.tif")) as ds:
        z = ds.read(1).astype(float)
    z[z < -1000] = np.nan
    return z


def kind(r):
    """What the bank did at a station: none (no bank face), setback, retreat, buildup or within (the error limit)."""
    if r["Move_mean_ft"] == "":
        return "none"
    if r["Bank_setting"] != "creek-facing":
        return "setback"
    if r["Real_change"] == "yes":
        return "retreat" if float(r["Move_mean_ft"]) > 0 else "buildup"
    return "within"


def save_png(fig, name):
    fig.savefig(os.path.join(OUT, name), facecolor="white", metadata={"Software": None}); plt.close(fig)


L04 = load_module(os.path.join(A, "2_Scripts", "04_lidar_south_bank.py"), "lidar04")
CL = np.array(shapefile.Reader(os.path.join(A, "3_GIS", "Centerline_Ref.shp")).shape(0).points)
T = np.gradient(CL, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
NRM = np.column_stack([T[:, 1], -T[:, 0]])                             # toward the south bank (house side)
ROWS = {int(r["Station"]): r for r in csv.DictReader(open(os.path.join(A, "4_Results", "LiDAR_South_Bank_Change.csv"), newline=""))
        if r["Station"].strip().isdigit()}


# ------------------------------------------------------------------------------------------------ 1. cross-section
def cross_section():
    d11, d22 = dem("2011_Nov"), dem("2022_Apr")
    r = L04.bank_positions(d22, {2011: d11, 2022: d22}, CL, NRM)[WORST]
    u = np.arange(-40, 80.01, 0.25)
    rc = [L04.YMAX - (CL[WORST, 1] + u * NRM[WORST, 1]) - 0.5, CL[WORST, 0] + u * NRM[WORST, 0] - L04.XMIN - 0.5]
    z11 = ndimage.map_coordinates(d11, rc, order=1, cval=np.nan)
    z22 = ndimage.map_coordinates(d22, rc, order=1, cval=np.nan)
    u11, u22 = np.array(r["u"][2011]), np.array(r["u"][2022])
    move = float(ROWS[WORST]["Move_mean_ft"])
    assert abs(np.mean(u22 - u11) - move) < 0.06, "the cross-section does not reproduce the results table"

    fig = plt.figure(figsize=(6.4, 4.0), dpi=250)
    ax = fig.add_axes([0.115, 0.165, 0.865, 0.665])
    face = (u >= u11.min() - 3) & (u <= u22.max() + 3) & (z11 > z22)
    ax.fill_between(u, z22, z11, where=face, color=RED, alpha=0.22, lw=0, zorder=1)
    ax.plot(u, z11, color="#8f8f8f", lw=2.2, zorder=3, solid_capstyle="round")
    ax.plot(u, z22, color=INK, lw=2.4, zorder=4, solid_capstyle="round")
    for level, a, b in zip(r["levels"], u11, u22):                      # the three heights the bank is measured at
        ax.add_patch(FancyArrowPatch((a + 0.3, level), (b - 0.3, level), arrowstyle="-|>", mutation_scale=11, lw=1.3,
                                     color=RED, zorder=5, shrinkA=0, shrinkB=0))
    mid = float(np.mean(r["levels"]))
    ax.text(u22.max() + 3.5, mid + 0.9, f"{move:.1f} ft", fontsize=19, weight="bold", va="center", ha="left")
    ax.text(u22.max() + 3.7, mid - 1.55, "toward the houses\n(average of 3 heights)", fontsize=10.5, color=INK2, va="center",
            ha="left", linespacing=1.15)
    water = np.flatnonzero(~np.isfinite(z22) & (u > -10) & (u < 30))
    if len(water):
        ax.text(u[water].mean(), np.nanmin(z22[(u > -15) & (u < 35)]) + 1.0, "creek", fontsize=10.5, color=INK2, ha="center",
                va="bottom")
    ax.text(-38, 28.6, "north bank", fontsize=10.5, color=INK2, ha="left")
    ax.text(79, 41.3, "houses this way  \u2192", fontsize=10.5, color=INK2, ha="right", va="bottom")
    ax.set_xlim(-40, 80); ax.set_ylim(18.6, 42.6)
    ax.set_xticks(range(-40, 81, 20)); ax.set_yticks(range(20, 41, 5))
    ax.tick_params(length=0, labelsize=10.5, pad=5)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("distance from the creek centreline (ft)", fontsize=11)
    ax.set_ylabel("ground height (ft)", fontsize=11)
    ax.legend(handles=[Line2D([0], [0], color="#8f8f8f", lw=2.2, label="ground in Nov 2011"),
                       Line2D([0], [0], color=INK, lw=2.4, label="ground in Apr 2022"),
                       Patch(color=RED, alpha=0.22, lw=0, label="bank lost")],
              loc="upper left", bbox_to_anchor=(0.0, 0.985), fontsize=10.5, frameon=True, framealpha=1, facecolor="white",
              edgecolor="none", handlelength=1.5, labelspacing=0.3, borderaxespad=0.2, borderpad=0.25)
    fig.text(0.02, 0.955, f"At the worst spot the bank moved {move:.0f} ft", fontsize=15.5, weight="bold", va="top")
    fig.text(0.02, 0.868, f"Cross-section at station {WORST}, cut from the two lidar ground surfaces", fontsize=10.5, color=INK2,
             va="top")
    save_png(fig, "cross_section_station_74.png")


# ------------------------------------------------------------------------------------------------ 2. map
def bank_map():
    with rasterio.open(os.path.join(A, "1_Imagery", "NYS_2025_RGB.tif")) as ds:
        photo = np.transpose(ds.read([1, 2, 3]), (1, 2, 0)).astype(float) / 255.0
        b = ds.bounds
    photo = np.clip((0.55 * photo + 0.45 * photo.mean(axis=2, keepdims=True)) * 0.80, 0, 1)   # muted, so the lines stand out
    fig = plt.figure(figsize=(6.4, 4.0), dpi=250)
    ax = fig.add_axes([0.0, 0.0, 1.0, 0.885])
    x0, x1, y0 = 636000.0, 636800.0, 863672.0
    y1 = y0 + (x1 - x0) * (4.0 * 0.885) / 6.4
    ax.imshow(photo, extent=[b.left, b.right, b.bottom, b.top], interpolation="lanczos")
    dark = lambda w: [pe.Stroke(linewidth=w, foreground=(0, 0, 0, 0.55)), pe.Normal()]
    ks = sorted(k for k, r in ROWS.items() if kind(r) in ("within", "retreat", "buildup") and r["Bank_u_2022_ft"] != "")
    P = {k: CL[k] + float(ROWS[k]["Bank_u_2022_ft"]) * NRM[k] for k in ks}
    run = []
    for k in ks + [None]:                                               # the creek-facing bank, broken where it is set back
        if run and (k is None or k != run[-1] + 1):
            xy = np.array([P[q] for q in run])
            if len(xy) > 1:
                ax.plot(xy[:, 0], xy[:, 1], color="white", lw=2.2, solid_capstyle="round", path_effects=dark(4.8), zorder=3)
            run = []
        if k is not None:
            run.append(k)
    for k in ks:                                                        # stations that moved more than their error limit
        what = kind(ROWS[k])
        if what == "within":
            continue
        a = (P[k - 1] + P[k]) / 2 if (k - 1) in P else P[k] - 5 * T[k]
        c = (P[k + 1] + P[k]) / 2 if (k + 1) in P else P[k] + 5 * T[k]
        seg = np.array([a, P[k], c])
        ax.plot(seg[:, 0], seg[:, 1], color=RED if what == "retreat" else BLUE, lw=4.4, solid_capstyle="butt",
                zorder=5 if what == "retreat" else 4, path_effects=[pe.Stroke(linewidth=6.6, foreground="white"), pe.Normal()])
    halo = [pe.withStroke(linewidth=3.2, foreground=(0, 0, 0, 0.75))]
    ax.annotate("up to 9 ft\ntoward the\nhouses", xy=P[WORST - 1] + np.array([3.0, -7.0]), xytext=(636612, 863822), fontsize=14,
                weight="bold", color="white", ha="center", va="center", linespacing=1.1, path_effects=halo, zorder=7,
                arrowprops=dict(arrowstyle="-", color="white", lw=1.6, shrinkA=2, shrinkB=1, relpos=(0.12, 1.0),
                                path_effects=dark(3.4)))
    ax.annotate("", xy=(636118, 863893), xytext=(636068, 863790), zorder=6,
                arrowprops=dict(arrowstyle="-|>", color="white", lw=2.0, mutation_scale=16, path_effects=dark(4.0)))
    ax.text(636052, 863846, "flow", fontsize=11.5, color="white", ha="right", va="center", path_effects=halo, zorder=6)
    ax.plot([636020, 636120], [y0 + 20, y0 + 20], color="white", lw=2.6, solid_capstyle="butt", zorder=6, path_effects=dark(4.6))
    ax.text(636070, y0 + 28, "100 ft", fontsize=10.5, color="white", ha="center", va="bottom", path_effects=halo, zorder=6)
    ax.annotate("", xy=(636772, y1 - 22), xytext=(636772, y1 - 72), zorder=6,
                arrowprops=dict(arrowstyle="-|>", color="white", lw=1.8, mutation_scale=14, path_effects=dark(3.8)))
    ax.text(636772, y1 - 78, "N", fontsize=11.5, color="white", ha="center", va="top", weight="bold", path_effects=halo, zorder=6)
    leg = ax.legend(handles=[Line2D([0], [0], color=RED, lw=4.4, label="moved toward the houses"),
                             Line2D([0], [0], color=BLUE, lw=4.4, label="moved toward the creek"),
                             Line2D([0], [0], color="white", lw=2.6, label="no measurable change", path_effects=dark(4.6))],
                    loc="upper left", bbox_to_anchor=(0.012, 0.972), fontsize=10.5, frameon=True, framealpha=0.9, facecolor="white",
                    edgecolor="none", handlelength=1.6, labelspacing=0.32, borderpad=0.55,
                    title="South bank, Nov 2011 to Apr 2022", title_fontsize=10.5)
    leg._legend_box.align = "left"; leg.get_title().set_weight("bold")
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.axis("off")
    fig.text(0.02, 0.953, "One active erosion spot on the south bank", fontsize=15.5, weight="bold", va="center")
    fig.text(0.02, 0.905, "The \u201cM\u201d bend of Minisceongo Creek. Aerial photo: New York State orthoimagery, 2025", fontsize=9.6,
             color=INK2, va="center")
    buf = io.BytesIO()
    fig.savefig(buf, format="png", facecolor="white"); plt.close(fig)
    Image.open(buf).convert("RGB").save(os.path.join(OUT, "map_south_bank.jpg"), quality=90, subsampling=0, optimize=True)


# ------------------------------------------------------------------------------------------------ 3. every station
def movement_chart():
    fig = plt.figure(figsize=(9.0, 3.9), dpi=200)
    ax = fig.add_axes([0.07, 0.2, 0.915, 0.57])
    st = sorted(k for k, r in ROWS.items() if r["Move_mean_ft"] != "")
    lim = np.array([float(ROWS[k]["Detection_limit_95pct_ft"]) for k in st])
    xs = np.array(st, float)
    ax.fill_between(np.repeat(np.append(xs - 0.5, xs[-1] + 0.5), 2)[1:-1], np.repeat(-lim, 2), np.repeat(lim, 2), color=BAND, lw=0,
                    zorder=1)
    colour = {"retreat": RED, "buildup": BLUE, "within": GREY, "setback": PALE}
    ax.bar(st, [float(ROWS[k]["Move_mean_ft"]) for k in st], width=0.72, color=[colour[kind(ROWS[k])] for k in st], lw=0, zorder=3)
    ax.axhline(0, color=AXIS, lw=0.9, zorder=4)
    for name, a, b in SECTIONS:
        if a:
            ax.axvline(a - 0.5, color=GRID, lw=0.8, zorder=0)
        ax.text((a + b) / 2, 10.9, name, fontsize=9, color=INK2, ha="center", va="center")
    top = float(ROWS[WORST]["Move_mean_ft"])
    ax.text(WORST + 5.5, top + 0.2, f"station {WORST}: {top:.1f} ft", fontsize=10.5, weight="bold", va="center", ha="left")
    ax.text(WORST + 5.5, top - 1.5, "stations 72 to 75", fontsize=9, color=INK2, va="center", ha="left")
    ax.text(1.0, 2.25, "grey band = error limit (95%)", fontsize=9, color=INK2, va="center", ha="left")
    ax.set_xlim(-1.5, 128.5); ax.set_ylim(-6.6, 11.8)
    ax.set_yticks(range(-6, 11, 2)); ax.set_xticks(range(0, 128, 10))
    ax.set_xticklabels([f"{10 * k:,}" for k in range(0, 128, 10)])
    ax.tick_params(length=0, labelsize=9, pad=4)
    ax.grid(axis="y", color=GRID, lw=0.7); ax.set_axisbelow(True)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("distance along the creek (ft), upstream to downstream; one bar per station, 10 ft apart", fontsize=9.5)
    ax.set_ylabel("bank moved (ft)\n+ = toward the houses", fontsize=9.5)
    fig.legend(handles=[Patch(color=RED, lw=0, label="moved toward the houses"), Patch(color=BLUE, lw=0, label="moved toward the creek"),
                        Patch(color=GREY, lw=0, label="within the error limit"),
                        Patch(color=PALE, lw=0, label="bank set back behind a gravel bar (not creek erosion)")],
               loc="upper left", bbox_to_anchor=(0.012, 0.865), ncol=4, fontsize=9, frameon=False, handlelength=1.1, handleheight=0.9,
               columnspacing=1.6, handletextpad=0.5)
    fig.text(0.015, 0.965, "South bank movement at every station, November 2011 to April 2022", fontsize=13, weight="bold", va="top")
    save_png(fig, "movement_by_station.png")


# ------------------------------------------------------------------------------------------------ 4. walk-through preview
def walkthrough_preview():
    j = json.load(open(os.path.join(DOCS, "frames.json"), encoding="utf-8"))
    last = {}
    for f in j["frames"]:                                               # last frame of each caption
        last[f["c"]] = f
    shown = [0, 3, 6, 10, 11, 12, 17, 19, 20, 21]                       # one telling caption per step
    font = lambda weight, size: ImageFont.truetype(font_manager.findfont(font_manager.FontProperties(family=FONTS, weight=weight)), size)
    bold, plain, head = font("semibold", 23), font("normal", 19), 50
    greys = sorted(set(range(0, 256, 17)) | {0x19, 0x4a, 0x66, 0xdc})   # kept in every frame's palette, so the header stays grey
    frames = []
    for c in shown:
        src = Image.open(os.path.join(DOCS, "frames", last[c]["f"])).convert("RGB")
        k, n = last[c]["k"], len(j["steps"])
        im = Image.new("RGB", (src.width, src.height + head), "white")
        im.paste(src, (0, head))
        d = ImageDraw.Draw(im)
        label = f"Step {k + 1} of {n}"
        d.text((16, head / 2), label, font=plain, fill=INK2, anchor="lm")
        d.text((16 + d.textlength(label, font=plain) + 14, head / 2), j["steps"][k], font=bold, fill=INK, anchor="lm")
        x = src.width - 16 - n * 22
        for q in range(n):
            d.rounded_rectangle([x + q * 22, head / 2 - 3, x + q * 22 + 17, head / 2 + 3], radius=3, fill="#4a4a4a" if q <= k else "#dcdcdc")
        room = 256 - len(greys)
        colours = (src.quantize(colors=room, method=Image.Quantize.MEDIANCUT).getpalette() + [0] * (3 * room))[:3 * room]
        palette = Image.new("P", (1, 1))
        palette.putpalette(colours + [v for g in greys for v in (g, g, g)])
        frames.append(im.quantize(palette=palette, dither=Image.Dither.FLOYDSTEINBERG))
    wait = [2600] * len(frames); wait[0], wait[-1] = 3000, 4500
    frames[0].save(os.path.join(OUT, "walkthrough_preview.gif"), save_all=True, append_images=frames[1:], duration=wait, loop=0,
                   optimize=True, disposal=1)


if __name__ == "__main__":
    for step in (cross_section, bank_map, movement_chart, walkthrough_preview):
        step()
        print("wrote", step.__name__)

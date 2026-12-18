# ECO346 Assignment 4 (Python). Run from the repo root:  python code/a4.py
# pip install geopandas pyogrio mapclassify matplotlib pandas numpy requests
import io, numpy as np, pandas as pd, geopandas as gpd, requests, mapclassify as mc
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, Normalize
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import os; os.makedirs("figures", exist_ok=True)

REG_NO = "FA24-BED-096"                       # <-- apni registration number
N = int(REG_NO[-3:]); K = ((N - 1) % 126) + 1

B = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
def get(p):                                    # read straight from the repo (no local copies)
    r = requests.get(B + p, timeout=120); r.raise_for_status(); return io.BytesIO(r.content)
dmap  = gpd.read_file(get("geo/pak_districts_pslm2019.gpkg"))
hh    = pd.read_csv(get("pslm_hh_subset.csv"))
codes = pd.read_csv(get("geo/pslm2019_district_codes.csv"))

PROJ = "+proj=aea +lat_1=24 +lat_2=36 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m +no_defs"
PROJ_NAME = "Albers equal-area conic (lat1 24, lat2 36, lon0 70)"
SRC = "PSLM 2019-20"

# ---------------- Q1.1 district shares ----------------
hh["recv"] = (hh.hh_inc_remit_for > 0).astype(float).where(hh.hh_inc_remit_for.notna())
ok = hh.dropna(subset=["recv"]).copy()                       # missing values left out of every share
ok["wy"] = ok.hhweight * ok.recv
d = ok.groupby("dist_code").agg(wy=("wy", "sum"), w=("hhweight", "sum"), n_valid=("recv", "size"))
d["share"] = d.wy / d.w * 100
d["n_file"] = hh.groupby("dist_code").size()                 # households in the file (all rows)
d = d.reset_index()
print("Q1.1 districts:", len(d), "| missing remit rows dropped:", hh.recv.isna().sum())

# ---------------- Q1.2 join on dist_code ----------------
dmap["dist_code"] = dmap.dist_code.astype("Int64")
m = dmap.merge(d[["dist_code", "share", "n_file", "n_valid"]], on="dist_code", how="left")
print("Q1.2 map units with a value:", m.share.notna().sum(), "of", len(m))
print("Q1.2 districts with < 50 households (file):", (d.n_file < 50).sum(), "| (valid):", (d.n_valid < 50).sum())
print("Q1.2 districts with share exactly 0:", (d.share == 0).sum())
sv = m[m.share.notna()].copy()
y = sv.share.values

# ---------------- Q2.1 five-class quantiles ----------------
qb = np.quantile(y, [.2, .4, .6, .8])
print("\nQ2.1 quantile breaks (20/40/60/80 pct):", np.round(qb, 3), "| max", round(y.max(), 3))
print("   share of districts at zero: %.1f%%" % ((y == 0).mean() * 100))
try: pd.qcut(y, 5)
except ValueError as e: print("   pd.qcut error:", e)

# ---------------- Q2.2 own classification + Fisher-Jenks ----------------
pos = y[y > 0]; q25, q50, q75 = np.quantile(pos, [.25, .5, .75])
own_edges = [0, q25, q50, q75, y.max()]
def own_class(v):
    if v == 0: return 0
    return 1 if v <= q25 else 2 if v <= q50 else 3 if v <= q75 else 4
sv["own"] = sv.share.map(own_class)
fj = mc.FisherJenks(y, k=5)
sv["fj"] = fj.yb
print("\nQ2.2 own classification upper bounds [zero, q25, q50, q75, max]:", np.round(own_edges, 3))
print("Q2.2 Fisher-Jenks upper bounds:", np.round(fj.bins, 3), "| class counts:", np.bincount(fj.yb))
print("     own class counts:", sv.own.value_counts().sort_index().tolist())
m = m.merge(sv[["dist_code", "own", "fj"]], on="dist_code", how="left")

PAL = ListedColormap(plt.get_cmap("YlGnBu")(np.linspace(.2, .95, 5)))
GRAY = "#bdbdbd"
def draw_classes(ax, col, labels, title):
    g = m.to_crs(PROJ)
    g[g[col].isna()].plot(ax=ax, color=GRAY, edgecolor="white", linewidth=.3)
    g[g[col].notna()].plot(ax=ax, column=col, cmap=PAL, vmin=0, vmax=4, edgecolor="white", linewidth=.3)
    small = g[(g.n_file < 50)] if "n_file" in g else None
    small = g[g.dist_code.isin(d[d.n_file < 50].dist_code)]
    pts = small.geometry.representative_point()
    ax.scatter(pts.x, pts.y, s=14, c="black", marker="o", zorder=5)
    h = [Patch(fc=PAL(i), label=labels[i]) for i in range(5)]
    h += [Patch(fc=GRAY, label="not surveyed"), Line2D([], [], marker="o", color="k", ls="", ms=4, label="fewer than 50 households")]
    ax.legend(handles=h, title="% of households", fontsize=7, title_fontsize=8, loc="lower left", frameon=False)
    ax.set_title(title, fontsize=9); ax.axis("off")
    ax.text(.01, .0, "Projection: " + PROJ_NAME, transform=ax.transAxes, fontsize=6)
m["n_file"] = m.dist_code.map(d.set_index("dist_code").n_file)
fmt = lambda a, b: f"{a:.1f} to {b:.1f}"
own_lab = ["0 (exactly zero)"] + [fmt(own_edges[i], own_edges[i + 1]) for i in range(4)]
fj_b = [y.min()] + list(fj.bins)
fj_lab = [fmt(fj_b[i], fj_b[i + 1]) for i in range(5)]
T = "Households receiving foreign remittances by district (%),\n" + SRC + ", survey-weighted. Source: PBS PSLM"
fig, axs = plt.subplots(1, 2, figsize=(15, 7))
draw_classes(axs[0], "own", own_lab, "Own classification: zero class + quartiles of positive shares\n" + T)
draw_classes(axs[1], "fj", fj_lab, "Fisher-Jenks, 5 classes\n" + T)
fig.savefig("figures/q2_own_vs_fisher_jenks.svg", bbox_inches="tight"); plt.close(fig)

# ---------------- Q3 province vs district ----------------
PN = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)", 3: "Sindh", 4: "Balochistan"}
pv = ok.groupby("prov_code").apply(lambda x: (x.hhweight * x.recv).sum() / x.hhweight.sum() * 100)
print("\nQ3.1 provincial shares:", {PN[k]: round(v, 1) for k, v in pv.items()})
dm = dmap.copy(); dm["prov_code"] = dm.pslm_prov
prov_poly = dm[dm.in_pslm == 1].dissolve(by="prov_code").reset_index()
prov_poly["share"] = prov_poly.prov_code.map(pv)
vmax = float(np.ceil(y.max()))
norm = Normalize(0, vmax); CM = "YlGnBu"
fig, axs = plt.subplots(1, 2, figsize=(15, 7))
for ax, gdf, ttl in [(axs[0], m, "District"), (axs[1], prov_poly, "Province")]:
    g = gdf.to_crs(PROJ)
    gr = dmap[dmap.in_pslm == 0].to_crs(PROJ); gr.plot(ax=ax, color=GRAY, edgecolor="white", linewidth=.3)
    g[g.share.notna()].plot(ax=ax, column="share", cmap=CM, norm=norm, edgecolor="white", linewidth=.3)
    ax.set_title(f"{ttl} level: households receiving foreign remittances (%),\n{SRC}. Source: PBS PSLM", fontsize=9)
    ax.axis("off"); ax.text(.01, 0, "Projection: " + PROJ_NAME + "\nGray = not surveyed", transform=ax.transAxes, fontsize=6)
sm = plt.cm.ScalarMappable(norm=norm, cmap=CM); sm.set_array([])
fig.colorbar(sm, ax=axs, shrink=.6, label="% of households receiving foreign remittances (common scale)")
fig.savefig("figures/q3_province_vs_district.svg", bbox_inches="tight"); plt.close(fig)

dd = d.merge(dmap[["dist_code", "district", "pslm_prov"]], on="dist_code")
dd["prov_share"] = dd.pslm_prov.map(pv); dd["gap"] = dd.share - dd.prov_share
print("Q3.3 biggest gaps vs province average (district, share, province share, n):")
print(dd.reindex(dd.gap.abs().sort_values(ascending=False).index).head(6)[["district", "share", "prov_share", "n_file"]].round(1).to_string(index=False))

# ---------------- Q4 focus district ----------------
fcode = int(codes.iloc[K - 1].dist_code)
row = d[d.dist_code == fcode].iloc[0]
fname = dmap.loc[dmap.dist_code == fcode, "district"].iloc[0]
print(f"\nQ4 k={K}, focus district: {fname} (code {fcode})")
print("   share: %.2f%% | households in file: %d (valid %d) | FJ class (1=lowest): %d" %
      (row.share, row.n_file, row.n_valid, sv.loc[sv.dist_code == fcode, "fj"].iloc[0] + 1))

# ---------------- Q5 redesign: shares with uncertainty and sample size ----------------
p = dd.share / 100; n = dd.n_valid; z = 1.96
dd["lo"] = ((p + z**2 / (2 * n) - z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))) / (1 + z**2 / n)) * 100
dd["hi"] = ((p + z**2 / (2 * n) + z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))) / (1 + z**2 / n)) * 100
dd = dd.sort_values("share").reset_index(drop=True)
cols = {1: "#1b9e77", 2: "#d95f02", 3: "#7570b3", 4: "#e7298a"}
fig, ax = plt.subplots(figsize=(8, 15))
for i, r in dd.iterrows():
    c = cols[int(r.pslm_prov)]
    ax.plot([r.lo, r.hi], [i, i], color=c, lw=1.2, alpha=.8)
    ax.scatter(r.share, i, s=max(r.n_file / 3, 8), color=c, zorder=3, edgecolor="k", linewidth=.3)
    if r.n_file < 50: ax.text(r.hi + .8, i, "n<50", fontsize=6, va="center")
ax.set_yticks(range(len(dd))); ax.set_yticklabels(dd.district, fontsize=6)
ax.set_xlabel("% of households receiving foreign remittances (survey-weighted, with 95% Wilson interval)")
ax.set_title("Foreign remittance receipt by district with 95% intervals, " + SRC + "\nSource: PBS PSLM. Dot size = households in file", fontsize=9)
ax.legend(handles=[Patch(fc=cols[k], label=PN[k]) for k in cols], loc="lower right", fontsize=7)
ax.grid(axis="x", alpha=.3)
fig.savefig("figures/q5_redesign_intervals.svg", bbox_inches="tight"); plt.close(fig)
wide = (dd.hi - dd.lo)
print("\nQ5 median interval width (pp): %.1f | widest: %s %.1f | intervals overlapping 0 share zero districts: %d" %
      (wide.median(), dd.loc[wide.idxmax(), "district"], wide.max(), (dd.share == 0).sum()))

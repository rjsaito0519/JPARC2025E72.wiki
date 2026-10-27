import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"] = ["Noto Sans CJK JP", "DejaVu Sans"]
out = "/home/had/sryuta/JPARC2025E72/wiki/images/"

# 1st-order x part of param/TM/D5TransferMatrix.param (x [cm], u [mrad], delta [%])
R11, R12, R16 = 0.19678, 0.20554, -1.33079
R21, R22, R26 = -4.63380, 0.24164, -7.67738
za, zb = -150.0, 150.0
gs = -R12/R16 + R22/R26                     # [%/mrad]
k = gs * (-2000.0/(zb - za))                # s response [%/mm]
kc = (-R11/R16 + R21/R26) / 10.0            # common response [%/mm]
det = R11*R22 - R12*R21
dx1 = 10*(R22*R16 - R12*R26)/det            # [mm] for delta +1 %
du1 = (R11*R26 - R21*R16)/det               # [mrad]
s_deg = -du1*(zb - za)/2000.0
print(f"k={k:.4f} kc={kc:.4f} det={det:.5f} dx1={dx1:.2f}mm du1={du1:.2f}mrad s_deg={s_deg:.3f} check={kc*dx1+k*s_deg:.2e}")

# Fig 1: c and s modes
fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), dpi=130)
for ax, mode in zip(axs, ["c", "s"]):
    z = np.linspace(-220, 220, 2)
    ax.plot(z, 0*z, color="0.6", lw=2, label="元の飛跡")
    if mode == "c":
        xa, xb = 1.0, 1.0
        title = "共通のずれ c（a, b とも +c）"
        note = "z = 0 で x₁ が c だけ変わる\nu₁ は変わらない"
    else:
        xa, xb = 1.0, -1.0
        title = "逆向きのずれ s（a に +s、b に −s）"
        note = "z = 0 で x₁ は変わらない\nΔu₁ = −2s / (z_b − z_a)"
    slope = (xb - xa)/(zb - za)
    ax.plot(z, xa + slope*(z - za), color="#1f6fd1", lw=2, label="ずらした後")
    for zc, xc, name in [(za, xa, "BLC1a"), (zb, xb, "BLC1b")]:
        ax.add_patch(plt.Rectangle((zc - 30, -1.9), 60, 3.8, color="#e8e8e8", zorder=0))
        ax.annotate("", xy=(zc, xc), xytext=(zc, 0), arrowprops=dict(arrowstyle="->", color="#d1481f", lw=1.8))
        ax.text(zc, -2.25, name, ha="center", va="top", fontsize=10)
    ax.axvline(0, color="k", ls="--", lw=1)
    ax.text(3, 1.75, "D5ZIn (z = 0)", fontsize=9, va="top")
    ax.text(0, -1.5, note, ha="center", va="center", fontsize=9,
            bbox=dict(fc="white", ec="0.7", boxstyle="round,pad=0.3"))
    ax.set_title(title, fontsize=11)
    ax.set_xlim(-220, 220); ax.set_ylim(-2.9, 2.0)
    ax.set_xlabel("z [mm]（BLC1 局所）"); ax.set_yticks([]); ax.set_ylabel("x（誇張）")
    for sp in ["top", "right"]: ax.spines[sp].set_visible(False)
axs[0].legend(loc="upper left", fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(out + "d5_x_modes.png", facecolor="white"); plt.close(fig)

# Fig 2: (c, s) plane
c = np.linspace(-16, 16, 321); s = np.linspace(-1.6, 1.6, 321)
C, Sg = np.meshgrid(c, s); D = kc*C + k*Sg
fig, ax = plt.subplots(figsize=(7.2, 4.8), dpi=130)
im = ax.contourf(C, Sg, D, levels=np.linspace(-1.6, 1.6, 33), cmap="RdBu_r", extend="both")
cb = fig.colorbar(im, ax=ax); cb.set_label("Δ⟨δx − δu⟩ [%]")
ax.contour(C, Sg, D, levels=[0], colors="k", linewidths=2)
ax.annotate("", xy=(dx1, s_deg), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="k", lw=2.2))
ax.plot([0], [0], "ko", ms=5)
ax.text(dx1 - 0.5, s_deg + 0.12, f"δ +1 % と同じ\n(c, s) ≈ ({dx1:.1f}, {s_deg:.2f}) mm", ha="right", fontsize=9,
        bbox=dict(fc="white", ec="0.6", alpha=0.9))
ax.text(-15, -0.95, "黒線: ⟨δx − δu⟩ が変わらない方向\n= D5 だけでは決まらない（FTOF の δ が要る）", fontsize=9,
        bbox=dict(fc="white", ec="0.6", alpha=0.9))
p = (-6.0, 0.55); p_end = (p[0], kc*p[0]/(-k))
ax.plot(*p, "o", color="#2a9d3a", ms=8)
ax.annotate("", xy=p_end, xytext=p, arrowprops=dict(arrowstyle="-|>", color="#2a9d3a", lw=2.2))
ax.text(p[0] + 0.4, (p[1] + p_end[1])/2, "pos の補正\nc はそのまま\ns = −⟨δx − δu⟩ / k", color="#1d6e29", fontsize=9, va="center")
ax.set_xlabel("共通のずれ c [mm]"); ax.set_ylabel("逆向きのずれ s [mm]")
ax.set_title(f"k = {k:.2f} %/mm（s）、{kc:+.3f} %/mm（c）", fontsize=11)
fig.tight_layout(); fig.savefig(out + "d5_x_cs_plane.png", facecolor="white"); plt.close(fig)

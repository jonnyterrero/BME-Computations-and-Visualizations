import os
import shutil
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec

# Set global matplotlib styles for a crisp, modern engineering aesthetic (180 DPI)
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial", "Segoe UI"],
    "axes.edgecolor": "#334155",
    "axes.linewidth": 1.1,
    "figure.facecolor": "#F8FAFC",
    "axes.facecolor": "#FFFFFF",
    "text.color": "#0F172A",
    "axes.labelcolor": "#1E293B",
    "xtick.color": "#334155",
    "ytick.color": "#334155",
})

OUT_DIR_1 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design-1\visuals\robotic-arm"
OUT_DIR_2 = r"C:\Users\JTerr\OneDrive\School\Intro to Mechatronic design\Intro-to-Mech-Design\visuals\robotic-arm"

os.makedirs(OUT_DIR_1, exist_ok=True)
os.makedirs(OUT_DIR_2, exist_ok=True)


# =============================================================================
# 1. IK GEOMETRY & REACHABLE WORKSPACE ENVELOPE
# =============================================================================
def generate_ik_geometry_workspace():
    fig = plt.figure(figsize=(16, 10.8), dpi=180)
    gs = GridSpec(
        1, 2, width_ratios=[1.08, 1.12], wspace=0.18,
        left=0.045, right=0.965, top=0.89, bottom=0.07
    )

    fig.suptitle(
        "4-DOF Robotic Arm — Analytical Inverse Kinematics Geometry & 2D Reachable Workspace Envelope",
        fontsize=15.5, fontweight="bold", color="#0F172A", y=0.96
    )
    fig.text(
        0.5, 0.925,
        "Scope: arm_kinematics.h  |  v4_ik_pick_and_place.ino  |  ik_validation_test.ino  |  ik_servo_calibration.ino  (L1 = 100 mm, L_eff = 80 mm, z0 = 50 mm)",
        ha="center", va="center", fontsize=10.2, color="#475569", style="italic"
    )

    # -------------------------------------------------------------------------
    # LEFT PANEL: 4-DOF Geometric Kinematic Diagram & Law of Cosines Equations
    # -------------------------------------------------------------------------
    ax_geo = fig.add_subplot(gs[0])
    ax_geo.set_title(
        "A. 4-DOF Planar Projection (r, z) & Closed-Form Law of Cosines Geometry",
        fontsize=11.8, fontweight="bold", loc="left", pad=10, color="#0F172A"
    )

    L1 = 100.0
    L2 = 80.0
    z0 = 50.0

    # Illustrative target in workspace for clean geometric angle labels:
    # Let target be (r_t = 130 mm, z_t = 95 mm) -> z' = 45 mm
    r_t, z_t = 130.0, 95.0
    zp_t = z_t - z0
    D_t = np.hypot(r_t, zp_t)
    cos_q2 = np.clip((D_t**2 - L1**2 - L2**2) / (2 * L1 * L2), -1.0, 1.0)

    # Elbow-Up (q2 < 0) and Elbow-Down (q2 > 0) solutions
    q2_up = -np.arccos(cos_q2)
    alpha_t = np.arctan2(zp_t, r_t)
    beta_t = np.arctan2(L2 * np.sin(np.abs(q2_up)), L1 + L2 * np.cos(q2_up))
    q1_up = alpha_t + beta_t  # since sin(q2_up) < 0, q1 = alpha - (-beta) = alpha + beta

    q2_dn = +np.arccos(cos_q2)
    q1_dn = alpha_t - beta_t

    # Wrist pivot coordinates for Elbow-Up (primary) and Elbow-Down (ghost)
    rw_up, zw_up = L1 * np.cos(q1_up), z0 + L1 * np.sin(q1_up)
    rw_dn, zw_dn = L1 * np.cos(q1_dn), z0 + L1 * np.sin(q1_dn)

    # Table ground surface (z = 0)
    ax_geo.axhline(0, color="#475569", lw=2.2, zorder=2)
    ax_geo.fill_between([-35, 195], -12, 0, color="#E2E8F0", hatch="///", edgecolor="#94A3B8", lw=0.8, zorder=1)
    ax_geo.text(188, -6.5, "Table Surface (z = 0 mm)", ha="right", va="center", fontsize=8.5, fontweight="bold", color="#334155")

    # Base pedestal & theta_base rotation column (r = 0, z = 0..50 mm)
    base_plate = patches.FancyBboxPatch(
        (-22, 0), 44, 10, boxstyle="round,pad=0.3,rounding_size=2",
        facecolor="#334155", edgecolor="#0F172A", lw=1.5, zorder=3
    )
    pedestal = patches.FancyBboxPatch(
        (-11, 10), 22, z0 - 10, boxstyle="round,pad=0.2,rounding_size=2",
        facecolor="#64748B", edgecolor="#1E293B", lw=1.5, zorder=3
    )
    ax_geo.add_patch(base_plate)
    ax_geo.add_patch(pedestal)

    # Vertical rotation axis dashed line (Yaw axis)
    ax_geo.plot([0, 0], [-10, 190], color="#64748B", linestyle="-.", lw=1.2, zorder=2)
    ax_geo.annotate(
        r"Base Yaw Axis $\theta_{\mathrm{base}}$ ($\theta_{\mathrm{elbow}}$)" "\nPin D5: 0°–180° Revolute",
        xy=(0, 26), xytext=(22, 16),
        fontsize=8.5, fontweight="bold", color="#1E293B",
        arrowprops=dict(arrowstyle="->", color="#334155", lw=1.2),
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#F1F5F9", edgecolor="#64748B", lw=1.0)
    )

    # Base height dimension z0 = 50 mm
    ax_geo.annotate("", xy=(-27, 0), xytext=(-27, z0), arrowprops=dict(arrowstyle="<->", color="#0F172A", lw=1.4))
    ax_geo.text(-30, z0 / 2.0, "$z_0 = 50$ mm\n(Pivot Height)", ha="right", va="center", fontsize=8.3, fontweight="bold", color="#0F172A")

    # Horizontal datum at z = z0
    ax_geo.plot([0, 175], [z0, z0], color="#94A3B8", linestyle="--", lw=1.1, zorder=2)
    ax_geo.text(173, z0 - 5.5, "Shoulder Horizontal Datum ($z' = 0$)", ha="right", va="top", fontsize=8.0, color="#475569", style="italic")

    # Radial chord D from Shoulder (0, z0) to Target (r_t, z_t)
    ax_geo.plot([0, r_t], [z0, z_t], color="#059669", linestyle="--", lw=2.0, zorder=4, label=r"Radial Distance $D = \sqrt{r^2 + (z - z_0)^2}$")

    # Alternate Ghost Branch (Elbow-Down q2 > 0)
    ax_geo.plot([0, rw_dn, r_t], [z0, zw_dn, z_t], color="#94A3B8", linestyle=":", lw=2.8, zorder=3, label=r"Candidate 1 (Elbow-Down: $q_2 = +\arccos$)")
    ax_geo.scatter([rw_dn], [zw_dn], s=55, color="#94A3B8", edgecolors="#475569", zorder=4)
    ax_geo.text(rw_dn + 4, zw_dn - 9, "Elbow-Down\nBranch ($+q_2$)", fontsize=8.0, color="#64748B", fontweight="bold")

    # Primary Active Branch (Elbow-Up q2 < 0): Link L1 and Link L2_eff
    ax_geo.plot([0, rw_up], [z0, zw_up], color="#2563EB", lw=5.5, solid_capstyle="round", zorder=6, label=r"Forearm Link $L_1 = 100$ mm (Pin D11)")
    ax_geo.plot([rw_up, r_t], [zw_up, z_t], color="#D97706", lw=5.0, solid_capstyle="round", zorder=6, label=r"Wrist+Gripper $L_{\mathrm{eff}} = 80$ mm (Pin D3)")

    # Extension line of L1 to show relative wrist angle q2
    ext_len = 42.0
    ax_geo.plot(
        [rw_up, rw_up + ext_len * np.cos(q1_up)],
        [zw_up, zw_up + ext_len * np.sin(q1_up)],
        color="#2563EB", linestyle="--", lw=1.3, zorder=4
    )
    # Horizontal line at wrist pivot and target to show approach angle phi
    ax_geo.plot([rw_up, rw_up + 45], [zw_up, zw_up], color="#64748B", linestyle=":", lw=1.1, zorder=4)

    # Draw joints: Shoulder (0, z0), Wrist (rw_up, zw_up), Target End-Effector (r_t, z_t)
    ax_geo.scatter([0], [z0], s=130, color="#1E40AF", edgecolors="#FFFFFF", lw=2.0, zorder=8)
    ax_geo.scatter([rw_up], [zw_up], s=120, color="#B45309", edgecolors="#FFFFFF", lw=2.0, zorder=8)
    ax_geo.scatter([r_t], [z_t], s=140, marker="*", color="#DC2626", edgecolors="#7F1D1D", lw=1.2, zorder=9, label="Target Tip $(r, z)$ — Hand Pin D7")

    # Angle arcs for alpha, q1, beta, q2, phi
    arc_alpha = patches.Arc((0, z0), 68, 68, angle=0, theta1=0, theta2=np.degrees(alpha_t), color="#059669", lw=1.8, zorder=5)
    arc_q1 = patches.Arc((0, z0), 96, 96, angle=0, theta1=0, theta2=np.degrees(q1_up), color="#2563EB", lw=2.0, zorder=5)
    arc_beta = patches.Arc((0, z0), 122, 122, angle=0, theta1=np.degrees(alpha_t), theta2=np.degrees(q1_up), color="#7C3AED", lw=1.8, zorder=5)
    arc_q2 = patches.Arc((rw_up, zw_up), 56, 56, angle=0, theta1=np.degrees(q1_up + q2_up), theta2=np.degrees(q1_up), color="#D97706", lw=2.0, zorder=5)
    arc_phi = patches.Arc((rw_up, zw_up), 76, 76, angle=0, theta1=np.degrees(q1_up + q2_up), theta2=0, color="#DC2626", lw=1.6, linestyle="--", zorder=5)

    for arc in (arc_alpha, arc_q1, arc_beta, arc_q2, arc_phi):
        ax_geo.add_patch(arc)

    # Labels for angles and links
    ax_geo.text(37, z0 + 6, r"$\alpha$", fontsize=10.5, fontweight="bold", color="#047857")
    ax_geo.text(46, z0 + 27, r"$q_1$ ($\theta_{\mathrm{shoulder}}$)", fontsize=9.2, fontweight="bold", color="#1E40AF")
    ax_geo.text(56, z0 + 43, r"$\beta$", fontsize=10.5, fontweight="bold", color="#6D28D9")
    ax_geo.text(rw_up + 25, zw_up + 9, r"$q_2$ ($\theta_{\mathrm{elbow}}$)", fontsize=9.2, fontweight="bold", color="#B45309")
    ax_geo.text(rw_up + 39, zw_up - 13, r"$\phi = q_1 + q_2$", fontsize=8.8, fontweight="bold", color="#B91C1C")

    ax_geo.text(rw_up / 2.0 - 12, (z0 + zw_up) / 2.0 + 14, "$L_1 = 100$ mm", fontsize=9.5, fontweight="bold", color="#1E3A8A", rotation=38)
    ax_geo.text((rw_up + r_t) / 2.0 + 6, (zw_up + z_t) / 2.0 + 8, "$L_{\\mathrm{eff}} = 80$ mm", fontsize=9.5, fontweight="bold", color="#92400E", rotation=-22)
    ax_geo.text(r_t / 2.0 + 8, (z0 + z_t) / 2.0 - 11, r"$D = \sqrt{r^2 + z'^2}$", fontsize=9.2, fontweight="bold", color="#047857", rotation=18)

    # Drop lines for target (r, z) and z'
    ax_geo.plot([r_t, r_t], [0, z_t], color="#DC2626", linestyle=":", lw=1.3, zorder=3)
    ax_geo.annotate("", xy=(r_t + 8, z0), xytext=(r_t + 8, z_t), arrowprops=dict(arrowstyle="<->", color="#DC2626", lw=1.3))
    ax_geo.text(r_t + 11, (z0 + z_t) / 2.0, "$z' = z - z_0$", fontsize=8.5, fontweight="bold", color="#B91C1C", va="center")
    ax_geo.text(
        r_t, z_t + 9,
        "Target $(r, z)$\nWrist-to-Tip + Gripper",
        ha="center", va="bottom", fontsize=8.8, fontweight="bold", color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FEF2F2", edgecolor="#EF4444", lw=1.0)
    )

    # Embedded Law of Cosines & Calibration Equation Card inside top-left / bottom-right
    eq_box = patches.FancyBboxPatch(
        (-34, 152), 226, 86, boxstyle="round,pad=0.8,rounding_size=4",
        facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=1.4, zorder=7
    )
    ax_geo.add_patch(eq_box)
    ax_geo.text(-28, 229, "Closed-Form Planar IK Equations & Servo Calibration (arm_kinematics.h):", fontsize=9.3, fontweight="bold", color="#0F172A", zorder=8)
    ax_geo.text(
        -28, 211,
        r"1. Law of Cosines:  $\cos(q_2) = \mathrm{clamp}\!\left(\frac{D^2 - L_1^2 - L_{\mathrm{eff}}^2}{2 L_1 L_{\mathrm{eff}}},\ -1,\ 1\right),\quad q_2 = \pm\arccos(\cos q_2)$",
        fontsize=8.8, color="#1E3A8A", zorder=8
    )
    ax_geo.text(
        -28, 192,
        r"2. Shoulder Angle:  $\alpha = \mathrm{atan2}(z - z_0,\ r),\quad \beta = \mathrm{atan2}(L_{\mathrm{eff}}\sin q_2,\ L_1 + L_{\mathrm{eff}}\cos q_2),\quad q_1 = \alpha - \beta$",
        fontsize=8.8, color="#065F46", zorder=8
    )
    ax_geo.text(
        -28, 174,
        r"3. Case A (Fixed Approach $\phi$):  $(r_w, z_w) = (r - L_{\mathrm{eff}}\cos\phi,\ z' - L_{\mathrm{eff}}\sin\phi),\quad q_1 = \mathrm{atan2}(z_w, r_w),\ q_2 = \phi - q_1$",
        fontsize=8.6, color="#7C2D12", zorder=8
    )
    ax_geo.text(
        -28, 158,
        r"4. Servo Mapping:  $s_{\mathrm{elbow}} = \theta_{\mathrm{base}},\quad s_{\mathrm{forearm}} = \mathrm{round}(105^\circ - q_1),\quad s_{\mathrm{wrist}} = \mathrm{round}(105^\circ - q_2)\ \in [0^\circ, 180^\circ]$",
        fontsize=8.6, fontweight="bold", color="#334155", zorder=8
    )

    ax_geo.set_xlim(-38, 196)
    ax_geo.set_ylim(-14, 244)
    ax_geo.set_aspect("equal", adjustable="box")
    ax_geo.set_xlabel("Radial Distance r from Base Yaw Axis (mm)", fontsize=10.0, fontweight="bold")
    ax_geo.set_ylabel("Vertical Height z above Table Surface (mm)", fontsize=10.0, fontweight="bold")
    ax_geo.grid(True, linestyle=":", alpha=0.45)
    ax_geo.legend(loc="lower right", fontsize=8.0, framealpha=0.95)
    ax_geo.spines["top"].set_visible(False)
    ax_geo.spines["right"].set_visible(False)

    # -------------------------------------------------------------------------
    # RIGHT PANEL: Computed 2D (r, z) Reachable Workspace & Waypoints
    # -------------------------------------------------------------------------
    ax_ws = fig.add_subplot(gs[1])
    ax_ws.set_title(
        "B. Computed 2D (r, z) Reachable Workspace Envelope & Pick-and-Place Waypoints",
        fontsize=11.8, fontweight="bold", loc="left", pad=10, color="#0F172A"
    )

    # Compute exact reachability grid using solveIK rules from arm_kinematics.h:
    # fa in (0, 180) strictly -> q1 in (-75, +105) deg
    # wr in (0, 180) strictly -> q2 in (-75, +105) deg
    r_grid = np.linspace(0, 195, 390)
    z_grid = np.linspace(-10, 235, 490)
    RR, ZZ = np.meshgrid(r_grid, z_grid)
    ZZP = ZZ - z0
    DD = np.hypot(RR, ZZP)

    D_max = (L1 + L2) * 0.95  # 171.0 mm
    D_min = abs(L1 - L2) * 1.10  # 22.0 mm

    in_annulus = (RR >= 10.0) & (ZZ >= 0.0) & (DD >= D_min) & (DD <= D_max)
    cosQ2_grid = np.clip((DD**2 - L1**2 - L2**2) / (2.0 * L1 * L2), -1.0, 1.0)
    q2_mag_grid = np.arccos(cosQ2_grid)
    alpha_grid = np.arctan2(ZZP, RR)

    valid_branches = np.zeros_like(RR, dtype=int)
    for sign in (+1.0, -1.0):
        q2r = sign * q2_mag_grid
        beta_g = np.arctan2(L2 * np.sin(q2r), L1 + L2 * np.cos(q2r))
        q1r = alpha_grid - beta_g
        q1_deg = np.degrees(q1r)
        q2_deg = np.degrees(q2r)
        fa = np.floor(105.0 - q1_deg + 0.5)
        wr = np.floor(105.0 - q2_deg + 0.5)
        branch_ok = in_annulus & (fa > 0) & (fa < 180) & (wr > 0) & (wr < 180)
        valid_branches += branch_ok.astype(int)

    # Plot shaded regions:
    # 1 = Single valid IK branch, 2 = Both Elbow-Up & Elbow-Down branches valid
    ax_ws.contourf(
        RR, ZZ, valid_branches, levels=[0.5, 1.5, 2.5],
        colors=["#BFDBFE", "#6EE7B7"], alpha=0.55, zorder=2
    )
    ax_ws.contour(
        RR, ZZ, (valid_branches >= 1).astype(float), levels=[0.5],
        colors=["#047857"], linewidths=1.6, zorder=3
    )

    # Plot theoretical 180 mm circle, D_max = 171 mm circle, D_min = 22 mm circle
    theta_arc = np.linspace(-np.pi / 2, np.pi / 2, 300)
    ax_ws.plot(
        180.0 * np.cos(theta_arc), z0 + 180.0 * np.sin(theta_arc),
        color="#94A3B8", linestyle=":", lw=1.5, label=r"Theoretical Max Reach $L_1 + L_{\mathrm{eff}} = 180$ mm"
    )
    ax_ws.plot(
        D_max * np.cos(theta_arc), z0 + D_max * np.sin(theta_arc),
        color="#1D4ED8", linestyle="--", lw=1.8, label=r"Outer Safety Margin $D_{\max} = 0.95 \times 180 = 171$ mm"
    )
    ax_ws.plot(
        D_min * np.cos(theta_arc), z0 + D_min * np.sin(theta_arc),
        color="#DC2626", linestyle="--", lw=1.6, label=r"Inner Singularity Guard $D_{\min} = 1.10 \times 20 = 22$ mm"
    )
    ax_ws.fill_betweenx(
        z0 + D_min * np.sin(theta_arc), 0, D_min * np.cos(theta_arc),
        color="#FEE2E2", alpha=0.7, zorder=2
    )

    # Overhead singularity line r_min = 10 mm and Table floor z_min = 0 mm
    ax_ws.axvline(10.0, color="#EF4444", linestyle="-.", lw=1.2, alpha=0.8, label=r"Min Radial Reach $r_{\min} = 10$ mm")
    ax_ws.axhline(0.0, color="#334155", lw=2.2)
    ax_ws.fill_between([0, 195], -14, 0, color="#E2E8F0", hatch="///", edgecolor="#94A3B8", lw=0.8)

    # Shoulder pivot marker
    ax_ws.scatter([0], [z0], s=110, color="#0F172A", zorder=7)
    ax_ws.text(3, z0 + 5, "Pivot\n(0, 50)", fontsize=8.0, fontweight="bold", color="#0F172A")

    # Legend patches for Dual vs Single branch regions
    dual_patch = patches.Patch(facecolor="#6EE7B7", edgecolor="#047857", alpha=0.6, label="Dual-Solution IK Zone (Elbow-Up & Down Valid)")
    single_patch = patches.Patch(facecolor="#BFDBFE", edgecolor="#1D4ED8", alpha=0.6, label="Single-Solution IK Zone (Servo-Clamped Branch)")

    # Plot key autonomous pick-and-place waypoints from arm_kinematics.h & DIAGRAMS.md
    waypoints = [
        # (r, z, color, marker, title, detail, xytext_pos)
        (70.0, 90.0, "#2563EB", "s", "1. HOME / RESET", "(r=70, z=90, θ=0°, φ=0°)\nServo: F=29°, W=173°", (14.0, 136.0)),
        (180.0, 50.0, "#7C3AED", "D", "2. SCAN SWEEP", "(r=180, z=50, θ=0°..135°)\nFK Pose: F=105°, W=105°", (118.0, 74.0)),
        (135.0, 30.0, "#D97706", "^", "3. APPROACH", "(r=135, z=30, φ=-90°)\nServo: F=107°, W=169°", (26.0, 33.0)),
        (135.0, 0.0, "#DC2626", "*", "4. PICKUP / GRASP", "(r=135, z=0, φ=-90°)\nServo: F=126°, W=159°, H=110°", (26.0, 1.5)),
        (135.0, 60.0, "#059669", "o", "5. LIFT PAYLOAD", "(r=135, z=60, φ=FREE)\nServo: F=69°, W=169°, H=110°", (114.0, 112.0)),
        (80.0, 100.0, "#0D9488", "P", "6. DROP / TRANSFER", "(r=80, z=100, θ=170°, φ=-45°)\nServo: E=170°, F=29°, W=172°", (54.0, 164.0)),
    ]

    # Draw trajectory arrows connecting Home -> Approach -> Pickup -> Lift -> Drop -> Home
    traj_pts = [(70, 90), (135, 30), (135, 0), (135, 60), (80, 100), (70, 90)]
    for (r0, z0_p), (r1, z1_p) in zip(traj_pts[:-1], traj_pts[1:]):
        ax_ws.annotate(
            "", xy=(r1, z1_p), xytext=(r0, z0_p),
            arrowprops=dict(arrowstyle="->", color="#1E293B", lw=1.6, linestyle="-", shrinkA=6, shrinkB=6, connectionstyle="arc3,rad=0.12"),
            zorder=6
        )

    for r_w, z_w, col, mkr, w_title, w_det, (tx, ty) in waypoints:
        ax_ws.scatter([r_w], [z_w], s=115 if mkr != "*" else 160, color=col, marker=mkr, edgecolors="#FFFFFF", lw=1.4, zorder=8)
        ax_ws.annotate(
            f"{w_title}\n{w_det}",
            xy=(r_w, z_w), xytext=(tx, ty),
            fontsize=7.9, fontweight="bold", color=col,
            arrowprops=dict(arrowstyle="->", color=col, lw=1.2),
            bbox=dict(boxstyle="round,pad=0.24", facecolor="#FFFFFF", edgecolor=col, lw=1.1, alpha=0.95),
            zorder=9
        )

    ax_ws.set_xlim(0, 198)
    ax_ws.set_ylim(-14, 244)
    ax_ws.set_aspect("equal", adjustable="box")
    ax_ws.set_xlabel("Radial Distance r from Base Yaw Axis (mm)", fontsize=10.0, fontweight="bold")
    ax_ws.set_ylabel("Vertical Height z above Table Surface (mm)", fontsize=10.0, fontweight="bold")
    ax_ws.grid(True, linestyle=":", alpha=0.45)

    handles, labels = ax_ws.get_legend_handles_labels()
    handles = [dual_patch, single_patch] + handles
    ax_ws.legend(handles=handles, loc="upper right", fontsize=7.8, framealpha=0.95)
    ax_ws.spines["top"].set_visible(False)
    ax_ws.spines["right"].set_visible(False)

    out_path_1 = os.path.join(OUT_DIR_1, "robotic_arm_ik_geometry_workspace.png")
    out_path_2 = os.path.join(OUT_DIR_2, "robotic_arm_ik_geometry_workspace.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


# =============================================================================
# 2. ANTI-JITTER SIGNAL PROCESSING & SLEW-RATE PIPELINE
# =============================================================================
def generate_jitter_suppression_pipeline():
    fig = plt.figure(figsize=(16, 11.5), dpi=180)
    gs = GridSpec(
        2, 1, height_ratios=[0.72, 1.38], hspace=0.26,
        left=0.05, right=0.965, top=0.905, bottom=0.06
    )

    fig.suptitle(
        "Robotic Arm Anti-Jitter Signal Conditioning: ADC Settling, EMA Filtering, Deadband & Slew Limiting",
        fontsize=15.5, fontweight="bold", color="#0F172A", y=0.965
    )
    fig.text(
        0.5, 0.932,
        "Scope: Robotic_arm_no_jitters.ino  |  05_polished_potentiometer.ino  |  06_complete_arm.ino  vs. Unsmoothed 01_joystick_fixed.ino / 04_potentiometer_basic.ino",
        ha="center", va="center", fontsize=10.2, color="#475569", style="italic"
    )

    # -------------------------------------------------------------------------
    # TOP PANEL: 4-Stage Signal Conditioning Block Diagram
    # -------------------------------------------------------------------------
    ax_blk = fig.add_subplot(gs[0])
    ax_blk.set_title(
        "A. Multi-Stage Hardware & Digital Signal Conditioning Architecture (ATmega328P @ 50 Hz Control Loop)",
        fontsize=11.8, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )
    ax_blk.axis("off")
    ax_blk.set_xlim(0, 100)
    ax_blk.set_ylim(0, 28)

    stages = [
        (1.0, 22.0, "#EFF6FF", "#2563EB", "#1E3A8A",
         "STAGE 1: ADC Mux Settling\n(stableRead in no_jitters.ino)",
         "• Throwaway analogRead(pin)\n  discharges S&H capacitor\n• Eliminates A1..A4 crosstalk\n• Clean 10-bit x[k] ∈ [0, 1023]"),
        (26.5, 22.0, "#ECFDF5", "#059669", "#065F46",
         "STAGE 2: 1st-Order EMA Filter\n(Low-Pass Wiper Noise Rejection)",
         "• y[k] = α·x[k] + (1 - α)·y[k-1]\n• Joystick Mode: α = 0.30\n  (fc ≈ 2.8 Hz @ 50 Hz loop)\n• Pot Mode: α = 0.08 (fc ≈ 0.66 Hz)"),
        (52.0, 23.0, "#FFFBEB", "#D97706", "#92400E",
         "STAGE 3: Deadband & Slew Limiter\n(Velocity vs. Position Control Laws)",
         "• Joystick Deadzone: y ∈ [340, 680]\n  → Hold θ; outside: Δθ = ±3°/tick\n• Pot Deadband: |e| < 2° → Hold;\n  Slew clamp: Δθ ∈ [-2°, +2°]/20ms"),
        (78.5, 20.5, "#FEF2F2", "#DC2626", "#991B1B",
         "STAGE 4: Saturation & Timer2 Fix\n(Hardware PWM Integrity)",
         "• Soft limits: constrain(θ, min, max)\n• ★ Pin D9 → Pin D3 Migration:\n  Moves 2nd Servo off Timer1 to\n  Timer2, curing PWM dropout!"),
    ]

    for x0, w, bg_c, edge_c, txt_c, hdr_txt, body_txt in stages:
        card = patches.FancyBboxPatch(
            (x0, 2.0), w, 23.5, boxstyle="round,pad=0.5,rounding_size=1.2",
            facecolor=bg_c, edgecolor=edge_c, lw=1.8
        )
        hdr = patches.FancyBboxPatch(
            (x0, 18.2), w, 7.3, boxstyle="round,pad=0.3,rounding_size=1.0",
            facecolor=edge_c, edgecolor=edge_c, lw=1.0
        )
        ax_blk.add_patch(card)
        ax_blk.add_patch(hdr)
        ax_blk.text(x0 + w / 2.0, 21.85, hdr_txt, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#FFFFFF")
        ax_blk.text(x0 + 1.1, 10.2, body_txt, ha="left", va="center", fontsize=8.2, fontweight="bold", color=txt_c, linespacing=1.35)

    # Arrows between stages
    arrow_x = [(23.2, 26.2, "x[k]"), (48.7, 51.7, "y[k]"), (75.2, 78.2, "θ_cmd[k]")]
    for ax0, ax1, albl in arrow_x:
        ax_blk.annotate(
            "", xy=(ax1, 13.5), xytext=(ax0, 13.5),
            arrowprops=dict(arrowstyle="->", color="#1E293B", lw=2.4)
        )
        ax_blk.text((ax0 + ax1) / 2.0, 15.6, albl, ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#0F172A")

    # -------------------------------------------------------------------------
    # BOTTOM PANELS: Comparative Time-Domain Simulations (50 Hz, dt = 20 ms)
    # -------------------------------------------------------------------------
    gs_bot = gs[1].subgridspec(2, 2, height_ratios=[1.0, 1.05], wspace=0.16, hspace=0.28)

    np.random.seed(42)
    dt = 0.02  # 50 Hz loop (20 ms)
    t = np.arange(0, 6.0 + dt, dt)
    N = len(t)

    # --- LEFT COLUMN: Joystick Velocity Mode (Robotic_arm_no_jitters.ino) ---
    # True user joystick intent: center (512) -> push high (840) -> center (512) -> push low (180) -> center (512)
    joy_true = np.full(N, 512.0)
    joy_true[(t >= 1.0) & (t < 2.2)] = 840.0
    joy_true[(t >= 3.4) & (t < 4.4)] = 180.0

    # Raw ADC with thermal noise + periodic multiplexer capacitive crosstalk spikes + center drift
    mux_spikes = np.zeros(N)
    spike_indices = np.arange(8, N, 14)
    mux_spikes[spike_indices] = np.random.choice([-165.0, 175.0, -140.0, 155.0], size=len(spike_indices))
    joy_raw = np.clip(joy_true + np.random.normal(0, 28.0, N) + 35.0 * np.sin(2 * np.pi * 1.5 * t) + mux_spikes, 0, 1023)

    # After stableRead (mux spikes removed) + EMA (alpha = 0.30)
    joy_stable = np.clip(joy_true + np.random.normal(0, 14.0, N) + 20.0 * np.sin(2 * np.pi * 1.5 * t), 0, 1023)
    joy_ema = np.zeros(N)
    joy_ema[0] = 512.0
    alpha_joy = 0.30
    for k in range(1, N):
        joy_ema[k] = alpha_joy * joy_stable[k] + (1.0 - alpha_joy) * joy_ema[k - 1]

    # Servo output comparison:
    # 1) Unsmoothed direct positional mapping (01_joystick_fixed.ino) + Timer1 Pin 9 twitching
    theta_unfiltered_joy = (joy_raw / 1023.0) * 180.0
    # 2) Filtered velocity deadzone [340..680] + +-3 deg/tick (Robotic_arm_no_jitters.ino)
    theta_nojitter = np.zeros(N)
    theta_nojitter[0] = 90.0
    for k in range(1, N):
        step = 0.0
        if joy_ema[k] > 680.0:
            step = +3.0  # scaled for clear visualization on 0..180 axis (1.5 deg/tick -> 75 deg/s)
        elif joy_ema[k] < 340.0:
            step = -3.0
        theta_nojitter[k] = np.clip(theta_nojitter[k - 1] + step * 0.5, 15.0, 165.0)

    ax_j_adc = fig.add_subplot(gs_bot[0, 0])
    ax_j_srv = fig.add_subplot(gs_bot[1, 0], sharex=ax_j_adc)

    ax_j_adc.set_title(
        "B1. Joystick ADC Conditioning: Raw Mux Crosstalk vs. stableRead + EMA (α = 0.30)",
        fontsize=10.8, fontweight="bold", loc="left", pad=6, color="#0F172A"
    )
    ax_j_adc.axhspan(340, 680, color="#FEF3C7", alpha=0.65, label="Velocity Deadzone [340, 680] (Δθ = 0° Hold)")
    ax_j_adc.axhline(680, color="#D97706", linestyle="--", lw=1.1)
    ax_j_adc.axhline(340, color="#D97706", linestyle="--", lw=1.1)
    ax_j_adc.plot(t, joy_raw, color="#94A3B8", lw=1.0, alpha=0.75, label="Raw ADC x[k] (Wiper Noise + Mux Crosstalk Spikes)")
    ax_j_adc.plot(t, joy_ema, color="#2563EB", lw=2.3, label="stableRead() + EMA Filtered y[k] (α = 0.30)")

    ax_j_adc.annotate(
        "Neutral Deadband [340..680]\nNoise suppressed → Zero drift!",
        xy=(0.55, 512), xytext=(0.15, 830),
        fontsize=8.0, fontweight="bold", color="#92400E",
        arrowprops=dict(arrowstyle="->", color="#D97706", lw=1.2),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFBEB", edgecolor="#F59E0B")
    )
    ax_j_adc.set_ylabel("10-Bit ADC Count", fontsize=9.2, fontweight="bold")
    ax_j_adc.set_ylim(-40, 1080)
    ax_j_adc.set_yticks([0, 340, 512, 680, 1023])
    ax_j_adc.grid(True, linestyle=":", alpha=0.45)
    ax_j_adc.legend(loc="upper right", fontsize=7.8, framealpha=0.95)
    ax_j_adc.spines["top"].set_visible(False)
    ax_j_adc.spines["right"].set_visible(False)

    ax_j_srv.set_title(
        "B2. Resulting Servo Trajectory: Unsmoothed Direct Map vs. Deadzone Velocity Ramp",
        fontsize=10.8, fontweight="bold", loc="left", pad=6, color="#0F172A"
    )
    ax_j_srv.plot(t, theta_unfiltered_joy, color="#EF4444", lw=1.1, alpha=0.65, label="Unsmoothed 01_joystick_fixed.ino (Continuous ±12° Twitch & Snap-Back)")
    ax_j_srv.plot(t, theta_nojitter, color="#059669", lw=2.8, label="Robotic_arm_no_jitters.ino (Rock-Solid Hold + Smooth Incremental Ramp)")

    ax_j_srv.annotate(
        "Holds Commanded Pose (135°)\nwhen Joystick Released to Center!",
        xy=(2.7, theta_nojitter[int(2.7 / dt)]), xytext=(2.15, 45),
        fontsize=8.2, fontweight="bold", color="#065F46",
        arrowprops=dict(arrowstyle="->", color="#059669", lw=1.4),
        bbox=dict(boxstyle="round,pad=0.24", facecolor="#ECFDF5", edgecolor="#10B981")
    )
    ax_j_srv.set_xlabel("Time (seconds)  [50 Hz Control Loop, Δt = 20 ms]", fontsize=9.5, fontweight="bold")
    ax_j_srv.set_ylabel("Servo Angle θ (deg)", fontsize=9.2, fontweight="bold")
    ax_j_srv.set_xlim(0, 6.0)
    ax_j_srv.set_ylim(0, 185)
    ax_j_srv.set_yticks([0, 45, 90, 135, 180])
    ax_j_srv.grid(True, linestyle=":", alpha=0.45)
    ax_j_srv.legend(loc="lower left", fontsize=7.8, framealpha=0.95)
    ax_j_srv.spines["top"].set_visible(False)
    ax_j_srv.spines["right"].set_visible(False)

    # --- RIGHT COLUMN: Potentiometer Position + Slew Mode (05_polished_potentiometer.ino) ---
    # Step target profile: 90 deg -> 155 deg at t=0.8s -> 35 deg at t=3.2s
    pot_target_true = np.full(N, 90.0)
    pot_target_true[(t >= 0.8) & (t < 3.2)] = 155.0
    pot_target_true[t >= 3.2] = 35.0

    # Raw noisy potentiometer angle (04_potentiometer_basic.ino) with wiper contact chatter
    pot_raw_deg = np.clip(
        pot_target_true + np.random.normal(0, 3.2, N) + 2.5 * np.sin(2 * np.pi * 6.0 * t),
        15.0, 165.0
    )

    # EMA filtered target (alpha = 0.08 in 05_polished_potentiometer.ino)
    pot_ema_deg = np.zeros(N)
    pot_ema_deg[0] = 90.0
    alpha_pot = 0.08
    for k in range(1, N):
        pot_ema_deg[k] = alpha_pot * pot_raw_deg[k] + (1.0 - alpha_pot) * pot_ema_deg[k - 1]

    # Deadband (|e| < 2 deg) + Slew Rate Limiter (max 2 deg / 20 ms = 100 deg/s)
    pot_slew_deg = np.zeros(N)
    pot_slew_deg[0] = 90.0
    for k in range(1, N):
        err = pot_ema_deg[k] - pot_slew_deg[k - 1]
        if abs(err) < 2.0:
            pot_slew_deg[k] = pot_slew_deg[k - 1]
        else:
            delta = np.clip(err, -2.0, 2.0)
            pot_slew_deg[k] = np.clip(pot_slew_deg[k - 1] + delta, 15.0, 165.0)

    # Angular velocity d(theta)/dt for mechanical stress comparison
    vel_unfiltered = np.abs(np.diff(pot_raw_deg, prepend=pot_raw_deg[0])) / dt
    vel_polished = np.abs(np.diff(pot_slew_deg, prepend=pot_slew_deg[0])) / dt

    ax_p_pos = fig.add_subplot(gs_bot[0, 1])
    ax_p_vel = fig.add_subplot(gs_bot[1, 1], sharex=ax_p_pos)

    ax_p_pos.set_title(
        "C1. Potentiometer Position Mode: Raw Wiper Chatter vs. EMA (α = 0.08) + Slew Limiter",
        fontsize=10.8, fontweight="bold", loc="left", pad=6, color="#0F172A"
    )
    ax_p_pos.plot(t, pot_raw_deg, color="#94A3B8", lw=1.1, alpha=0.75, label="Unsmoothed 04_potentiometer_basic.ino (Instant Step + Wiper Chatter)")
    ax_p_pos.plot(t, pot_ema_deg, color="#3B82F6", linestyle="--", lw=2.0, label="EMA Filtered Target (α = 0.08, fc ≈ 0.66 Hz)")
    ax_p_pos.plot(t, pot_slew_deg, color="#D97706", lw=2.8, label="05_polished_potentiometer.ino (≤ 2°/20ms Slew + ±2° Deadband)")

    ax_p_pos.annotate(
        "Slew-Limited Ramp\nMax 2° / 20 ms (100°/s)\nPrevents Gear Stripping!",
        xy=(3.75, pot_slew_deg[int(3.75 / dt)]), xytext=(4.25, 112),
        fontsize=8.0, fontweight="bold", color="#92400E",
        arrowprops=dict(arrowstyle="->", color="#D97706", lw=1.4),
        bbox=dict(boxstyle="round,pad=0.24", facecolor="#FFFBEB", edgecolor="#F59E0B")
    )
    ax_p_pos.annotate(
        "±2° Deadband Lock\nZero steady-state hunting",
        xy=(2.6, pot_slew_deg[int(2.6 / dt)]), xytext=(1.55, 78),
        fontsize=8.0, fontweight="bold", color="#1E40AF",
        arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.2),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#EFF6FF", edgecolor="#3B82F6")
    )
    ax_p_pos.set_ylabel("Servo Angle θ (deg)", fontsize=9.2, fontweight="bold")
    ax_p_pos.set_ylim(10, 180)
    ax_p_pos.set_yticks([15, 45, 90, 135, 165])
    ax_p_pos.grid(True, linestyle=":", alpha=0.45)
    ax_p_pos.legend(loc="lower left", fontsize=7.6, framealpha=0.95)
    ax_p_pos.spines["top"].set_visible(False)
    ax_p_pos.spines["right"].set_visible(False)

    ax_p_vel.set_title(
        "C2. Instantaneous Slew Rate |dθ/dt|: Unbounded Step Current Spike vs. Clamped 100°/s Ceiling",
        fontsize=10.8, fontweight="bold", loc="left", pad=6, color="#0F172A"
    )
    ax_p_vel.plot(t, np.clip(vel_unfiltered, 0, 480), color="#EF4444", lw=1.1, alpha=0.65, label="Unsmoothed Step & Noise Rate (> 3000°/s Impulse Spikes + Continuous Chatter)")
    ax_p_vel.plot(t, vel_polished, color="#059669", lw=2.5, label="Polished Slew-Limited Rate (Strictly Bounded ≤ 100°/s, 0°/s at Rest)")
    ax_p_vel.fill_between(t, 0, vel_polished, color="#6EE7B7", alpha=0.35)
    ax_p_vel.axhline(100.0, color="#047857", linestyle="--", lw=1.4, label="Hardware Slew Ceiling: MAX_STEP_DEG = 2° / 20 ms = 100°/s")

    ax_p_vel.annotate(
        "0°/s at Rest inside ±2° Deadband\n(Eliminates Servo Hum & Thermal Stall)",
        xy=(5.2, 2.0), xytext=(3.55, 240),
        fontsize=8.0, fontweight="bold", color="#065F46",
        arrowprops=dict(arrowstyle="->", color="#059669", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.24", facecolor="#ECFDF5", edgecolor="#10B981")
    )
    ax_p_vel.set_xlabel("Time (seconds)  [50 Hz Control Loop, Δt = 20 ms]", fontsize=9.5, fontweight="bold")
    ax_p_vel.set_ylabel("Angular Rate |dθ/dt| (°/s)", fontsize=9.2, fontweight="bold")
    ax_p_vel.set_xlim(0, 6.0)
    ax_p_vel.set_ylim(-15, 420)
    ax_p_vel.set_yticks([0, 100, 200, 300, 400])
    ax_p_vel.grid(True, linestyle=":", alpha=0.45)
    ax_p_vel.legend(loc="upper right", fontsize=7.6, framealpha=0.95)
    ax_p_vel.spines["top"].set_visible(False)
    ax_p_vel.spines["right"].set_visible(False)

    out_path_1 = os.path.join(OUT_DIR_1, "robotic_arm_jitter_suppression_pipeline.png")
    out_path_2 = os.path.join(OUT_DIR_2, "robotic_arm_jitter_suppression_pipeline.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


# =============================================================================
# 3. AUTONOMOUS PICK-AND-PLACE FSM MULTI-SERVO TIMELINE
# =============================================================================
def generate_fsm_pick_and_place_timeline():
    fig = plt.figure(figsize=(16, 11.8), dpi=180)
    gs = GridSpec(
        3, 1, height_ratios=[0.52, 1.35, 0.95], hspace=0.22,
        left=0.055, right=0.965, top=0.905, bottom=0.055
    )

    fig.suptitle(
        "Autonomous Ultrasonic Pick-and-Place FSM — Multi-Servo Joint Progression & Sensor Gating Timeline",
        fontsize=15.5, fontweight="bold", color="#0F172A", y=0.965
    )
    fig.text(
        0.5, 0.932,
        "Scope: robotic_arm_fsm_complete_v2.ino  |  v3_pick_and_place.ino  |  Working_robotic_arm.ino  |  v4_ik_pick_and_place.ino",
        ha="center", va="center", fontsize=10.2, color="#475569", style="italic"
    )

    # Define FSM state intervals across a complete 16.5-second autonomous retrieval cycle
    fsm_states = [
        (0.0, 2.6, "1. ST_SCAN\n(Sweep 0°→60°)", "#DBEAFE", "#1D4ED8"),
        (2.6, 3.8, "2. ST_DETECTED\n(Dwell ≥ 800 ms)", "#FEF3C7", "#D97706"),
        (3.8, 5.2, "3. APPROACH +\nOPEN_GRIP", "#E0E7FF", "#4338CA"),
        (5.2, 7.0, "4. LOWER_WRIST\n(Reach Ball z=0)", "#FCE7F3", "#BE185D"),
        (7.0, 8.2, "5. CLOSE_GRIP\n(jointHold Lock)", "#FEE2E2", "#DC2626"),
        (8.2, 10.0, "6. STATE_LIFT\n(Elevate Clear)", "#D1FAE5", "#059669"),
        (10.0, 12.8, "7. TRANSFER\n(Base→180° Cup)", "#CCFBF1", "#0F766E"),
        (12.8, 14.0, "8. STATE_DROP\n(Release Ball)", "#FFEDD5", "#C2410C"),
        (14.0, 16.5, "9. STATE_RESET\n(Return Home)", "#F1F5F9", "#334155"),
    ]

    # -------------------------------------------------------------------------
    # TOP PANEL: FSM State Ribbon & Fault / Safety Recovery Branches
    # -------------------------------------------------------------------------
    ax_fsm = fig.add_subplot(gs[0])
    ax_fsm.set_title(
        "A. Non-Blocking Finite State Machine Progression & Safety Recovery Gating (ST_HALT / Timeout Guards)",
        fontsize=11.5, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )
    ax_fsm.set_xlim(0, 16.5)
    ax_fsm.set_ylim(0, 10)
    ax_fsm.axis("off")

    for t0, t1, st_lbl, bg_c, edge_c in fsm_states:
        box = patches.FancyBboxPatch(
            (t0 + 0.04, 4.2), (t1 - t0) - 0.08, 5.2,
            boxstyle="round,pad=0.05,rounding_size=0.2",
            facecolor=bg_c, edgecolor=edge_c, lw=1.6
        )
        ax_fsm.add_patch(box)
        ax_fsm.text(
            (t0 + t1) / 2.0, 6.8, st_lbl,
            ha="center", va="center", fontsize=8.1, fontweight="bold", color=edge_c
        )

    # Sub-banner showing Safety / Fault branches below the state ribbon
    halt_box = patches.FancyBboxPatch(
        (0.2, 0.3), 7.6, 3.1, boxstyle="round,pad=0.05,rounding_size=0.2",
        facecolor="#FEF2F2", edgecolor="#EF4444", lw=1.3
    )
    ax_fsm.add_patch(halt_box)
    ax_fsm.text(
        4.0, 1.85,
        "★ Transient Hand Rejection Branch (ST_HALT / STOP_HAND): If object disappears < 800 ms during ST_DETECTED (or d < 8 cm),\n"
        "abort grab → Open Hand (0°) + Raise Wrist (150°) → Pause HALT_PAUSE_MS = 2000 ms → Resume ST_SCAN",
        ha="center", va="center", fontsize=7.9, fontweight="bold", color="#991B1B"
    )

    watchdog_box = patches.FancyBboxPatch(
        (8.2, 0.3), 8.1, 3.1, boxstyle="round,pad=0.05,rounding_size=0.2",
        facecolor="#F8FAFC", edgecolor="#64748B", lw=1.3
    )
    ax_fsm.add_patch(watchdog_box)
    ax_fsm.text(
        12.25, 1.85,
        "★ Watchdog & IK Fallback Guards: State Timeout (> 12 s) or Carry Timeout (> 5..20 s) forces STATE_RESET.\n"
        "In v4_ik_pick_and_place.ino: If solveIK() returns valid=false (outside D ∈ [22, 171] mm), auto-fallback to v3 fixed angles!",
        ha="center", va="center", fontsize=7.9, fontweight="bold", color="#334155"
    )

    # -------------------------------------------------------------------------
    # MIDDLE PANEL: Multi-Servo Joint Angle Trajectories θ(t)
    # -------------------------------------------------------------------------
    ax_jnt = fig.add_subplot(gs[1])
    ax_jnt.set_title(
        "B. Synchronized 4-Axis Servo Joint Angle Profiles θ(t) (robotic_arm_fsm_complete_v2 / v3 vs. v4 Analytical IK)",
        fontsize=11.5, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )

    t_sim = np.linspace(0, 16.5, 1650)

    def build_piecewise(knots_t, knots_y, t_arr):
        return np.interp(t_arr, knots_t, knots_y)

    # Joint 1: Base / Elbow (Pin D5) — sweeps 0->60 in SCAN, holds 60 through LIFT, sweeps 60->180 in TRANSFER, returns 180->0 in RESET
    t_elbow = [0.0, 2.6, 3.8, 5.2, 7.0, 8.2, 10.0, 11.8, 12.8, 14.0, 16.0, 16.5]
    y_elbow = [0.0, 60.0, 60.0, 60.0, 60.0, 60.0, 60.0, 180.0, 180.0, 180.0, 0.0, 0.0]

    # Joint 2: Shoulder / Forearm (Pin D11) — 45 deg in scan/dwell/approach, extends to 105 deg in LOWER_WRIST, retracts to 45 deg in LIFT
    t_forearm_v2 = [0.0, 5.2, 6.6, 7.0, 8.2, 9.5, 10.0, 12.8, 14.0, 16.5]
    y_forearm_v2 = [45.0, 45.0, 105.0, 105.0, 105.0, 45.0, 45.0, 45.0, 45.0, 45.0]

    # Joint 3: Elbow / Wrist (Pin D3) — 150 deg (up) in scan/dwell/approach, lowers to 60 deg in LOWER_WRIST, lifts to 150 deg in LIFT, tilts to 90 deg in TRANSFER
    t_wrist_v2 = [0.0, 5.2, 6.6, 7.0, 8.2, 9.5, 10.0, 11.5, 12.3, 12.8, 14.0, 15.2, 16.5]
    y_wrist_v2 = [150.0, 150.0, 60.0, 60.0, 60.0, 150.0, 150.0, 150.0, 90.0, 90.0, 90.0, 150.0, 150.0]

    # Joint 4: Gripper / Hand (Pin D7) — 0 deg (open) until CLOSE_GRIP (7.0s), ramps to 90 deg (closed) and holds until DROP (12.8s), opens to 0 deg
    t_hand = [0.0, 7.0, 7.7, 8.2, 12.8, 13.4, 16.5]
    y_hand = [0.0, 0.0, 90.0, 90.0, 90.0, 0.0, 0.0]

    # v4 IK Forearm & Wrist overlay trajectories (from Table 5.2 in DIAGRAMS.md: Scan 105, Approach 107/169, Pickup 126/159, Lift 69/169, Drop 29/172, Home 29/173)
    t_forearm_ik = [0.0, 3.8, 4.7, 5.2, 6.6, 7.0, 8.2, 9.5, 10.0, 11.8, 14.0, 15.5, 16.5]
    y_forearm_ik = [105.0, 105.0, 107.0, 107.0, 126.0, 126.0, 126.0, 69.0, 69.0, 29.0, 29.0, 29.0, 29.0]

    for t0, t1, _, bg_c, _ in fsm_states:
        ax_jnt.axvspan(t0, t1, color=bg_c, alpha=0.28, zorder=1)
        ax_jnt.axvline(t1, color="#94A3B8", linestyle="--", lw=0.9, zorder=2)

    ax_jnt.plot(t_sim, build_piecewise(t_elbow, y_elbow, t_sim), color="#2563EB", lw=2.8, label="Base / Elbow (Pin D5) — Scan 0°→60° → Transfer 180° → Home 0°")
    ax_jnt.plot(t_sim, build_piecewise(t_forearm_v2, y_forearm_v2, t_sim), color="#059669", lw=2.6, label="Shoulder / Forearm (Pin D11, v2/v3) — Retracted 45° ↔ Reach 105°")
    ax_jnt.plot(t_sim, build_piecewise(t_wrist_v2, y_wrist_v2, t_sim), color="#D97706", lw=2.6, label="Elbow / Wrist (Pin D3, v2) — Up 150° → Down 60° → Drop Tilt 90°")
    ax_jnt.plot(t_sim, build_piecewise(t_hand, y_hand, t_sim), color="#DC2626", lw=3.0, label="Gripper / Hand (Pin D7) — Open 0° ↔ Closed 90° (110° in v4 IK)")
    ax_jnt.plot(t_sim, build_piecewise(t_forearm_ik, y_forearm_ik, t_sim), color="#7C3AED", linestyle="--", lw=2.0, label="v4 Analytical IK Forearm Profile (105° → 107° → 126° → 69° → 29°)")

    # Key annotations on joint plot
    ax_jnt.annotate(
        "Target Locked at θ_det = 60°\n(Scan Halts on 3 Consecutive Hits)",
        xy=(2.6, 60), xytext=(0.45, 118),
        fontsize=8.0, fontweight="bold", color="#1E40AF",
        arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#EFF6FF", edgecolor="#3B82F6")
    )
    ax_jnt.annotate(
        "Reach to Ball (z = 0 mm)\nForearm → 105° (v4 IK: 126°)\nWrist → 60° (v3: 170°)",
        xy=(6.6, 105), xytext=(4.35, 132),
        fontsize=8.0, fontweight="bold", color="#065F46",
        arrowprops=dict(arrowstyle="->", color="#059669", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#ECFDF5", edgecolor="#10B981")
    )
    ax_jnt.annotate(
        "Gripper Clamps Ball (90°)\njointHold(jHand) Engaged!\n(Continuous PWM Torque)",
        xy=(7.7, 90), xytext=(7.25, 18),
        fontsize=8.0, fontweight="bold", color="#991B1B",
        arrowprops=dict(arrowstyle="->", color="#DC2626", lw=1.4),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FEF2F2", edgecolor="#EF4444")
    )
    ax_jnt.annotate(
        "Arrived at Drop Zone (180°)\nWrist Tilts (90°), Hand Opens (0°)",
        xy=(12.8, 90), xytext=(10.25, 122),
        fontsize=8.0, fontweight="bold", color="#92400E",
        arrowprops=dict(arrowstyle="->", color="#D97706", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFBEB", edgecolor="#F59E0B")
    )

    ax_jnt.set_xlim(0, 16.5)
    ax_jnt.set_ylim(-10, 195)
    ax_jnt.set_yticks([0, 45, 60, 90, 105, 150, 180])
    ax_jnt.set_ylabel("Servo Joint Angle θ (degrees)", fontsize=9.5, fontweight="bold")
    ax_jnt.grid(True, linestyle=":", alpha=0.45)
    ax_jnt.legend(loc="upper right", fontsize=7.8, ncol=2, framealpha=0.95)
    ax_jnt.spines["top"].set_visible(False)
    ax_jnt.spines["right"].set_visible(False)

    # -------------------------------------------------------------------------
    # BOTTOM PANEL: HC-SR04 Ultrasonic Distance Filtering & Torque-Hold Gate
    # -------------------------------------------------------------------------
    ax_sns = fig.add_subplot(gs[2], sharex=ax_jnt)
    ax_sns.set_title(
        "C. HC-SR04 Ultrasonic Distance Discrimination (Median-of-3 + EWMA α = 0.35) & Servo Auto-Detach / Torque-Hold Gate",
        fontsize=11.5, fontweight="bold", loc="left", pad=8, color="#0F172A"
    )

    for t0, t1, _, bg_c, _ in fsm_states:
        ax_sns.axvspan(t0, t1, color=bg_c, alpha=0.22, zorder=1)
        ax_sns.axvline(t1, color="#94A3B8", linestyle="--", lw=0.9, zorder=2)

    # Detection window [2.0 cm, 15.0 cm]
    ax_sns.axhspan(2.0, 15.0, color="#D1FAE5", alpha=0.55, zorder=1, label="Valid Object Detection Zone d ∈ [2.0 cm, 15.0 cm]")
    ax_sns.axhline(15.0, color="#059669", linestyle="--", lw=1.2)
    ax_sns.axhline(2.0, color="#059669", linestyle="--", lw=1.2)

    # Simulated ultrasonic distance: background 34 cm -> drops to 8.5 cm at t=2.4s (ball at 60 deg) -> sensor lifted away after t=5.2s
    d_ewma = np.full_like(t_sim, 34.0)
    mask_ball = (t_sim >= 2.3) & (t_sim <= 7.2)
    d_ewma[mask_ball] = 8.5 + 25.5 * np.exp(-(t_sim[mask_ball] - 2.3) / 0.18)
    mask_after = t_sim > 7.2
    d_ewma[mask_after] = 34.0 - 25.5 * np.exp(-(t_sim[mask_after] - 7.2) / 0.35)

    # Raw acoustic pings with single-ping multipath glitch at t=1.2s (rejected by Median-of-3!)
    d_raw = d_ewma + np.random.normal(0, 0.45, len(t_sim))
    d_raw[(t_sim >= 1.18) & (t_sim <= 1.24)] = 6.2  # Multipath spike during scan

    # Transient hand wave trace (< 800 ms) for comparison
    t_hand_wave = np.linspace(2.3, 3.6, 130)
    d_hand_wave = np.where(t_hand_wave < 2.85, 7.0, 34.0)

    ax_sns.plot(t_sim, d_raw, color="#94A3B8", lw=1.0, alpha=0.8, label="Raw HC-SR04 Ping (25 ms interval, Single-Ping Glitch @ t = 1.2 s)")
    ax_sns.plot(t_sim, d_ewma, color="#047857", lw=2.6, label="Median-of-3 + EWMA Filtered Distance d_filt(t) (α = 0.35)")
    ax_sns.plot(t_hand_wave, d_hand_wave, color="#EF4444", linestyle=":", lw=2.2, label="Transient Hand Wave (< 800 ms) → Triggers ST_HALT")

    # Torque-Hold indicator strip at top of bottom panel (y = 38..43 cm equivalent scale)
    hold_active = (t_sim >= 7.0) & (t_sim <= 12.8)
    ax_sns.fill_between(
        t_sim, 37.5, np.where(hold_active, 43.5, 37.5),
        color="#DC2626", alpha=0.82, label="Gripper Torque Lock: holdAttached = true (Active PWM 7.0 s → 12.8 s)"
    )
    ax_sns.fill_between(
        t_sim, 37.5, np.where(~hold_active, 41.0, 37.5),
        color="#CBD5E1", alpha=0.75, label="Auto-Detach Power Save: Servo.detach() after 500 ms idle"
    )
    ax_sns.text(10.0, 40.5, "jointHold(jHand) ON — Continuous PWM Prevents Ball Slippage", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#FFFFFF")

    ax_sns.annotate(
        "Single-Ping Glitch\nRejected by Median-of-3!",
        xy=(1.21, 6.2), xytext=(0.15, 22.0),
        fontsize=7.9, fontweight="bold", color="#334155",
        arrowprops=dict(arrowstyle="->", color="#475569", lw=1.2),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#F1F5F9", edgecolor="#64748B")
    )
    ax_sns.annotate(
        "Ball Confirmed: d = 8.5 cm\n3 Hits & Dwell ≥ 800 ms\n→ Transition to APPROACH",
        xy=(3.4, 8.5), xytext=(3.95, 21.5),
        fontsize=8.0, fontweight="bold", color="#065F46",
        arrowprops=dict(arrowstyle="->", color="#059669", lw=1.3),
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#ECFDF5", edgecolor="#10B981")
    )

    ax_sns.set_xlim(0, 16.5)
    ax_sns.set_ylim(0, 46)
    ax_sns.set_yticks([2, 8.5, 15, 34, 40.5])
    ax_sns.set_yticklabels(["2.0 cm\n(Min)", "8.5 cm\n(Ball)", "15.0 cm\n(Max)", "34.0 cm\n(Clear)", "PWM Hold\nGate"], fontsize=8.2, fontweight="bold")
    ax_sns.set_xlabel("Autonomous Cycle Elapsed Time (seconds)  [Non-Blocking Loop: STEP_INTERVAL = 20 ms, PING_INTERVAL = 25 ms]", fontsize=9.8, fontweight="bold")
    ax_sns.set_ylabel("HC-SR04 Distance (cm)", fontsize=9.5, fontweight="bold")
    ax_sns.grid(True, linestyle=":", alpha=0.45)
    ax_sns.legend(loc="lower right", fontsize=7.6, ncol=2, framealpha=0.95)
    ax_sns.spines["top"].set_visible(False)
    ax_sns.spines["right"].set_visible(False)

    out_path_1 = os.path.join(OUT_DIR_1, "robotic_arm_fsm_pick_and_place_timeline.png")
    out_path_2 = os.path.join(OUT_DIR_2, "robotic_arm_fsm_pick_and_place_timeline.png")
    fig.savefig(out_path_1, dpi=180)
    shutil.copy2(out_path_1, out_path_2)
    plt.close(fig)
    print(f"Saved: {out_path_1}")
    print(f"Copied: {out_path_2}")


if __name__ == "__main__":
    generate_ik_geometry_workspace()
    generate_jitter_suppression_pipeline()
    generate_fsm_pick_and_place_timeline()

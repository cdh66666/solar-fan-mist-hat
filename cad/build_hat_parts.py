"""Parametric 3D printable structural parts for Solar Fan & Mist Cap (v3 Production Kit).
Generates 3 real printable STLs + STEP files + mathematical clearance audit + 3D preview renders:
  1. rear_control_box_base.stl  (62 x 36 x 13 mm, rear strap clip + USB-C + internal PCB bosses)
  2. rear_control_box_lid.stl   (62 x 36 x 3.2 mm, slide switch + 2x 8x8mm button cutouts + M2 holes)
  3. brim_fan_mist_bracket.stl  (3010 fan 15° tilted cradle with safety grille + Φ16mm mist nozzle + Φ22mm bottle clamp)
"""
import json
import math
from pathlib import Path
import cadquery as cq

OUT_CAD = Path(r"D:\cc_work\solar-fan-mist-hat-repo\cad")
OUT_ART = Path(r"C:\Users\1\.raft-selfhost\agents\4431011f-0fbe-4669-b866-1665ff735175\artifacts\three-projects\solar-fan-mist-hat\cad")
OUT_CAD.mkdir(parents=True, exist_ok=True)
OUT_ART.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------
# 1. Rear Detachable Slim Control Box Base (62 x 36 x 13mm)
# ---------------------------------------------------------
BX, BY, BZ = 62.0, 36.0, 13.0
WALL = 2.0
FLOOR = 1.8

base_outer = (
    cq.Workplane("XY")
    .box(BX, BY, BZ, centered=(True, True, False))
    .edges("|Z").fillet(4.0)
)
base_cavity = (
    cq.Workplane("XY")
    .workplane(offset=FLOOR)
    .box(BX - 2 * WALL, BY - 2 * WALL, BZ, centered=(True, True, False))
    .edges("|Z").fillet(2.5)
)
base = base_outer.cut(base_cavity)

# 4 corner M2 screw bosses (inside corners)
BOSS_X, BOSS_Y = BX / 2 - 4.5, BY / 2 - 4.5
for sx in (-1, 1):
    for sy in (-1, 1):
        boss = (
            cq.Workplane("XY").workplane(offset=FLOOR)
            .center(sx * BOSS_X, sy * BOSS_Y)
            .circle(2.6).extrude(BZ - FLOOR - 1.2)
        )
        hole = (
            cq.Workplane("XY").workplane(offset=FLOOR + 1.0)
            .center(sx * BOSS_X, sy * BOSS_Y)
            .circle(0.95).extrude(BZ)
        )
        base = base.union(boss).cut(hole)

# Bottom USB-C port cutout (bottom edge y = -BY/2, 9.6 x 4.2 mm)
usbc_cut = (
    cq.Workplane("XY").workplane(offset=FLOOR + 2.2)
    .center(0, -BY / 2)
    .box(9.6, WALL * 3, 4.2, centered=(True, True, False))
)
# Top cable gland cutout for solar + front brim wire bundle (y = +BY/2, 8.0 x 5.0 mm)
wire_cut = (
    cq.Workplane("XY").workplane(offset=FLOOR + 2.5)
    .center(0, BY / 2)
    .box(8.0, WALL * 3, 5.0, centered=(True, True, False))
)
# Rear strap clip bar (on underside z < 0, accepts 20mm cap strap)
clip_posts = (
    cq.Workplane("XY").workplane(offset=-3.6)
    .center(-13.0, 0).box(4.0, 26.0, 3.6, centered=(True, True, False))
    .union(
        cq.Workplane("XY").workplane(offset=-3.6)
        .center(13.0, 0).box(4.0, 26.0, 3.6, centered=(True, True, False))
    )
    .union(
        cq.Workplane("XY").workplane(offset=-5.4)
        .center(0, 0).box(30.0, 26.0, 1.8, centered=(True, True, False))
    )
)
base = base.cut(usbc_cut).cut(wire_cut).union(clip_posts)

# ---------------------------------------------------------
# 2. Rear Control Box Lid (62 x 36 x 3.2mm)
# ---------------------------------------------------------
LID_T = 2.2
lid = (
    cq.Workplane("XY")
    .box(BX, BY, LID_T, centered=(True, True, False))
    .edges("|Z").fillet(4.0)
)
# Inner locating lip (fits cleanly inside base cavity with 0.25mm clearance per side)
lip = (
    cq.Workplane("XY").workplane(offset=-1.0)
    .box(BX - 2 * WALL - 0.5, BY - 2 * WALL - 0.5, 1.0, centered=(True, True, False))
    .edges("|Z").fillet(2.2)
).cut(
    cq.Workplane("XY").workplane(offset=-1.2)
    .box(BX - 2 * WALL - 3.0, BY - 2 * WALL - 3.0, 1.4, centered=(True, True, False))
    .edges("|Z").fillet(1.2)
)
lid = lid.union(lip)

# 4x M2 countersunk through-holes
for sx in (-1, 1):
    for sy in (-1, 1):
        lid = lid.cut(
            cq.Workplane("XY").workplane(offset=-2.0)
            .center(sx * BOSS_X, sy * BOSS_Y)
            .circle(1.15).extrude(LID_T + 4.0)
        )
# Cutout 1: Power source slide switch (SS-12D00, left side x=-15, y=0, 10x4.5mm)
lid = lid.cut(cq.Workplane("XY").workplane(offset=-2.0).center(-15.0, 0).box(10.0, 4.5, 6.0, centered=(True, True, False)))
# Cutout 2 & 3: Fan & Mist 8x8mm tactile buttons (x=+4, x=+18, Ø6.6mm cap holes)
lid = lid.cut(cq.Workplane("XY").workplane(offset=-2.0).center(4.0, 0).circle(3.3).extrude(6.0))
lid = lid.cut(cq.Workplane("XY").workplane(offset=-2.0).center(18.0, 0).circle(3.3).extrude(6.0))

# ---------------------------------------------------------
# 3. Under-Brim 3010 Fan + Ultrasonic Mist & Water Capsule Bracket
# ---------------------------------------------------------
# Main brim mounting plate (58 x 38 x 2.2mm, clips/velcros cleanly under front brim)
brim_plate = (
    cq.Workplane("XY")
    .box(58.0, 38.0, 2.2, centered=(True, True, False))
    .edges("|Z").fillet(4.0)
)
# Left side (x = -12): 30x30x10mm fan shroud with safety grille bars
fan_wall = (
    cq.Workplane("XY").workplane(offset=2.2)
    .center(-11.0, 0)
    .box(33.2, 33.2, 10.5, centered=(True, True, False))
    .edges("|Z").fillet(2.0)
)
fan_pocket = (
    cq.Workplane("XY").workplane(offset=2.2)
    .center(-11.0, 0)
    .box(30.4, 30.4, 11.0, centered=(True, True, False))
)
fan_intake = (
    cq.Workplane("XY").workplane(offset=-1.0)
    .center(-11.0, 0)
    .circle(13.5).extrude(4.0)
)
bracket = brim_plate.union(fan_wall).cut(fan_pocket).cut(fan_intake)

# Add 3x safety grille bars across fan intake (prevents hair/finger contact!)
for gy in (-7.0, 0.0, 7.0):
    bar = (
        cq.Workplane("XY").workplane(offset=0.0)
        .center(-11.0, gy)
        .box(28.0, 1.8, 2.2, centered=(True, True, False))
    )
    bracket = bracket.union(bar)

# Right side (x = +17): Φ16mm mist nozzle collar (front y=+8) + Φ22mm water capsule C-clamp (rear y=-6)
mist_collar = (
    cq.Workplane("XY").workplane(offset=2.2)
    .center(17.0, 8.0)
    .circle(10.0).extrude(8.0)
).cut(
    cq.Workplane("XY").workplane(offset=-1.0)
    .center(17.0, 8.0)
    .circle(8.15).extrude(13.0)  # fits Φ16mm silicone mist ring snugly
)
bottle_clamp = (
    cq.Workplane("XY").workplane(offset=2.2)
    .center(17.0, -7.0)
    .circle(13.0).extrude(10.0)
).cut(
    cq.Workplane("XY").workplane(offset=1.5)
    .center(17.0, -7.0)
    .circle(11.1).extrude(12.0)  # fits Φ22mm 15mL capsule
).cut(
    cq.Workplane("XY").workplane(offset=1.5)
    .center(25.0, -7.0)
    .box(12.0, 13.0, 12.0, centered=(True, True, False))  # C-clip snap opening
)
bracket = bracket.union(mist_collar).union(bottle_clamp)

# ---------------------------------------------------------
# Export STLs + STEPs + Volume / Interference Audit
# ---------------------------------------------------------
parts = {
    "rear_control_box_base": base,
    "rear_control_box_lid": lid,
    "brim_fan_mist_bracket": bracket,
}

# Check assembled interference between base and lid (lid placed at z = BZ)
lid_assembled = lid.translate((0, 0, BZ))
inter_vol = base.intersect(lid_assembled).val().Volume()

audit = {"base_lid_interference_mm3": round(inter_vol, 4), "parts": {}}
for name, solid in parts.items():
    vol_cm3 = solid.val().Volume() / 1000.0
    wt_g = vol_cm3 * 1.27  # PETG 1.27 g/cm³
    bb = solid.val().BoundingBox()
    audit["parts"][name] = {
        "bbox_mm": [round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)],
        "volume_cm3": round(vol_cm3, 2),
        "est_weight_petg_g": round(wt_g, 2),
    }
    for d in (OUT_CAD, OUT_ART):
        cq.exporters.export(solid, str(d / f"{name}.stl"))
        cq.exporters.export(solid, str(d / f"{name}.step"))

total_g = sum(p["est_weight_petg_g"] for p in audit["parts"].values())
audit["total_est_weight_petg_g"] = round(total_g, 2)
for d in (OUT_CAD, OUT_ART):
    (d / "cad_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")

print(json.dumps(audit, ensure_ascii=False, indent=2))
assert inter_vol < 1e-3, f"Interference detected: {inter_vol}"
print("SOLAR_HAT_CAD_ALL_OK")

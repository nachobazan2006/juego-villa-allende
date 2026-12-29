from shapely.geometry import box

import cells


def tri_area(t):
    total = 0.0
    for k in range(0, len(t), 6):
        x1, z1, x2, z2, x3, z3 = t[k:k + 6]
        total += abs((x2 - x1) * (z3 - z1) - (x3 - x1) * (z2 - z1)) / 2
    return total


def test_grid_covers_zone():
    g = cells.cell_grid(500, 250)
    assert len(g) == 4
    assert abs(sum(c[2].area for c in g) - 500 * 500) < 1e-6


def test_triangulation_preserves_area_with_hole():
    p = box(-50, -50, 50, 50).difference(box(-10, -10, 10, 10))
    t = cells.triangulate(p, 0, 0)
    assert abs(tri_area(t) - p.area) < 1.0


def test_building_assigned_to_exactly_one_cell_and_ground_complete():
    blds = [{"id": "x", "kind": "house", "h": 5, "invented": False, "poly": box(240, 240, 260, 260)}]
    layers = {"road": box(-250, -5, 250, 5)}
    n = 0
    for i, j, cb in cells.cell_grid(500, 250):
        c = cells.build_cell(i, j, cb, layers, blds, [], zone_half=250)
        n += len(c["buildings"])
        area = sum(tri_area(v) for v in c["ground"].values())
        assert abs(area - 250 * 250) < 5.0  # el suelo de cada celda la cubre completa
    assert n == 1

import math

from shapely.geometry import LineString

import traffic
from osm import Feature


def street(oid, coords, ids, hw="residential", **tags):
    return Feature(oid, {"highway": hw, **tags}, LineString(coords), ids)


def ring(**tags):
    """Manzana cuadrada de 100 m, recorrida en sentido horario visto en el mapa (x este, z sur)."""
    c = [(0, 0), (100, 0), (100, 100), (0, 100)]
    out = [street(f"way/{k}", [c[k], c[(k + 1) % 4]], [k, (k + 1) % 4], **tags) for k in range(4)]
    return out + [street(f"way/9{k}", [c[k], (c[k][0] * 1.6 - 30, c[k][1] * 1.6 - 30)], [k, 10 + k], oneway="no") for k in range(4)]


def pts(lane):
    p = lane["p"]
    return list(zip(p[::2], p[1::2]))


def test_two_way_keeps_right_and_never_dead_ends():
    t = traffic.build(ring(), [], 500)
    assert all(l["to"] for l in t["lanes"])
    east = [l for l in t["lanes"] if all(abs(z) < 3 for _, z in pts(l)) and pts(l)[-1][0] - pts(l)[0][0] > 50]
    assert east and all(abs(z - 1.75) < 0.05 for _, z in pts(east[0]))   # yendo al este, la derecha es el sur


def test_oneway_is_respected():
    t = traffic.build(ring(oneway="yes"), [], 500)
    top = [l for l in t["lanes"] if all(abs(z) < 3 and -1 < x < 101 for x, z in pts(l)) and math.dist(pts(l)[0], pts(l)[-1]) > 50]
    assert top and all(pts(l)[-1][0] > pts(l)[0][0] for l in top)


def test_lane_moves_away_from_parked_car():
    car = {"pos": [50, 2.35], "yaw": 0.0}
    t = traffic.build(ring(), [car], 500)
    lane = next(l for l in t["lanes"] if all(abs(z) < 3 for _, z in pts(l)) and pts(l)[-1][0] - pts(l)[0][0] > 50)
    near = [z for x, z in pts(lane) if abs(x - 50) < 3]
    assert near and max(near) < 0.35 and 1 in lane["n"]
    assert abs(pts(lane)[0][1] - 1.75) < 0.05

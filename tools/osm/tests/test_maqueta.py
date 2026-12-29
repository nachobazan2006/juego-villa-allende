import json
import struct

import numpy as np
from shapely.geometry import box

import maqueta


def _glb(path, meshes):
    """GLB mínimo: meshes = [(nombre, triángulos (T,3,3), color lineal (3))], sin índices."""
    binc, views, accs, gm, nodes = b"", [], [], [], []
    for name, tris, col in meshes:
        p = np.asarray(tris, dtype=np.float32).reshape(-1, 3)
        c = np.tile(np.asarray(col, dtype=np.float32), (len(p), 1))
        ids = []
        for arr in (p, c):
            views.append({"buffer": 0, "byteOffset": len(binc), "byteLength": arr.nbytes})
            accs.append({"bufferView": len(views) - 1, "componentType": 5126, "count": len(arr), "type": "VEC3",
                         "min": arr.min(0).tolist(), "max": arr.max(0).tolist()})
            ids.append(len(accs) - 1)
            binc += arr.tobytes()
        gm.append({"primitives": [{"attributes": {"POSITION": ids[0], "COLOR_0": ids[1]}}]})
        nodes.append({"name": name, "mesh": len(gm) - 1})
    js = {"asset": {"version": "2.0"}, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": gm,
          "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(binc)}]}
    jb = json.dumps(js).encode()
    jb += b" " * (-len(jb) % 4)
    binc += b"\0" * (-len(binc) % 4)
    path.write_bytes(b"glTF" + struct.pack("<II", 2, 12 + 8 + len(jb) + 8 + len(binc)) + struct.pack("<II", len(jb), 0x4E4F534A)
                     + jb + struct.pack("<II", len(binc), 0x004E4942) + binc)


def _cube(x0, z0, x1, z1, h):
    v = [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1), (x0, h, z0), (x1, h, z0), (x1, h, z1), (x0, h, z1)]
    f = [(4, 7, 6), (4, 6, 5), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return [[v[a], v[b], v[c]] for a, b, c in f]


def test_flat_goes_to_ground_clipped_and_solid_gets_boxes(tmp_path):
    floor = [[(-30, 0.05, -10), (30, 0.05, 10), (30, 0.05, -10)], [(-30, 0.05, -10), (-30, 0.05, 10), (30, 0.05, 10)]]
    _glb(tmp_path / "m.glb", [("piso", floor, (0.4, 0.3, 0.2)), ("caja", _cube(0, 0, 4, 2, 1.0), (0.38, 0.09, 0.04)),
                              ("omitida", _cube(5, 5, 6, 6, 1.0), (0.5, 0.5, 0.5))])
    spec = {"_dir": str(tmp_path), "glb": "m.glb", "origen": [0.0, 0.0], "omitir": ["omitida"], "capas": {"#664c33": "dirt"}}
    zone = {"center_lat": 0.0, "center_lon": 0.0}
    park = box(-20, -20, 20, 20)
    r = maqueta.resolve(spec, zone, park, box(-20, -20, -15, 20))     # una vereda en x < -15
    geom, y, lay, col = r["flat"][0]
    assert lay == "dirt" and 0.04 < y < 0.1
    assert abs(geom.area - 35 * 20) < 1.0                              # recortado al predio y sin la vereda
    assert len(r["tris"]) == 10                                        # la caja, sin la malla omitida
    assert r["tris"][0][3] == "brick"                                  # rojizo -> ladrillo por tono
    assert len(r["boxes"]) == 1 and abs(r["boxes"][0][4] - 1.0) < 1e-6

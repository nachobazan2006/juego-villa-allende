import math

from zone import M_PER_DEG, Projector


def test_center_is_origin():
    p = Projector(-31.2889, -64.2934)
    assert p.to_xz(-31.2889, -64.2934) == (0.0, 0.0)


def test_north_is_negative_z_and_east_positive_x():
    p = Projector(-31.2889, -64.2934)
    x, z = p.to_xz(-31.2889 + 0.001, -64.2934 + 0.001)
    assert z < 0 and x > 0


def test_roundtrip_and_scale():
    p = Projector(-31.2889, -64.2934)
    lat, lon = p.to_latlon(250.0, -250.0)
    x, z = p.to_xz(lat, lon)
    assert abs(x - 250.0) < 1e-6 and abs(z + 250.0) < 1e-6
    # 1/1000 grado de latitud ~ 111,2 m
    assert abs(M_PER_DEG / 1000 - 111.19) < 0.05
    # error de la proyección local a 250 m frente a haversine < 1 cm
    lat2, lon2 = p.to_latlon(250.0, 0.0)
    r = 6_371_008.8
    dlon = math.radians(lon2 + 64.2934)
    a = math.cos(math.radians(lat2)) ** 2 * math.sin(dlon / 2) ** 2
    d = 2 * r * math.asin(math.sqrt(a))
    assert abs(d - 250.0) < 0.01

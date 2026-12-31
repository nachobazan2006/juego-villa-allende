"""Vereda SW (numeración par) de Av. Goycoechea Sur: desde Quark Baterías (~1280) hasta frente a Barceló (~2155).

Nota de orientación: mirando desde la avenida hacia la vereda SW, x=0 (izquierda) es el extremo SE (s1) y x=w (derecha) es el extremo NO (s0),
exactamente igual que en obras_centro_sur.py.
"""
from __future__ import annotations

import math

from obras import DARK, STEEL, WHITE, Obra
from obras_centro import alto, cerco, costado, fascia, mesa, sombrilla, vid
from obras_goycochea import murete, parada, seto, terraza
from obras_goycoechea_sur import BRICK, BRICK_LT, CREAM, PIEDRA, TILE, G_sw, Sur
from obras_yrigoyen import B, C, P, awning, bar, bars, glass, hip
from volumen import chapa, letras, lona, marco, reflector


def _yaw(a, b) -> float:
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def _tramo_bodereau_penaloza(q: Sur) -> None:
    """s = 40..138: junto a rot-baterias2 -> Repuestos La Rotonda, local azul, Naranja X, Monk, Embragues, Electro Mundo y Villa Vet."""
    # Baldío cercado junto a Quark Baterías (rot-baterias2 de rotondas.json termina en s~38) + Repuestos La Rotonda, una planta (#073)
    kb = q.eje_sw(40.0, 42.2, 9.0)[2]
    cerco(kb, 0.1, 2.0, 0.0, 2.2, "#e8e6e0", "plaster")
    kr = q.lote_sw("la_rotonda", 42.4, 54.4, 10.0, 4.0, "#e07a2c",
                   [B(0.0, 12.0, 2.6, 3.9, 0, 0.25, "#c6262a")] + vid(12.0, "VPVPV", 2.45, 0.2), d=9.0)
    chapa(kr, "gs_larotonda", 6.0, 3.27, 4.3, 1.22, 0.25, "#c6262a", "#8e191c")
    for i in range(16):
        x = 0.4 + i * 0.75
        kr.prof([(x - 0.16, 2.58), (x + 0.16, 2.58), (x, 2.24)], 0.27, 0.29, ("#f0c22c", "#2458a6", "#f4f4f0", "#2f8a4a")[i % 4])
    # Local 1P azul Francia intenso (#071 y #073)
    q.lote_sw("azul_1289", 57.5, 64.5, 9.5, 3.5, "#1f56b8", vid(7.0, "VPV", 2.4, 0.3, WHITE), d=9.0)
    # Tapia de bloques con cartelera blanca de marco rojo, paño rojo, portones de chapa oxidados y portón de madera (s = 66..87)
    kt = q.eje_sw(65.2, 87.4, 9.0)[2]
    cerco(kt, 0.2, 21.8, 0.0, 2.1, "#b9b6ae", "concrete")
    kt.box(0.5, 3.6, 0.0, 2.3, 0.0, 0.08, "#4a3224", "slats")
    for x0 in (4.2, 7.0):
        kt.box(x0, x0 + 2.7, 0.0, 2.35, 0.0, 0.08, "#8c5c44", "corrugated")
    kt.box(10.2, 13.0, 0.0, 2.5, 0.0, 0.08, "#c22c2c", "metal")
    kt.box(13.4, 21.4, 0.55, 3.45, 0.0, 0.10, "#c22c2c", "metal")
    kt.box(13.6, 21.2, 0.75, 3.25, 0.10, 0.12, "#f3f3ef", "plain")
    kt.calco(17.4, 2.0, 0.14, "gs_naranjax", 5.6, 2.27)

    # Local de cañas/varillas en abanico MONK (s = 88.7..98.7, #068)
    km = q.lote_sw("monk", 88.7, 98.7, 10.0, 3.3, "#b89668",
                   [P(0.9, 3.9, 0.05, 2.4, "#3a2a1e", "shutter", 1), P(6.0, 9.0, 0.05, 2.4, "#3a2a1e", "shutter", 1)], d=9.0, material="madera")
    for i in range(24):
        xm = 0.2 + i * 0.42
        bar(km, 5.0 + (xm - 5.0) * 0.82, 2.45, xm, 3.5 + (i % 3) * 0.14, 0.08, 0.10, "#c6a476" if i % 2 else "#a8865a", "slats")
    chapa(km, "gs_monk", 4.95, 2.6, 1.9, 1.9, 0.12, "#17181b", "#0e0f11", t=0.03)
    # Camino de tierra con una casa de piedra a dos aguas al fondo
    q.suelo_sw(98.9, 102.2, 8.6, 22.0, "dirt")
    kpi = q.lote_sw("casa_piedra_fondo", 96.5, 104.5, 7.0, 3.0, PIEDRA, vid(8.0, "WDW", 2.2, 0.9), d=22.5)
    kpi.prof([(-0.3, 2.95), (8.3, 2.95), (4.0, 4.9)], -7.3, 0.4, TILE, "roof_tiles")
    # EMBRAGUES Auto Express (1299, s = 102.5..109.5): paredón bajo pintado y portón de chapa
    q.lote_sw("embragues", 102.5, 109.4, 12.0, 2.9, "#e6dec8",
              [C(4.6, 1.45, "gs_embragues", 4.2, 0.06, 2.1), P(0.3, 2.3, 0.05, 2.4, "#7d8186", "garage", 1)], d=9.2)

    # Cochera abierta + Electro Mundo (2P ladrillo visto) + Veterinaria Villa Vet (esq. NO R. V. Peñaloza, s = 110..139, #065)
    kc = q.eje_sw(110.0, 116.8, 9.2)[2]
    kc.box(0.2, 6.5, 2.55, 2.72, -8.0, -0.5, "#dfe2e6", "corrugated")
    cerco(kc, 0.1, 6.6, 0.0, 0.4, "#a6543e", "brick", 0.9, "#22252a")
    kem = q.lote_sw("electro_mundo", 117.0, 127.5, 11.5, 6.4, "#a6543e",
              [B(0.6, 9.9, 3.5, 5.9, 0, 0.22, "#24272c"),
               B(0, 10.5, 2.55, 3.35, 0, 0.35, "#1c1a26"),
               P(6.2, 10.1, 0.05, 2.5, "#8c9196", "shutter", 1)]
              + glass(0.4, 3.6, 0.2, 2.5, 2) + glass(4.0, 5.6, 0.05, 2.5, 1), d=9.0, material="ladrillo")
    kem.calco(5.25, 4.7, 0.26, "gs_electro_rayo", 2.1, 2.1, luz=0.5)
    for x in (3.7, 6.8):                          # el ventanal de arriba tiene tres paños
        kem.box(x - 0.04, x + 0.04, 3.5, 5.9, 0.22, 0.25, "#101114", "metal")
    chapa(kem, "gs_electromundo", 5.25, 2.95, 8.4, 0.78, 0.35, "#1c1a26", "#3a3846", t=0.03)
    for x in (2.6, 7.9):                          # tubos de luz sobre el cartel
        kem.box(x - 1.9, x + 1.9, 3.42, 3.47, 0.44, 0.50, "#f4f6ff", "luz")
    kvv = q.lote_sw("villa_vet", 128.4, 138.9, 11.0, 3.7, "#ac5840",
                    fascia(10.5, "#f4f5f6", 2.65, 3.55, "gs_villavet", 9.8, 0.22) + vid(10.5, "WPDW", 2.4, 0.75, WHITE),
                    d=9.0, material="ladrillo")
    bars(kvv, 0.9, 4.0, 0.75, 2.4, 0.14, WHITE, 0.22)
    bars(kvv, 6.6, 9.6, 0.75, 2.4, 0.14, WHITE, 0.22)


def _tramo_piedritas_race(q: Sur) -> None:
    """s = 152..326: Vidrios DVH, Parrilla Las Piedritas + Karú, casas, Cerrajería Córdoba, Okey, galpón gris, Centro Financiero y Race."""
    # Esquina SE R. V. Peñaloza: Vidrios Cañete (chapa blanca + vidrio espejado verde azulado, s = 154..166, #063)
    kvi = q.lote_sw("vidrios_dvh", 154.0, 166.0, 11.0, 4.9, "#eceeee",
              [B(0, 12.0, 3.1, 4.9, 0, 0.25, "#f2f4f6", "corrugated"),
               B(0.3, 9.0, 0.15, 3.0, 0, 0.06, "#4f8f93", "glass")]
              + [B(0.3 + i * 2.17, 0.38 + i * 2.17, 0.15, 3.0, 0.05, 0.10, "#e8eaec", "metal") for i in range(5)], d=9.0)
    lona(kvi, "gs_vidrios", 10.45, 1.75, 2.75, 1.95, 0.02, "#1d2150")
    for n, x, y, cap in (("canete_logo", 7.75, 4.02, 0.52), ("canete_1", 9.75, 4.2, 0.40), ("canete_2", 10.25, 3.62, 0.25)):
        letras(kvi, n, x, y, 0.26, cap, "#6d747c", 0.07)
    kvi.box(8.45, 9.35, 3.60, 3.625, 0.26, 0.30, "#6d747c")
    # Casa crema de una planta con murete claro, reja y árbol grande en la vereda
    kcr = q.lote_sw("blanco_1363", 166.8, 174.6, 9.0, 3.2, "#e8dfc6", vid(7.8, "WDW", 2.3, 0.9, WHITE), d=12.4)
    cerco(kcr, 0.1, 7.6, 3.2, 0.55, "#efe9d8", "plaster", 1.1, "#2a2b2e")
    q.arbol_sw(170.5, 7.6, "round")
    # Parrilla Las Piedritas + Karú con galería de chapa y postes de madera sobre piso de ladrillos (1367, #059 y #061)
    q.suelo_sw(175.2, 195.6, 8.6, 12.2, "ladrillo")
    kp = q.lote_sw("las_piedritas", 175.2, 195.6, 11.0, 3.7, "#8e5842", vid(20.4, "VPVWPV", 2.4, 0.5), d=12.0, material="ladrillo")
    kp.box(0.0, 20.4, 2.62, 2.72, 0.0, 2.9, "#9a9fa3", "corrugated")
    kp.box(0.0, 20.4, 2.50, 2.62, 2.6, 2.75, "#5a3e2e", "slats")
    for xc in (0.3, 5.2, 10.1, 15.1, 20.1):
        kp.box(xc - 0.1, xc + 0.1, 0.0, 2.55, 2.55, 2.75, "#4a3224", "slats", True)
    chapa(kp, "gs_piedritas", 7.2, 3.62, 6.0, 1.75, 2.72, "#2b1d16", "#5a3e2e", 0.55, 0.14)
    for x in (4.9, 9.5):
        kp.box(x - 0.04, x + 0.04, 2.72, 4.3, 2.60, 2.72, "#3a2a20", "metal")
    kp.calco(17.2, 3.3, 2.82, "gs_karu", 2.4, 1.15, luz=0.45)
    for xm in (4.0, 8.0, 12.5, 17.0):
        mesa(kp, xm, 1.4)
    kp.box(1.0, 2.5, 0.75, 1.15, 1.9, 2.5, "#1d1e20", "metal", True)
    for xc in (1.1, 2.4):
        kp.box(xc - 0.04, xc + 0.04, 0.0, 0.75, 2.0, 2.4, "#1d1e20", "metal")

    # Casas intermedias + casa baja blanca de murete rosa + Cerrajería Córdoba (1401, #055, #057 y #059)
    q.casa_sw("casa_tejas_1385", 196.4, 205.2, 3.3, BRICK, "WDW", 9.5, 1.6, TILE, d=11.5, material="ladrillo")
    q.lote_sw("rustico_1395", 205.8, 210.8, 8.5, 2.9, PIEDRA, vid(5.0, "DW", 2.1), d=13.0)
    q.suelo_sw(205.4, 211.0, 8.6, 13.2, "green")
    kbl = q.lote_sw("blanca_1399", 211.4, 220.4, 9.5, 2.8, WHITE, vid(9.0, "WDW", 2.2, 0.85), d=11.6)
    kbl.face([[-0.2, 2.78, 0.4], [9.2, 2.78, 0.4], [9.2, 3.5, -9.7], [-0.2, 3.5, -9.7]], "#b9a598", "roof_tiles")
    cerco(kbl, 0.1, 8.9, 2.4, 0.9, "#e3a3a6", "plaster")
    q.suelo_sw(221.0, 235.4, 8.6, 24.0, "green")
    kbd = q.eje_sw(221.0, 235.4, 9.2)[2]
    cerco(kbd, 0.2, 14.0, 0.0, 0.45, BRICK, "brick", 1.1, "#222428")
    q.arbol_sw(225.0, 13.5, "round")
    q.arbol_sw(231.5, 16.0, "street")
    kce = q.lote_sw("cerrajeria_1401", 235.8, 244.6, 10.0, 2.9, "#eb8a2c",
              fascia(8.8, "#f09a24", 2.6, 5.2, d=0.22) + vid(8.8, "VPV", 2.5, 0.25, "#d9701c"), d=9.0)
    lona(kce, "gs_cerrajeria", 4.4, 3.9, 8.2, 2.54, 0.22, "#f09a24", 0.2)
    for x in (2.4, 6.4):
        reflector(kce, x, 5.24, 0.1, k=0.35)
    # Jardín con reja y casa retirada atrás
    q.suelo_sw(244.8, 248.8, 8.6, 20.0, "green")
    kj = q.eje_sw(244.8, 248.8, 9.2)[2]
    cerco(kj, 0.0, 3.9, 0.0, 0.45, BRICK, "brick", 1.1, "#222428")
    q.casa_sw("retirada_1415", 239.5, 249.0, 3.2, "#9e523c", "WDW", 8.0, 1.7, TILE, d=21.5, material="ladrillo")

    # OKEY 2P (gris arriba, blanco abajo) con escalera metálica negra exterior del lado NO (#054 y #055)
    ko = q.lote_sw("okey", 250.4, 260.4, 11.5, 6.4, "#c9cdd1",
                   [B(0, 10.0, 0.0, 2.7, 0, 0.05, "#f1f2f0")] + fascia(10.0, "#23262a", 2.65, 3.7, "gs_okey", 7.0, 0.35)
                   + vid(10.0, "VPV", 2.55, 0.15) + alto(10.0, 2, 4.1, 5.4, WHITE), d=9.2)
    for i in range(16):                          # escalones calados: se ve entre uno y otro
        ko.box(10.1, 11.1, 0.18 + i * 0.2, 0.23 + i * 0.2, -0.9 - i * 0.3, -0.6 - i * 0.3, "#202226", "metal")
    ko.ramp(10.1, 11.1, -0.6, -5.4, 0.0, 3.4)
    ko.box(10.05, 11.15, 3.32, 3.42, -7.0, -5.4, "#202226", "metal", True)
    for z0, y0, z1, y1 in ((-0.6, 0.0, -5.4, 3.3), (-0.6, 0.95, -5.4, 4.3), (-5.4, 4.3, -7.0, 4.3)):
        s = ko.side((11.12, z0), (11.12, z1))
        bar(s, 0.0, y0, abs(z1 - z0), y1, 0.0, 0.05, "#202226", "metal")
    # AKROVA, academia de gimnasia: galpón alto de chapa gris oscura (s = 262..283, #052)
    q.suelo_sw(262.0, 283.2, 8.6, 16.2, "concrete")
    wa = math.dist(*q.eje_sw(262.2, 283.0, 16.0)[:2])
    ka = q.lote_sw("galpon_gris", 262.2, 283.0, 16.0, 9.5, "#464a50",
                   [P(0.7, 5.3, 0.05, 6.0, "#7c8086", "garage", 1), P(wa - 5.3, wa - 0.7, 0.05, 6.0, "#7c8086", "garage", 1),
                    P(5.8, 8.6, 0.05, 3.4, "#7c8086", "garage", 1)]
                   + glass(9.1, wa - 5.8, 0.1, 3.4, 4, DARK), d=16.0, material="chapa")
    letras(ka, "akrova", wa * 0.5, 7.95, 0.05, 1.3, WHITE, 0.14)
    letras(ka, "akrova_2", wa * 0.5, 6.75, 0.05, 0.36, WHITE, 0.06)
    ka.luz(wa * 0.5, 6.5, 2.0, 18, "#eef2ff", 1.0, 0.0, 6.0)
    # Edificio claro 2P con reja oscura y dos árboles grandes en la vereda (#052)
    kcf = q.lote_sw("centro_financiero", 286.0, 298.0, 11.5, 6.3, "#f1f2f0",
                    vid(12.0, "VPVPV", 2.6, 0.2) + alto(12.0, 2, 4.0, 5.3, DARK), d=10.5)
    chapa(kcf, "gs_financiero", 3.4, 3.12, 5.8, 1.38, 0.12, "#88cf36", "#e8ebe6")
    for x0, x1 in ((0.2, 4.4), (6.4, 11.8)):
        cerco(kcf, x0, x1, 1.7, 0.3, "#d9d6cc", "plaster", 1.2, "#26282c")
    q.arbol_sw(288.5, 7.9, "round")
    q.arbol_sw(295.5, 7.9, "round")
    q.casa_sw("ladrillo_1465", 299.0, 309.0, 3.2, "#a6553e", "WDW", 9.5, 0.8, WHITE, d=12.0, material="ladrillo")
    # Showroom Menzi Almada / Equipamientos Race: cartel blanco con franja roja, dos carteles rojos y camionetas (s = 310..323, #049 y #052)
    q.suelo_sw(309.6, 325.0, 8.6, 15.0, "concrete")
    a_rc, b_rc, krc = q.eje_sw(310.0, 323.2, 14.2)
    wr = math.dist(a_rc, b_rc)
    q.lote_sw("menzi_race", 310.0, 323.2, 13.0, 5.2, "#383b40", vid(wr, "VVPVV", 2.9, 0.15), d=14.2)
    krc.box(0.0, wr, 3.0, 5.3, 0.0, 3.6, WHITE, "plaster")
    krc.box(wr * 0.5 - 3.8, wr * 0.5 + 3.8, 5.3, 6.0, 3.42, 3.6, WHITE, "plaster")
    lona(krc, "gs_race", wr * 0.5, 4.99, 7.6, 2.0, 3.6, "#f1f2f4", 0.2)
    for xc in (wr * 0.25, wr * 0.75):
        chapa(krc, "gs_race_sport", xc, 3.47, 2.4, 0.91, 3.6, "#cf232a", "#dfe2e5", 0.5, 0.08, 0.04)
    for xc in (0.4, wr * 0.5, wr - 0.4):
        krc.box(xc - 0.16, xc + 0.16, 0.0, 3.0, 3.25, 3.55, WHITE, "plaster", True)
    q.autos.append([krc.w(2.5, 1.7), krc.w(wr - 2.5, 1.7), 3, _yaw(a_rc, b_rc) + 90])
    kpn = q.eje_sw(323.4, 325.2, 9.4)[2]
    kpn.box(0.0, 1.7, 0.0, 2.9, -9.0, 0.0, "#22242a", "plaster", True)


def _tramo_seguros_austral(q: Sur) -> None:
    """s = 327..410: Restaurante 2P con sombrillas, 3 cajas dobles (JGL, Lic. Bolaños, Seguros) y salas velatorias Casa D'Agostino."""
    # Restaurante: planta baja roja con toldos plásticos, planta alta crema, sombrillas y un árbol enorme pegado al cordón (#048 y #049)
    kr = q.lote_sw("resto_1499", 325.6, 338.2, 11.0, 6.1, "#e6dcc6",
                   [B(0, 12.5, 0.0, 3.0, 0, 0.12, "#b8262a"), B(0, 12.5, 2.75, 3.05, 0, 1.8, "#c82428")]
                   + vid(12.5, "VPVPV", 2.65, 0.4, "#c82428") + alto(12.5, 2, 3.9, 5.1, "#4a3828"), d=10.5)
    for x0 in (0.3, 4.5, 8.7):
        kr.box(x0, x0 + 3.5, 0.5, 2.7, 1.74, 1.76, "#dfe6e6", "glass")
    for xs in (3.5, 8.5):
        mesa(kr, xs, 0.9)
        sombrilla(kr, xs, 2.9, WHITE, r=0.9)
    q.arbol_sw(330.5, 5.5, "tipa")

    # De JGL a Seguros (1501-1535, s = 339..359.5): negro, blanco, azul oscuro y gris, con playa de adoquín y dos pindós (#046 y #048)
    q.suelo_sw(338.6, 359.8, 8.6, 11.5, "plaza")
    q.lote_sw("jgl", 339.0, 345.9, 12.0, 5.8, "#2b2e33",
              [C(3.4, 4.3, "gs_jgl", 5.6, 0.2, 2.45)] + vid(6.8, "GP", 2.7, 0.1), d=10.5)
    kbo = q.lote_sw("bolanos", 346.1, 352.5, 12.0, 5.8, "#191b1f",
              [B(0, 6.3, 3.0, 5.8, 0, 0.16, "#f4f5f6")] + vid(6.3, "VPV", 2.8, 0.1), d=10.5)
    chapa(kbo, "gs_bolanos", 3.15, 4.4, 5.9, 2.55, 0.16, "#eef0f1", "#3a3d43", 0.15, t=0.05)
    ks = q.lote_sw("seguros", 352.8, 359.6, 12.0, 5.8, "#1a3566",
                   [B(0, 2.7, 0, 5.8, 0, 0.12, "#8f9499"), C(4.7, 4.2, "gs_seguros", 3.6, 0.2, 1.62)]
                   + glass(0.4, 2.3, 0.15, 2.8, 1, STEEL) + glass(3.1, 6.3, 0.15, 2.8, 2, STEEL), d=10.5)
    ks.box(1.0, 1.7, 2.95, 5.65, 0.12, 0.3, "#1a3566", "metal")
    ks.calco(1.35, 4.3, 0.32, "gs_seguros_v", 0.65, 2.5, luz=0.5)
    q.arbol_sw(345.8, 9.2, "pindo")
    q.arbol_sw(352.6, 9.2, "pindo")

    # Salas velatorias Casa D'Agostino / Sepelios (1555-1575, s = 361..380) y esquina de Pje. Austral con reja y casa roja (#042, #044 y #046)
    q.suelo_sw(360.4, 402.0, 8.6, 22.0, "green")
    kd = q.eje_sw(360.6, 402.0, 9.2)[2]
    wk = 41.3
    cerco(kd, 0.5, wk - 10.0, 0.0, 0.35, BRICK, "brick", 1.25, "#1f2124")
    kd.calco(wk - 13.0, 1.1, 0.08, "gs_dagostino", 2.8, 0.75)
    for i in range(7):
        q.trees.append((*kd.w(2.5 + i * 2.6, -1.3), "bush"))
    # Dos muros ciegos de ladrillo visto con el cartel celeste SEPELIOS sobre el muro (#046)
    kd.box(wk - 9.2, wk - 5.0, 0.0, 2.7, -0.35, 0.0, "#a6553e", "brick", True)
    kd.box(wk - 4.2, wk - 0.4, 0.0, 2.7, -0.35, 0.0, "#a6553e", "brick", True)
    chapa(kd, "gs_sepelios", wk - 7.1, 1.75, 3.8, 1.19, 0.0, "#f2f5f8", "#e6eaee", t=0.05)
    q.casa_sw("dagostino", 362.0, 377.5, 3.5, "#a6553e", "WWDWW", 9.5, 2.1, TILE, d=12.8, material="ladrillo")
    q.casa_sw("casa_roja_austral", 384.5, 394.5, 5.8, "#a4483e", "WDW", 8.0, 0.0, TILE, arriba=2, d=16.0)


def _tramo_durlock_kapa(q: Sur) -> None:
    """s = 424..510: MF Construcciones / Durlock (esq. SE Pje. Austral), obra 2P en construcción, Lubricentro y showroom KAPA."""
    # MF Construcciones / Durlock (s = 424..436): chapa negra, el amarillo es sólo un paño; cartel viejo oxidado en el techo (#038 y #042)
    kmf = q.lote_sw("mf_durlock", 424.0, 435.6, 12.5, 4.4, "#25282c",
                    fascia(11.5, "#1c1e22", 2.9, 4.35, d=0.28, tex="corrugated")
                    + [B(0.2, 4.0, 0.3, 2.6, 0, 0.08, "#ecc226"), C(2.1, 1.45, "gs_durlock", 2.25, 0.05)]
                    + glass(4.4, 7.4, 0.35, 2.6, 2) + glass(7.7, 9.2, 0.05, 2.6, 1) + [P(9.5, 11.3, 0.05, 2.6, "#7c8186", "shutter", 1)],
                    d=9.2, material="chapa")
    letras(kmf, "mf", 2.25, 3.64, 0.28, 1.05, "#d62828", 0.12)
    letras(kmf, "mf_2", 7.05, 3.52, 0.28, 0.50, WHITE, 0.08)
    for x in (2.3, 7.0):
        reflector(kmf, x, 4.40, 0.1)
    costado(kmf, (11.5, 0), (11.5, -12.5), "#1c1e22", None, y=(2.9, 4.35), vano=((3.0, 6.0), (7.5, 10.5)))
    kmf.box(2.0, 8.5, 5.0, 6.8, -1.6, -1.5, "#8a5a40", "metal")
    for xc in (2.6, 5.2, 7.9):
        kmf.box(xc - 0.05, xc + 0.05, 4.4, 6.8, -1.72, -1.6, "#5f463a", "metal")

    # Obra de 2 plantas en hormigón visto y ladrillo hueco, muro blanco de bloques y dos árboles podados adelante (#035 y #038)
    wo = math.dist(*q.eje_sw(437.0, 452.0, 10.5)[:2])
    kob = q.lote_sw("obra_1650", 437.0, 452.0, 11.0, 3.2, "#8d9094", vid(wo, "G.G", 2.5), d=10.5)
    kob.box(0.4, wo - 0.4, 3.2, 6.1, -10.5, -0.4, "#cc6838", "brick", True)
    for xc in (0.4, 5.1, 9.8, wo - 0.6):
        kob.box(xc - 0.2, xc + 0.2, 3.2, 6.2, -0.5, -0.3, "#96999e", "concrete")
    kob.box(0.2, wo - 0.2, 6.0, 6.25, -10.7, -0.2, "#96999e", "concrete")
    cerco(kob, 0.3, 5.6, 1.6, 1.7, "#e9e8e2", "concrete")
    for xt in (4.2, 10.4):
        kob.cyl(xt, 0.0, 2.6, 0.15, 2.4, "#6f5f52", "bark")
        kob.hit(xt - 0.15, xt + 0.15, 0.0, 2.4, 2.45, 2.75)
        for dx, dy in ((-0.7, 1.0), (0.1, 1.3), (0.8, 0.9)):
            bar(kob, xt, 2.35, xt + dx, 2.35 + dy, 2.6, 0.12, "#6f5f52", "bark")

    # Lubricentro (1681, s = 452.5..462): cenefa ancha de chapa blanca, reja negra y playa con tambores (#035)
    kl = q.lote_sw("lubricentro_1681", 452.5, 462.0, 12.0, 4.8, "#363a40",
                   [B(0, 9.4, 2.9, 4.75, 0, 0.45, "#eceee9", "corrugated")] + vid(9.4, "GGP", 2.75, 0.1), d=11.0)
    kl.box(5.0, 9.2, 0.0, 2.2, 1.8, 1.95, "#23252a", "metal", True)
    kl.calco(7.1, 1.25, 1.98, "gs_lubricentro", 3.8, 1.45)
    for xc, zc in ((0.8, 1.3), (1.5, 1.4), (1.1, 1.9)):
        kl.cyl(xc, 0.0, zc, 0.29, 0.88, "#e0702a", "metal")
    kl.hit(0.5, 1.8, 0.0, 0.9, 1.0, 2.2)

    # Showroom KAPA (1699, esq. NO Lisandro de la Torre, s = 462.5..500): negro, alto y en cuña, alero largo con cielorraso de madera (#031 y #033)
    q.suelo_sw(462.3, 501.5, 8.6, 16.2, "plaza")
    a_k, b_k, _ = q.eje_sw(462.6, 500.0, 16.0)
    wk = math.dist(a_k, b_k)
    kk = q.lote_sw("kapa", 462.6, 500.0, 9.0, 7.2, "#24272b",
                   [B(0.2, wk - 0.2, 2.95, 6.34, 0, 0.08, "#1b1d20")] + vid(wk, "VVPVVVVPVV", 2.9, 0.15, "#3a3e44"), d=16.0)
    kk.prof([(0.0, 7.15), (wk, 7.15), (wk, 10.0)], -9.0, 0.0, "#24272b", "metal")
    kk.box(-0.4, wk + 0.4, 6.42, 6.9, -0.05, 3.2, "#1c1e21", "metal")
    kk.box(-0.3, wk + 0.3, 6.34, 6.42, 0.05, 3.1, "#a8703e", "slats")
    # vinilos sobre los paños altos: KAPA en la esquina y la banda de marcas; el logo va además en letras corpóreas
    wm = wk - 5.5
    kk.calco(0.3 + 2.45, 4.65, 0.09, "gs_kapa", 4.9, 3.1, luz=0.2)
    kk.calco(5.2 + wm / 2, 4.65, 0.09, "gs_marcas", wm, 3.1)
    for x in (0.3, 1.59, *(5.2 + wm * c / 3180 for c in (0, 640, 960, 1300, 1650, 1960, 2400, 2710, 2925, 3172))):      # parantes entre marca y marca
        kk.box(x - 0.04, x + 0.04, 2.95, 6.34, 0.08, 0.15, "#1b1d20", "metal")
    letras(kk, "kapa_barra", 0.3, 6.2, 0.16, 1.0, "#eeb72a", 0.12)
    letras(kk, "kapa_k", 0.3, 6.2, 0.16, 1.0, WHITE, 0.12)
    letras(kk, "kapa_apa", 3.92, 5.08, 0.16, 0.84, WHITE, 0.12)
    # frente de chapa del alero, que sube con el techo, con "Marina I" sobre la punta alta
    kk.prof([(-0.4, 6.42), (wk + 0.4, 6.42), (wk + 0.4, 8.7), (-0.4, 7.15)], 3.02, 3.22, "#1c1e21", "corrugated")
    letras(kk, "marina", wk - 5.0, 7.42, 3.22, 1.2, WHITE, 0.14)
    kk.luz(wk - 5.0, 7.4, 4.4, 6, "#fff2dc", 0.9, 0.0, 8.6)
    costado(kk, (0, -8.5), (0, 0), "#222428", "gs_kapa", 3.4, (3.2, 5.4), ((1.5, 7.0),))
    terraza(kk, 0.0, 12.0, 1.6, 0.3, 2, "#c3beb4")
    for xc in (8.0, 19.0, 30.0):
        kk.luz(xc, 5.9, 1.4, 16, "#fff2dc", 1.1, 0.2, 6.2)


def _tramo_deportivo_alem(q: Sur) -> None:
    """s = 525..785: Maderera, arco de ladrillo del Predio Deportivo, parque arbolado con quincho, paredón de afiches y muro negro/verde menta."""
    # Maderera esq. SE Lisandro de la Torre (s = 525.0..545.0, #031) + garita de colectivo
    q.suelo_sw(553.0, 569.0, 6.8, 14.0, "lajas")
    q.suelo_sw(525.0, 705.0, 6.8, 38.0, "green")
    km = q.eje_sw(525.0, 546.0, 7.6)[2]
    parada(km, 13.5, 0.35)
    # Cerco con media sombra verde, pilas de madera y techo largo de tejas (s = 525..551)
    kv = q.eje_sw(525.5, 551.0, 9.0)[2]
    for x0, x1 in ((0.2, 13.0), (17.0, 25.2)):
        kv.box(x0, x1, 0.0, 1.95, -0.06, 0.0, "#2f6b46", "plain", True)
        for i in range(int((x1 - x0) / 3.0) + 1):
            kv.box(x0 + i * 3.0, x0 + i * 3.0 + 0.1, 0.0, 2.15, -0.12, 0.03, "#6b4a34", "slats")
    for xp, zp, hp in ((1.0, -5.5, 1.9), (5.6, -5.0, 1.5), (10.0, -5.6, 2.1), (19.0, -4.8, 1.6), (22.0, -9.0, 1.9)):
        for i in range(int(hp / 0.3)):
            kv.box(xp + 0.05 * (i % 2), xp + 3.4 - 0.05 * (i % 2), i * 0.3 + 0.03, i * 0.3 + 0.27, zp - 1.6, zp + 1.0, ("#b68856", "#c49a68", "#a87a4a")[i % 3], "slats")
        kv.hit(xp, xp + 3.4, 0.0, hp, zp - 1.6, zp + 1.0)
    q.casa_sw("maderera", 526.5, 549.0, 3.4, "#d8d2c6", "GPVG", 10.0, 1.7, TILE, d=19.5)
    kv.box(5.0, 13.0, 2.35, 3.55, -0.16, -0.08, "#f3f4f5", "metal")
    kv.calco(9.0, 2.95, -0.05, "gs_aserrados", 7.6, 1.16)

    # Acceso con arco semicircular de ladrillo visto al Predio Deportivo (1747, centro en s = 561, #028)
    ka = q.eje_sw(551.5, 570.5, 8.2)[2]
    murete(ka, 1.0, 6.2, 0.75, 0.0, "#1e58a6", "plaster")
    murete(ka, 12.8, 18.0, 0.75, 0.0, "#1e58a6", "plaster")
    for xp in (6.4, 12.6):
        ka.box(xp - 0.45, xp + 0.45, 0.0, 3.1, -0.45, 0.35, "#a6543e", "brick", True)
        ka.box(xp - 0.48, xp + 0.48, 0.0, 0.95, -0.48, 0.38, "#1e58a6", "plaster")
        ka.prof([(xp - 0.4, 0.1), (xp + 0.4, 0.1), (xp, 0.85)], 0.38, 0.40, "#ecc426")
    arc_d = [(9.5 + 3.1 * math.cos(math.pi * i / 14), 3.0 + 2.1 * math.sin(math.pi * i / 14)) for i in range(15)]
    arc_in = [(9.5 - 2.45 * math.cos(math.pi * i / 14), 3.0 + 1.55 * math.sin(math.pi * i / 14)) for i in range(15)]
    ka.prof(arc_d + arc_in, -0.35, 0.25, "#a6543e", "brick")
    letras(ka, "predio_1", 9.5, 3.0, 0.25, 1.0, WHITE, 0.05)
    letras(ka, "predio_2", 9.5, 3.0, 0.25, 1.0, WHITE, 0.04)
    chapa(ka, "gs_deportivo", 15.3, 1.9, 3.6, 1.48, -1.2, "#1c67b4", "#cfd6dc", 0.5, 0.13, 0.04)
    for x in (13.7, 16.9):
        ka.box(x - 0.04, x + 0.04, 0.0, 2.6, -1.28, -1.2, "#8d9298", "metal")

    # Parque muy arbolado (1760-1853, s = 571..701) con alambrado, lonas, quincho sobre la calle y pabellón adentro (#019-#026)
    kp = q.eje_sw(571.0, 701.0, 7.2)[2]
    for i in range(27):
        xf = 0.6 + i * 4.9
        kp.box(xf - 0.06, xf + 0.06, 0.0, 1.85, -0.2, -0.08, "#bfc2c6", "concrete")
    kp.box(0.6, 128.0, 0.05, 1.75, -0.15, -0.13, "#8f9499", "reja", True)
    for xl, name in ((99.5, "gs_lona_gimnasio"), (64.0, "gs_lona_folklore"), (28.0, "gs_lona_gimnasio")):
        kp.calco(xl, 1.0, -0.06, name, 3.8, 1.35)
    # Pilar de ladrillo/rojo en el acceso de 1825 (#022), quincho de ladrillo y azul (s = 611) y pabellón de chapa adentro (#026)
    kp.box(38.0, 39.2, 0.0, 2.2, -0.4, 0.2, "#b53c38", "brick", True)
    kp.box(85.0, 95.0, 0.0, 2.7, -8.5, -3.0, "#a6543e", "brick", True)
    kp.box(84.95, 95.05, 0.0, 0.9, -8.55, -2.95, "#1e58a6", "plaster")
    for x0 in (86.0, 89.0, 92.0):
        kp.box(x0, x0 + 2.0, 1.0, 2.1, -2.99, -2.93, "#33414c", "glass")
    hip(kp, 84.5, 95.5, -9.0, -2.4, 2.65, 4.0, 2.4, TILE)
    kp.box(70.0, 82.0, 2.7, 3.0, -25.0, -15.0, "#c8ccd0", "corrugated")
    hip(kp, 69.5, 82.5, -25.5, -14.5, 2.95, 4.5, 4.5, "#aeb4ba")
    for xc in (71.0, 81.0):
        for zc in (-24.0, -16.0):
            kp.box(xc - 0.18, xc + 0.18, 0.0, 2.7, zc - 0.18, zc + 0.18, "#7a4a38", "brick", True)
    for fila, (d_a, paso, tipos) in enumerate(((10.4, 9, ("tipa", "round", "street")), (18.0, 11, ("round", "tipa", "eucalipto")), (28.0, 12, ("tall", "round", "tipa")))):
        for i, s_tr in enumerate(range(574 + fila * 4, 700, paso)):
            x_t = 701.0 - s_tr
            if not (83 < x_t < 97 and d_a < 19) and not (68 < x_t < 84 and 15 < d_a):
                q.arbol_sw(s_tr, d_a + (i % 3) * 0.9, tipos[i % 3])

    # Carteleras grandes (s = 702..746) + largo muro negro con pilastras verde esmeralda + garita + pórtico esmeralda (s = 749..786, #013-#016)
    kw = q.eje_sw(706.0, 786.0, 7.2)[2]
    # Tramo SE (s = 786..749): muro negro con zócalo de piedra, pilastras y cornisa verdes + pórtico esmeralda en esquina Alem
    # Pórtico: dos pilares y dintel, desde x = 3.6 (antes de eso ya es la vereda de Alem)
    for xp in (3.6, 7.4):
        kw.box(xp, xp + 0.6, 0.0, 3.1, -0.65, 0.05, "#3aae5e", "plaster", True)
    kw.box(3.5, 8.1, 3.1, 3.8, -0.72, 0.12, "#3aae5e", "plaster")
    kw.box(8.0, 37.0, 0.0, 0.55, -0.35, 0.05, PIEDRA, "piedra", True)
    kw.box(8.0, 37.0, 0.55, 2.85, -0.30, 0.0, "#26282b", "plaster", True)
    kw.box(8.0, 37.0, 2.85, 3.12, -0.35, 0.08, "#38a673", "plaster")
    for i in range(1, 9):
        xp = 8.0 + i * 3.6
        kw.box(xp - 0.18, xp + 0.18, 0.55, 2.95, -0.34, 0.08, "#38a673", "plaster")
    # Techo largo de tejas coloniales que asoma detrás del muro + garita de colectivo adelante (#015)
    hip(kw, 8.0, 35.0, -11.0, -2.5, 2.8, 4.4, 3.6, TILE)
    parada(kw, 15.0, 0.35)
    # Tramo NO (s = 702..746): pocos carteles grandes y apaisados, con zócalo de chapa, un portón y árboles atrás (#016)
    kg = q.eje_sw(702.0, 746.4, 7.6)[2]
    for x0, ancho, marco, name in ((0.3, 9.2, "#f1f2ef", "gs_skay"), (10.0, 9.2, "#2a62b0", "gs_aviso_azul"), (23.6, 9.8, "#f1f2ef", "gs_naranjax"), (33.9, 9.8, "#2a62b0", "gs_aviso_claro")):
        kg.box(x0, x0 + ancho, 0.0, 0.55, -0.12, -0.04, "#8f9499", "corrugated")
        kg.box(x0, x0 + ancho, 0.55, 3.25, -0.16, 0.0, marco, "metal", True)
        kg.calco(x0 + ancho / 2, 1.9, 0.03, name, ancho - 0.5, 2.3)
        for xc in (x0 + 0.6, x0 + ancho - 0.7):
            kg.box(xc, xc + 0.12, 0.0, 3.2, -0.55, -0.42, "#6d7277", "metal")
    kg.box(19.6, 23.2, 0.0, 2.3, -0.12, -0.04, "#7f6a58", "corrugated", True)
    q.suelo_sw(705.0, 747.0, 6.8, 24.0, "green")
    for s_tr, d_tr, ty in ((709.0, 13.0, "tipa"), (718.0, 16.5, "round"), (727.0, 12.5, "round"), (735.0, 16.0, "tipa"), (743.0, 13.0, "round")):
        q.arbol_sw(s_tr, d_tr, ty)


def _tramo_canchas_llano(q: Sur) -> None:
    """s = 814..922: Canchas de fútbol (esq. SE Alem), comedor verde/naranja, Coca-Cola, Muebles de Algarrobo y esquina del pino."""
    # Canchas de fútbol con arcos blancos y alambrado alto (s = 814.0..856.0, #011)
    # (playa de tierra adelante y superficie negra en la canchita; el primer suelo de la lista le gana al que sigue)
    q.suelo_sw(814.0, 856.0, 6.8, 10.5, "dirt")
    q.suelo_sw(815.0, 842.0, 13.0, 36.0, "parking")
    q.suelo_sw(814.0, 856.0, 6.8, 36.0, "green")
    kf = q.eje_sw(814.5, 855.5, 10.5)[2]
    for i in range(9):
        xf = 0.5 + i * 5.0
        kf.cyl(xf, 0.0, 0.0, 0.05, 4.6, "#7c8085", "metal")
    # Dos arcos de fútbol blancos enfrentados adentro
    for xg in (6.0, 34.0):
        kf.box(xg - 0.06, xg + 0.06, 0.0, 2.1, -15.5, -15.38, WHITE, "metal")
        kf.box(xg - 0.06, xg + 0.06, 0.0, 2.1, -9.5, -9.38, WHITE, "metal")
        kf.box(xg - 0.06, xg + 0.06, 2.04, 2.14, -15.5, -9.38, WHITE, "metal")
    q.arbol_sw(849.0, 17.0, "sauce")
    q.arbol_sw(844.0, 31.0, "sauce")

    # Comedor colorido verde lima/naranja + local rojo Coca-Cola + local blanco (1969, s = 856.5..888.5, #011)
    kc1 = q.lote_sw("comedor_1965", 856.5, 868.5, 9.5, 3.4, "#54b448",
                    [B(0, 6.0, 0, 3.4, 0, 0.08, "#eb7a24"), B(0, 12.0, 2.75, 3.4, 0, 0.2, "#f0c6d0")] + vid(12.0, "VPV", 2.4), d=8.2)
    for xm in (3.0, 8.5):
        mesa(kc1, xm, 1.3)
        sombrilla(kc1, xm, 1.3, "#cf2428")
    kc2 = q.lote_sw("cocacola_1969", 868.5, 878.5, 9.5, 3.3, "#c62828",
                    fascia(10.0, "#cf2228", 2.5, 3.3, "gs_cocacola", 7.5, 0.25) + vid(10.0, "PV", 2.35), d=8.2)
    sombrilla(kc2, 5.0, 1.3, "#cf2428")
    q.lote_sw("blanco_1975", 878.5, 888.5, 9.5, 3.3, "#f1f2f0",
              [B(0, 10.0, 2.6, 2.8, 0, 0.7, WHITE)] + vid(10.0, "VPV", 2.45, 0.2), d=8.2)

    # Muebles de Algarrobo + Lote esquinero NO Raúl del Llano con cerco blanco de madera y pino gigante (1999, s = 889.0..922.0, #008)
    km = q.lote_sw("algarrobo", 889.0, 903.5, 11.5, 3.6, "#e4dcc8", vid(14.5, "VPV", 2.4), d=11.0)
    km.prof([(0, 3.55), (14.5, 3.55), (7.25, 4.65)], -11.5, 0.1, "#e4dcc8", "plaster")
    km.calco(7.25, 3.95, 0.14, "gs_algarrobo", 9.6, 1.45)
    km.box(0.0, 14.5, 2.55, 2.72, 0.0, 3.2, "#7a5234", "slats")
    for xc in (0.4, 7.25, 14.1):
        km.box(xc - 0.1, xc + 0.1, 0.0, 2.55, 2.95, 3.15, "#6b4428", "slats", True)
    for xm in (3.5, 10.5):
        mesa(km, xm, 1.5)

    q.suelo_sw(904.0, 918.0, 6.8, 32.0, "green")
    kp = q.eje_sw(904.0, 918.0, 7.4)[2]
    # Cerco rústico de tablas horizontales blancas + pino gigante protagonista y casa al fondo
    for i in range(5):
        xp = i * 3.45
        kp.box(xp, xp + 0.14, 0.0, 0.95, -0.1, 0.04, WHITE, "slats", True)
    for yb in (0.28, 0.56, 0.84):
        kp.box(0.0, 14.0, yb, yb + 0.09, -0.06, 0.02, "#f4f4f0", "slats")
    kp.hit(0.0, 14.0, 0.0, 0.95, -0.12, 0.06)
    q.arbol_sw(911.5, 14.5, "tall")
    q.arbol_sw(914.5, 16.5, "cedro")
    q.casa_sw("casa_pino", 905.5, 916.0, 3.2, "#ded6c2", "WWDW", 9.5, 1.8, TILE, d=24.0)


def _tramo_tira_granja(q: Sur) -> None:
    """s = 937..1085: Tira comercial blanca 2P con escalinata (esq. SE Raúl del Llano), edificio verde oliva 2P, La Granja y bar con bananos."""
    # Tira comercial blanca de 2 plantas sobre escalinata corrida (2100-2135, s = 937.0..1005.0, #003 y #006)
    a_tb, b_tb, ktb = q.eje_sw(937.0, 1005.0, 10.6)
    wtb = math.dist(a_tb, b_tb)
    det_tb = [
        # Esquina NO (derecha mirando al frente: x = wtb-14..wtb): PA muro cortina vidrio oscuro y PB marcos rojos
        B(wtb - 14.0, wtb, 3.2, 6.2, 0, 0.18, "#22262c", "glass"),
        B(wtb - 14.0, wtb, 2.55, 3.2, 0, 0.25, "#c9302c"),
        # Farmacia en módulo centro-derecho + Moto en módulo izquierdo (SE)
        B(wtb - 30.0, wtb - 15.0, 2.6, 3.3, 0, 0.25, "#f4f5f6"),
        C(wtb - 22.5, 2.95, "gs_farmacia_llano", 7.2, 0.28),
        B(0.5, 16.0, 2.6, 3.3, 0, 0.25, "#d63224"),
        C(8.2, 2.95, "gs_moto", 5.2, 0.28),
    ] + vid(wtb, "VPVPVPVPVPVPV", 2.55, 0.15) + alto(wtb - 15.0, 6, 3.8, 5.1, DARK)
    q.lote_sw("tira_blanca_2120", 937.0, 1005.0, 12.5, 6.3, "#dcdfe2", det_tb, d=10.6)
    terraza(ktb, 0.0, wtb, 1.8, 0.52, 4, "#c6c3ba")
    for xm in (22.0, 27.5, 33.0):
        mesa(ktb, xm, 0.9, y=0.52)
        sombrilla(ktb, xm, 0.9, WHITE, y=0.52)
    q.arbol_sw(986.0, 6.1, "palm")
    q.arbol_sw(944.0, 6.1, "palm")

    # Edificio prismático 2 plantas verde oliva oscuro con playa frontal y 5 autos (2137, s = 1006.0..1034.0, #003)
    q.suelo_sw(1006.0, 1034.0, 6.8, 14.5, "concrete")
    a_vo, b_vo, kvo = q.eje_sw(1006.5, 1033.5, 13.8)
    wvo = math.dist(a_vo, b_vo)
    q.lote_sw("verde_oliva", 1006.5, 1033.5, 13.0, 6.5, "#465b33",
              [P(0.6, 5.2, 0.05, 2.7, "#4b4e52", "garage", 1)] + vid(wvo, "..VPV..", 2.6, 0.2)
              + glass(4.0, 10.5, 4.1, 4.9, 3, DARK) + glass(15.5, 22.0, 4.1, 4.9, 3, DARK), d=13.8)
    kvo.box(6.0, 21.0, 2.85, 3.0, 0.0, 3.4, "#7c8288", "metal")
    q.autos.append([kvo.w(4.0, 2.2), kvo.w(23.0, 2.2), 5, _yaw(a_vo, b_vo) + 90])

    # Local negro 1P LA GRANJA con obra blanca de columnas en PA atrás (s = 1035.0..1058.0, #003 y #004)
    klg = q.lote_sw("la_granja", 1035.0, 1058.0, 12.0, 3.6, "#9c9e9b",
                    fascia(23.0, "#1d1f23", 2.65, 3.6, "gs_lagranja", 9.2, 0.28) + vid(23.0, "VVPVV", 2.55, 0.2), d=8.8)
    klg.box(2.0, 21.0, 3.6, 5.8, -11.5, -4.0, "#e6e8ea", "plaster")
    for xc in range(3, 21, 4):
        klg.cyl(xc, 5.8, -4.2, 0.07, 1.3, "#7a7e82", "metal")

    # Local negro retirado detrás de canteros negros con plantas de banano y rampa (frente a Del Niágara / Barceló, s = 1060..1085, #004)
    kbn = q.lote_sw("bar_bananos", 1060.0, 1084.0, 11.0, 3.8, "#222428", vid(24.0, "VPVPV", 2.6, 0.3, DARK), d=11.2)
    murete(kbn, 0.5, 10.0, 0.65, 3.2, "#1e2024")
    murete(kbn, 14.0, 23.5, 0.65, 3.2, "#1e2024")
    kbn.ramp(10.0, 14.0, 3.4, 0.0, 0.12, 0.32, "#bdb9b0")
    for s_bn in (1064.0, 1068.5, 1076.5, 1081.0):
        q.arbol_sw(s_bn, 9.2, "palm")
        q.arbol_sw(s_bn + 1.2, 8.8, "bush")


def armar(q: Sur) -> None:
    _tramo_bodereau_penaloza(q)
    _tramo_piedritas_race(q)
    _tramo_seguros_austral(q)
    _tramo_durlock_kapa(q)
    _tramo_deportivo_alem(q)
    _tramo_canchas_llano(q)
    _tramo_tira_granja(q)

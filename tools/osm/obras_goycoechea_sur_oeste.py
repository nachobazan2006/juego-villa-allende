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


def _yaw(a, b) -> float:
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def _tramo_bodereau_penaloza(q: Sur) -> None:
    """s = 40..138: junto a rot-baterias2 -> Repuestos La Rotonda, local azul, Naranja X, Monk, Embragues, Electro Mundo y Villa Vet."""
    # Baldío cercado junto a Quark Baterías (rot-baterias2 de rotondas.json termina en s~38) + edificio 2P Repuestos La Rotonda (#073)
    kb = q.eje_sw(40.0, 47.0, 9.0)[2]
    cerco(kb, 0.2, 6.8, 0.0, 2.2, "#e8e6e0", "plaster")
    q.lote_sw("la_rotonda", 47.5, 57.5, 10.0, 6.1, "#4a4d52",
              [B(5.0, 10.0, 2.5, 3.3, 0, 0.25, "#c6262a"), C(7.5, 2.9, "gs_larotonda", 4.6, 0.28),
               B(0.0, 5.0, 2.5, 3.3, 0, 0.25, WHITE)] + vid(10.0, "VPVPV", 2.45, 0.2) + alto(10.0, 2, 3.8, 5.1, WHITE), d=9.0)
    # Local 1P azul Francia intenso + tapia de bloques blancos con portón negro (#071 y #073)
    q.lote_sw("azul_1289", 57.5, 64.5, 9.5, 3.5, "#1f56b8", vid(7.0, "VPV", 2.4, 0.3, WHITE), d=9.0)
    kt = q.eje_sw(64.5, 79.0, 9.0)[2]
    cerco(kt, 0.2, 14.2, 0.0, 2.1, "#eceee9", "concrete")
    kt.calco(4.0, 1.45, 0.08, "gs_naranjax", 3.6, 1.45)

    # Local de cañas/varillas en abanico MONK + Galpón a dos aguas EMBRAGUES Auto Express (1299, s = 79.5..105.0, #068)
    km = q.lote_sw("monk", 79.5, 92.0, 10.0, 3.3, "#b89668",
                   [C(6.2, 2.75, "gs_monk", 1.8, 0.14, 1.1)] + vid(12.5, "VPV", 2.3, 0.35, "#3a2a1e"), d=9.0, material="madera")
    for i in range(26):
        xm = 0.25 + i * 0.48
        km.box(xm - 0.08, xm + 0.08, 0.0, 3.35 + (i % 3) * 0.14, 0.02, 0.12, "#c6a476" if i % 2 else "#a8865a", "slats")
    ke = q.lote_sw("embragues", 92.5, 105.0, 12.0, 3.4, "#e6dec8",
                   [C(6.2, 1.95, "gs_embragues", 5.8, 0.10, 2.7), P(0.6, 2.6, 0.05, 2.4, DARK, "door")], d=9.2)
    ke.prof([(0.0, 3.35), (12.5, 3.35), (6.25, 5.15)], -12.0, 0.1, "#8d9196", "corrugated")

    # Cochera abierta + Electro Mundo (2P ladrillo visto) + Veterinaria Villa Vet (esq. NO R. V. Peñaloza, s = 106.0..138.0, #065)
    kc = q.eje_sw(106.0, 115.5, 9.2)[2]
    kc.box(0.5, 9.0, 2.55, 2.72, -8.0, -0.5, "#dfe2e6", "corrugated")
    cerco(kc, 0.3, 9.2, 0.0, 0.4, WHITE, "plaster", 0.9, "#22252a")
    q.lote_sw("electro_mundo", 116.0, 126.5, 11.5, 6.4, "#a6543e",
              [B(0.6, 9.9, 3.5, 5.9, 0, 0.22, "#24272c"), C(5.25, 4.7, "gs_electro_rayo", 2.0, 0.26, 2.0),
               B(0, 10.5, 2.55, 3.35, 0, 0.35, "#24272c"), C(5.25, 2.95, "gs_electromundo", 8.2, 0.38)]
              + vid(10.5, "VPV", 2.5, 0.2), d=9.0, material="ladrillo")
    kvv = q.lote_sw("villa_vet", 126.5, 138.0, 11.0, 3.7, "#ac5840",
                    fascia(11.5, "#f4f5f6", 2.65, 3.55, "gs_villavet", 10.6, 0.22) + vid(11.5, "WPDW", 2.4, 0.75, WHITE),
                    d=9.0, material="ladrillo")
    bars(kvv, 1.0, 4.4, 0.75, 2.4, 0.14, WHITE, 0.22)
    bars(kvv, 7.2, 10.5, 0.75, 2.4, 0.14, WHITE, 0.22)


def _tramo_piedritas_race(q: Sur) -> None:
    """s = 152..326: Vidrios DVH, Parrilla Las Piedritas + Karú, casas, Cerrajería Córdoba, Okey, galpón gris, Centro Financiero y Race."""
    # Esquina SE R. V. Peñaloza: Vidrios DVH (chapa blanca + vidrio azulado, s = 152.5..164.0, #063)
    q.lote_sw("vidrios_dvh", 152.5, 164.0, 11.0, 4.9, "#f0f2f4",
              [B(0, 11.5, 3.1, 4.9, 0, 0.25, "#f2f4f6", "corrugated"), C(8.2, 1.85, "gs_vidrios", 2.5, 0.12, 1.8)]
              + vid(11.5, "VVPV", 3.0, 0.15, "#3a5062"), d=9.0)
    q.lote_sw("blanco_1363", 164.0, 172.5, 10.0, 3.9, "#f3f2f0",
              [B(0, 8.5, 2.65, 2.85, 0, 0.65, "#d84858")] + vid(8.5, "VPV", 2.55, 0.25, WHITE), d=9.0)
    # Parrilla Las Piedritas + Karú con galería rústica sobre piso de ladrillos (1367, s = 172.5..195.5, #059 y #061)
    q.suelo_sw(172.5, 195.5, 8.6, 12.2, "ladrillo")
    kp = q.lote_sw("las_piedritas", 172.5, 195.5, 11.0, 3.7, "#8e5842", vid(23.0, "VPVWPV", 2.4, 0.5), d=12.0, material="ladrillo")
    kp.box(0.0, 23.0, 2.55, 2.75, 0.0, 2.8, "#5a3e2e", "slats")
    for xc in (0.4, 7.8, 15.2, 22.6):
        kp.box(xc - 0.1, xc + 0.1, 0.0, 2.55, 2.55, 2.75, "#4a3224", "slats", True)
    kp.calco(15.5, 3.3, 2.82, "gs_piedritas", 5.8, 1.65, luz=0.55)
    kp.calco(5.5, 3.15, 2.82, "gs_karu", 2.4, 1.15, luz=0.45)
    for xm in (4.0, 12.0, 18.5):
        mesa(kp, xm, 1.4)

    # Casas intermedias + Cerrajería Córdoba naranja (1401, s = 196.5..252.0, #055, #057 y #059)
    q.casa_sw("casa_tejas_1385", 196.5, 211.0, 3.3, BRICK, "WWDW", 10.0, 1.9, TILE, d=11.5, material="ladrillo")
    q.lote_sw("rustico_1395", 212.0, 221.0, 8.5, 2.9, PIEDRA, vid(9.0, "DW", 2.1), d=9.5)
    q.lote_sw("blanca_1399", 221.5, 231.5, 9.5, 3.3, WHITE, vid(10.0, "WDW", 2.25, 0.85), d=10.2)
    q.lote_sw("cerrajeria_1401", 232.0, 241.5, 10.0, 4.3, "#eb8a2c",
              fascia(9.5, "#f09a24", 2.65, 4.25, "gs_cerrajeria", 9.0, 0.22) + vid(9.5, "VPV", 2.5, 0.25), d=9.0)
    kc_ret = q.casa_sw("retirada_1415", 242.0, 252.5, 3.2, "#9e523c", "WDW", 9.5, 1.7, TILE, d=13.5, material="ladrillo")
    cerco(kc_ret, 0.0, 10.5, 4.0, 0.45, BRICK, "brick", 1.1, "#222428")

    # OKEY 2P + Galpón chapa gris grafito doble altura + Edificio blanco 2P Centro Financiero + casa + Race (s = 253..326, #049, #052, #054 y #055)
    q.lote_sw("okey", 253.0, 265.0, 11.5, 6.4, "#d6d9dd",
              fascia(12.0, "#383c42", 2.65, 3.7, "gs_okey", 7.2, 0.35)
              + vid(12.0, "VPV", 2.55, 0.15) + alto(12.0, 2, 4.1, 5.4, WHITE), d=9.2)
    q.suelo_sw(265.5, 286.0, 8.6, 12.5, "concrete")
    q.lote_sw("galpon_gris", 265.5, 286.0, 16.0, 7.2, "#464a50",
              [P(0.8, 6.2, 0.05, 4.0, "#7c8086", "garage", 1), P(7.0, 12.4, 0.05, 4.0, "#7c8086", "garage", 1)]
              + glass(13.5, 19.6, 0.1, 3.1, 3, DARK), d=11.8, material="chapa")
    q.lote_sw("centro_financiero", 286.5, 299.5, 11.5, 6.3, "#f1f2f0",
              [C(3.4, 3.05, "gs_financiero", 5.8, 0.22)] + vid(13.0, "VPVPV", 2.6, 0.2) + alto(13.0, 2, 4.0, 5.3, DARK), d=10.5)
    q.casa_sw("ladrillo_1465", 300.0, 310.0, 3.2, "#a6553e", "WDW", 9.5, 0.8, WHITE, d=12.0, material="ladrillo")
    # Showroom Menzi Almada / Equipamientos Race con marquesina sobre columnas blancas y autos (#049 y #052)
    q.suelo_sw(310.5, 326.5, 8.6, 15.0, "concrete")
    a_rc, b_rc, krc = q.eje_sw(310.5, 326.5, 14.2)
    q.lote_sw("menzi_race", 310.5, 326.5, 13.0, 5.2, "#383b40", vid(16.0, "VVPVV", 2.9, 0.15), d=14.2)
    krc.box(0.0, 16.0, 3.0, 5.3, 0.0, 3.6, WHITE, "plaster")
    krc.calco(8.0, 4.15, 3.64, "gs_race", 14.8, 2.2, luz=0.6)
    for xc in (0.4, 8.0, 15.6):
        krc.box(xc - 0.16, xc + 0.16, 0.0, 3.0, 3.25, 3.55, WHITE, "plaster", True)
    q.autos.append([krc.w(3.0, 1.7), krc.w(13.0, 1.7), 3, _yaw(a_rc, b_rc) + 90])


def _tramo_seguros_austral(q: Sur) -> None:
    """s = 327..410: Restaurante 2P con sombrillas, 3 cajas dobles (JGL, Lic. Bolaños, Seguros) y salas velatorias Casa D'Agostino."""
    # Casa 2P beige con restaurante rojo/negro en PB y 2 sombrillas blancas (#048 y #049)
    kr = q.lote_sw("resto_1499", 327.5, 341.0, 11.0, 6.1, "#dfd6c4",
                   [B(0, 13.5, 0.0, 3.0, 0, 0.15, "#23252a"), B(0, 13.5, 2.75, 3.05, 0, 1.8, "#c82428")]
                   + vid(13.5, "VPVPV", 2.65, 0.2, "#c82428") + alto(13.5, 2, 3.9, 5.1, "#4a3828"), d=10.5)
    for xs in (3.5, 8.5):
        mesa(kr, xs, 1.4)
        sombrilla(kr, xs, 1.4, WHITE)

    # 3 cajas comerciales modernas de doble altura (1501-1535): JGL, Lic. Pablo Bolaños y SEGUROS (#046 y #048)
    q.suelo_sw(341.5, 374.5, 8.6, 11.5, "concrete")
    q.lote_sw("jgl", 341.5, 351.5, 12.0, 5.8, "#2b2e33",
              [C(5.0, 4.3, "gs_jgl", 7.6, 0.2, 3.1)] + vid(10.0, "GPV", 2.7, 0.1), d=10.5)
    q.lote_sw("bolanos", 351.5, 362.5, 12.0, 5.8, "#191b1f",
              [B(0, 11.0, 3.2, 5.8, 0, 0.16, "#f4f5f6"), C(5.5, 3.1, "gs_bolanos", 9.6, 0.2, 5.2)] + vid(11.0, "VPV", 2.8, 0.1), d=10.5)
    ks = q.lote_sw("seguros", 362.5, 374.5, 12.0, 5.8, "#1a3566",
                   [C(6.0, 4.2, "gs_seguros", 8.4, 0.2, 3.2)] + vid(12.0, "VVPV", 2.8, 0.15, STEEL), d=10.5)
    ks.box(10.8, 11.5, 0.0, 2.7, 1.2, 1.5, "#1a3566", "metal", True)
    ks.calco(11.15, 1.35, 1.53, "gs_seguros_v", 0.65, 2.5, luz=0.5)
    q.arbol_sw(351.5, 9.2, "palm")
    q.arbol_sw(362.5, 9.2, "palm")

    # Salas velatorias Casa D'Agostino / Sepelios (1555-1575, esq. NO Pje. Austral, s = 375.5..402.0, #042, #044 y #046)
    q.suelo_sw(375.5, 402.0, 8.6, 22.0, "green")
    kd = q.eje_sw(375.5, 402.0, 9.2)[2]
    cerco(kd, 0.5, 17.5, 0.0, 0.35, BRICK, "brick", 1.25, "#1f2124")
    kd.calco(9.0, 1.1, 0.08, "gs_dagostino", 2.8, 0.75)
    # Dos muros ciegos de ladrillo visto con cartel SEPELIOS en el extremo NO (#046)
    kd.box(18.5, 22.5, 0.0, 2.7, -0.35, 0.0, "#a6553e", "brick", True)
    kd.box(23.5, 26.2, 0.0, 2.7, -0.35, 0.0, "#a6553e", "brick", True)
    kd.calco(20.5, 1.7, 0.05, "gs_sepelios", 3.6, 1.12)
    q.casa_sw("dagostino", 376.5, 392.0, 3.5, "#a6553e", "WWDWW", 9.5, 2.1, TILE, d=12.8, material="ladrillo")


def _tramo_durlock_kapa(q: Sur) -> None:
    """s = 424..510: MF Construcciones / Durlock (esq. SE Pje. Austral), obra 2P en construcción, Lubricentro y showroom KAPA."""
    # MF Construcciones / Durlock (s = 424.5..445.5, #038 y #042)
    kmf = q.lote_sw("mf_durlock", 424.5, 445.5, 12.5, 4.4, "#ecc226",
                    fascia(21.0, "#1c1e22", 2.9, 4.35, "gs_mf", 13.5, 0.28)
                    + [C(5.5, 1.65, "gs_durlock", 3.6, 0.14)] + vid(21.0, ".VPV.", 2.6, 0.35), d=9.2)
    costado(kmf, (21.0, 0), (21.0, -12.5), "#1c1e22", None, y=(2.9, 4.35), vano=((3.0, 6.0), (7.5, 10.5)))

    # Obra de 2 plantas en hormigón visto y ladrillo hueco cerámico naranja + contenedor gris (#035 y #038)
    kob = q.lote_sw("obra_1650", 447.0, 466.5, 11.0, 3.2, "#8d9094", vid(19.5, "G.G", 2.5), d=10.5)
    kob.box(0.5, 19.0, 3.2, 6.1, -10.5, -0.4, "#cc6838", "brick", True)
    for xc in (0.5, 6.5, 12.5, 18.7):
        kob.box(xc - 0.2, xc + 0.2, 3.2, 6.2, -0.5, -0.3, "#96999e", "concrete")
    kob.box(0.3, 19.2, 6.0, 6.25, -10.7, -0.2, "#96999e", "concrete")
    kob.box(12.0, 17.5, 0.0, 2.4, 0.6, 2.8, "#6a7075", "corrugated", True)

    # Lubricentro (1681, cenefa ancha de chapa blanca + lona negra, s = 467.5..484.0, #035)
    kl = q.lote_sw("lubricentro_1681", 467.5, 484.0, 12.0, 4.8, "#363a40",
                   [B(0, 16.5, 2.9, 4.75, 0, 0.45, "#eceee9", "corrugated")] + vid(16.5, "GGPV", 2.75, 0.1), d=11.0)
    kl.box(12.0, 16.4, 0.0, 2.2, 1.8, 1.95, "#23252a", "metal", True)
    kl.calco(14.2, 1.25, 1.98, "gs_lubricentro", 3.8, 1.45)

    # Showroom KAPA Instalaciones Sanitarias (1699, esq. NO Lisandro de la Torre, s = 484.5..500.5, #031 y #033)
    q.suelo_sw(484.5, 501.5, 8.6, 11.5, "concrete")
    kk = q.lote_sw("kapa", 484.5, 500.5, 9.0, 5.6, "#2c2f34",
                   [B(-0.4, 16.4, 4.15, 5.6, 0, 1.15, "#222428"),
                    B(-0.3, 1.5, 4.05, 4.18, 0, 1.1, "#eb6a1e"),
                    C(4.0, 3.35, "gs_kapa", 5.4, 0.22, 1.9)]
                   + [B(7.2 + i * 2.2, 9.2 + i * 2.2, 2.75, 3.95, 0, 0.12, "#ecc426" if i % 2 == 0 else "#bfc4ca") for i in range(4)]
                   + vid(16.0, "VVPV", 2.65, 0.15, "#3a3e44"), d=10.2)
    costado(kk, (0, -8.5), (0, 0), "#222428", "gs_kapa", 4.4, (3.2, 5.4), ((1.5, 7.0),))
    kk.luz(8.0, 4.0, 1.0, 18, "#fff2dc", 1.2, 0.2, 5.0)


def _tramo_deportivo_alem(q: Sur) -> None:
    """s = 525..785: Maderera, arco de ladrillo del Predio Deportivo, parque arbolado con quincho, paredón de afiches y muro negro/verde menta."""
    # Maderera esq. SE Lisandro de la Torre (s = 525.0..545.0, #031) + garita de colectivo
    q.suelo_sw(525.0, 705.0, 6.8, 38.0, "green")
    km = q.eje_sw(525.0, 546.0, 7.6)[2]
    parada(km, 13.5, 0.8)
    for xp in (3.0, 7.5, 11.5):
        km.box(xp, xp + 3.2, 0.0, 1.65, -8.5, -4.5, "#b68856", "slats", True)
    q.casa_sw("maderera", 527.0, 543.0, 3.4, "#d8d2c6", "GPV", 10.0, 1.7, TILE, d=18.5)
    km.calco(10.5, 3.05, -10.8, "gs_aserrados", 7.2, 1.1)

    # Acceso con arco semicircular de ladrillo visto al Predio Deportivo (1747, s = 547.0..566.0, #028)
    ka = q.eje_sw(547.0, 566.0, 8.2)[2]
    q.suelo_sw(548.0, 565.0, 6.8, 14.0, "lajas")
    murete(ka, 1.0, 6.2, 0.75, 0.0, "#1e58a6", "plaster")
    murete(ka, 12.8, 18.0, 0.75, 0.0, "#1e58a6", "plaster")
    for xp in (6.4, 12.6):
        ka.box(xp - 0.45, xp + 0.45, 0.0, 3.1, -0.45, 0.35, "#a6543e", "brick", True)
    arc_d = [(9.5 + 3.1 * math.cos(math.pi * i / 14), 3.0 + 2.1 * math.sin(math.pi * i / 14)) for i in range(15)]
    arc_in = [(9.5 - 2.45 * math.cos(math.pi * i / 14), 3.0 + 1.55 * math.sin(math.pi * i / 14)) for i in range(15)]
    ka.prof(arc_d + arc_in, -0.35, 0.25, "#a6543e", "brick")
    ka.box(13.4, 17.2, 1.1, 2.7, -1.2, -1.05, "#1c58a6", "metal")
    ka.calco(15.3, 1.9, -1.01, "gs_deportivo", 3.6, 1.48)

    # Parque muy arbolado (1760-1853, s = 567.0..705.0) con alambrado, portón ladrillo y gran quincho interior (#019-#026)
    kp = q.eje_sw(567.0, 705.0, 7.2)[2]
    for i in range(28):
        xf = 1.0 + i * 4.9
        kp.box(xf - 0.06, xf + 0.06, 0.0, 1.85, -0.2, -0.08, "#bfc2c6", "concrete")
    # Pilar de ladrillo/rojo en el acceso de 1825 (#022) y pabellón/quincho de chapa adentro (#026)
    kp.box(42.0, 43.2, 0.0, 2.2, -0.4, 0.2, "#b53c38", "brick", True)
    kp.box(76.0, 98.0, 2.7, 3.0, -22.0, -11.0, "#c8ccd0", "corrugated")
    hip(kp, 75.5, 98.5, -22.5, -10.5, 2.95, 4.5, 4.5, "#aeb4ba")
    for xc in (77.0, 84.0, 91.0, 97.0):
        for zc in (-21.0, -12.0):
            kp.box(xc - 0.18, xc + 0.18, 0.0, 2.7, zc - 0.18, zc + 0.18, "#7a4a38", "brick", True)
    for s_tr in range(572, 704, 13):
        q.arbol_sw(s_tr, 10.5 if (s_tr // 13) % 2 == 0 else 17.5, "tipa" if s_tr % 2 == 0 else "round")

    # Paredón blanco de 6 carteleras de afiches + largo muro negro con pilastras verde menta + garita + pórtico esmeralda (s = 706..786, #013-#016)
    kw = q.eje_sw(706.0, 786.0, 7.2)[2]
    # Tramo SE (x = 0..48 -> s = 786..738): muro negro con pilastras y cornisa verde menta (#6cc48e) + pórtico esmeralda en esquina Alem
    kw.box(0.0, 5.8, 0.0, 3.8, -4.5, 0.1, "#3aae5e", "plaster", True)
    kw.box(5.8, 48.0, 0.0, 0.55, -0.35, 0.05, PIEDRA, "piedra", True)
    kw.box(5.8, 48.0, 0.55, 2.85, -0.30, 0.0, "#26282b", "plaster", True)
    kw.box(5.8, 48.0, 2.85, 3.12, -0.35, 0.08, "#6cc48e", "plaster")
    for i in range(11):
        xp = 5.8 + i * 4.2
        kw.box(xp - 0.18, xp + 0.18, 0.55, 2.95, -0.34, 0.08, "#6cc48e", "plaster")
    # Techo largo de tejas coloniales que asoma detrás del muro + garita de colectivo adelante (#015)
    hip(kw, 8.0, 44.0, -11.0, -2.5, 2.8, 4.4, 3.6, TILE)
    parada(kw, 15.0, 1.2)
    # Tramo NO (x = 48.5..79.5 -> s = 737..706): paredón blanco con 6 marcos de afiches (#016)
    kw.box(48.5, 79.5, 0.0, 2.65, -0.30, 0.0, "#eceee9", "plaster", True)
    for i in range(6):
        xa = 50.5 + i * 4.8
        kw.calco(xa + 1.9, 1.4, 0.04, "gs_skay" if i % 2 == 0 else "gs_naranjax", 4.1, 1.75)


def _tramo_canchas_llano(q: Sur) -> None:
    """s = 814..922: Canchas de fútbol (esq. SE Alem), comedor verde/naranja, Coca-Cola, Muebles de Algarrobo y esquina del pino."""
    # Canchas de fútbol con arcos blancos y alambrado alto (s = 814.0..856.0, #011)
    q.suelo_sw(814.0, 856.0, 6.8, 36.0, "green")
    q.suelo_sw(814.0, 856.0, 6.8, 10.5, "dirt")
    kf = q.eje_sw(814.5, 855.5, 10.5)[2]
    for i in range(9):
        xf = 0.5 + i * 5.0
        kf.cyl(xf, 0.0, 0.0, 0.05, 4.6, "#7c8085", "metal")
    # Dos arcos de fútbol blancos enfrentados adentro
    for xg in (6.0, 34.0):
        kf.box(xg - 0.06, xg + 0.06, 0.0, 2.1, -15.5, -15.38, WHITE, "metal")
        kf.box(xg - 0.06, xg + 0.06, 0.0, 2.1, -9.5, -9.38, WHITE, "metal")
        kf.box(xg - 0.06, xg + 0.06, 2.04, 2.14, -15.5, -9.38, WHITE, "metal")
    q.arbol_sw(822.0, 30.0, "sauce")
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
    q.arbol_sw(986.0, 7.6, "palm")
    q.arbol_sw(944.0, 7.6, "palm")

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

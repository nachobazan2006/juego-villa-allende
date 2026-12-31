"""Vereda NE (numeración impar) de Av. Goycoechea Sur: desde GNC La Cañada (1267) hasta Cementerio Parque (2137).

Barceló (~2160) se arma en obras_goycoechea_sur._barcelo().
Izquierda a derecha de cada frente (x creciente en Obra) avanza de NO a SE (hacia números crecientes).
"""
from __future__ import annotations

import math

from obras import DARK, STEEL, WHITE, Obra
from obras_centro import alto, cajones, cerco, costado, fascia, pizarra, vid
from obras_goycochea import murete, parada, seto, terraza
from obras_goycoechea_sur import BRICK, BRICK_LT, CREAM, PIEDRA, TILE, G_ne, Sur
from obras_yrigoyen import B, C, P, awning, bars, glass, hip
from volumen import lona, marco


def _yaw(a, b) -> float:
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def _tramo_rotonda_disco(q: Sur) -> None:
    """s = 46..222: GNC La Cañada (1267), Baterías Marín (1289-1299), Supermercado Disco (1301-1357), Auto Express (1377) y Valkiria (1399)."""
    # --- GNC La Cañada / Bandera Blanca (1267, s = 47..73, #072 y #074): entrada ancha de asfalto que sube al fondo ---
    q.suelo_ne(63.5, 73.2, 8.2, 20.0, "green")
    q.suelo_ne(47, 73.2, 8.2, 34.0, "parking")
    k = q.eje_ne(47, 72.5, 9.0)[2]
    # Pilar blanco de medidores con remate escalonado y muretes bajos; la flecha SALIDA va en el del pasto
    k.box(0.4, 2.2, 0.0, 2.05, -0.3, 0.3, "#eceeec", "plaster", True)
    k.box(0.6, 2.0, 2.05, 2.35, -0.25, 0.25, "#f4f5f3", "plaster")
    k.box(0.65, 1.25, 0.35, 1.45, 0.3, 0.34, DARK, "metal")
    murete(k, 2.2, 4.6, 0.65, 0.1, WHITE)
    murete(k, 17.0, 24.8, 0.65, 0.1, WHITE)
    k.calco(18.2, 0.38, 0.12, "gs_salida", 1.5, 0.48)
    # Al fondo: marquesina baja naranja y roja con dos islas, caseta blanca y tanque
    k.box(3.0, 15.0, 3.3, 3.95, -17.5, -9.5, "#e8742a", "plain")
    k.box(2.9, 15.1, 3.95, 4.08, -17.6, -9.4, "#cf242a", "metal")
    for xc in (4.5, 13.5):
        for zc in (-16.6, -10.4):
            k.box(xc - 0.18, xc + 0.18, 0.0, 3.3, zc - 0.18, zc + 0.18, WHITE, "plaster", True)
        k.box(xc - 0.8, xc + 0.8, 0.0, 0.18, -15.4, -11.6, "#cfd2d6", "concrete")
        k.box(xc - 0.45, xc + 0.45, 0.18, 1.85, -14.2, -12.8, "#2658a6", "metal", True)
        k.box(xc - 0.40, xc + 0.40, 1.25, 1.65, -12.78, -12.73, "#e8edf2", "plain")
    k.luz(9.0, 3.2, -13.5, 18, "#eef4ff", 1.4, 0.3, 3.4)
    k.box(3.0, 15.5, 0.0, 3.6, -24.5, -18.5, WHITE, "plaster", True)
    k.box(5.0, 11.0, 0.4, 2.5, -18.48, -18.4, "#6f8291", "glass")
    k.cyl(17.2, 0.5, -20.0, 0.65, 2.4, WHITE, "metal")
    # Medianera derecha con gran cartel GNC LA CAÑADA y tótem alto
    k.box(24.6, 25.0, 0.0, 2.9, -18.0, -1.5, "#c5c8cc", "plaster", True)
    f_med = k.side((24.55, -2.0), (24.55, -13.0))
    f_med.calco(5.5, 1.75, 0.06, "gs_gnc_canada", 6.2, 2.2, luz=0.45)
    k.cyl(19.5, 0.0, -1.6, 0.18, 4.42, WHITE, "metal")
    k.hit(19.3, 19.7, 0.0, 3.0, -1.8, -1.4)
    k.box(18.1, 20.9, 4.4, 6.5, -1.75, -1.45, "#d63228", "plain")
    marco(k, 19.5, 5.45, 2.76, 2.06, -1.80, -1.40, "#eceeee", 0.05)          # caja de luz de dos caras
    k.box(18.36, 20.64, 4.86, 6.04, -1.45, -1.41, WHITE)
    k.calco(19.5, 5.45, -1.39, "gs_gnc_box", 2.2, 1.1, luz=0.65)
    k.box(18.36, 20.64, 4.86, 6.04, -1.79, -1.75, WHITE)
    k.calco(19.5, 5.45, -1.81, "gs_gnc_box", 2.2, 1.1, luz=0.65, back=True)
    for s_tr, d_tr in ((65.5, 13.0), (69.0, 15.5), (71.0, 11.5)):
        q.arbol_ne(s_tr, d_tr, "street")

    # --- Baterías Marín (1289-1299, s = 73.5..101.0, esquina NO de Leopoldo Lugones, #067 y #070): el local va casi sobre la vereda ---
    # Torre angosta 2P con garaje blanco a la izquierda + vivienda/local 1P gris claro con cartel en techo a la derecha
    k0 = q.lote_ne("marin_casa", 73.5, 81.0, 10.0, 6.1, "#c4c8cc",
                   [P(1.2, 4.4, 0.05, 2.45, "#eceee9", "garage", 1)] + glass(1.8, 4.2, 3.6, 4.9, 2, WHITE), d=9.0)
    k0.box(-0.1, 7.6, 5.85, 6.15, -0.1, 0.2, "#aeb3b8", "plaster")
    a_m, b_m, _ = q.eje_ne(81.2, 101.0, 8.75)
    w_m = math.dist(a_m, b_m)
    km = q.lote_ne("marin", 81.2, 101.0, 11.0, 3.8, "#e4e6e6",
                   [B(0, w_m, 3.45, 3.85, 0, 0.22, "#c8ccd0")] + vid(w_m, "WWDWV", 2.4, 0.95, WHITE, 0.8), d=8.75)
    bars(km, 0.8, 7.6, 0.95, 2.4, 0.14, "#eceee9", 0.22)
    # Zócalo amarillo gastado en la esquina con 'baterias' pintado y gran cartel sobre el techo
    km.box(12.5, w_m, 0.0, 0.9, 0.0, 0.10, "#d8c058", "plaster")
    km.calco(16.2, 0.46, 0.12, "gs_baterias_muro", 3.1, 0.72)
    km.box(12.2, w_m - 0.2, 3.8, 5.85, -0.35, -0.15, "#dfe3e8", "metal")
    km.calco(16.0, 4.82, -0.11, "gs_marin", 7.2, 2.0, luz=0.65)
    costado(km, (w_m, 0), (w_m, -11.0), "#b2b6bc", None, y=(3.45, 3.85), vano=((2.0, 4.2), (6.5, 8.8)))

    # --- Supermercado Disco (1301-1357, s = 116.5..175.5, #062 y #064) ---
    q.suelo_ne(116.5, 175.5, 8.3, 11.0, "green")
    q.suelo_ne(117.5, 175.5, 11.0, 35.0, "parking")
    a_d, b_d, kd = q.eje_ne(116.5, 175.5, 9.2)
    wd = math.dist(a_d, b_d)
    # Reja perimetral negra sobre murete gris con escalera peatonal (izq.) y rampa vehicular con pilares rojos (der.)
    for x0, x1 in ((0.5, 13.5), (18.0, 46.5), (54.5, wd - 0.5)):
        cerco(kd, x0, x1, 0.0, 0.55, "#b5b8bc", "concrete", 1.35, "#1f2124", 0.22)
    kd.calco(56.6, 1.25, 0.05, "gs_reinacarlota", 2.7, 1.15)
    # Escalera peatonal NO + tótem circular alto rojo DiSCO
    kd.stairs(13.8, 17.6, 0.6, -1.8, 0.45, 3, "#cfc9bd")
    kd.cyl(9.5, 0.0, -3.2, 0.28, 8.6, "#8d9298", "metal")
    kd.hit(9.2, 9.8, 0.0, 4.0, -3.5, -2.9)
    kd.box(9.2, 9.8, 8.4, 9.0, -3.35, -3.05, "#8d9298", "metal")
    for dz, bk in ((0.22, False), (-0.22, True)):
        kd.calco(9.5, 10.4, -3.2 + dz * 0.5, "gs_disco_totem", 4.2, 4.2, luz=0.8, back=bk)
    # Entrada vehicular SE con dos pilares/tótems verticales rojos ESTACIONAMIENTO
    for xp in (47.0, 54.0):
        kd.box(xp - 0.32, xp + 0.32, 0.0, 3.1, -0.35, 0.15, "#cf232a", "metal", True)
        kd.calco(xp, 1.58, 0.18, "gs_disco_est", 0.58, 2.7, luz=0.5)
    # Cocheras metálicas oscuras en la playa
    for x0, x1 in ((6.0, 26.0), (30.0, 45.0)):
        kd.box(x0, x1, 2.75, 2.95, -13.5, -4.5, "#2b2e33", "corrugated")
        for xc in (x0 + 0.5, (x0 + x1) * 0.5, x1 - 0.5):
            kd.box(xc - 0.08, xc + 0.08, 0.0, 2.75, -9.0, -8.84, "#34383e", "metal", True)
    # Nave principal de Disco (d = 26 m): blanca, franjas negras a la izquierda y alero oscuro
    kn = q.lote_ne("disco_nave", 133.0, 176.0, 22.0, 5.2, "#eceeee",
                   [B(1.5 + i * 4.6, 4.1 + i * 4.6, 0, 5.2, 0, 0.18, "#2a2d32") for i in range(3)]
                   + [B(0, 42.5, 4.95, 5.25, 0, 0.28, "#b6bac0"), B(14.5, 42.5, 3.3, 3.6, 0, 2.2, "#33363b", "metal")]
                   + glass(18.0, 32.0, 0.1, 3.2, 5, "#33373d")
                   + [C(25.0, 4.3, "gs_disco_totem", 1.4, 0.18, 1.4)], d=26.0)
    kn.luz(25.0, 3.2, 2.5, 22, "#fff2dc", 1.3, 0.25, 5.0)
    yaw_d = _yaw(a_d, b_d)
    q.autos.append([kd.w(8.0, -9.0), kd.w(24.0, -9.0), 6, yaw_d + 90])
    q.autos.append([kd.w(31.5, -9.0), kd.w(43.5, -9.0), 4, yaw_d + 90])
    q.arbol_ne(152.0, 11.5, "round")

    # --- Chalet comercial 1377 Auto Express (s = 176.5..192.0, #060) y su entrada de autos ---
    kc = q.lote_ne("autoexpress_1377", 176.8, 192.3, 10.5, 3.3, "#f1f0ec",
                   vid(10.4, "VVP", 2.4, 0.45, DARK) + [B(10.6, 15.4, 0.0, 3.3, 0, 0.05, "#a9adb0"), B(10.6, 15.4, 2.45, 3.25, 0, 0.28, "#8a8f94", "corrugated")]
                   + glass(10.9, 13.3, 0.85, 2.3, 2, WHITE) + [P(13.7, 14.9, 0.1, 2.3, WHITE, "door")]
                   + [C(12.9, 0.55, "gs_autoexpress", 2.3, 0.12)], d=11.0)
    terraza(kc, 0.0, 15.4, 1.8, 0.42, 3, "#cbc6bc")
    hip(kc, -0.3, 15.7, -10.8, 0.5, 3.25, 4.95, 3.8, TILE)
    q.suelo_ne(192.8, 197.0, 8.3, 22.0, "concrete")

    # --- Predio esquinero Valkiria (1399, s = 197.5..222.0, esq. NO Alfonsina Storni, #058) ---
    q.suelo_ne(197.5, 222.0, 8.3, 30.0, "green")
    kv = q.eje_ne(197.5, 222.0, 9.0)[2]
    for i in range(7):
        a0 = i * 3.5
        cerco(kv, a0 + 0.45, a0 + 3.5, 0.0, 0.72, "#ece6d8", "plaster", 1.15, "#232528")
        kv.box(a0, a0 + 0.45, 0.0, 1.85, -0.25, 0.2, "#efeadc", "plaster", True)
        if i in (5, 6):
            kv.ball(a0 + 0.22, 2.02, -0.02, 0.16, "#25282c", "metal")
    kv.calco(19.5, 1.2, -0.6, "gs_valkiria", 1.5, 0.62)
    for sp in (200.5, 204.5, 208.0, 212.5, 217.0):
        q.arbol_ne(sp, 12.2, "washingtonia")
    for sp in (202.5, 210.5, 219.5):
        q.arbol_ne(sp, 10.6, "santarita")
    # Salón al fondo con frontón triangular naranja vivo VALKIRIA y pérgola negra
    kv = q.eje_ne(202.0, 220.0, 9.0)[2]
    kv.box(2.5, 14.5, 0.0, 3.4, -24.0, -13.0, "#3a3836", "plaster", True)
    kv.prof([(2.2, 3.35), (14.8, 3.35), (8.5, 5.65)], -24.2, -12.8, "#e56a1e", "plaster")
    kv.face([[2.0, 3.3, -12.6], [8.5, 5.75, -12.6], [8.5, 5.75, -24.4], [2.0, 3.3, -24.4]], TILE, "roof_tiles")
    kv.face([[8.5, 5.75, -12.6], [15.0, 3.3, -12.6], [15.0, 3.3, -24.4], [8.5, 5.75, -24.4]], TILE, "roof_tiles")
    kv.calco(8.5, 4.32, -12.75, "gs_valkiria", 3.6, 1.45, luz=0.55)
    kv.box(3.0, 14.0, 2.75, 2.9, -13.0, -9.8, "#23252a", "metal")


def _tramo_storni_alto(q: Sur) -> None:
    """s = 236..406: Tira Red Acindar / Ferrocons / Amanogar / Buenos Días / Papa-Echo, Bridgestone, Alto Village y Los Eucaliptus."""
    # --- Tira comercial con amplia playa (1401-1459, s = 241..321.5, reemplaza way/1571491386, #051, #053 y #056) ---
    q.suelo_ne(238.0, 321.6, 8.2, 21.5, "parking")
    # 1. Red Acindar
    q.lote_ne("acindar", 241.5, 256.0, 16.0, 5.4, "#25282c",
              fascia(14.5, "#1b4448", 3.4, 5.2, "gs_acindar", 13.7, 0.3) + vid(14.5, "VVPVV", 3.1, 0.2), d=21.0)
    # 2. Ferrocons
    q.lote_ne("ferrocons", 256.0, 271.0, 16.0, 5.6, "#1c4850",
              fascia(15.0, "#1c4850", 3.3, 5.5, "gs_ferrocons", 9.5, 0.22) + vid(15.0, "VVPV", 3.0, 0.2), d=21.0)
    # 3. Amanogar
    q.lote_ne("amanogar", 271.0, 284.5, 16.0, 4.9, "#a63d34",
              fascia(13.5, "#f4f4f2", 3.3, 4.5, "gs_amanogar", 8.8, 0.25)
              + [P(0.8, 6.4, 0.1, 3.0, "#9aa0a6", "shutter", 2), awning(7.0, 12.8, 3.0, "#c92b27")] + glass(7.2, 12.6, 0.15, 2.85, 3), d=21.0)
    # 4. Supermercado Buenos Días + tótem en vereda
    kb = q.lote_ne("buenosdias", 284.5, 301.0, 18.0, 5.1, "#f2f4f6",
                   [B(0, 16.5, 3.3, 4.3, 0, 0.25, "#2484c6"), C(8.25, 3.8, "gs_buenosdias", 7.4, 0.28)]
                   + vid(16.5, "VVPPVV", 2.9, 0.2, "#2f9c96"), d=21.0)
    kb.cyl(12.6, 0.0, 10.8, 0.18, 5.6, "#8d9298", "metal")
    kb.hit(12.4, 12.8, 0.0, 3.0, 10.6, 11.0)
    kb.box(11.0, 14.2, 4.5, 5.8, 10.65, 10.95, WHITE, "plain")
    kb.calco(12.6, 5.15, 10.98, "gs_buenosdias", 3.1, 1.15, luz=0.65)
    # 5. Maquinarias Oregon / Miguel Ángel Papa 50 / Echo (pórtico naranja vivo)
    q.lote_ne("papa_echo", 301.0, 314.5, 16.0, 5.0, "#24272c",
              [B(0, 13.5, 2.8, 3.2, 0, 0.45, "#ef6a1c"), B(0, 0.8, 0, 3.2, 0, 0.45, "#ef6a1c"),
               B(6.35, 7.15, 0, 3.2, 0, 0.45, "#ef6a1c"), B(12.7, 13.5, 0, 3.2, 0, 0.45, "#ef6a1c"),
               C(2.3, 4.05, "gs_oregon", 3.9, 0.22), C(6.75, 4.05, "gs_papa", 4.2, 0.24), C(11.2, 4.05, "gs_echo", 3.9, 0.22)]
              + vid(13.5, "VPVPV", 2.75, 0.2), d=21.0)
    # 6. Local rojo extremo SE de la tira
    q.lote_ne("tira_rojo", 314.5, 321.4, 15.0, 4.8, "#c82828",
              [B(0, 6.9, 3.3, 4.8, 0, 0.2, "#585c62")] + vid(6.9, "VPV", 2.8, 0.2), d=21.0)
    a_t, b_t, kt = q.eje_ne(243.0, 320.0, 14.6)
    q.autos.append([kt.w(4.0, 0.0), kt.w(72.0, 0.0), 13, _yaw(a_t, b_t) + 90])
    for s_tr, ty in ((246.0, "street"), (257.0, "pindo"), (270.0, "round"), (286.0, "pindo"), (301.0, "street"), (314.0, "pindo")):
        q.arbol_ne(s_tr, 9.6, ty)

    # --- Gomería Bridgestone (1499, s = 322..333, #047 y #050) ---
    q.suelo_ne(321.8, 333.2, 8.3, 23.0, "concrete")
    kbs = q.lote_ne("bridgestone", 322.0, 333.0, 15.0, 5.4, "#e6e8ea",
                    fascia(11.0, "#cfd3d8", 4.2, 5.3, "gs_bridgestone", 9.0, 0.3)
                    + [B(0.4, 7.2, 2.5, 4.2, 0, 0.15, "#cf232a"), P(0.6, 7.0, 0.05, 2.5, "#22252a", "garage", 2),
                       P(7.6, 10.6, 0.05, 2.8, "#26292e", "glass", 2)], d=23.0)
    kbs.box(0.5, 1.7, 0.0, 5.2, 13.2, 13.5, "#cf232a", "metal", True)
    kbs.calco(1.1, 4.3, 13.53, "gs_bridge_b", 1.1, 1.5, luz=0.6)

    # --- Centro Comercial Alto Village (1501-1535, s = 333.5..380, reemplaza way/1571491387, #043, #045 y #047) ---
    q.suelo_ne(333.4, 386.6, 8.3, 12.8, "parking")
    a_av, b_av, kav = q.eje_ne(333.6, 380.0, 12.6)
    wav = math.dist(a_av, b_av)
    e = wav / 36.0
    det_av = [
        # Alero metálico claro corrido y cinta de ventanas de la planta alta
        B(-0.2, wav + 0.2, 5.15, 6.25, 0.0, 1.45, "#c6cbd0", "metal"),
        B(6.3 * e, wav, 3.95, 4.95, 0.0, 0.10, "#5d6f7c", "glass"),
        # 1. NELSON (azul marino doble altura)
        B(0.0, 6.0 * e, 0.0, 5.15, 0.0, 0.25, "#1b2e59"),
        C(3.0 * e, 3.85, "gs_nelson", 5.6, 0.28),
        # 2. ABIERTO PM 24 HS
        B(6.0 * e, 11.8 * e, 2.75, 3.65, 0.0, 0.32, "#a81d4e"),
        C(8.9 * e, 3.2, "gs_abierto_pm", 5.2, 0.35),
        # 3. FARMACIA 24 Hs. del Milagro
        B(11.8 * e, 18.2 * e, 2.75, 3.75, 0.0, 0.32, "#b02062"),
        C(15.0 * e, 3.25, "gs_delmilagro", 5.8, 0.35),
        # 4. ANDREANI
        B(18.2 * e, 25.0 * e, 2.75, 3.70, 0.0, 0.32, "#cf232a"),
        C(21.6 * e, 3.22, "gs_andreani", 6.0, 0.35),
        # 5. iptel y otro local celeste
        B(25.0 * e, 30.8 * e, 2.75, 3.70, 0.0, 0.32, "#ef6c1e"),
        C(27.9 * e, 3.22, "gs_iptel", 5.4, 0.35),
        B(30.8 * e, wav, 2.75, 3.70, 0.0, 0.32, "#58a9d6"),
    ] + vid(wav, "VPVPVPVPVPVPV", 2.7, 0.15, "#3a3e44")
    q.lote_ne("altovillage", 333.6, 380.0, 16.0, 6.2, "#dfe2e6", det_av, d=12.6)
    kav.luz(wav * 0.5, 4.9, 1.0, 22, "#fff2dc", 1.35, 0.25, 5.5)
    # Tótem alto gris ALTO VILLAGE en la punta NO de la playa
    kav.box(0.8, 3.0, 0.0, 7.6, 2.75, 3.25, "#bfc4ca", "metal", True)
    kav.calco(1.9, 6.75, 3.28, "gs_altovillage", 2.2, 1.25, luz=0.7)
    for idx, sgn in enumerate(("gs_nelson", "gs_andreani", "gs_delmilagro", "gs_iptel")):
        yy = 5.4 - idx * 0.85
        kav.calco(1.9, yy, 3.28, sgn, 1.85, 0.52, luz=0.5)
    # Repuestos LANDI: edificio oscuro con frontón rojo y árbol adelante (#043 y #045)
    kl = q.lote_ne("landi", 380.6, 386.2, 14.0, 6.0, "#4b3f3d",
                   fascia(5.6, "#f4f5f6", 2.75, 3.7, "gs_landi", 5.2, 0.28)
                   + [awning(0.2, 5.4, 2.7, "#1e2024")] + vid(5.6, "VP", 2.55, 0.2) + alto(5.6, 2, 4.1, 5.3, DARK, 1.2), d=14.0)
    kl.prof([(0.0, 5.95), (5.6, 5.95), (2.8, 7.3)], -0.5, 0.1, "#b5302c", "plaster")
    q.arbol_ne(383.5, 10.4, "round")

    # --- Pasaje Los Eucaliptus (1555, #043): de tierra, sobre la traza que da OSM (s = 387..393), entre pilares de piedra ---
    q.suelo_ne(386.8, 393.6, 8.3, 27.0, "dirt")
    q.suelo_ne(393.6, 406.6, 8.3, 20.0, "green")
    ke = q.eje_ne(384.4, 406.4, 9.0)[2]
    for x0 in (0.2, 9.8):
        murete(ke, x0, x0 + 2.0, 0.65, 0.0, PIEDRA, "piedra")
        ke.ball(x0 + 1.0, 0.88, -0.1, 0.16, WHITE)
    ke.box(9.9, 11.7, 0.65, 1.65, -0.5, -0.35, "#3b3e42", "plaster", True)
    ke.calco(10.8, 1.15, -0.32, "gs_eucaliptus", 1.6, 0.88)
    cerco(ke, 12.0, 21.8, 0.0, 0.35, WHITE, "plaster", 1.3, "#5a5e63", 0.3)
    q.arbol_ne(397.0, 13.0, "eucalipto")
    q.arbol_ne(402.5, 14.0, "eucalipto")


def _tramo_austral_argentina(q: Sur) -> None:
    """s = 407..510: Obra 1575, Casa 1601 con afiches, Cloro Super (1631), Chalets 1661, 1683 y esquina Av. Argentina 1699."""
    # Obra bloques grises 1575 + casa blanca losa plana 1601 con bastidor de afiches (#039 y #041)
    q.lote_ne("obra_1575", 407.0, 415.5, 9.0, 4.4, "#9ea2a6", vid(8.5, "GW", 2.4), d=11.0)
    k16 = q.lote_ne("afiches_1601", 415.5, 428.0, 9.5, 3.3, "#EAE8E2", vid(12.5, "WDW", 2.3, 0.9), d=10.5)
    k16.box(0.2, 12.2, 0.0, 2.25, 1.5, 1.65, "#2b2e33", "metal", True)
    for xp in (3.2, 9.1):
        k16.calco(xp, 1.15, 1.68, "gs_skay", 5.4, 2.1)
    q.arbol_ne(419.0, 7.6, "street")

    # Cloro Super (1631, s = 431.0..449.0, ladrillo visto rojizo con rejas negras y cartel azul pileta, #037 y #039)
    q.suelo_ne(428.0, 431.5, 8.2, 20.0, "concrete")
    kc = q.lote_ne("cloro_super", 431.5, 449.0, 11.5, 3.6, "#a85842",
                   glass(1.2, 6.2, 0.85, 2.45, 3) + glass(8.4, 14.8, 0.85, 2.45, 3)
                   + [P(14.8, 16.2, 0.35, 2.45, DARK, "door"), C(3.8, 3.95, "gs_cloro", 4.6, 0.16, 1.7)],
                   d=8.8, material="ladrillo")
    kc.box(0.6, 6.6, 3.2, 4.75, -0.2, 0.12, "#1f82c4")
    bars(kc, 1.2, 6.2, 0.85, 2.45, 0.14, "#1e2024", 0.22)
    bars(kc, 8.4, 14.8, 0.85, 2.45, 0.14, "#1e2024", 0.22)
    costado(kc, (0, -9.0), (0, 0), "#1f82c4", "gs_cloro", 3.6, (3.1, 4.5), ((2.0, 6.5),))
    q.arbol_ne(440.0, 22.0, "cedro")

    # Casa 1661 con terraza elevada de ladrillo (#037)
    kh = q.casa_ne("casa_1661", 451.0, 467.5, 3.2, BRICK_LT, "WWDW", 9.5, 1.7, "#58605c", d=12.0, material="ladrillo")
    terraza(kh, 0.5, 15.8, 2.4, 0.55, 4, "#b66852")

    # Última casa antes de Av. Argentina (s = 475..487), sobre muro de piedra gris oscura con reja y escalera (#032 y #034)
    q.suelo_ne(468.5, 489.0, 8.3, 24.0, "green")
    kp = q.eje_ne(468.5, 489.0, 8.8)[2]
    cerco(kp, 0.3, 9.8, 0.0, 0.95, "#636568", "piedra", 1.0, "#232528")
    cerco(kp, 13.0, 20.2, 0.0, 0.95, "#636568", "piedra", 1.0, "#232528")
    kp.stairs(9.8, 13.0, 0.1, -1.8, 0.95, 5, "#8c8e90")
    q.casa_ne("chalet_1683", 474.6, 487.2, 3.5, "#efece4", "VPDV", 9.5, 2.0, TILE, d=13.5)
    q.arbol_ne(471.0, 11.5, "cedro")

    # Av. Argentina entra en diagonal (s = 495..520). En los datos de OSM le falta el último tramo: acá va sólo el asfalto.
    a_ar, b_ar = (883.6, 1536.5), (904.6, 1476.5)
    ln = math.dist(a_ar, b_ar)
    ux, uz = (b_ar[0] - a_ar[0]) / ln, (b_ar[1] - a_ar[1]) / ln
    lado = lambda p, m: [round(p[0] - uz * m, 2), round(p[1] + ux * m, 2)]
    q.suelo.append({"k": "parking", "tras_vereda": False, "borde": None, "p": [lado(a_ar, -4.5), lado(b_ar, -4.5), lado(b_ar, 4.5), lado(a_ar, 4.5)]})
    # Tapita de asfalto en la punta del tramo que sí está en OSM
    Obra((900.4, 1477.9), (0.956, 0.29), q.bag).box(0.0, 7.5, 0.0, 0.025, 0.0, 4.2, "#cfcfd2", "asphalt")
    for m0, m1 in ((-6.7, -4.5), (4.5, 6.7)):
        q.suelo.append({"k": "concrete", "tras_vereda": True, "borde": None, "p": [lado(a_ar, m0), lado(b_ar, m0), lado(b_ar, m1), lado(a_ar, m1)]})


def _tramo_lagarez_monoblocks(q: Sur) -> None:
    """s = 525..731: Esquina 1709 + garita, Complejo Lagarez / Todo Suspensión (1731), jardines 1747, chalet 1821 y Monoblocks #1 y #2."""
    # Esquina SE Av. Argentina (1709, s = 525.5..545.5, #030) + parada de colectivo
    q.suelo_ne(525.0, 545.5, 6.8, 22.0, "green")
    k09 = q.eje_ne(525.5, 545.5, 7.6)[2]
    cerco(k09, 0.4, 19.4, 0.0, 0.55, CREAM, "plaster", 1.35, "#222428")
    parada(k09, 6.2, 0.35)
    q.casa_ne("casa_1709", 528.0, 543.5, 3.3, "#efe8d4", "WDW", 9.5, 1.8, TILE, d=14.5)
    q.arbol_ne(527.0, 10.2, "cipres")
    q.arbol_ne(540.0, 10.2, "cipres")

    # Complejo Lagarez 1731 / ts Todo Suspensión (s = 546.5..576.5, 2 plantas ladrillo visto + playón, #029)
    q.suelo_ne(546.5, 576.5, 6.8, 9.6, "concrete")
    a_ts, b_ts, _ = q.eje_ne(547.0, 576.0, 9.2)
    wts = math.dist(a_ts, b_ts)
    kts = q.lote_ne(
        "todo_suspension", 547.0, 576.0, 13.0, 6.7, "#a85740",
        [B(i * wts / 4 - 0.2, i * wts / 4 + 0.2, 0, 6.7, 0, 0.2, "#944a35", "brick") for i in range(5)]
        + [C(3.6, 5.95, "gs_lagarez", 4.6, 0.22),
           C(wts * 0.50, 1.45, "gs_corven", 8.0, 0.16)]
        + glass(0.8, wts * 0.24, 3.6, 5.2, 2) + glass(wts * 0.76, wts - 0.8, 3.7, 5.1, 2, WHITE)
        + vid(wts, "VVPVVPV", 2.8, 0.2, "#e0b826"),
        d=9.2, material="ladrillo",
    )
    lona(kts, "gs_todosusp", wts * 0.5, 4.55, 10.6, 2.6, 0.2, "#f3f4f2")
    kts.luz(wts * 0.5, 3.1, 1.2, 16, "#ffe4b5", 1.1, 0.2, 5.5)

    # Dos lotes parquizados amplios 1741-1747 (#027)
    q.suelo_ne(577.5, 620.5, 6.8, 28.0, "green")
    k47 = q.eje_ne(578.0, 620.0, 7.6)[2]
    cerco(k47, 0.4, 20.5, 0.0, 0.5, PIEDRA, "piedra", 1.25, "#7d8288")
    cerco(k47, 21.0, 41.5, 0.0, 0.45, BRICK, "brick", 1.25, "#2f6a42")
    q.casa_ne("chalet_1741", 581.0, 596.0, 3.3, WHITE, "WDWW", 9.5, 1.9, TILE, d=19.0)
    # Chalet colonial de piedra y tejas 1821, antes de Romano Rolland (s = 605..620, #025)
    k21 = q.casa_ne("chalet_1821", 605.0, 619.6, 3.3, PIEDRA, "WWDWW", 10.0, 1.8, TILE, d=12.5)
    k21.prof([(5.0, 3.3), (10.0, 3.3), (9.4, 4.1), (7.5, 4.55), (5.6, 4.1)], -0.4, 0.35, "#e2c2b6", "plaster")
    for xc in (4.6, 6.4, 8.4, 10.2):
        k21.box(xc - 0.18, xc + 0.18, 0.0, 2.6, 1.5, 1.86, PIEDRA, "piedra", True)
    k21.face([[4.2, 2.55, 2.1], [10.6, 2.55, 2.1], [10.6, 3.3, 0.0], [4.2, 3.3, 0.0]], TILE, "roof_tiles")
    for sc in (585.0, 598.0, 603.0):
        q.arbol_ne(sc, 11.2, "cedro" if sc < 600 else "tall")

    # Monoblock #2 (1823, s = 636..660, 4 pisos salmón con torre cilíndrica a la IZQUIERDA, en la esquina de Rolland, #023)
    q.suelo_ne(634.0, 676.0, 6.8, 24.0, "green")
    _monoblock(q, "monoblock2", 640.0, 660.5, torre_izq=True, d=7.6, col="#d99c80")

    # Dúplex amarillo vivo y dúplex verde oscuro, llegando a Margarita Ricardi (#021 y #023)
    q.lote_ne("duplex_bicolor", 662.6, 667.3, 9.5, 5.8, "#e6be2e",
              vid(4.7, "DW", 2.3, 0.8) + alto(4.7, 2, 3.4, 4.7, DARK, 1.2), d=9.6)
    ksg = q.lote_ne("duplex_salvia", 667.3, 672.0, 9.5, 5.7, "#34503c",
                    vid(4.7, "WD", 2.3, 0.8) + alto(4.7, 2, 3.4, 4.7, WHITE, 1.2), d=9.6)
    ksg.cyl(3.6, 4.4, 0.05, 0.42, 0.08, "#2b3238")
    ksg.face([[0.0, 2.5, 1.3], [2.6, 2.5, 1.3], [2.6, 3.0, 0.0], [0.0, 3.0, 0.0]], TILE, "roof_tiles")

    # Entre Margarita Ricardi (s=682.6) y Córdoba (s=737.1): casas 2P blancas y Monoblock #1 (1883, #018 y #021)
    q.suelo_ne(689.0, 730.5, 6.8, 24.0, "green")
    q.casa_ne("casa_ricardi_se", 689.5, 700.5, 5.8, "#2f6272", "WDW", 9.5, 1.6, TILE, arriba=2, d=9.5)
    kc2 = q.casa_ne("casa_blanca_1875", 701.5, 712.5, 5.9, WHITE, "WWD", 9.5, 0.0, TILE, arriba=2, d=10.0)
    cerco(kc2, 0.0, 11.0, 2.2, 0.5, WHITE, "plaster", 1.2, "#222428")
    # Monoblock #1 (1883, s = 713.5..729.5, 4 pisos ocre con torre cilíndrica a la DERECHA/SE sobre Córdoba, #017 y #018)
    _monoblock(q, "monoblock1", 713.5, 729.5, torre_izq=False)


def _monoblock(q: Sur, name: str, s0: float, s1: float, torre_izq: bool, d: float = 10.8, col: str = "#b88c68") -> None:
    """Edificio colectivo de 4 plantas ocre/salmón con persianas verdes, parapeto calado y torre cilíndrica lateral."""
    a, b, _ = q.eje_ne(s0, s1, d)
    w = math.dist(a, b)
    det = [B(0, w, 0.0, 0.6, 0, 0.08, BRICK, "brick"), B(0, w, 12.2, 13.0, 0, 0.16, "#a67c5c")]
    for fl in range(4):
        y0 = 0.9 + fl * 2.85
        medio = ((w * 0.5 - 2.4, 1.7, True), (w * 0.5 + 0.7, 1.7, True)) if w > 18 else ()
        for xw, ww, shut in ((1.0, 1.7, True), (3.8, 1.0, False), *medio, (w - 4.8, 1.0, False), (w - 2.7, 1.7, True)):
            if shut:
                det.append(P(xw, xw + ww, y0, y0 + 1.45, "#364d36", "shutter", 2))
            else:
                det += glass(xw, xw + ww, y0 + 0.15, y0 + 1.35, 1, DARK)
    km = q.lote_ne(name, s0, s1, 13.5, 12.4, col, det, d=d)
    xt = -1.35 if torre_izq else w + 1.35
    km.cyl(xt, 0.0, -5.5, 1.85, 14.0, "#9e8b7a", "concrete")
    km.hit(xt - 1.8, xt + 1.8, 0.0, 14.0, -7.3, -3.7)
    murete(km, -0.5, w + 0.5, 0.45, min(2.8, d - 7.0), PIEDRA, "piedra")


def _tramo_cordoba_delcid(q: Sur) -> None:
    """s = 743..906: El Arriero (1899), Pollo a la Leña / Radiadores Pino (1923), La Huevería (1959), Allocco / Ferremar / Forrajería (1977) y La Previa (1999)."""
    # Carnicería y verdulería amarilla El Arriero / Todo Cerdo (esq. SE Córdoba, s = 743.5..755.5, #017)
    ka = q.lote_ne("el_arriero", 743.5, 755.5, 10.5, 3.8, "#e6c66e",
                   [B(-0.3, 12.3, 3.55, 3.9, 0, 0.45, "#aeb2b6", "concrete"),
                    C(3.2, 3.05, "gs_todocerdo", 4.2, 0.16), C(8.6, 3.05, "gs_arriero", 5.2, 0.16)]
                   + vid(12.0, "DPVD", 2.35, 0.3), d=7.8)
    for xp in (1.5, 4.6, 7.8, 10.6):
        pizarra(ka, xp, 0.55, "gs_piz_carne", 1.15, 1.45)
    # Chimenea industrial a franjas rojas y blancas detrás por calle Córdoba (#017)
    for i in range(6):
        ka.cyl(2.0, i * 1.6, -12.0, 0.65, 1.6, "#cf2828" if i % 2 == 0 else WHITE, "plaster")

    # Radiadores Pino, lote retirado, Pollo a la Leña y local salmón (1923, s = 756.5..796.0, #014)
    q.lote_ne("obleas_gnc", 755.8, 761.6, 8.0, 3.2, "#e9cf3a",
              [B(0, 5.8, 0.0, 0.8, 0, 0.06, "#2f8a4a"), B(0, 5.8, 2.45, 3.2, 0, 0.15, "#2f8a4a"), C(2.9, 2.82, "gs_obleas", 5.2, 0.17)]
              + vid(5.8, "VP", 2.35, 0.9, WHITE), d=7.8)
    q.lote_ne("radiadores_pino", 762.2, 769.7, 9.5, 3.5, "#d8dad8",
              [P(0.8, 5.2, 0.05, 2.5, "#9c3234", "garage", 2), C(3.4, 3.0, "gs_radiadores", 3.6, 0.14)], d=7.8)
    kp = q.lote_ne("pollo_lena", 774.4, 785.6, 10.0, 3.6, "#d95632",
                   [B(0, 1.2, 0, 3.6, 0, 0.15, "#5d3f82"), C(6.2, 3.0, "gs_pollo_lena", 4.4, 0.16)]
                   + vid(11.5, "PVW", 2.35, 0.5), d=8.5)
    for xc in (1.6, 2.6, 7.4):
        kp.cyl(xc, 3.5, -3.5, 0.22, 2.4, "#b4b8bc", "metal")
    pizarra(kp, 4.2, 0.9, "gs_piz_carne", 0.75, 1.1)

    # Cartelera celeste larga (s = 786..800) con la garita de Alem adelante
    kc = q.eje_ne(786.4, 800.0, 8.6)[2]
    kc.box(0.0, 13.4, 0.35, 3.5, -0.18, 0.0, "#f1f4f5", "metal", True)
    kc.box(0.0, 13.4, 0.0, 0.35, -0.14, -0.04, "#8f9499", "corrugated")
    kc.calco(6.7, 1.95, 0.03, "gs_personal", 13.0, 2.85, luz=0.35)
    for i in range(5):
        kc.box(0.3 + i * 3.15, 0.45 + i * 3.15, 0.0, 3.4, -0.5, -0.36, "#6d7277", "metal")
    parada(kc, 4.2, 1.1)
    kc.box(4.0, 8.5, 2.45, 2.62, 0.8, 2.65, "#e0b020", "metal")
    kc.box(4.0, 8.5, 2.62, 2.70, 0.75, 2.70, "#2b2d31", "metal")

    # Nuevo Look, ladrillo y tejas (s = 804.5..819) + edificio terracota 2P La Huevería / Tacos (1959) + ladrillo arena (#012)
    knl = q.casa_ne("nuevo_look", 804.6, 818.8, 3.3, "#9e5540", "VPVW", 10.0, 1.9, TILE, d=9.8, material="ladrillo")
    knl.box(1.2, 9.2, 2.45, 3.25, 0.0, 0.16, "#17181b")
    knl.calco(5.2, 2.85, 0.18, "gs_nuevolook", 7.6, 0.76, luz=0.4)
    kh2 = q.lote_ne("hueveria_1959", 819.5, 832.5, 11.0, 6.2, "#9c3b36",
                    [C(3.2, 2.85, "gs_hueveria", 4.4, 0.16), awning(0.4, 6.0, 2.5, "#2458a6", "#ecd836")]
                    + vid(13.0, "VPDV", 2.4) + alto(13.0, 2, 3.7, 5.0, WHITE), d=9.5)
    kh2.box(6.5, 12.8, 2.55, 2.95, 0.0, 2.4, "#1e2024", "metal")
    kh2.calco(9.65, 2.78, 2.44, "gs_tacos", 4.4, 0.95, luz=0.55)
    q.suelo_ne(818.5, 843.0, 6.8, 10.0, "concrete")
    q.lote_ne("ladrillo_arena", 833.0, 843.5, 10.5, 4.9, "#bfa58a",
              [B(0, 10.5, 4.55, 4.95, 0, 0.22, "#a88f75")] + vid(10.5, "VPVPV", 2.6, 0.35), d=9.5, material="ladrillo")

    # Taller Allocco (1977) + Ferremar + Forrajería Pupy Food / Nutribon con 4 banderas (s = 844.0..883.0, #010)
    q.lote_ne("taller_allocco", 844.0, 856.5, 12.0, 4.4, "#e8eaec",
              fascia(12.5, "#f4f5f7", 2.7, 4.2, "gs_allocco", 11.6, 0.24)
              + [P(0.6, 2.2, 0.05, 2.4, DARK, "door"), P(2.8, 11.8, 0.05, 2.6, "#484c52", "garage", 2)], d=8.5)
    kf = q.lote_ne("ferremar", 856.5, 869.5, 13.0, 4.8, "#cf2e28",
                   fascia(13.0, "#e0322c", 2.75, 4.55, "gs_ferremar", 12.4, 0.38) + vid(13.0, "PVPV", 2.6, 0.2), d=8.5)
    q.suelo_ne(856.5, 869.5, 6.8, 8.8, "ladrillo")
    kf.box(1.5, 8.5, 0.12, 1.02, 1.4, 1.55, "#dc322c", "metal", True)
    kf.calco(5.0, 0.58, 1.58, "gs_ferreteria", 4.6, 0.92)
    # Galpón parabólico forrajería con 4 banderas en el techo (#009 y #010)
    kpup = q.lote_ne("forrajeria_pupy", 869.5, 883.0, 15.0, 5.2, "#34383e",
                     fascia(13.5, "#23252a", 2.8, 5.0, "gs_pupy", 12.6, 0.22) + vid(13.5, "VVPV", 2.65, 0.2), d=8.5)
    arc_p = [(6.75 - 6.75 * math.cos(math.pi * i / 10), 5.0 + 1.45 * math.sin(math.pi * i / 10)) for i in range(11)]
    kpup.prof([(0, 5.0)] + arc_p + [(13.5, 5.0)], -15.0, -0.1, "#7d8882", "corrugated")
    for idx, fcol in enumerate(("#2b72c6", WHITE, "#d62828", "#ef7a1e")):
        xf = 2.0 + idx * 3.1
        kpup.cyl(xf, 5.2, 0.05, 0.03, 1.9, STEEL, "metal")
        kpup.box(xf + 0.03, xf + 0.95, 6.45, 7.05, 0.04, 0.07, fcol)

    # Local blanco + esquina lila 'la previa' (esq. NO Del Cid, s = 883.5..906.0) + galpón Ferrucci Mármoles adentro (#009)
    q.lote_ne("local_blanco_1991", 883.5, 891.0, 10.0, 3.8, "#e8eae8", vid(7.5, "VP", 2.5, 0.3, DARK), d=8.0)
    klp = q.lote_ne("la_previa", 891.0, 906.0, 11.5, 4.8, "#9b8da8",
                    [B(0, 15.0, 3.8, 4.2, 0, 0.12, DARK), C(7.5, 3.15, "gs_laprevia", 2.6, 0.18, 1.5)]
                    + vid(15.0, "VPV", 2.65, 0.35, DARK), d=7.6)
    costado(klp, (15.0, 0), (15.0, -11.5), None, "gs_laprevia", 2.4, (2.7, 4.0), ((2.5, 7.5),))
    # Galpón parabólico Ferrucci Mármoles retirado sobre calle Del Cid
    klp.box(4.0, 14.8, 0.0, 4.6, -28.0, -16.0, "#dcded9", "plaster", True)
    arc_f = [(9.4 - 5.4 * math.cos(math.pi * i / 10), 4.6 + 1.3 * math.sin(math.pi * i / 10)) for i in range(11)]
    klp.prof([(4.0, 4.6)] + arc_f + [(14.8, 4.6)], -28.0, -16.0, "#9ea4a8", "corrugated")
    f_fer = klp.side((14.8, -16.0), (14.8, -28.0))
    f_fer.calco(6.0, 3.2, 0.08, "gs_ferrucci", 6.5, 2.1)


def _tramo_emun_cementerio(q: Sur) -> None:
    """s = 919..1038: Complejo de pádel EMUN (2013-2121) y Cementerio Parque Lomas de Villa Allende (2137)."""
    # --- EMUN Pádel (s = 919..945, #005 y #007) ---
    q.suelo_ne(919.0, 945.6, 6.8, 52.0, "green")
    ke = q.eje_ne(919.5, 945.5, 7.4)[2]
    # Dos pilares negros de acceso (2013), cerco vivo y gran cartel azul EMUN
    for xp in (3.0, 7.2):
        ke.box(xp - 0.35, xp + 0.35, 0.0, 1.65, -0.35, 0.25, "#23262a", "plaster", True)
    seto(ke, 12.0, 25.4, -0.3, 1.8)
    ke.box(14.5, 23.0, 2.6, 5.3, -1.6, -1.35, "#1b64b0", "metal")
    ke.calco(18.75, 3.95, -1.30, "gs_emun", 7.8, 2.6, luz=0.6)
    # Gran galpón de pádel al fondo, largo, techo celeste y gris (#005 y #007)
    ke.box(1.0, 25.0, 0.0, 7.6, -44.5, -31.0, "#23262b", "corrugated", True)
    ke.prof([(0.8, 7.6), (25.2, 7.6), (13.0, 9.1)], -44.6, -30.9, "#8fb4c8", "corrugated")
    # Las canchas van una detrás de la otra: el eje x entra al lote (d = 12..22 y 26..36)
    (xa, za), (xb, zb) = G_ne(945.0, 6.0), G_ne(945.0, 36.0)
    ke = Obra((xa, za), (xb - xa, zb - za), q.bag)
    # Dos canchas de pádel exteriores de blindex con estructura negra y reflectores
    for xc in (6.0, 20.0):
        ke.box(xc, xc + 10.0, 0.0, 0.12, -18.5, -4.5, "#2c6b8e", "concrete")
        for xw in (xc, xc + 10.0):
            ke.box(xw - 0.05, xw + 0.05, 0.12, 3.0, -18.5, -4.5, "#6f8a96", "glass", True)
        for zw in (-18.5, -4.5):
            ke.box(xc, xc + 10.0, 0.12, 3.4, zw - 0.05, zw + 0.05, "#22252a", "reja", True)
            ke.box(xc - 0.05, xc + 10.05, 3.36, 3.44, zw - 0.04, zw + 0.04, DARK, "metal")
            for i in range(5):
                ke.box(xc + i * 2.5 - 0.04, xc + i * 2.5 + 0.04, 0.12, 3.4, zw - 0.04, zw + 0.04, DARK, "metal")
        for xp_l in (xc + 2.0, xc + 8.0):
            ke.cyl(xp_l, 0.0, -4.3, 0.06, 5.8, DARK, "metal")
            ke.box(xp_l - 0.25, xp_l + 0.25, 5.65, 5.85, -4.35, -4.15, "#eef4ff", "luz")
    # Calle de asfalto hacia el fondo, entre EMUN y el cementerio (s = 946..957): OSM trae las dos manos, acá se tapa el hueco del medio
    q.suelo_ne(946.0, 957.6, 6.8, 53.0, "parking", borde=None)

    # --- Cementerio Parque Lomas de Villa Allende (2137, s = 960.0..1038.0, #002, #004 y #005) ---
    q.suelo_ne(959.0, 1038.0, 6.6, 48.0, "green")
    kc = q.eje_ne(960.5, 1037.5, 6.6)[2]
    # Fila de bolardos bajos cilíndricos blancos con tope rojo junto a la vereda
    for i in range(21):
        xb = 2.0 + i * 3.6
        kc.cyl(xb, 0.0, 0.35, 0.08, 0.42, WHITE, "plaster")
        kc.cyl(xb, 0.42, 0.35, 0.082, 0.10, "#d83828", "plain")
    # Alambrado olímpico retirado (~5.5 m) con postes de hormigón
    for i in range(17):
        xf = 1.5 + i * 4.5
        kc.box(xf - 0.06, xf + 0.06, 0.0, 1.85, -5.5, -5.38, "#bfc2c6", "concrete")
    # Hilera protagonista de 10 palmeras altas + arboleda interior y edificio blanco largo al fondo (s = 970..1022)
    for i in range(10):
        q.arbol_ne(974.0 + i * 6.4, 9.2, "palm")
    for s_in, d_in in ((982.0, 22.0), (998.0, 26.0), (1016.0, 20.0), (1030.0, 25.0)):
        q.arbol_ne(s_in, d_in, "round")
    kc.box(9.5, 61.0, 0.0, 3.6, -46.5, -37.5, "#f2f2ee", "plaster", True)
    hip(kc, 9.1, 61.4, -46.8, -37.1, 3.55, 5.1, 4.2, TILE)


def armar(q: Sur) -> None:
    _tramo_rotonda_disco(q)
    _tramo_storni_alto(q)
    _tramo_austral_argentina(q)
    _tramo_lagarez_monoblocks(q)
    _tramo_cordoba_delcid(q)
    _tramo_emun_cementerio(q)

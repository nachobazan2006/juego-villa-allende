"""Río de Janeiro entre el Poli y Pasaje Córdoba. Coordenadas de las colectoras OSM.
Las fachadas y los desniveles son estimaciones de las 24 referencias del usuario.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from shapely.geometry import Polygon

from obras import DARK, STEEL, WHITE, Obra
from obras_centro import mesa, sombrilla, vid
from obras_yrigoyen import B, C, P, awning, glass, hip

# Coordenadas x,z de las colectoras, simplificadas a 0,35 m.
ESTE = [(188,337),(220,410),(239,455),(285,557),(357,722),(372,762),
        (377,774),(412,843),(434,894),(472,975),(475,980),(482,984),(503,988)]
OESTE = [(160,358),(215,476),(278,619),(328,734),(349,786),(380,847),
         (390,870),(401,894),(413,929),(417,936),(436,970),(463,1009)]
HORMIGON, ARCILLA, VIDRIO = "#baafa3", "#b76e48", "#677e8b"
LADRILLO = "#c4a897"


def eje(puntos, z, impar, retiro, ancho=0):
    a, b = next((a, b) for a, b in zip(puntos, puntos[1:]) if a[1] <= z <= b[1])
    largo = math.dist(a, b)
    ux, uz = (b[0]-a[0])/largo, (b[1]-a[1])/largo
    x = a[0] + (z-a[1])*ux/uz
    signo = 1 if impar else -1
    return Obra((x + signo*(retiro*uz-ancho*ux/2), z - signo*(retiro*ux+ancho*uz/2)),
                (signo*ux, signo*uz))


def rect(o, x0, x1, z0, z1):
    return o.poly([(x0,z0),(x1,z0),(x1,z1),(x0,z1)])


class Tramo:
    def __init__(self, zona, base=False):
        self.area = Polygon(zona)
        self.d = {"zona": zona, "base": base, "aclarar": 0.62, "frentes": [], "suelo": [],
                  "arboles": [], "arboles_fijos": True, "estacionados": [], "piezas": []}
        self.bag = {}

    def local(self, clave, o, w, fondo, h, col, detalles):
        self.d["frentes"].append({"id":"rjr-"+clave, "a":o.w(0,0), "b":o.w(w,0),
            "fondo":fondo, "h":h, "pared":col, "locales":[{"w":1,"frente":"pared"}],
            "detalles":detalles})
        o.bag = self.bag
        return o

    def suelo(self, k, p):
        self.d["suelo"].append({"k":k,"p":p,"borde":None,"tras_vereda":True})

    def playa(self, o, w, largo, cantidad):
        self.suelo("plaza",rect(o,0,w,0,largo))
        if cantidad:
            self.d["estacionados"].append([o.w(1,largo-3),o.w(w-1,largo-3),cantidad,90-o.yaw])
            for i in range(cantidad+1):
                x = 1 + (w-2)*i/cantidad
                o.box(x-.05,x+.05,.025,.04,largo-5.4,largo-.6,WHITE)

    def arbol(self,o,x,z,tipo):
        self.d["arboles"].append([*o.w(x,z),tipo])

    def fin(self):
        self.d["piezas"] = list(self.bag.values())
        return self.d


def plataforma(o,w,h,prof,col=HORMIGON):
    o.box(0,w,0,h,0,prof,col,"concrete",True)
    o.stairs(w*.42,w*.67,prof+h*2,prof,h,max(3,round(h/.16)))
    o.rail(.3,w*.40,h,prof-.1,DARK)
    o.rail(w*.69,w-2.3,h,prof-.1,DARK)
    o.ramp(w-2.1,w,prof+h*5,prof,0,h,col)


def paneles(xs,y0,y1,col=WHITE,d=.08):
    return [B(a,b,y0,y1,0,d,col) for a,b in xs]


def zoom(t):
    """Ala de chapa oscura con paneles blancos, torre clara y ala vidriada (fotos 19 a 21)."""
    w = 33
    o = eje(ESTE,869,True,23,w)
    chapa, acero = "#45484c", "#6f757b"
    det = [B(0,13.6,0,7.4,0,.3,chapa,"metal"),C(4.1,6.55,"rio_zoom",3.6,.33)]
    det += paneles(((2.4,5.4),(7.4,10.4)),4.3,5.8,d=.36) + paneles(((7.4,10.4),),1.7,3.6,d=.36)
    det += [P(2.4,5.4,1.7,3.6,"#536675","glass",2,.33)]
    det += [B(13.6,17.6,4.5,9,0,.7,"#e4e5e4","metal"),B(17.6,18.1,4.5,9,0,.5,DARK),
            B(14,17.2,1.35,4.1,0,.12,WHITE),B(13.4,w,4.2,4.5,0,1.1,DARK)]
    det += glass(17.9,32.6,1.35,4.15,6,"#d9dbdc","#536675")
    det += [B(18.1,21.6,4.5,7,0,.14,acero,"metal"),P(21.8,25,4.6,5.2,"#3b4046","metal",2,.05)]
    det += glass(21.8,25,5.3,6.8,2,WHITE,"#536675") + glass(25.2,32.8,4.6,6.9,4,acero,"#6d7780")
    det += [B(17.6,w,7,7.4,0,.35,DARK,"metal")]
    t.local("zoom-869",o,w,16,7.4,DARK,det)
    plataforma(o,w,1.25,2.8,"#5b5d5f")
    t.playa(o,w,15,4)
    for x in (18.6,24.5,27,29.5):
        z = .8 if x<20 else 2.2
        o.cyl(x,1.25,z,.27,.75,"#ece9e0"); o.ball(x,2.25,z,.36,"#618751","grass")
    o.luz(20,4,1.2,12)


def copello(t):
    """Marco de chapa gris, vidriera de doble altura y pilares naranjas (foto 15)."""
    w = 24
    o = eje(OESTE,965,False,19,w)
    gris, naranja = "#54585d", "#e8622a"
    det = glass(1.9,w-1.9,.15,5.5,7,DARK,"#445762")
    det += [B(1.9,w-1.9,2.85,3.05,0,.14,"#8d949b","metal"),B(0,w,5.5,7.4,0,1.1,gris,"metal"),
            C(w/2,6.45,"rio_copello",13.5,1.13)]
    det += [B(a,b,0,5.5,0,.9,naranja) for a,b in ((.5,1.8),(w-1.8,w-.5))]
    det += [B(a,b,0,5.5,0,.5,gris,"metal") for a,b in ((0,.5),(w-.5,w))]
    t.local("copello-1008",o,w,15,7.4,"#47484b",det)
    t.playa(o,w,11,3)
    for a,b in ((0,7),(14,w)):
        o.rail(a,b,0,11.4,DARK,1.2,1.5)
    t.arbol(o,w+2.2,7,"pindo")
    o.luz(w/2,4.5,1.6,9)


def paseo(t):
    """De norte a sur, como en las fotos 12, 13, 16 y 17."""
    # Interrumpir el paseo en la transversal al norte de la rotonda.
    o = eje(ESTE,942,True,15,63)
    negro, luz = "#2a2a2d", "#5f7380"
    v = lambda w,a=.25,b=.25,y1=3.05,n=None: glass(a,w-b,.65,y1,n or max(2,round((w-a-b)/1.7)),DARK,luz)
    tiendas = [
        (7,5.6,"#d3d5d6","plain",glass(.7,4.6,.65,3.5,2,DARK,luz)+[C(2.65,3.9,"rio_mapfre",3.4,.1),
            P(5.5,6.8,.6,4.2,"#3f4246","metal",2),C(5.1,2.7,"rio_mapfre_v",.62,.1)]),
        (6,6.2,"#c9cbcc","plain",v(6,y1=2.8)+[B(0,6,4.8,6.2,0,.5,"#23272f"),C(3,5.5,"rio_odonto",5.6,.53),
            C(1.65,3.8,"rio_huella",2.15,.1),C(4.35,3.8,"rio_huella",2.15,.1)]),
        (6,5.5,"#85794b","brick",v(6)+[B(0,6,3.05,4.7,0,.15,"#2b2a28"),C(3,3.88,"rio_peluq",4.3,.18)]),
        (8,6.8,"#85794b","brick",v(8)+[P(.2,7.8,3.9,5.15,"#34373a","metal",3),B(0,8,5.2,6.8,0,.5,"#d8432f"),
            C(4,6,"rio_franc",6,.53),B(0,8,3.05,3.9,0,1.1,"#e0502f"),C(4,3.48,"rio_franc_b",4.4,1.13)]),
        (9,7.4,LADRILLO,"brick",v(9,.4,.4,3.1,5)+glass(.5,8.6,4.2,6.4,5,DARK,luz)+[B(0,9,3.65,3.85,0,.7,negro),
            B(1.2,2.7,3.2,3.6,0,.1,"#7fb7ae"),B(2.75,4.1,3.2,3.6,0,.1,"#cf3f2e"),B(4.15,5.6,3.2,3.6,0,.1,"#4b9a4e"),
            C(7.1,4.2,"rio_constanza",3.4,.75)]),
        (10,6,LADRILLO,"brick",v(10,y1=2.9)+[B(0,10,3.35,6,0,.25,LADRILLO,"brick"),B(.2,9.8,2.95,3.3,0,.1,"#d9d8d3"),
            C(3.3,4.7,"rio_keep",3.6,.28),C(7.9,4.5,"rio_km",2.7,.28)]
            +[B(.5+i*1.35,1.3+i*1.35,2.98,3.27,0,.12,"#4a4c4f") for i in range(7)]),
        (8,5.8,LADRILLO,"brick",v(8,y1=2.75)+[B(0,8,3.1,3.95,0,.9,"#26262a"),C(1.9,3.52,"rio_coco",2.4,.93),
            B(3.2,7.8,2.8,3.1,0,.12,"#3f9447")]+glass(2,6,4.3,5.4,3,DARK,luz)),
        (9,5.3,LADRILLO,"brick",v(9)+[B(0,9,3.1,4.6,0,.3,negro),C(3.9,3.85,"rio_wollen",4.4,.33),
            C(7.9,3.85,"rio_bakery",1.5,.33),B(0,9,3.05,3.15,0,1.6,negro)])]
    s = 0
    for i,(w,alto,col,tex,det) in enumerate(tiendas):
        if tex=="brick":
            det = [P(0,w-.04,0,alto,col,"brick",round(w/2),.02)]+det
        f=t.local("paseo-"+str(i),o.side((s,0),(s+w-.035,0)),w-.035,9,alto,col,det)
        f.box(0,w,0,.6,0,1.6,HORMIGON,"concrete",True)
        f.stairs(1,w-1,2.8,1.6,.6,4)
        if i==5:                                         # volúmenes que asoman detrás
            f.box(1,5,6,7.7,-7,-3,LADRILLO,"brick")
        if i==7:
            mesa(f,2,4.2); mesa(f,6.8,4.2); sombrilla(f,4.8,4.4,"#ece8db")
            for x in (.4,8.5):
                f.cyl(x,0,4.6,.3,.6,DARK); f.ball(x,.95,4.6,.45,"#5f7f43","grass")
        s+=w
    o.bag=t.bag
    t.playa(o,54,8,6)
    t.suelo("plaza",rect(o,54,63,0,8))
    for x,z,tipo in ((46,2.4,"street"),(54,2.4,"street"),(65.2,3,"sauce")):
        t.arbol(o,x,z,tipo)


def margen(t):
    # Faja entre la colectora par y la ruta. Perfil bajo junto a la calzada
    # y descenso hacia el estacionamiento, sin intervenir los carriles OSM.
    for z in (925,949):
        o=eje(OESTE,z,True,7.9,13)
        o.bag=t.bag
        o.ramp(0,13,.55,-.05,0,.32,"#929958")
        o.box(0,13,0,.32,-.24,-.05,"#929958","grass",True)
        o.ramp(0,13,-.68,-.24,0,.32,"#929958")


def casas(t,zs,impar):
    tonos = ("#e1c9a9","#c79579","#d6d1c2","#c3b29c")
    for i,z in enumerate(zs):
        w = (9,12,10,14)[i%4]
        o = eje(ESTE if impar else OESTE,z,impar,12+(i%3)*1.6,w)
        fondo=7+i%3
        if not t.area.covers(Polygon(rect(o,-1,w+1,-fondo-1,4))):
            continue
        alto = 4.9 if i%5==2 else 3
        det = vid(w,"WDP" if i%3==0 else "WDW",2.25,.8,WHITE)
        if alto>4:
            det += glass(1,w*.46,3.2,4.35,2)
        t.local(("este-" if impar else "oeste-")+str(z),o,w,fondo,alto,tonos[i%4],det)
        hip(o,-.25,w+.25,-fondo-.3,.5,alto,alto+1,2.1,"#b77758")
        o.box(0,w*.45,0,1.1,3.7,3.9,tonos[(i+1)%4],"plaster",True)
        o.box(w*.55,w-.2,0,1.5,3.7,3.85,"#796653","slats",True)
        t.arbol(o,.5,-fondo-2,("tipa","jacaranda","round")[i%3])


def banquinas(t,zs):
    # Modelar el relieve fuera del asfalto; pendiente con el mismo choque que se ve.
    for i,z in enumerate(zs):
        o=eje(ESTE,z,True,9,19)
        o.bag=t.bag
        h=(1.4,2.1,2.6,1.9)[i%4]
        o.ramp(0,19,2,-3,0,h,ARCILLA)
        o.box(0,19,0,h,-6,-3,"#87945f","grass",True)
        o.ramp(0,19,-10,-6,0,h,"#87945f")
        t.arbol(o,9,-5,"street")
    for a,b in ((732,749),(753,767),(772,785)):
        if not zs or b<zs[0]-45 or a>zs[-1]+45:
            continue
        w=(b-a)*1.09
        o=eje(OESTE,(a+b)/2,True,-7.2,w)
        o.bag=t.bag
        o.box(0,w,.55,.87,-.1,.1,STEEL,"metal",True)
        for i in range(math.ceil(w/3)):
            o.box(i*3,i*3+.12,0,.76,-.16,-.03,"#8d9090","metal")


def poli():
    t=Tramo([(144,358),(242,358),(298,500),(194,500)],True)
    casas(t,[374,401,431,483],True)
    casas(t,[384,412,443,456],False)
    banquinas(t,[447])
    return t.fin()


def corredor():
    # El borde oeste deja intactos la costanera y los solares ya reconstruidos.
    t=Tramo([(194,500),(298,500),(510,924),(527,966),(505,983),(456,1013),(395,991),
             (315,791),(311,736),(313,701),(302,674),(285,639),(269,602),
             (250,562),(240,540),(230,523),(210,510)])
    casas(t,[515,573,828],True)
    casas(t,[579,609,639,666,699,731,761,793,810,862,886,915,940,991],False)
    banquinas(t,[587,612,642,670,700,727,760,787,815])
    zoom(t); copello(t); paseo(t); margen(t)
    return t.fin()


def consultorios():
    # Frente lateral cercano a la galería. Veracruz es el rótulo de la referencia.
    o=Obra((583.7,1018.4),(-.955,.297))
    w=19
    t=Tramo(rect(o,-1,w+1,4,-9))
    azul="#2f56a6"
    det=glass(.7,15.6,.85,4.6,9,"#b9c3cc","#567aab")+glass(16,18.4,.85,4.6,2,WHITE,"#567aab")
    det += [P(.7,15.6,a,b,c,"plain",1,.07) for a,b,c in ((3.7,4.5,azul),(2.9,3.6,"#d7dde4"),(2.1,2.8,azul))]
    det += [C(x,3.25,"rio_emer",1.7,.1) for x in (3,8.2,13.3)]
    det += [B(0,w,4.7,6,0,1.4,WHITE),C(w/2,5.35,"rio_consultorios",18.9,1.43),B(1.5,17,6,6.7,-.6,.6,azul)]
    t.local("consultorios",o,w,8,6.2,WHITE,det)
    o.box(0,w,0,.64,0,1.2,azul,"concrete",True)
    o.stairs(3,8,2.6,1.2,.64,4)
    o.ramp(14,16.4,4,1.2,0,.64,HORMIGON)
    o.box(17.4,18.6,0,3.7,3.2,3.45,"#2b3a8c","plain",True)
    o.calco(18,1.9,3.47,"rio_totem",1.18,3.55)
    for x in (.8,9.4,11.4,13):
        o.ball(x,.35,2.2,.6,"#9aa06a","grass")
    return t.fin()


def isla():
    # Isla de la primera rotonda, no confundir con la segunda junto al ACA.
    x,z=492.1,1021.2
    borde=[(x+9*math.cos(i*math.tau/24),z+9*math.sin(i*math.tau/24)) for i in range(24)]
    t=Tramo(borde)
    t.d["suelo"]=[{"k":"green","circulo":[[x,z],8.7],"borde":"#e9c453"}]
    o=Obra((x,z),(1,0),t.bag)
    for dx,dz in ((-3.5,1),(3.6,-1.3)):
        t.arbol(o,dx,dz,"pindo")
    o.cyl(0,0,0,.14,10,STEEL,"metal")
    o.box(-1.25,1.25,9.8,10,-.18,.18,STEEL,"metal")
    o.luz(0,9.6,0,18,"#ffe1a7",1.1,.4)
    return t.fin()


def eyro():
    return (glass(.35,11.65,.14,3.35,4,DARK,"#5f7380") + [B(0,12,3.4,5.4,0,.3,"#9a9ea2","metal"),
            C(6,4.4,"rio_eyro",4.2,.33)])


def pet_one():
    """Royal Canin, consultorio, torre de entrada y cirugía; marcos naranjas (fotos 8 y 11)."""
    gris, naranja = "#3c4145", "#f07a28"
    det = [e for a,b in ((.3,3.5),(5.4,8.5),(11.4,15.7)) for e in glass(a,b,.75,2.9,2,DARK,"#5f7380")]
    det += [B(a,b,.1,.75,0,.1,WHITE) for a,b in ((.3,3.5),(5.4,8.5),(11.4,15.7))]
    det += [awning(a,b,3.35,"#f1efec","#d8606c",1) for a,b in ((.2,3.5),(5.4,8.5),(11.4,15.8))]
    det += [B(0,5.4,3.6,4.9,0,.22,"#efeeea"),C(2.7,4.25,"royal",2.6,.25),B(0,5.4,3.6,3.68,0,.24,"#d8606c"),
            B(5.4,8.6,3.6,4.9,0,.22,gris),C(7,4.25,"rio_petone_a",2.9,.25),
            B(8.6,11.3,3.3,5.6,0,.5,gris),C(9.95,4.65,"rio_petone",2.6,.53),
            B(11.3,16,3.6,5.3,0,.22,gris),C(13.65,4.5,"rio_petone_b",4.4,.25)]
    for a,b,h in ((3.65,5.25,2.95),(8.8,11.1,3.25)):
        det += [P(a,b,.1,h,"#38444d","glass",2,.05),B(a,a+.32,0,h,0,.45,naranja),B(b-.32,b,0,h,0,.45,naranja),
                B(a,b,h-.35,h,0,.45,naranja)]
    return det


def text_text():
    det = glass(.35,9.65,.14,2.9,5,DARK,"#5f7380") + glass(.35,9.65,3,5.2,5,DARK,"#5f7380")
    return det + [B(0,10,5.3,6.1,0,.6,"#8b8d90","metal"),B(0,.3,0,5.3,0,.4,"#77797c"),B(9.7,10,0,5.3,0,.4,"#77797c"),
                  B(2.3,5.5,3.15,5,0,.16,WHITE),C(3.9,4.08,"rio_text",3.1,.19),C(6.9,4.1,"rio_piso",1.8,.14)]


def rotondas():
    carpeta = Path(__file__).resolve().parents[2] / "data/corrections/polideportivo"
    sector = json.loads((carpeta / "rotondas.json").read_text(encoding="utf8"))
    paseo = json.loads((carpeta / "rio_paseo.json").read_text(encoding="utf8"))
    frente = next(f for f in sector["frentes"] if f["id"] == "rot-gastronomicos")
    frente["detalles"] += [C(2.4,3.95,"rio_bonafide",2.6,.33),P(5.7,8.4,.8,3,"#efeeea","plaster",1,.06),
                           C(7.05,2.35,"rio_bonafide_b",1.15,.09),C(10.4,3.55,"rio_numen",1.8,1.63),
                           C(13.6,3.55,"rio_agofa",1.9,1.63)]
    detalles = {"rjr-eyro": eyro, "rjr-pet-one-1070": pet_one, "rjr-text-text": text_text}
    for f in paseo["frentes"]:
        f["detalles"] = detalles[f["id"]]()
    sector["nuevos"] = [f for f in sector["nuevos"] if f["id"] not in paseo["sustituidos"]]
    sector["frentes"].extend(paseo["frentes"])
    sector["piezas"].extend(paseo["terraza"])
    largo = math.dist(frente["a"], frente["b"])
    o = Obra(frente["a"], tuple((q-p)/largo for p, q in zip(frente["a"], frente["b"])))
    sector["arboles"] += [[*o.w(-1.4,3),"sauce"],[*o.w(9.5,3.2),"street"]]      # árboles de la terraza
    sector["muritos"][0][0][0] = [551.1,1040.8]                               # deja libre la escalera de Bonafide
    return sector


TODAS = {"rio_rotondas": rotondas, "rio_isla": isla, "rio_poli": poli, "rio_corredor": corredor, "rio_consultorios": consultorios}

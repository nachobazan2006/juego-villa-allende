# Cómo se escribe un diálogo

Cada archivo es una conversación con partes: `{"inicio": [línea, línea], "gracias": [...]}`. Una línea es
`["Quién", "Qué dice"]` o, si hace algo más, un objeto:

| Campo | Qué es |
|---|---|
| `quien`, `texto` | nombre (igual al del personaje) y frase; `{cumple}` se cambia por ese monto de `config/economia.json` |
| `gesto` | `manos`, `manos2`, `manos3`, `asentir` o `negar`; sin esto, mueve las manos al azar |
| `voz` | nombre del audio; todavía no se usa |
| `si` | condiciones para que aparezca: `{"hecha": "cumple"}`, `{"no_hecha": "cumple"}`, `{"plata": 5000}` (tiene eso o más), `{"sin_plata": 5000}` (tiene menos), `{"hora": [21, 4]}` |
| `efecto` | al pasar la línea: `{"dar": 1000}`, `{"cobrar": 1000}`, `{"extra": 1000}` (suma o resta a la paga de esta misión), `{"mision": "picada"}` (la empieza después), `{"marca": "algo"}` y `{"borrar_marca": "algo"}` (lo recuerda la partida; se mira con `hecha`), `{"cancelar": "texto"}` |
| `ir` | parte con la que sigue |
| `opciones` | hasta tres respuestas; cada una con `texto` y, si hace falta, `si`, `efecto` e `ir` |

Los montos pueden ser un número o un nombre de `economia.json`. `frases.json` son las frases sueltas de los vecinos, por motivo.

#!/usr/bin/env python3
"""Descarga del INE el IRAV y el IPC general (variación anual) y los guarda en data/indices.json.

Uso (desde la raíz): python3 scripts/indices.py [--ine carpeta]
Con --ine lee IRAV.json e IPC.json de esa carpeta (respuestas guardadas de la API del INE) en vez de descargarlas.
Solo escribe si hay cambios. Si algo no cuadra (meses que faltan, valores raros, menos datos que antes) se para sin tocar nada.
Después hay que ejecutar scripts/generar.py: la calculadora de subida del alquiler y la guía IPC/IRAV leen este fichero.
"""
import datetime, json, pathlib, sys, urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "data" / "indices.json"
API = "https://servicios.ine.es/wstempus/js/ES/DATOS_SERIE/{}?nult=60"
SERIES = {"IRAV": "IRAV1", "IPC": "IPC290750"}  # variación anual del índice general, total nacional
DESDE = "2024-11"  # primer mes del IRAV


def leer(nombre):
    if "--ine" in sys.argv:
        return json.loads((pathlib.Path(sys.argv[sys.argv.index("--ine") + 1]) / f"{nombre}.json").read_text(encoding="utf-8"))
    pet = urllib.request.Request(API.format(SERIES[nombre]), headers={"User-Agent": "calculadorapisos.com (datos INE)"})
    with urllib.request.urlopen(pet, timeout=60) as r:
        return json.load(r)


def serie(nombre):
    d = leer(nombre)
    if d["COD"] != SERIES[nombre] or "Variación anual" not in d["Nombre"]:
        sys.exit(f"{nombre}: la serie no es la esperada ({d['COD']}, {d['Nombre']})")
    v = {f"{x['Anyo']}-{x['FK_Periodo']:02d}": x["Valor"] for x in d["Data"] if x["Valor"] is not None}
    v = {k: v[k] for k in sorted(v) if k >= DESDE}
    a, m = map(int, DESDE.split("-"))
    for k in v:
        if k != f"{a}-{m:02d}":
            sys.exit(f"{nombre}: falta el mes {a}-{m:02d}")
        if not -5 < v[k] < 15:
            sys.exit(f"{nombre}: valor fuera de rango en {k}: {v[k]}")
        a, m = (a + 1, 1) if m == 12 else (a, m + 1)
    return v


def main():
    nuevo = {n.lower(): serie(n) for n in SERIES}
    # Solo meses con los dos índices publicados.
    comunes = [k for k in nuevo["irav"] if k in nuevo["ipc"]]
    nuevo = {n: {k: v[k] for k in comunes} for n, v in nuevo.items()}
    viejo = json.loads(DESTINO.read_text(encoding="utf-8")) if DESTINO.exists() else {"irav": {}, "ipc": {}}
    if len(comunes) < max(1, len(viejo["irav"])):
        sys.exit("El INE devuelve menos meses de los que ya había: no se cambia nada.")
    if all(nuevo[n] == viejo[n] for n in nuevo):
        print("Sin cambios: último mes", comunes[-1])
        return
    DESTINO.write_text(json.dumps({"fuente": "INE, series IRAV1 e IPC290750 (variación anual, total nacional)",
                                   "actualizado": datetime.date.today().isoformat(), **nuevo}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("Actualizado: último mes", comunes[-1], "IRAV", nuevo["irav"][comunes[-1]], "IPC", nuevo["ipc"][comunes[-1]])


if __name__ == "__main__":
    main()

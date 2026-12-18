#!/usr/bin/env python3
"""ERT: genera TODO para Santiago con un solo comando.
  python hacer_santiago.py                      (descarga Chile de Geofabrik, ~340 MB)
  python hacer_santiago.py --pbf chile.osm.pbf  (usa tu archivo ya descargado)
Salida: grafo_santiago.json (navegacion offline) y santiago.mbtiles (mapa offline).
Requisitos: Python 3, y Java 21+ solo para el mapa (se baja Planetiler solo). Usa --sin-mapa para omitirlo."""
import argparse, os, shutil, subprocess, sys, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__))
PBF_URL = "https://download.geofabrik.de/south-america/chile-latest.osm.pbf"
JAR_URL = "https://github.com/onthegomap/planetiler/releases/latest/download/planetiler.jar"
ap = argparse.ArgumentParser()
ap.add_argument("--pbf"); ap.add_argument("--bbox", default="-70.85,-33.65,-70.45,-33.30", help="minlon,minlat,maxlon,maxlat (Gran Santiago)")
ap.add_argument("--sin-mapa", action="store_true"); ap.add_argument("--sin-grafo", action="store_true"); ap.add_argument("--ram", default="3g")
a = ap.parse_args()

def bajar(url, dst):
    if os.path.exists(dst): print("ya existe:", dst); return
    print("descargando", url)
    def pr(b, bs, t):
        if t > 0: print(f"\r  {min(100, b*bs*100//t)}%", end="", flush=True)
    urllib.request.urlretrieve(url, dst + ".part", pr); os.replace(dst + ".part", dst); print()

pbf = a.pbf or "chile-latest.osm.pbf"
if not a.pbf: bajar(PBF_URL, pbf)
if not os.path.exists(pbf): sys.exit("No encuentro " + pbf)

if not a.sin_grafo:
    try: import osmium  # noqa
    except ImportError: subprocess.check_call([sys.executable, "-m", "pip", "install", "osmium"])
    print("== Grafo de rutas =="); subprocess.check_call([sys.executable, os.path.join(AQUI, "build_graph.py"), pbf, "grafo_santiago.json", a.bbox])

if not a.sin_mapa:
    if not shutil.which("java"): sys.exit("Falta Java 21+ para el mapa (https://adoptium.net). Vuelve a correr, o usa --sin-mapa.")
    bajar(JAR_URL, "planetiler.jar")
    print("== Mapa offline (puede tardar varios minutos) ==")
    subprocess.check_call(["java", f"-Xmx{a.ram}", "-jar", "planetiler.jar", f"--osm-path={pbf}", f"--bounds={a.bbox}", "--download", "--output=santiago.mbtiles", "--force"])

print("\nLISTO. Copia al celular/radio: " + ", ".join(f for f in ("grafo_santiago.json", "santiago.mbtiles") if os.path.exists(f)))
print("En ERT: OFFLINE MAPS -> IMPORTAR .MBTILES ; NEXUS NAVIGATION -> IMPORTAR GRAFO.")

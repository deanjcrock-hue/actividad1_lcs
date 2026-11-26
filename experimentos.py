"""Experimentos: caso principal, prueba de estres, llamadas y entorno.

CPU: time.process_time() sin tracemalloc, 7 procesos independientes por
version y pareja (se publica la mediana y se conserva cada replica).
Memoria: 3 procesos aparte con tracemalloc; se toma el mayor pico.
La generacion de entradas y la validacion quedan fuera de la zona medida.
"""
import csv
import json
import os
import platform
import statistics
import subprocess
import sys
import time
import tracemalloc

from lcs import VERSIONES, lcs_recursiva_contada
from pruebas import es_subsecuencia

REPLICAS_CPU = 7
REPLICAS_MEM = 3
TAMANOS = [64, 128, 256, 512, 1024]
TAMANOS_ESTRES = list(range(4, 11))
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")


def par_principal(n):
    """X = n letras A; Y = n-1 letras A y una Z al final. LCS = n-1."""
    return "A" * n, "A" * (n - 1) + "Z"


def par_estres(n):
    """A repetida n veces frente a B repetida n veces: sin coincidencias."""
    return "A" * n, "B" * n


GENERADORES = {"principal": par_principal, "estres": par_estres}


# ------------------------------------------------------------- proceso hijo
def trabajador(version, caso, n, modo):
    """Mide una sola ejecucion y escribe un JSON por stdout."""
    x, y = GENERADORES[caso](n)
    f = VERSIONES[version]
    if modo == "cpu":
        t0 = time.process_time()
        r = f(x, y)
        valor = time.process_time() - t0
    else:
        tracemalloc.start()
        r = f(x, y)
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        valor = pico / 1024  # KiB
    # validacion fuera de la zona medida
    ok = es_subsecuencia(r, x) and es_subsecuencia(r, y)
    print(json.dumps({"valor": valor, "lcs": len(r), "ok": ok}))


def lanzar(version, caso, n, modo):
    cmd = [sys.executable, os.path.abspath(__file__), "--trabajador",
           version, caso, str(n), modo]
    salida = subprocess.run(cmd, capture_output=True, text=True, check=True,
                            cwd=os.path.dirname(os.path.abspath(__file__)))
    datos = json.loads(salida.stdout.strip().splitlines()[-1])
    if not datos["ok"]:
        raise RuntimeError(f"Resultado invalido: {version} {caso} n={n}")
    return datos


# --------------------------------------------------------------- utilidades
def fmt(v, dec):
    return f"{v:.{dec}f}"


def escribir_csv(nombre, cabecera, filas):
    ruta = os.path.join(DIR, nombre)
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(cabecera)
        w.writerows(filas)
    return ruta


def medir(caso, n, version, con_memoria):
    cpu, lcs_len = [], None
    for _ in range(REPLICAS_CPU):
        d = lanzar(version, caso, n, "cpu")
        cpu.append(d["valor"])
        lcs_len = d["lcs"]
    pico = None
    if con_memoria:
        pico = max(lanzar(version, caso, n, "mem")["valor"]
                   for _ in range(REPLICAS_MEM))
    return cpu, lcs_len, pico


# ------------------------------------------------------------- experimentos
def experimento_principal(tamanos):
    print("\n== Caso principal (X=A^n, Y=A^(n-1)Z) ==")
    resumen, individuales = [], []
    for n in tamanos:
        fila = {"n": n}
        for v in "ABC":
            cpu, lcs_len, pico = medir("principal", n, v, True)
            fila.update({"lcs": lcs_len, f"cpu{v}": statistics.median(cpu),
                         f"min{v}": min(cpu), f"max{v}": max(cpu),
                         f"pico{v}": pico})
            for k, t in enumerate(cpu, 1):
                individuales.append(["principal", n, v, k, fmt(t, 6)])
        resumen.append(fila)
        print(f"n={n:5d} LCS={fila['lcs']:5d} "
              f"CPU A/B/C = {fila['cpuA']:.4f}/{fila['cpuB']:.4f}/"
              f"{fila['cpuC']:.4f} s | pico KiB A/B/C = "
              f"{fila['picoA']:.1f}/{fila['picoB']:.1f}/{fila['picoC']:.1f}")
    cab = ["n", "lcs", "cpu_A_s", "cpu_B_s", "cpu_C_s",
           "rango_A_s", "rango_B_s", "rango_C_s",
           "pico_A_KiB", "pico_B_KiB", "pico_C_KiB"]
    filas = [[r["n"], r["lcs"]]
             + [fmt(r[f"cpu{v}"], 4) for v in "ABC"]
             + [f"{r[f'min{v}']:.4f}-{r[f'max{v}']:.4f}" for v in "ABC"]
             + [fmt(r[f"pico{v}"], 1) for v in "ABC"] for r in resumen]
    escribir_csv("resultados_principales.csv", cab, filas)
    return individuales


def experimento_estres():
    print("\n== Prueba de estres (A^n frente a B^n) ==")
    resumen, individuales = [], []
    for n in TAMANOS_ESTRES:
        fila = [n, 0]
        for v in "ABC":
            cpu, lcs_len, _ = medir("estres", n, v, False)
            fila[1] = lcs_len
            fila.append(fmt(statistics.median(cpu), 6))
            for k, t in enumerate(cpu, 1):
                individuales.append(["estres", n, v, k, fmt(t, 6)])
        resumen.append(fila)
        print(f"n={n:3d} LCS={fila[1]} CPU A/B/C = {fila[2]}/{fila[3]}/{fila[4]} s")
    escribir_csv("estres.csv", ["n", "lcs", "cpu_A_s", "cpu_B_s", "cpu_C_s"],
                 resumen)
    return individuales


def recuento_llamadas(tamanos):
    print("\n== Recuento de llamadas de la version A ==")
    filas = []
    casos = [("principal", n) for n in tamanos] + \
            [("estres", n) for n in TAMANOS_ESTRES]
    for caso, n in casos:
        x, y = GENERADORES[caso](n)
        _, llamadas, estados = lcs_recursiva_contada(x, y)
        filas.append([caso, n, llamadas, estados, llamadas - estados])
        print(f"{caso:9s} n={n:5d} llamadas={llamadas:8d} "
              f"estados distintos={estados:8d} repetidas={llamadas - estados}")
    escribir_csv("llamadas.csv",
                 ["caso", "n", "llamadas", "estados_distintos", "repetidas"],
                 filas)


def guardar_entorno():
    datos = {
        "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
        "python": platform.python_version(),
        "implementacion": platform.python_implementation(),
        "sistema": platform.platform(),
        "arquitectura": platform.machine(),
        "procesador": platform.processor(),
        "cpus": os.cpu_count(),
        "replicas_cpu": REPLICAS_CPU,
        "replicas_memoria": REPLICAS_MEM,
        "reloj_cpu": "time.process_time()",
        "memoria": "tracemalloc (solo asignaciones de Python)",
    }
    with open(os.path.join(DIR, "entorno.json"), "w", encoding="utf-8") as fh:
        json.dump(datos, fh, indent=2, ensure_ascii=False)


def ejecutar(rapido=False):
    os.makedirs(DIR, exist_ok=True)
    tamanos = TAMANOS[:3] if rapido else TAMANOS
    ind = experimento_principal(tamanos) + experimento_estres()
    escribir_csv("mediciones_individuales.csv",
                 ["experimento", "n", "version", "replica", "cpu_s"], ind)
    recuento_llamadas(tamanos)
    guardar_entorno()
    print(f"\nResultados guardados en {DIR}")


if __name__ == "__main__":
    if len(sys.argv) == 6 and sys.argv[1] == "--trabajador":
        trabajador(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5])

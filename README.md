# Actividad 1 - LCS: recursiva, Hirschberg y programacion dinamica

Python 3.9 o posterior, sin dependencias externas.

## Ejecucion (un unico comando)

    python main.py            # pruebas de correccion + experimentos (~1-2 min)
    python main.py --tests    # solo pruebas de correccion
    python main.py --rapido   # experimentos reducidos (n <= 256)

## Archivos

- `lcs.py`: versiones A (recursiva), B (Hirschberg) y C (tabular).
- `pruebas.py`: 235 parejas (10 preparadas + 225 combinaciones cortas sobre
  A y B) y 3 casos conocidos. La longitud esperada se obtiene enumerando
  subsecuencias; ademas se exige que el resultado sea subsecuencia de ambas.
- `experimentos.py`: mediciones. Cada medida se hace en un proceso nuevo.
- `main.py`: punto de entrada.
- `resultados/`: se generan al ejecutar.
  - `resultados_principales.csv`: medianas, rangos de CPU y picos de memoria.
  - `estres.csv`: prueba sin coincidencias (A^n frente a B^n).
  - `llamadas.csv`: llamadas y estados distintos de la version A.
  - `mediciones_individuales.csv`: cada replica de CPU.
  - `entorno.json`: version de Python, sistema y parametros.

## Metodologia de medida

- **CPU**: `time.process_time()` sin `tracemalloc`, 7 procesos independientes
  por version y pareja; se guarda la mediana y cada replica.
- **Memoria**: 3 procesos aparte con `tracemalloc`; se toma el mayor pico.
  Solo cuenta asignaciones de Python, no toda la RAM del proceso.
- La generacion de entradas y la validacion quedan fuera de la zona medida.
- Las cifras dependen de la maquina; cambian entre equipos y ejecuciones.

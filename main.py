"""Punto de entrada.

  python main.py           pruebas de correccion + experimentos
  python main.py --tests   solo pruebas de correccion
  python main.py --rapido  experimentos reducidos (n <= 256) para probar
"""
import sys

import experimentos
import pruebas


def main():
    args = sys.argv[1:]
    if not pruebas.ejecutar():
        sys.exit(1)
    if "--tests" in args:
        return
    experimentos.ejecutar(rapido="--rapido" in args)


if __name__ == "__main__":
    main()

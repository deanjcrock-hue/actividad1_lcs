"""Pruebas de correccion: 235 parejas + casos conocidos."""
from itertools import combinations, product

from lcs import VERSIONES, lcs_recursiva_contada


def es_subsecuencia(s, t):
    it = iter(t)
    return all(c in it for c in s)


def subsecuencias(s):
    """Conjunto de todas las subsecuencias de s (enumeracion exhaustiva)."""
    res = set()
    for r in range(len(s) + 1):
        for idx in combinations(range(len(s)), r):
            res.add("".join(s[i] for i in idx))
    return res


def longitud_esperada(x, y):
    """Comprobacion independiente: enumera subsecuencias de ambas cadenas."""
    return max(len(s) for s in subsecuencias(x) & subsecuencias(y))


CASOS_PREPARADOS = [
    ("", ""),
    ("", "ABC"),
    ("ABC", ""),
    ("ABC", "ABC"),
    ("ABC", "XYZ"),
    ("AAAA", "AA"),
    ("ABABAB", "BABABA"),
    ("AXBYCZ", "ABC"),
    ("ZYXWV", "VWXYZ"),
    ("ABCBDAB", "BDCABA"),
]

CASOS_CONOCIDOS = [
    ("ABCBDAB", "BDCABA", 4),
    ("AGGTAB", "GXTXAYB", 4),
    ("ABCDEF", "ACE", 3),
]


def _combinaciones_cortas():
    """Todas las cadenas sobre {A,B} de longitud 0..3 (15) por pares: 225."""
    cadenas = [""]
    for n in range(1, 4):
        cadenas += ["".join(p) for p in product("AB", repeat=n)]
    return [(a, b) for a in cadenas for b in cadenas]


def ejecutar():
    parejas = CASOS_PREPARADOS + _combinaciones_cortas()
    fallos = []
    for x, y in parejas:
        esperada = longitud_esperada(x, y)
        for nombre, f in VERSIONES.items():
            r = f(x, y)
            if not (len(r) == esperada and es_subsecuencia(r, x)
                    and es_subsecuencia(r, y)):
                fallos.append((nombre, x, y, r, esperada))
        # la version con contador debe coincidir con A
        if lcs_recursiva_contada(x, y)[0] != VERSIONES["A"](x, y):
            fallos.append(("A-contada", x, y, "", esperada))
    for x, y, n in CASOS_CONOCIDOS:
        for nombre, f in VERSIONES.items():
            r = f(x, y)
            if not (len(r) == n and es_subsecuencia(r, x)
                    and es_subsecuencia(r, y)):
                fallos.append((nombre, x, y, r, n))
    print(f"Parejas comprobadas: {len(parejas)} "
          f"({len(CASOS_PREPARADOS)} preparadas + "
          f"{len(parejas) - len(CASOS_PREPARADOS)} combinaciones cortas) "
          f"+ {len(CASOS_CONOCIDOS)} casos conocidos")
    if fallos:
        print(f"FALLOS: {len(fallos)}")
        for f in fallos[:10]:
            print("  ", f)
        return False
    print("Todas las versiones son correctas.")
    return True

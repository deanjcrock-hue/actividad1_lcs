"""Tres algoritmos para la subsecuencia comun mas larga (LCS).

Todos devuelven la subsecuencia completa, no solo su longitud.
  A: recursion directa (sin cache)
  B: Hirschberg (divide y conquista, espacio lineal)
  C: programacion dinamica tabular
No se usa ninguna libreria externa.
"""
import sys
import threading


def _con_pila_grande(funcion, profundidad):
    """Ejecuta funcion() en un hilo con pila amplia y limite de recursion alto."""
    if profundidad < 500:  # recursion corta: no hace falta hilo aparte
        return funcion()
    resultado = {}

    def objetivo():
        resultado["valor"] = funcion()

    limite_anterior = sys.getrecursionlimit()
    sys.setrecursionlimit(max(limite_anterior, profundidad + 1000))
    tam_anterior = threading.stack_size()
    threading.stack_size(512 * 1024 * 1024)
    try:
        hilo = threading.Thread(target=objetivo)
        hilo.start()
        hilo.join()
    finally:
        threading.stack_size(tam_anterior)
        sys.setrecursionlimit(limite_anterior)
    return resultado["valor"]


# ---------------------------------------------------------------- Version A
def lcs_recursiva(x, y):
    """Recursion directa: compara los ultimos simbolos de los prefijos."""

    def f(i, j):
        if i == 0 or j == 0:
            return ""
        if x[i - 1] == y[j - 1]:
            return f(i - 1, j - 1) + x[i - 1]
        a = f(i - 1, j)
        b = f(i, j - 1)
        return a if len(a) >= len(b) else b

    return _con_pila_grande(lambda: f(len(x), len(y)), len(x) + len(y))


def lcs_recursiva_contada(x, y):
    """Misma recursion que A, pero cuenta llamadas y estados distintos.

    Devuelve (lcs, llamadas, estados_distintos). Solo para el analisis;
    no se usa en las mediciones de tiempo.
    """
    llamadas = 0
    vistos = set()

    def f(i, j):
        nonlocal llamadas
        llamadas += 1
        vistos.add((i, j))
        if i == 0 or j == 0:
            return ""
        if x[i - 1] == y[j - 1]:
            return f(i - 1, j - 1) + x[i - 1]
        a = f(i - 1, j)
        b = f(i, j - 1)
        return a if len(a) >= len(b) else b

    res = _con_pila_grande(lambda: f(len(x), len(y)), len(x) + len(y))
    return res, llamadas, len(vistos)


# ---------------------------------------------------------------- Version B
def _ultima_fila(x, y):
    """Longitudes LCS(x, y[:j]) para j = 0..len(y), usando una sola fila."""
    n = len(y)
    anterior = [0] * (n + 1)
    for c in x:
        actual = [0] * (n + 1)
        for j in range(1, n + 1):
            if c == y[j - 1]:
                actual[j] = anterior[j - 1] + 1
            else:
                arriba = anterior[j]
                izq = actual[j - 1]
                actual[j] = arriba if arriba >= izq else izq
        anterior = actual
    return anterior


def _hirschberg(x, y, salida):
    m, n = len(x), len(y)
    if m == 0 or n == 0:
        return
    if m == 1:
        if x in y:
            salida.append(x)
        return
    medio = m // 2
    fila_ida = _ultima_fila(x[:medio], y)
    fila_vuelta = _ultima_fila(x[medio:][::-1], y[::-1])
    corte, mejor = 0, -1
    for j in range(n + 1):
        valor = fila_ida[j] + fila_vuelta[n - j]
        if valor > mejor:
            mejor, corte = valor, j
    _hirschberg(x[:medio], y[:corte], salida)
    _hirschberg(x[medio:], y[corte:], salida)


def lcs_hirschberg(x, y):
    """Hirschberg. La segunda cadena fija el ancho de las filas, asi que se
    intercambian las entradas para que sea siempre la mas corta."""
    if len(y) > len(x):
        x, y = y, x
    salida = []
    _hirschberg(x, y, salida)
    return "".join(salida)


# ---------------------------------------------------------------- Version C
def lcs_tabular(x, y):
    """Programacion dinamica con matriz (m+1) x (n+1) y reconstruccion."""
    m, n = len(x), len(y)
    t = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        fila, previa, c = t[i], t[i - 1], x[i - 1]
        for j in range(1, n + 1):
            if c == y[j - 1]:
                fila[j] = previa[j - 1] + 1
            else:
                arriba, izq = previa[j], fila[j - 1]
                fila[j] = arriba if arriba >= izq else izq
    resultado = []
    i, j = m, n
    while i > 0 and j > 0:
        if x[i - 1] == y[j - 1]:
            resultado.append(x[i - 1])
            i -= 1
            j -= 1
        elif t[i - 1][j] >= t[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(resultado))


VERSIONES = {"A": lcs_recursiva, "B": lcs_hirschberg, "C": lcs_tabular}

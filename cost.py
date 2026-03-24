"""
cost.py
Funciones de costo heurístico para búsqueda informada.

Cada función recibe dos Cell (o tuplas) y devuelve un float >= 0.
Ambas son admisibles: nunca sobreestiman el costo real.
"""

import math
from grid import Cell


def chebyshev_free(a: Cell, b: Cell) -> float:
    """
    Distancia de Manhattan.
    Exacta para grillas con 4 direcciones de movimiento.
    h(n) = |Δrow| + |Δcol|
    """
    return abs(a.row - b.row) + abs(a.col - b.col)


def straight_line(a: Cell, b: Cell) -> float:
    """
    Distancia Euclidiana.
    Subestima más que Manhattan en grillas de 4 dir., exploración más amplia.
    h(n) = sqrt(Δrow² + Δcol²)
    """
    return math.hypot(a.row - b.row, a.col - b.col)


# Registro para acceso por clave
COST_FUNCTIONS: dict[str, callable] = {
    'manhattan': chebyshev_free,
    'euclidean': straight_line,
}

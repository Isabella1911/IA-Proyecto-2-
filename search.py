"""
search.py
Algoritmos de búsqueda implementados como clases con herencia.

Jerarquía:
  Searcher (base)
    ├── BreadthFirstSearcher  (BFS)
    ├── DepthFirstSearcher    (DFS)
    └── HeuristicSearcher     (base para informados)
          ├── GreedySearcher
          └── AStarSearcher

Cada clase expone un único método público:
  solve(grid, origin, targets) -> SearchResult
"""

import heapq
import time
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field

from grid import Grid, Cell
from cost import COST_FUNCTIONS


# ─────────────────────────────────────────────
#  RESULTADO
# ─────────────────────────────────────────────

@dataclass
class SearchResult:
    algorithm:   str
    heuristic:   str | None
    solved:      bool
    route:       list[Cell]     = field(default_factory=list)
    steps:       int            = 0   # largo del camino
    expansions:  int            = 0   # nodos expandidos
    elapsed_ms:  float          = 0.0
    destination: Cell | None    = None

    @property
    def branching_factor(self) -> float:
        """Branching factor efectivo estimado por búsqueda binaria."""
        return _effective_bf(self.expansions, self.steps)


def _effective_bf(n_expanded: int, depth: int,
                  precision: float = 1e-4, iterations: int = 100) -> float:
    """
    Resuelve b* en: b* + b*² + ... + b*^d = N  mediante bisección.
    """
    import math
    if depth <= 0 or n_expanded <= 0:
        return 0.0

    lo, hi = 1.0, min(float(n_expanded), 1e6)

    for _ in range(iterations):
        mid = (lo + hi) / 2.0
        if mid <= 1.0 + 1e-9:
            total = depth
        else:
            try:
                exponent = math.log(mid) * depth + math.log((1 - 1 / mid**depth) / (1 - 1 / mid))
                total = math.exp(exponent) if exponent < 700 else float('inf')
            except (OverflowError, ZeroDivisionError, ValueError):
                total = float('inf')

        if abs(total - n_expanded) < precision:
            return round(mid, 4)
        if total < n_expanded:
            lo = mid
        else:
            hi = mid

    return round((lo + hi) / 2, 4)


# ─────────────────────────────────────────────
#  UTILIDAD COMPARTIDA
# ─────────────────────────────────────────────

def _trace_back(predecessors: dict[Cell, Cell | None],
                origin: Cell, destination: Cell) -> list[Cell]:
    """Reconstruye el camino desde destination hasta origin."""
    route, cursor = [], destination
    while cursor != origin:
        route.append(cursor)
        cursor = predecessors[cursor]
    route.append(origin)
    route.reverse()
    return route


# ─────────────────────────────────────────────
#  BASE
# ─────────────────────────────────────────────

class Searcher(ABC):
    """Interfaz común para todos los algoritmos de búsqueda."""

    @abstractmethod
    def solve(self, grid: Grid, origin: Cell,
              targets: list[Cell]) -> SearchResult:
        ...

    # nombre para mostrar en reportes
    @property
    @abstractmethod
    def label(self) -> str:
        ...


# ─────────────────────────────────────────────
#  BFS
# ─────────────────────────────────────────────

class BreadthFirstSearcher(Searcher):
    """
    Búsqueda en anchura.
    Usa una cola FIFO; garantiza el camino de menor número de pasos.
    Complejidad: O(V + E) tiempo y espacio.
    """

    label = 'BFS'

    def solve(self, grid: Grid, origin: Cell,
              targets: list[Cell]) -> SearchResult:
        target_set = set(t.as_tuple() for t in targets)
        queue: deque[Cell] = deque([origin])
        predecessors: dict[Cell, Cell | None] = {origin: None}
        expansions = 0

        t0 = time.perf_counter()

        while queue:
            current = queue.popleft()
            expansions += 1

            if current.as_tuple() in target_set:
                route = _trace_back(predecessors, origin, current)
                return SearchResult(
                    algorithm='BFS', heuristic=None, solved=True,
                    route=route, steps=len(route) - 1,
                    expansions=expansions,
                    elapsed_ms=(time.perf_counter() - t0) * 1000,
                    destination=current,
                )

            for neighbor in grid.neighbors(current):
                if neighbor not in predecessors:
                    predecessors[neighbor] = current
                    queue.append(neighbor)

        return SearchResult(
            algorithm='BFS', heuristic=None, solved=False,
            expansions=expansions,
            elapsed_ms=(time.perf_counter() - t0) * 1000,
        )


# ─────────────────────────────────────────────
#  DFS
# ─────────────────────────────────────────────

class DepthFirstSearcher(Searcher):
    """
    Búsqueda en profundidad (iterativa con pila explícita).
    No garantiza optimalidad; puede generar caminos muy largos.
    Útil como baseline de comparación.
    """

    label = 'DFS'

    def solve(self, grid: Grid, origin: Cell,
              targets: list[Cell]) -> SearchResult:
        target_set = set(t.as_tuple() for t in targets)
        stack: list[Cell] = [origin]
        predecessors: dict[Cell, Cell | None] = {origin: None}
        expansions = 0

        t0 = time.perf_counter()

        while stack:
            current = stack.pop()
            expansions += 1

            if current.as_tuple() in target_set:
                route = _trace_back(predecessors, origin, current)
                return SearchResult(
                    algorithm='DFS', heuristic=None, solved=True,
                    route=route, steps=len(route) - 1,
                    expansions=expansions,
                    elapsed_ms=(time.perf_counter() - t0) * 1000,
                    destination=current,
                )

            for neighbor in grid.neighbors(current):
                if neighbor not in predecessors:
                    predecessors[neighbor] = current
                    stack.append(neighbor)

        return SearchResult(
            algorithm='DFS', heuristic=None, solved=False,
            expansions=expansions,
            elapsed_ms=(time.perf_counter() - t0) * 1000,
        )


# ─────────────────────────────────────────────
#  BASE HEURÍSTICA
# ─────────────────────────────────────────────

class HeuristicSearcher(Searcher, ABC):
    """Base para algoritmos que usan una función heurística."""

    def __init__(self, cost_fn: str = 'manhattan'):
        if cost_fn not in COST_FUNCTIONS:
            raise ValueError(f'Unknown cost function: {cost_fn!r}. '
                             f'Available: {list(COST_FUNCTIONS)}')
        self.cost_fn_name = cost_fn
        self._h_single = COST_FUNCTIONS[cost_fn]

    def _h(self, node: Cell, targets: list[Cell]) -> float:
        """h(n) = min distancia a cualquier target."""
        return min(self._h_single(node, t) for t in targets)


# ─────────────────────────────────────────────
#  GREEDY
# ─────────────────────────────────────────────

class GreedySearcher(HeuristicSearcher):
    """
    Greedy Best-First Search.
    Ordena la frontera solo por h(n).
    Rápido pero no óptimo: puede quedar atrapado en callejones.
    """

    @property
    def label(self) -> str:
        return f'Greedy ({self.cost_fn_name})'

    def solve(self, grid: Grid, origin: Cell,
              targets: list[Cell]) -> SearchResult:
        target_set = set(t.as_tuple() for t in targets)
        # heap: (h_value, tie_breaker, cell)
        heap: list = [(self._h(origin, targets), 0, origin)]
        predecessors: dict[Cell, Cell | None] = {origin: None}
        counter = 0
        expansions = 0

        t0 = time.perf_counter()

        while heap:
            _, _, current = heapq.heappop(heap)
            expansions += 1

            if current.as_tuple() in target_set:
                route = _trace_back(predecessors, origin, current)
                return SearchResult(
                    algorithm='Greedy', heuristic=self.cost_fn_name,
                    solved=True, route=route, steps=len(route) - 1,
                    expansions=expansions,
                    elapsed_ms=(time.perf_counter() - t0) * 1000,
                    destination=current,
                )

            for neighbor in grid.neighbors(current):
                if neighbor not in predecessors:
                    predecessors[neighbor] = current
                    counter += 1
                    heapq.heappush(heap, (self._h(neighbor, targets), counter, neighbor))

        return SearchResult(
            algorithm='Greedy', heuristic=self.cost_fn_name, solved=False,
            expansions=expansions,
            elapsed_ms=(time.perf_counter() - t0) * 1000,
        )


# ─────────────────────────────────────────────
#  A*
# ─────────────────────────────────────────────

class AStarSearcher(HeuristicSearcher):
    """
    A* Search.
    Ordena la frontera por f(n) = g(n) + h(n).
    Con heurística admisible y consistente, garantiza solución óptima.
    """

    @property
    def label(self) -> str:
        return f'A* ({self.cost_fn_name})'

    def solve(self, grid: Grid, origin: Cell,
              targets: list[Cell]) -> SearchResult:
        target_set = set(t.as_tuple() for t in targets)

        g: dict[Cell, int] = {origin: 0}
        predecessors: dict[Cell, Cell | None] = {origin: None}
        # heap: (f, g_cost, tie_breaker, cell)
        heap: list = [(self._h(origin, targets), 0, 0, origin)]
        counter = 0
        expansions = 0

        t0 = time.perf_counter()

        while heap:
            f_val, g_cost, _, current = heapq.heappop(heap)

            # Entrada obsoleta: ya encontramos un camino más corto a este nodo
            if g_cost > g.get(current, float('inf')):
                continue

            expansions += 1

            if current.as_tuple() in target_set:
                route = _trace_back(predecessors, origin, current)
                return SearchResult(
                    algorithm='A*', heuristic=self.cost_fn_name,
                    solved=True, route=route, steps=len(route) - 1,
                    expansions=expansions,
                    elapsed_ms=(time.perf_counter() - t0) * 1000,
                    destination=current,
                )

            for neighbor in grid.neighbors(current):
                g_new = g[current] + 1
                if g_new < g.get(neighbor, float('inf')):
                    g[neighbor] = g_new
                    predecessors[neighbor] = current
                    counter += 1
                    f_new = g_new + self._h(neighbor, targets)
                    heapq.heappush(heap, (f_new, g_new, counter, neighbor))

        return SearchResult(
            algorithm='A*', heuristic=self.cost_fn_name, solved=False,
            expansions=expansions,
            elapsed_ms=(time.perf_counter() - t0) * 1000,
        )

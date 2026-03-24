"""
session.py
Orquesta las ejecuciones: benchmark, simulación aleatoria y menú interactivo.

Una Session agrupa un Grid con el conjunto de Searchers a usar,
y expone métodos para ejecutar y reportar resultados.
"""

from grid import Grid, Cell
from search import (
    SearchResult,
    BreadthFirstSearcher,
    DepthFirstSearcher,
    GreedySearcher,
    AStarSearcher,
)
from render import draw_grid
from report import print_result, print_scoreboard, print_averages


# Conjunto completo de searchers usados en el benchmark
def _default_searchers():
    return [
        BreadthFirstSearcher(),
        DepthFirstSearcher(),
        GreedySearcher('manhattan'),
        GreedySearcher('euclidean'),
        AStarSearcher('manhattan'),
        AStarSearcher('euclidean'),
    ]


class Session:
    """
    Agrupa un Grid y coordina la ejecución de algoritmos sobre él.
    """

    def __init__(self, grid: Grid):
        self.grid     = grid
        self.searchers = _default_searchers()

    # ── benchmark ──────────────────────────────────────────────────────────

    def benchmark(self, origin: Cell | None = None,
                  show_grid: bool = True) -> list[SearchResult]:
        """
        Ejecuta todos los searchers desde `origin` (defecto: grid.entry).
        Imprime métricas individuales, scoreboard y visualización.
        """
        origin  = origin or self.grid.entry
        targets = self.grid.exits

        print(f'\n{"═"*60}')
        print(f'  Origen  : {origin}')
        print(f'  Salidas : {targets}')
        print(f'{"═"*60}')

        results = [s.solve(self.grid, origin, targets) for s in self.searchers]

        for r in results:
            print_result(r)

        print_scoreboard(results)

        if show_grid:
            # Mostrar el laberinto con el camino de A* Manhattan
            astar_result = next(
                (r for r in results if r.algorithm == 'A*' and r.heuristic == 'manhattan'),
                None
            )
            if astar_result and astar_result.solved:
                print('  Laberinto — camino A* [manhattan]')
                print(draw_grid(self.grid, astar_result))

        return results

    # ── simulación aleatoria ────────────────────────────────────────────────

    def simulate_random_origins(self, n: int = 5) -> None:
        """
        Ejecuta el benchmark desde n orígenes aleatorios y muestra promedios.
        """
        origins = self.grid.random_open_cells(n)

        print(f'\n{"═"*60}')
        print(f'  SIMULACIÓN — {n} orígenes aleatorios')
        print(f'{"═"*60}')

        # Acumular por label de searcher (la clave coincide con s.label)
        accumulator: dict[str, list[dict]] = {s.label: [] for s in self.searchers}

        for i, origin in enumerate(origins, 1):
            print(f'\n  ── Origen #{i}: {origin}')
            results = self.benchmark(origin, show_grid=False)
            for s, r in zip(self.searchers, results):
                if r.solved:
                    accumulator[s.label].append({
                        'steps':      r.steps,
                        'expansions': r.expansions,
                        'bf':         r.branching_factor,
                    })

        print_averages(accumulator, n)

    # ── menú interactivo ───────────────────────────────────────────────────

    def run_interactive(self) -> None:
        """Menú de terminal para uso manual durante la presentación."""
        while True:
            print('\n' + '═'*50)
            print('  PATHFINDER — Menú')
            print('═'*50)
            print('  1  Benchmark completo (origen por defecto)')
            print('  2  Ejecutar un algoritmo')
            print('  3  Simulación con orígenes aleatorios')
            print('  4  Ver laberinto vacío')
            print('  0  Salir')
            print('─'*50)

            opt = input('  › ').strip()

            if opt == '0':
                break

            elif opt == '1':
                self.benchmark()

            elif opt == '2':
                self._run_single()

            elif opt == '3':
                raw = input('  Cantidad de orígenes [default=5]: ').strip()
                n   = int(raw) if raw.isdigit() else 5
                self.simulate_random_origins(n)

            elif opt == '4':
                print(draw_grid(self.grid))

    def _run_single(self) -> None:
        """Sub-menú para elegir un algoritmo específico."""
        menu = {
            '1': BreadthFirstSearcher(),
            '2': DepthFirstSearcher(),
            '3': GreedySearcher('manhattan'),
            '4': GreedySearcher('euclidean'),
            '5': AStarSearcher('manhattan'),
            '6': AStarSearcher('euclidean'),
        }
        print('\n  Algoritmos:')
        for k, s in menu.items():
            print(f'    {k}  {s.label}')

        opt = input('  › ').strip()
        if opt not in menu:
            print('  Opción inválida.')
            return

        searcher = menu[opt]
        result   = searcher.solve(self.grid, self.grid.entry, self.grid.exits)

        print_result(result)
        if result.solved:
            print(draw_grid(self.grid, result))

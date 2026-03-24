"""
report.py
Formateo e impresión de resultados y métricas.

Funciones:
  print_result     — métricas de un único SearchResult
  print_scoreboard — tabla comparativa de múltiples resultados
  print_averages   — promedios de una simulación multi-origen
"""

from search import SearchResult


_W = 55  # ancho de separador


def _bar(char: str = '─') -> str:
    return char * _W


def print_result(result: SearchResult, show_grid_fn=None) -> None:
    """
    Imprime las métricas de un SearchResult.
    Si se pasa show_grid_fn (callable), lo invoca para mostrar el laberinto.
    """
    tag  = f'{result.algorithm}'
    if result.heuristic:
        tag += f'  [{result.heuristic}]'

    print(f'\n{_bar()}')
    print(f'  {tag}')
    print(_bar())

    if result.solved:
        print(f'  Status       :  ✔  solución encontrada')
        print(f'  Pasos        :  {result.steps}')
        print(f'  Expansiones  :  {result.expansions}')
        print(f'  Tiempo       :  {result.elapsed_ms:.3f} ms')
        print(f'  B* efectivo  :  {result.branching_factor:.4f}')
        if result.destination:
            print(f'  Destino      :  {result.destination}')
    else:
        print(f'  Status       :  ✘  sin solución')
        print(f'  Expansiones  :  {result.expansions}')
        print(f'  Tiempo       :  {result.elapsed_ms:.3f} ms')

    print(_bar())

    if show_grid_fn and result.solved:
        show_grid_fn(result)


def print_scoreboard(results: list[SearchResult]) -> None:
    """
    Imprime una tabla comparativa de todos los resultados.
    Resalta el mejor camino y el menor número de expansiones.
    """
    solved = [r for r in results if r.solved]

    best_steps  = min((r.steps for r in solved), default=None)
    best_expand = min((r.expansions for r in solved), default=None)

    col_algo  = 22
    col_steps =  8
    col_exp   = 13
    col_time  = 13
    col_bf    = 10

    header = (f"{'Algoritmo':<{col_algo}}"
              f"{'Pasos':>{col_steps}}"
              f"{'Expansiones':>{col_exp}}"
              f"{'ms':>{col_time}}"
              f"{'B*':>{col_bf}}")

    width = len(header) + 2
    bar   = '═' * width

    print(f'\n{bar}')
    print(f'  SCOREBOARD')
    print(bar)
    print(f'  {header}')
    print('─' * width)

    for r in results:
        label = r.algorithm
        if r.heuristic:
            label += f' [{r.heuristic[:3]}]'

        if r.solved:
            bf   = r.branching_factor
            mark_s = ' ★' if r.steps      == best_steps  else '  '
            mark_e = ' ★' if r.expansions == best_expand else '  '
            print(f"  {label:<{col_algo}}"
                  f"{r.steps:>{col_steps}}{mark_s}"
                  f"{r.expansions:>{col_exp}}{mark_e}"
                  f"{r.elapsed_ms:>{col_time}.3f}"
                  f"{bf:>{col_bf}.4f}")
        else:
            print(f"  {label:<{col_algo}}"
                  f"{'—':>{col_steps}}  "
                  f"{'—':>{col_exp}}  "
                  f"{r.elapsed_ms:>{col_time}.3f}"
                  f"{'—':>{col_bf}}")

    print(bar)
    if solved:
        print(f'  ★ = mejor valor en esa columna')
    print()


def print_averages(accumulator: dict[str, list[dict]], n_runs: int) -> None:
    """
    Imprime tabla de promedios de una simulación con múltiples orígenes.
    `accumulator` mapea label → lista de {'steps', 'expansions', 'bf'}.
    """
    print(f'\n{"═"*70}')
    print(f'  PROMEDIOS  ({n_runs} orígenes aleatorios)')
    print(f'{"═"*70}')

    hdr = f"{'Algoritmo':<24} {'Pasos avg':>10} {'Expansiones avg':>16} {'B* avg':>10}"
    print(f'  {hdr}')
    print('─' * 70)

    for label, runs in accumulator.items():
        if runs:
            avg_s  = sum(x['steps']      for x in runs) / len(runs)
            avg_e  = sum(x['expansions'] for x in runs) / len(runs)
            avg_bf = sum(x['bf']         for x in runs) / len(runs)
            print(f"  {label:<24} {avg_s:>10.1f} {avg_e:>16.1f} {avg_bf:>10.4f}")
        else:
            print(f"  {label:<24} {'—':>10} {'—':>16} {'—':>10}")

    print('═' * 70)

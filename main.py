"""
main.py
Punto de entrada del Pathfinder.

Uso:
  python main.py <laberinto.txt>           menú interactivo
  python main.py <laberinto.txt> --run     benchmark automático completo
"""

import sys
from grid import Grid
from session import Session


def main() -> None:
    if len(sys.argv) < 2:
        print('Uso: python main.py <laberinto.txt> [--run]')
        sys.exit(1)

    filepath = sys.argv[1]
    auto_run = '--run' in sys.argv

    print(f'\n  Cargando: {filepath}')
    grid = Grid(filepath)
    print(f'  {grid}')

    session = Session(grid)

    if auto_run:
        session.benchmark()
        session.simulate_random_origins(n=5)
    else:
        session.run_interactive()


if __name__ == '__main__':
    main()

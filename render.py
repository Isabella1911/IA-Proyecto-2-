"""
render.py
Renderizado visual del laberinto en terminal.

Usa bloques Unicode de doble ancho para representar celdas,
lo que produce una visualización proporcional y legible.
"""

from grid import Grid, Cell
from search import SearchResult

# Paleta de símbolos (2 caracteres cada uno para alinear columnas)
SYM = {
    'wall':   '▓▓',
    'open':   '  ',
    'route':  '░░',
    'origin': '◈ ',
    'target': '✦ ',
}


def draw_grid(grid: Grid, result: SearchResult | None = None,
              cap: int = 64) -> str:
    """
    Renderiza el laberinto limitado a `cap`×`cap` celdas.

    Si se pasa un SearchResult con solución, marca el camino encontrado.

    Leyenda:
      ▓▓  pared       ░░  camino solución
      ◈   entrada      ✦  salida
         espacio libre
    """
    route_set: set[tuple] = set()
    if result and result.solved:
        route_set = {(c.row, c.col) for c in result.route}

    exit_set = {(e.row, e.col) for e in grid.exits}
    origin    = (grid.entry.row, grid.entry.col)

    max_r = min(grid.rows, cap)
    max_c = min(grid.cols, cap)

    lines = []
    for r in range(max_r):
        row_buf = ''
        for c in range(max_c):
            pos = (r, c)
            ch  = grid.at(r, c)
            if ch == '1':
                row_buf += SYM['wall']
            elif pos == origin:
                row_buf += SYM['origin']
            elif pos in exit_set:
                row_buf += SYM['target']
            elif pos in route_set:
                row_buf += SYM['route']
            else:
                row_buf += SYM['open']
        lines.append(row_buf)

    if grid.rows > cap or grid.cols > cap:
        lines.append(f'  [ {grid.rows}×{grid.cols} — mostrando {max_r}×{max_c} ]')

    return '\n'.join(lines)

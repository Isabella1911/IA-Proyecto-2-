"""
grid.py
Representa el laberinto como un objeto Grid.

Codificación de celdas:
  WALL  = '1'   celda bloqueada
  OPEN  = '0'   celda transitable
  ENTRY = '2'   punto de entrada
  EXIT  = '3'   punto de salida
"""

import random
from dataclasses import dataclass, field
from typing import Iterator

# Movimientos en orden de prioridad: N, E, S, W
_MOVES = [(-1, 0), (0, 1), (1, 0), (0, -1)]

WALL  = '1'
OPEN  = '0'
ENTRY = '2'
EXIT  = '3'


@dataclass
class Cell:
    row: int
    col: int

    def __iter__(self):
        yield self.row
        yield self.col

    def __hash__(self):
        return hash((self.row, self.col))

    def __eq__(self, other):
        if isinstance(other, tuple):
            return (self.row, self.col) == other
        return (self.row, self.col) == (other.row, other.col)

    def __lt__(self, other):
        return (self.row, self.col) < (other.row, other.col)

    def as_tuple(self) -> tuple:
        return (self.row, self.col)

    def __repr__(self):
        return f'({self.row},{self.col})'


class Grid:
    """
    Encapsula el laberinto leído desde disco.
    Provee acceso a celdas, vecinos y posiciones especiales.
    """

    def __init__(self, filepath: str):
        self._cells: list[list[str]] = []
        self._entry: Cell | None = None
        self._exits: list[Cell] = []
        self._load(filepath)

    # ── carga ──────────────────────────────────────────────────────────────

    def _load(self, filepath: str) -> None:
        with open(filepath) as fh:
            for r, line in enumerate(fh):
                row = list(line.rstrip('\n'))
                if not row:
                    continue
                for c, ch in enumerate(row):
                    if ch == ENTRY:
                        self._entry = Cell(r, c)
                    elif ch == EXIT:
                        self._exits.append(Cell(r, c))
                self._cells.append(row)

    # ── propiedades públicas ────────────────────────────────────────────────

    @property
    def rows(self) -> int:
        return len(self._cells)

    @property
    def cols(self) -> int:
        return len(self._cells[0]) if self._cells else 0

    @property
    def entry(self) -> Cell:
        if self._entry is None:
            raise ValueError('No entry point (2) found in grid.')
        return self._entry

    @property
    def exits(self) -> list[Cell]:
        if not self._exits:
            raise ValueError('No exit point (3) found in grid.')
        return self._exits

    def at(self, row: int, col: int) -> str:
        return self._cells[row][col]

    def is_passable(self, row: int, col: int) -> bool:
        return (0 <= row < self.rows and
                0 <= col < self.cols and
                self._cells[row][col] != WALL)

    # ── navegación ──────────────────────────────────────────────────────────

    def neighbors(self, cell: Cell) -> Iterator[Cell]:
        """Vecinos transitables en orden N → E → S → W."""
        for dr, dc in _MOVES:
            nr, nc = cell.row + dr, cell.col + dc
            if self.is_passable(nr, nc):
                yield Cell(nr, nc)

    # ── utilidades ──────────────────────────────────────────────────────────

    def random_open_cells(self, count: int, seed: int = 0) -> list[Cell]:
        """Devuelve `count` celdas abiertas elegidas aleatoriamente."""
        random.seed(seed)
        pool = [
            Cell(r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if self._cells[r][c] == OPEN
        ]
        return random.sample(pool, min(count, len(pool)))

    def __repr__(self):
        return f'Grid({self.rows}x{self.cols}, entry={self._entry}, exits={self._exits})'

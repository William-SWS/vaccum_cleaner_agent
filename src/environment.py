import random
from collections import deque
from dataclasses import dataclass
from enum import Enum

# --8<-- [start:enums]
class Heading(Enum):
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3

    def turn_left(self) -> "Heading":
        return Heading((self.value - 1) % 4)

    def turn_right(self) -> "Heading":
        return Heading((self.value + 1) % 4)


_HEADING_DELTAS = {
    Heading.NORTH: (0, -1),
    Heading.EAST: (1, 0),
    Heading.SOUTH: (0, 1),
    Heading.WEST: (-1, 0),
}


class CellState(Enum):
    CLEAN = "clean"
    DIRTY = "dirty"
    OBSTACLE = "obstacle"


class Action(Enum):
    SUCK = "suck"
    MOVE_FORWARD = "move_forward"
    TURN_LEFT = "turn_left"
    TURN_RIGHT = "turn_right"
# --8<-- [end:enums]


# --8<-- [start:value-types]
@dataclass
class Configuration:
    width: int = 10
    height: int = 10
    dirt_probability: float = 0.3
    obstacle_probability: float = 0.1


@dataclass(frozen=True)
class Percept:
    is_current_cell_dirty: bool
    is_front_blocked: bool


@dataclass(frozen=True)
class MetricsSnapshot:
    clean_count: int
    dirty_count: int
    total_free_cells: int


@dataclass(frozen=True)
class RenderSnapshot:
    grid: tuple[tuple[CellState, ...], ...]
    agent_x: int
    agent_y: int
    agent_heading: Heading
# --8<-- [end:value-types]


# --8<-- [start:private-state]
class Environment:
    """Grid do aspirador de po: deterministico e parcialmente observavel.

    O agente nunca conhece a geografia (extensao, limites, obstaculos) nem o
    padrao de sujeira; toda informacao chega so por get_percept(), e toda
    mudanca de estado passa por execute_action(). Nenhum atributo interno e
    exposto fora desta classe.
    """

    def __init__(self, config: Configuration, seed: int | None = None):
        self._config = config
        self._grid: list[list[CellState]] = []
        self._agent_x = 0
        self._agent_y = 0
        self._agent_heading = Heading.NORTH
        self.reset(seed)

    def reset(self, seed: int | None = None) -> None:
        rng = random.Random(seed)
        width, height = self._config.width, self._config.height

        while True:
            grid = [[self._random_cell_state(rng) for _ in range(width)] for _ in range(height)]
            free_cells = [
                (x, y)
                for y in range(height)
                for x in range(width)
                if grid[y][x] is not CellState.OBSTACLE
            ]
            if free_cells and self._is_fully_connected(free_cells):
                break

        self._grid = grid
        self._agent_x, self._agent_y = rng.choice(free_cells)
        self._agent_heading = rng.choice(list(Heading))

    def _random_cell_state(self, rng: random.Random) -> CellState:
        r = rng.random()
        if r < self._config.obstacle_probability:
            return CellState.OBSTACLE
        if r < self._config.obstacle_probability + self._config.dirt_probability:
            return CellState.DIRTY
        return CellState.CLEAN

    def _is_fully_connected(self, free_cells: list[tuple[int, int]]) -> bool:
        free_set = set(free_cells)
        visited = {free_cells[0]}
        queue = deque([free_cells[0]])
        while queue:
            x, y = queue.popleft()
            for dx, dy in _HEADING_DELTAS.values():
                neighbor = (x + dx, y + dy)
                if neighbor in free_set and neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        return len(visited) == len(free_set)
# --8<-- [end:private-state]

    # --8<-- [start:get-percept]
    def get_percept(self) -> Percept:
        is_current_cell_dirty = self._grid[self._agent_y][self._agent_x] is CellState.DIRTY
        front_x, front_y = self._front_cell()
        is_front_blocked = not self._is_free(front_x, front_y)
        return Percept(is_current_cell_dirty=is_current_cell_dirty, is_front_blocked=is_front_blocked)
    # --8<-- [end:get-percept]

    # --8<-- [start:execute-action]
    def execute_action(self, action: Action) -> bool:
        if action is Action.SUCK:
            if self._grid[self._agent_y][self._agent_x] is CellState.DIRTY:
                self._grid[self._agent_y][self._agent_x] = CellState.CLEAN
                return True
            return False
        if action is Action.MOVE_FORWARD:
            front_x, front_y = self._front_cell()
            if self._is_free(front_x, front_y):
                self._agent_x, self._agent_y = front_x, front_y
                return True
            return False
        if action is Action.TURN_LEFT:
            self._agent_heading = self._agent_heading.turn_left()
            return True
        if action is Action.TURN_RIGHT:
            self._agent_heading = self._agent_heading.turn_right()
            return True
        raise ValueError(f"Acao desconhecida: {action}")
    # --8<-- [end:execute-action]

    # --8<-- [start:metrics-snapshot]
    def get_metrics_snapshot(self) -> MetricsSnapshot:
        flat_cells = [cell for row in self._grid for cell in row]
        clean_count = sum(1 for cell in flat_cells if cell is CellState.CLEAN)
        dirty_count = sum(1 for cell in flat_cells if cell is CellState.DIRTY)
        return MetricsSnapshot(
            clean_count=clean_count,
            dirty_count=dirty_count,
            total_free_cells=clean_count + dirty_count,
        )
    # --8<-- [end:metrics-snapshot]

    # --8<-- [start:render-snapshot]
    # Estado real do grid, exposto só para um driver de visualização (gui_demo.py)
    # desenhar a cena; agentes nunca recebem referência ao Environment, então não
    # têm como chamar isto — não afeta a fronteira agente/ambiente da ADR-0001.
    def get_render_snapshot(self) -> RenderSnapshot:
        return RenderSnapshot(
            grid=tuple(tuple(row) for row in self._grid),
            agent_x=self._agent_x,
            agent_y=self._agent_y,
            agent_heading=self._agent_heading,
        )
    # --8<-- [end:render-snapshot]

    def _front_cell(self) -> tuple[int, int]:
        dx, dy = _HEADING_DELTAS[self._agent_heading]
        return self._agent_x + dx, self._agent_y + dy

    def _is_free(self, x: int, y: int) -> bool:
        if not (0 <= x < self._config.width and 0 <= y < self._config.height):
            return False
        return self._grid[y][x] is not CellState.OBSTACLE

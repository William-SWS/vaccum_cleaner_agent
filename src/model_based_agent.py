from collections import deque
from environment import Action, CellState, Heading, Percept

_HEADING_DELTAS = {
    Heading.NORTH: (0, -1),
    Heading.EAST:(1,0),
    Heading.SOUTH: (0,1),
    Heading.WEST: (-1, 0),
}
_HEADING_FROM_DELTA = {delta: heading for heading, delta in _HEADING_DELTAS.items()}

class ModelBasedAgent:
    def __init__(self):
        self.reset()

    def reset(self) -> None:
        self._map: dict[tuple[int, int], CellState] = {}
        self._position = (0, 0)
        self._heading = Heading.NORTH
        self._frontier: deque[tuple[int, int]] = deque()
        self._visited: set[tuple[int, int]] = {(0, 0)}
        self._target: tuple[int, int] | None = None

    def choose_action(self, percept: Percept) -> Action:
        self._record_percept(percept)

        if percept.is_current_cell_dirty:
            return Action.SUCK

        unexplored_heading = self._unexplored_heading_from(self._position)
        if unexplored_heading is not None:
            self._target = None
            return self._turn_towards(unexplored_heading)

        if self._target is not None and not self._is_target_still_valid(self._target):
            self._target = None

        if self._target is None:
            self._target = self._nearest_reachable(CellState.DIRTY)
            if self._target is None:
                self._target = self._nearest_reachable(None)
        if self._target is None:
            return Action.TURN_RIGHT

        path = self._plan_path_to(self._target)
        if path is None or len(path) < 2:
            self._target = None
            return Action.TURN_RIGHT

        return self._action_towards(path[1])

    def update_after_action(self, percept: Percept, action: Action, action_succeeded: bool) -> None:
        if action is Action.TURN_LEFT:
            self._heading = self._heading.turn_left()
        elif action is Action.TURN_RIGHT:
            self._heading = self._heading.turn_right()
        elif action is Action.MOVE_FORWARD:
            front = self._front_cell()
            if action_succeeded:
                self._position = front
            else:
                self._map[front] = CellState.OBSTACLE
        elif action is Action.SUCK:
            if action_succeeded:
                self._map[self._position] = CellState.CLEAN

    def _front_cell(self) -> tuple[int, int]:
        dx, dy = _HEADING_DELTAS[self._heading]
        return (self._position[0] + dx, self._position[1] + dy)

    def _record_percept(self, percept: Percept) -> None:
        self._map[self._position] = CellState.DIRTY if percept.is_current_cell_dirty else CellState.CLEAN

        front = self._front_cell()
        if percept.is_front_blocked:
            self._map[front] = CellState.OBSTACLE
        elif front not in self._map and front not in self._visited:
            self._visited.add(front)
            self._frontier.append(front)

    def _unexplored_heading_from(self, position: tuple[int, int]) -> Heading | None:
        for heading in Heading:
            dx, dy = _HEADING_DELTAS[heading]
            neighbor = (position[0] + dx, position[1] + dy)
            if neighbor not in self._map and neighbor not in self._visited:
                return heading
        return None

    def _turn_towards(self, required_heading: Heading) -> Action:
        if required_heading is self._heading.turn_right():
            return Action.TURN_RIGHT
        return Action.TURN_LEFT

    def _is_target_still_valid(self, target: tuple[int, int]) -> bool:
        state = self._map.get(target)
        if state is None:
            return True
        return state is CellState.DIRTY

    def _nearest_reachable(self, wanted_state: CellState | None) -> tuple[int, int] | None:
        if wanted_state is CellState.DIRTY:
            candidates = [cell for cell, state in self._map.items() if state is CellState.DIRTY]
        else:
            candidates = [cell for cell in self._frontier if cell not in self._map]

        candidates.sort(key=lambda cell: abs(cell[0] - self._position[0]) + abs(cell[1] - self._position[1]))
        for candidate in candidates:
            path = self._plan_path_to(candidate)
            if path is not None and len(path) >= 2:
                return candidate
        return None

    def _plan_path_to(self, target: tuple[int, int]) -> list[tuple[int, int]] | None:
        if target == self._position:
            return [self._position]

        queue = deque([self._position])
        came_from: dict[tuple[int, int], tuple[int, int] | None] = {self._position: None}

        while queue:
            current = queue.popleft()
            if current == target:
                break
            x, y = current
            for dx, dy in _HEADING_DELTAS.values():
                neighbor = (x + dx, y + dy)
                if neighbor in came_from:
                    continue
                is_known_passable = self._map.get(neighbor) in (CellState.CLEAN, CellState.DIRTY) or neighbor in self._visited
                if neighbor == target or is_known_passable:
                    came_from[neighbor] = current
                    queue.append(neighbor)

        if target not in came_from:
            return None

        path = []
        node = target
        while node is not None:
            path.append(node)
            node = came_from[node]
        path.reverse()
        return path

    def _action_towards(self, next_cell: tuple[int, int]) -> Action:
        delta = (next_cell[0] - self._position[0], next_cell[1] - self._position[1])
        required_heading = _HEADING_FROM_DELTA[delta]
        if required_heading is self._heading:
            return Action.MOVE_FORWARD
        return self._turn_towards(required_heading)
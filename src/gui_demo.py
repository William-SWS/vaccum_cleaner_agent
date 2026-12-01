import tkinter as tk
from tkinter import ttk

from environment import Action, CellState, Configuration, Environment, Heading
from metrics import step
from simple_reflex_agent import SimpleReflexAgent
from model_based_agent import ModelBasedAgent

GRID_SIZE = 5
CELL_SIZE = 70
AUTO_DELAY_MS = 150
MAX_STEPS = 500

CELL_COLORS = {
    CellState.CLEAN: "white",
    CellState.DIRTY: "#8b5a2b",
    CellState.OBSTACLE: "#555555",
}

AGENT_FACTORIES = {
    "Reativo Simples": SimpleReflexAgent,
    "Baseado em Modelos": ModelBasedAgent,
}


class GuiDemo:
    def __init__(self, root: tk.Tk):
        self._root = root
        self._config = Configuration(width=GRID_SIZE, height=GRID_SIZE)
        self._agent_name = tk.StringVar(value=next(iter(AGENT_FACTORIES)))
        self._is_auto_running = False
        self._step_count = 0

        self._build_widgets()
        self._new_episode()

    def _build_widgets(self) -> None:
        controls = tk.Frame(self._root)
        controls.pack(side=tk.TOP, fill=tk.X, padx=8, pady=8)

        tk.Label(controls, text="Agente:").pack(side=tk.LEFT)
        selector = ttk.Combobox(
            controls,
            textvariable=self._agent_name,
            values=list(AGENT_FACTORIES),
            state="readonly",
            width=20,
        )
        selector.pack(side=tk.LEFT, padx=(4, 12))
        selector.bind("<<ComboboxSelected>>", lambda _event: self._new_episode())

        tk.Button(controls, text="Passo", command=self._advance_one_step).pack(side=tk.LEFT, padx=4)
        self._auto_button = tk.Button(controls, text="Auto", command=self._on_auto_clicked)
        self._auto_button.pack(side=tk.LEFT, padx=4)
        tk.Button(controls, text="Reiniciar", command=self._new_episode).pack(side=tk.LEFT, padx=4)

        self._status_label = tk.Label(controls, text="")
        self._status_label.pack(side=tk.LEFT, padx=12)

        self._canvas = tk.Canvas(
            self._root,
            width=self._config.width * CELL_SIZE,
            height=self._config.height * CELL_SIZE,
            background="white",
        )
        self._canvas.pack(side=tk.TOP, padx=8, pady=(0, 8))

    def _new_episode(self) -> None:
        self._is_auto_running = False
        self._auto_button.config(text="Auto")
        self._step_count = 0
        self._env = Environment(self._config)
        self._agent = AGENT_FACTORIES[self._agent_name.get()]()
        self._draw()

    def _advance_one_step(self) -> None:
        action, success = step(self._env, self._agent)
        self._step_count += 1
        self._draw(last_action=action, last_success=success)

    def _on_auto_clicked(self) -> None:
        self._is_auto_running = not self._is_auto_running
        self._auto_button.config(text="Parar" if self._is_auto_running else "Auto")
        if self._is_auto_running:
            self._run_auto_tick()

    def _run_auto_tick(self) -> None:
        if not self._is_auto_running:
            return
        if self._step_count >= MAX_STEPS:
            self._is_auto_running = False
            self._auto_button.config(text="Auto")
            return
        self._advance_one_step()
        self._root.after(AUTO_DELAY_MS, self._run_auto_tick)

    def _draw(self, last_action: Action | None = None, last_success: bool | None = None) -> None:
        snapshot = self._env.get_render_snapshot()
        self._canvas.delete("all")

        for y, row in enumerate(snapshot.grid):
            for x, cell_state in enumerate(row):
                x0, y0 = x * CELL_SIZE, y * CELL_SIZE
                self._canvas.create_rectangle(
                    x0, y0, x0 + CELL_SIZE, y0 + CELL_SIZE,
                    fill=CELL_COLORS[cell_state], outline="#cccccc",
                )

        self._draw_agent(snapshot.agent_x, snapshot.agent_y, snapshot.agent_heading)
        self._update_status(last_action, last_success)

    def _draw_agent(self, x: int, y: int, heading: Heading) -> None:
        cx, cy = x * CELL_SIZE + CELL_SIZE / 2, y * CELL_SIZE + CELL_SIZE / 2
        r = CELL_SIZE * 0.35
        tips = {
            Heading.NORTH: [(cx, cy - r), (cx - r * 0.7, cy + r * 0.6), (cx + r * 0.7, cy + r * 0.6)],
            Heading.EAST: [(cx + r, cy), (cx - r * 0.6, cy - r * 0.7), (cx - r * 0.6, cy + r * 0.7)],
            Heading.SOUTH: [(cx, cy + r), (cx - r * 0.7, cy - r * 0.6), (cx + r * 0.7, cy - r * 0.6)],
            Heading.WEST: [(cx - r, cy), (cx + r * 0.6, cy - r * 0.7), (cx + r * 0.6, cy + r * 0.7)],
        }
        points = [coordinate for point in tips[heading] for coordinate in point]
        self._canvas.create_polygon(points, fill="#1b3a6b")

    def _update_status(self, last_action: Action | None, last_success: bool | None) -> None:
        metrics_snapshot = self._env.get_metrics_snapshot()
        status = f"passo {self._step_count} | limpas {metrics_snapshot.clean_count}/{metrics_snapshot.total_free_cells}"
        if last_action is not None:
            status += f" | ultima acao: {last_action.value} ({'ok' if last_success else 'falhou'})"
        self._status_label.config(text=status)


def main() -> None:
    root = tk.Tk()
    root.title("Aspirador de Po - Demonstracao")
    GuiDemo(root)
    root.mainloop()


if __name__ == "__main__":
    main()

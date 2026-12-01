from dataclasses import dataclass
from environment import Action, Environment


@dataclass(frozen=True)
class EpisodeResult:
    metric_a: int
    metric_b: int
    steps: int


def step(env: Environment, agent) -> tuple[Action, bool]:
    percept = env.get_percept()
    action = agent.choose_action(percept)
    success = env.execute_action(action)
    if hasattr(agent, "update_after_action"):
        agent.update_after_action(percept, action, success)
    return action, success


def compute_metric_a(clean_counts: list[int]) -> int:
    return sum(clean_counts)


def compute_metric_b(clean_counts: list[int], move_forward_count: int) -> int:
    return compute_metric_a(clean_counts) - move_forward_count


def run_episode(agent, env: Environment, max_steps: int = 500) -> EpisodeResult:
    clean_counts = []
    move_forward_count = 0

    for _ in range(max_steps):
        action, _ = step(env, agent)
        if action is Action.MOVE_FORWARD:
            move_forward_count += 1
        clean_counts.append(env.get_metrics_snapshot().clean_count)

    metric_a = compute_metric_a(clean_counts)
    metric_b = compute_metric_b(clean_counts, move_forward_count)
    return EpisodeResult(metric_a=metric_a, metric_b=metric_b, steps=len(clean_counts))
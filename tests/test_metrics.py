from environment import Action, Configuration, Environment
from metrics import compute_metric_a, compute_metric_b, run_episode
from simple_reflex_agent import SimpleReflexAgent


def test_compute_metric_a_sums_the_clean_counts():
    assert compute_metric_a([3, 4, 5]) == 12


def test_compute_metric_b_subtracts_move_forward_count():
    assert compute_metric_b([3, 4, 5], move_forward_count=2) == 10


def test_run_episode_always_runs_the_full_max_steps():
    config = Configuration(width=3, height=3, dirt_probability=0.3, obstacle_probability=0.0)
    env = Environment(config, seed=0)
    agent = SimpleReflexAgent()

    result = run_episode(agent, env, max_steps=20)

    assert result.steps == 20
    assert result.metric_b <= result.metric_a
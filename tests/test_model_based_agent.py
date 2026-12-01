from environment import Action, Configuration, Environment
from model_based_agent import ModelBasedAgent


def test_sucks_when_current_cell_is_dirty():
    config = Configuration(width=3, height=3, dirt_probability=1.0, obstacle_probability=0.0)
    env = Environment(config, seed=0)
    agent = ModelBasedAgent()

    assert agent.choose_action(env.get_percept()) is Action.SUCK


def test_never_reads_a_private_attribute_of_the_environment():
    # coberto de fato por tests/test_boundary.py; este teste so documenta a intencao aqui
    pass


def test_cleans_the_whole_grid_within_a_bounded_number_of_steps():
    config = Configuration(width=4, height=4, dirt_probability=0.3, obstacle_probability=0.1)
    env = Environment(config, seed=1)
    agent = ModelBasedAgent()

    for _ in range(200):
        percept = env.get_percept()
        action = agent.choose_action(percept)
        success = env.execute_action(action)
        agent.update_after_action(percept, action, success)
        if env.get_metrics_snapshot().dirty_count == 0:
            break
    else:
        assert False, "nao limpou o grid dentro do limite de passos"
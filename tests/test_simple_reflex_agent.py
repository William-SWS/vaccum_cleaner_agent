from environment import Action, Configuration, Environment
from simple_reflex_agent import SimpleReflexAgent

def test_sucks_when_current_cell_is_dirty():
    config = Configuration(width=3, height=3, dirt_probability=1.0, obstacle_probability=0.0)
    env = Environment(config, seed=0)
    agent = SimpleReflexAgent()

    assert agent.choose_action(env.get_percept()) is Action.SUCK

def test_moves_foward_when_clean_and_front_is_free():
    config = Configuration(width=3, height=3, dirt_probability=0.0, obstacle_probability=0.0)
    env = Environment(config, seed=0)
    agent = SimpleReflexAgent()

    assert agent.choose_action(env.get_percept()) is Action.MOVE_FORWARD

def test_turns_right_when_clean_and_front_is_blockesd():
    config = Configuration(width=3, height=3, dirt_probability=0.0, obstacle_probability=0.0)
    env = Environment(config, seed=1)
    agent = SimpleReflexAgent()

    assert agent.choose_action(env.get_percept()) is Action.TURN_RIGHT

def test_runs_a_full_episoded_without_errors():
    config = Configuration(width=4, height=4, dirt_probability=0.3, obstacle_probability=0.1)
    env = Environment(config, seed=1)
    agent = SimpleReflexAgent()

    for _ in range(20):
        action = agent.choose_action(env.get_percept())
        env.execute_action(action)
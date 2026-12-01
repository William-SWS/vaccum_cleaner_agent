from environment import Action, CellState, Configuration, Environment


def test_reset_is_deterministic_given_the_same_seed():
    config = Configuration(width=4, height=4, dirt_probability=0.3, obstacle_probability=0.1)

    env_a = Environment(config, seed=42)
    env_b = Environment(config, seed=42)

    for _ in range(4):
        percept_a = env_a.get_percept()
        percept_b = env_b.get_percept()
        assert percept_a == percept_b
        env_a.execute_action(Action.MOVE_FORWARD)
        env_b.execute_action(Action.MOVE_FORWARD)


def test_different_seeds_produce_different_layouts():
    config = Configuration(width=6, height=6, dirt_probability=0.4, obstacle_probability=0.2)

    env_a = Environment(config, seed=1)
    env_b = Environment(config, seed=2)

    snapshots_match = env_a.get_metrics_snapshot() == env_b.get_metrics_snapshot()
    percepts_match = env_a.get_percept() == env_b.get_percept()
    assert not (snapshots_match and percepts_match)


def test_percept_reports_dirt_on_an_all_dirty_grid():
    config = Configuration(width=3, height=3, dirt_probability=1.0, obstacle_probability=0.0)
    env = Environment(config, seed=0)

    assert env.get_percept().is_current_cell_dirty is True


def test_suck_cleans_the_current_cell_and_is_a_no_op_afterwards():
    config = Configuration(width=3, height=3, dirt_probability=1.0, obstacle_probability=0.0)
    env = Environment(config, seed=0)

    assert env.execute_action(Action.SUCK) is True
    assert env.get_percept().is_current_cell_dirty is False
    assert env.execute_action(Action.SUCK) is False


def test_move_forward_is_always_blocked_on_a_single_cell_grid():
    config = Configuration(width=1, height=1, dirt_probability=0.0, obstacle_probability=0.0)
    env = Environment(config, seed=0)

    for _ in range(4):
        assert env.get_percept().is_front_blocked is True
        assert env.execute_action(Action.MOVE_FORWARD) is False
        env.execute_action(Action.TURN_RIGHT)


def test_turning_is_never_blocked():
    config = Configuration(width=1, height=1, dirt_probability=0.0, obstacle_probability=0.0)
    env = Environment(config, seed=0)

    assert env.execute_action(Action.TURN_LEFT) is True
    assert env.execute_action(Action.TURN_RIGHT) is True


def test_metrics_snapshot_is_consistent_with_percept_after_cleaning():
    config = Configuration(width=3, height=3, dirt_probability=1.0, obstacle_probability=0.0)
    env = Environment(config, seed=0)

    before = env.get_metrics_snapshot()
    assert before.dirty_count == 9
    assert before.clean_count == 0
    assert before.total_free_cells == 9

    env.execute_action(Action.SUCK)

    after = env.get_metrics_snapshot()
    assert after.dirty_count == 8
    assert after.clean_count == 1
    assert after.total_free_cells == 9


def test_render_snapshot_matches_real_grid_and_agent_pose():
    config = Configuration(width=3, height=3, dirt_probability=1.0, obstacle_probability=0.0)
    env = Environment(config, seed=0)

    snapshot = env.get_render_snapshot()
    assert len(snapshot.grid) == 3
    assert all(len(row) == 3 for row in snapshot.grid)
    assert snapshot.grid[snapshot.agent_y][snapshot.agent_x] is CellState.DIRTY

    env.execute_action(Action.SUCK)

    updated_snapshot = env.get_render_snapshot()
    assert updated_snapshot.grid[updated_snapshot.agent_y][updated_snapshot.agent_x] is CellState.CLEAN


def test_reset_regenerates_a_fresh_layout():
    config = Configuration(width=4, height=4, dirt_probability=0.3, obstacle_probability=0.1)
    env = Environment(config, seed=1)
    snapshot_before = env.get_metrics_snapshot()

    env.reset(seed=2)

    env.reset(seed=1)
    snapshot_replayed = env.get_metrics_snapshot()

    assert snapshot_replayed == snapshot_before

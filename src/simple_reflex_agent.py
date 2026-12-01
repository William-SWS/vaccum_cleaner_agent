from environment import Action, Percept

class SimpleReflexAgent:
    def __init__(self):
        self.name = "simple_reflex"

    def reset(self) -> None:
        pass        #Sem estado interno

    def choose_action(self, percept: Percept) -> Action:
        if percept.is_current_cell_dirty:
            return Action.SUCK
        if not percept.is_front_blocked:
            return Action.MOVE_FORWARD
        return Action.TURN_RIGHT 
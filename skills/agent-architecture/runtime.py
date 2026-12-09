"""Small policy boundary for a draft agent. In-memory teaching example only."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class State:
    project: str
    operation: str
    remaining: int = 3
    phase: str = "search"
    revision: str | None = None


def step(state, propose, service):
    """Run one transition. Only trusted application code supplies state and service."""
    if not service.allowed(state.project):
        # A denial is a response to the caller, never an operation checkpoint.
        return replace(state, phase="denied", revision=None)
    state = service.states.get((state.project, state.operation), state)
    result = transition(state, propose, service)
    service.checkpoint(result)
    return result


def transition(state, propose, service):
    if state.phase in {"done", "denied", "review", "exhausted"}:
        return state
    if state.phase == "pending":
        # A lost acknowledgement permits a receipt lookup only.
        try:
            status = service.lookup(state.project, state.operation, state.revision)
        except TimeoutError:
            status = "unknown"
        return replace(state, phase="done" if status == "confirmed" else "review")
    if state.remaining <= 0:
        return replace(state, phase="exhausted")
    state = replace(state, remaining=state.remaining - 1)
    service.checkpoint(state)
    try:
        action = propose(state.phase, state.revision)
    except TimeoutError:
        return replace(state, phase="exhausted") if state.remaining == 0 else state
    if action == {"action": "stop"}:
        return replace(state, phase="review")
    if state.phase == "search" and action == {"action": "read"}:
        revision = service.current(state.project)
        if not revision:
            return replace(state, phase="review")
        return replace(state, phase="ready", revision=revision)
    if state.phase == "ready" and state.revision and action == {"action": "draft"}:
        pending = replace(state, phase="pending")
        service.checkpoint(pending)
        try:
            # The service rechecks scope and revision atomically with the effect.
            status = service.save(state.project, state.operation, state.revision)
        except TimeoutError:
            return pending
        if status == "confirmed":
            return replace(pending, phase="done")
        if status == "unknown":
            return pending
        return replace(pending, phase="review")
    # Invalid proposals consume a turn without gaining a capability.
    return replace(state, phase="exhausted") if state.remaining == 0 else state


class Fixture:
    """Trusted local double. No network, credentials or model required."""

    def __init__(self):
        self.access = True
        self.revision = "r2"
        self.saved = {}
        self.last = None
        self.states = {}
        self.lose_reply = False
        self.writes = 0

    def allowed(self, project):
        return self.access and project == "A"

    def current(self, project):
        return self.revision if self.allowed(project) else None

    def checkpoint(self, state):
        self.last = state
        self.states[state.project, state.operation] = state

    def save(self, project, key, revision):
        self.writes += 1
        if not self.allowed(project) or revision != self.revision:
            return "rejected"
        if self.saved.setdefault((project, key), revision) != revision:
            return "rejected"
        if self.lose_reply:
            raise TimeoutError
        return "confirmed"

    def lookup(self, project, key, revision):
        if self.allowed(project) and self.saved.get((project, key)) == revision:
            return "confirmed"
        return "unknown"


def scripted(*actions):
    sequence = iter(actions)
    return lambda phase, revision: next(sequence)


def demo():
    service = Fixture()
    service.lose_reply = True
    model = scripted({"action": "read"}, {"action": "draft"})
    ready = step(State("A", "op1"), model, service)
    pending = step(ready, model, service)
    if pending.phase != "pending" or pending != service.last:
        raise AssertionError("Expected pending checkpoint")
    resumed = step(service.last, model, service)
    if resumed.phase != "done" or service.writes != 1 or len(service.saved) != 1:
        raise AssertionError("Expected recovery without another write")
    print("search -> ready -> pending -> done (one write, scripted proposals)")


if __name__ == "__main__":
    demo()

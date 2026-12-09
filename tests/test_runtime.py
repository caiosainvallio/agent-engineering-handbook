import runpy
import unittest

from scripts.check import ROOT

runtime = runpy.run_path(str(ROOT / "skills/agent-architecture/runtime.py"))
Fixture, State, step, scripted = (runtime[k] for k in ("Fixture", "State", "step", "scripted"))
READ, DRAFT = {"action": "read"}, {"action": "draft"}


class Runtime(unittest.TestCase):
    def setUp(self):
        self.service = Fixture()
        self.start = State("A", "op", remaining=2)

    def advance(self, state, *actions):
        model = scripted(*actions)
        for _ in actions:
            state = step(state, model, self.service)
        return state

    def test_normal_and_terminal(self):
        end = self.advance(self.start, READ, DRAFT)
        self.assertEqual(end.phase, "done")
        self.assertEqual(self.service.saved, {("A", "op"): "r2"})
        self.assertEqual(step(end, scripted(), self.service), end)
        self.assertEqual(self.service.writes, 1)

    def test_invalid_proposals_cannot_expand_scope_or_budget(self):
        end = self.advance(self.start, DRAFT, dict(READ, project="B"), READ)
        self.assertEqual(end.phase, "exhausted")
        self.assertEqual(self.service.writes, 0)
        self.assertEqual(self.advance(self.start, READ, dict(DRAFT, publish=True)).phase, "exhausted")
        self.assertFalse(self.service.saved)

    def test_lost_response_and_restart_without_model_budget(self):
        self.service.lose_reply = True
        state = self.advance(self.start, READ, DRAFT)
        self.assertEqual((state.phase, state.remaining), ("pending", 0))
        self.assertEqual(self.service.last, state)
        self.assertEqual(step(self.service.last, scripted(), self.service).phase, "done")
        self.assertEqual(self.service.writes, 1)

    def test_crash_after_checkpoint_before_dispatch(self):
        def crash(*args):
            raise RuntimeError("worker lost")
        self.service.save = crash
        with self.assertRaises(RuntimeError):
            self.advance(self.start, READ, DRAFT)
        self.assertEqual(step(self.service.last, scripted(), self.service).phase, "review")
        self.assertFalse(self.service.saved)

    def test_stale_revision_and_revocation(self):
        ready = self.advance(self.start, READ)
        self.service.revision = "r3"
        self.assertEqual(self.advance(ready, DRAFT).phase, "review")
        self.assertFalse(self.service.saved)
        self.service.access = False
        self.assertEqual(step(self.service.last, scripted(), self.service).phase, "denied")
        self.assertEqual(step(ready, scripted(), self.service).phase, "denied")

    def test_abstention_and_absent_source(self):
        self.assertEqual(self.advance(self.start, {"action": "stop"}).phase, "review")
        self.service.revision = None
        self.assertEqual(self.advance(self.start, READ).phase, "review")
        self.assertFalse(self.service.saved)

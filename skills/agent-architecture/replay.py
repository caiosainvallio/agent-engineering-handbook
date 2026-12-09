"""Exercise an idempotent write adapter against an isolated fixture."""

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Request:
    actor: str
    resource: str
    key: str
    payload: str


def check_replay(write, snapshot, expected_effect=None, read_receipt=None):
    """write(request) -> (status, receipt or None). snapshot() -> immutable effects.

    Supply an empty local fixture. The first response is deliberately discarded.
    Map project outcomes to ok, conflict and denied. Only ok may return a receipt.
    """

    def check(condition, message):
        if not condition:
            raise AssertionError(message)

    request = Request("owner", "draft-1", "op-1", "first")
    check(len(snapshot()) == 0, "Start with an empty fixture")
    expected = (
        expected_effect(request)
        if expected_effect is not None
        else ((request.resource, request.key), request.payload)
    )
    write(request)  # Simulate lost acknowledgement after dispatch.
    committed = tuple(snapshot())
    check(len(committed) == 1, "Expected one durable effect")
    status, receipt = write(request)
    check(status == "ok" and receipt is not None, "Replay needs a receipt")
    check(write(request) == (status, receipt), "Unstable receipt")
    check(tuple(snapshot()) == committed, "Replay changed durable effects")
    check(
        write(replace(request, payload="changed")) == ("conflict", None),
        "Key reuse with changed intent must conflict",
    )
    check(tuple(snapshot()) == committed, "Conflict changed state")
    check(
        write(replace(request, actor="outsider")) == ("denied", None),
        "Unauthorized caller received access or a receipt",
    )
    check(tuple(snapshot()) == committed, "Denied call changed state")
    check(committed == (expected,), "Wrong target, operation or payload")
    if read_receipt is not None:
        check(read_receipt(receipt) == expected, "Receipt belongs to another operation")
    return {"stable": True, "receipt_verified": read_receipt is not None}


def demo():
    effects = {}

    def write(req):
        if req.actor != "owner":
            return "denied", None
        key = (req.resource, req.key)
        stored = effects.setdefault(key, req.payload)
        if stored != req.payload:
            return "conflict", None
        return "ok", "receipt-1"

    check_replay(write, lambda: tuple(effects.items()))


if __name__ == "__main__":
    demo()
    print(
        "Synthetic replay passed. Supply your own isolated adapter to test the project."
    )

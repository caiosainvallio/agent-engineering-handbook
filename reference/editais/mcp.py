"""Small read-only MCP stdio teaching subset. One trusted local identity per process."""

import json
import sys
from .policy import encode, unique
from .store import records, tx

VERSION = "2025-11-25"
TOOL = {
    "name": "lookup",
    "description": "Read current notices for one authorized campus.",
    "inputSchema": {
        "type": "object",
        "required": ["campus"],
        "additionalProperties": False,
        "properties": {"campus": {"type": "string", "enum": ["Norte", "Sul"]}},
    },
}


def call(path, actor, args):
    if (
        not isinstance(args, dict)
        or set(args) != {"campus"}
        or args["campus"] not in ("Norte", "Sul")
    ):
        raise ValueError("invalid arguments")
    with tx(path) as db:
        return records(db, actor, args["campus"])


def serve(path, actor, lines=sys.stdin, output=sys.stdout):
    initialized = ready = False
    for line in lines:
        reply = {"jsonrpc": "2.0", "id": None}
        code = -32700
        try:
            msg = json.loads(line, object_pairs_hook=unique)
            code = -32600
            if (
                not isinstance(msg, dict)
                or msg.get("jsonrpc") != "2.0"
                or not isinstance(msg.get("method"), str)
            ):
                raise ValueError
            method, params = msg["method"], msg.get("params", {})
            if "id" not in msg:
                if method == "notifications/initialized" and initialized:
                    ready = True
                continue
            if type(msg["id"]) not in (int, str):
                raise ValueError
            reply["id"] = msg["id"]
            code = -32602
            if not isinstance(params, dict):
                raise ValueError
            if method == "initialize" and not initialized:
                if not isinstance(params.get("protocolVersion"), str):
                    raise ValueError
                initialized = True
                result = {
                    "protocolVersion": VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "editais", "version": "1.0"},
                }
            elif method == "ping":
                result = {}
            elif not ready:
                code = -32002
                raise ValueError
            elif method == "tools/list":
                result = {"tools": [TOOL]}
            elif method == "tools/call" and params.get("name") == "lookup":
                try:
                    result = {
                        "content": [
                            {
                                "type": "text",
                                "text": encode(call(path, actor, params["arguments"])),
                            }
                        ]
                    }
                except PermissionError:
                    result = {
                        "isError": True,
                        "content": [{"type": "text", "text": "access denied"}],
                    }
            else:
                code = -32602 if method == "tools/call" else -32601
                raise ValueError
            reply["result"] = result
        except (ValueError, KeyError, TypeError, RecursionError):
            reply["error"] = {"code": code, "message": "Request rejected"}
        print(encode(reply), file=output, flush=True)

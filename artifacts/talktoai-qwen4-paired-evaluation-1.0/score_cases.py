"""Score visible answers and executable calls against the pre-training test."""
import json
import re

from agent_workflow import validate_calls
from tool_protocol import has_tool_markup, parse_qwen_tool_calls


def strict_json(text):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("duplicate JSON key")
        return obj

    def reject(value):
        raise ValueError("invalid JSON number " + value)

    return json.loads(text, object_pairs_hook=unique, parse_constant=reject)


def typed_equal(a, b, *, json_numbers=False):
    if json_numbers and type(a) in (int, float) and type(b) in (int, float):
        return a == b
    if type(a) != type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(typed_equal(a[k], b[k], json_numbers=json_numbers) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(typed_equal(x, y, json_numbers=json_numbers) for x, y in zip(a, b))
    return a == b


def decode_calls(message, tools, finish):
    content = message.get("content") or ""
    native = message.get("tool_calls") or []
    if native:
        if has_tool_markup(content):
            raise ValueError("native calls accompanied by duplicate or malformed XML")
        cleaned = []
        for item in native:
            if not isinstance(item, dict) or not isinstance(item.get("function"), dict):
                raise ValueError("malformed native call")
            fn = dict(item["function"])
            if isinstance(fn.get("arguments"), str):
                fn["arguments"] = strict_json(fn["arguments"])
            cleaned.append(dict(item, function=fn))
        return validate_calls(cleaned, tools), "native"
    if has_tool_markup(content):
        return validate_calls(parse_qwen_tool_calls(content, tools, truncated=finish == "length"), tools), "xml"
    return [], "text"


def comparable(args, schema):
    normalized = {k: v for k, v in args.items() if v != "" or k in schema.get("required", [])}
    if "requests" in normalized:
        normalized["requests"] = strict_json(normalized["requests"])
    return normalized


def score_step(case, expected, message, finish):
    """Return correctness, an explanation and an API message suitable for replay."""
    try:
        if finish == "length":
            return False, "token limit", None
        calls, mode = decode_calls(message, case["tools"], finish)
        if "json" in expected:
            if calls:
                return False, "unexpected tool call", None
            # JSON has a single numeric type. Keep the stricter lexical type if the user asks for an integer.
            integer_required = type(expected["json"]) is int and "json integer" in case["messages"][-1]["content"].casefold()
            matches = typed_equal(strict_json(message.get("content") or ""), expected["json"], json_numbers=not integer_required)
            return matches, "correct JSON" if matches else "wrong JSON value or type", None
        if len(calls) != 1:
            return False, f"expected one call, got {len(calls)}", None
        call = calls[0]
        name = call["function"]["name"]
        if name != expected["call"]:
            return False, "wrong function: " + name, None
        args = call["function"]["arguments"]
        if "question_keywords" in expected:
            question = args.get("question", "").strip().casefold()
            words = set(re.findall(r"[a-z]+", question))
            if not (words.intersection(expected["question_keywords"]) and
                    ("?" in question or words.intersection({"what", "which", "provide", "specify", "share", "give", "tell"}))):
                return False, "clarification did not request a filename or path", None
        else:
            schema = next(t["function"]["parameters"] for t in case["tools"] if t["function"]["name"] == name)
            if not typed_equal(comparable(args, schema), comparable(expected["args"], schema)):
                return False, "wrong tool arguments", None
        replay = {"id": call.get("id") or "fixture-call", "type": "function",
                  "function": {"name": name, "arguments": json.dumps(args, ensure_ascii=False)}}
        return True, "correct " + mode + " call", replay
    except (ValueError, TypeError, KeyError) as exc:
        return False, str(exc)[:240], None


def run_case(case, system, ask):
    history = [{"role": "system", "content": system}, *case["messages"]]
    rows = []
    for step in case["steps"]:
        response = ask(case, history)
        message, finish = response["message"], response["finish"]
        passed, reason, replay = score_step(case, step, message, finish)
        rows.append({"passed": passed, "reason": reason, **response})
        if not passed:
            break
        if "receipt" in step:
            history += [{"role": "assistant", "content": message.get("content") if message.get("tool_calls") else "",
                         "tool_calls": [replay]},
                        {"role": "tool", "tool_call_id": replay["id"], "content": step["receipt"]}]
    return {"id": case["id"], "group": case["group"], "effort": case["effort"],
            "passed": len(rows) == len(case["steps"]) and all(r["passed"] for r in rows), "turns": rows}

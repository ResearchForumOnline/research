"""Run the sealed cases on one verified llama.cpp server at a time."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import socket
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

from score_cases import run_case

PROTOCOL_SHA = "494f9fa7f0477b1aa80334e33562d9a4553792fed177e146342d4b35eae29993"
ALIAS = "paired-model"
loopback = build_opener(ProxyHandler({}))


def save(path, data):
    temp = path.with_suffix(path.suffix + ".partial")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    temp.replace(path)


def load_protocol(path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != PROTOCOL_SHA:
        raise ValueError("sealed evaluation integrity failure")
    return json.loads(data)


def request(port, path, key, timeout, body=None):
    req = Request(f"http://127.0.0.1:{port}{path}", data=None if body is None else json.dumps(body).encode(),
                  headers={"Content-Type": "application/json", "Authorization":"Bearer "+key})
    try:
        with loopback.open(req, timeout=timeout) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code}: " + exc.read(400).decode(errors="replace")) from exc


@contextlib.contextmanager
def server(exe, weights, env, logpath):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    key = secrets.token_urlsafe(24)
    cmd = [str(exe), "-m", str(weights), "--alias", ALIAS, "--host", "127.0.0.1", "--port", str(port),
           "--no-webui", "--no-slots", "--jinja", "--parallel", "1", "--ctx-size", "8192", "-b", "256",
           "-ub", "128", "--reasoning-effort", "high", "--no-warmup", "--log-verbosity", "3",
           "--top-k", "20", "--top-p", "0.95", "--min-p", "0", "--fit", "on", "--fit-target", "1024"]
    with open(logpath, "wb") as log:
        process = subprocess.Popen(cmd, env=dict(env, LLAMA_API_KEY=key), stdout=log, stderr=subprocess.STDOUT,
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            deadline = time.monotonic()+360
            while time.monotonic()<deadline and process.poll() is None:
                try:
                    if request(port, "/health", key, 3).get("status") == "ok":
                        break
                except (OSError, URLError, RuntimeError, ValueError):
                    pass
                time.sleep(1)
            else:
                detail = Path(logpath).read_text(errors="replace")[-1800:].replace(key, "[redacted]")
                raise RuntimeError("llama-server failed to become ready. " + detail)
            if ALIAS not in [m["id"] for m in request(port, "/v1/models", key, 8)["data"]]:
                raise RuntimeError("unexpected local model")
            yield port, key
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def ask_model(case, history, spec, port, key):
    effort = case["effort"]
    body = {"model": ALIAS, "messages": history, "stream":False, "temperature":spec["temperature"],
            "seed":spec["seed"], "top_k":20, "top_p":0.95, "min_p":0,
            "chat_template_kwargs":{"reasoning_effort":effort, "enable_thinking":effort!="off"},
            "max_tokens":spec["reasoning_tokens" if case["group"]=="reasoning" else "tool_tokens"],
            "cache_prompt":True}
    if case["tools"]:
        body["tools"] = case["tools"]
    start = time.monotonic()
    data = request(port, "/v1/chat/completions", key, spec["seconds_per_request"], body)
    choice = data["choices"][0]
    m = choice["message"]
    # Only the visible answer and proposed calls are kept. Some renderers include reasoning tags in content.
    content = re.sub(r"<think>.*?(?:</think>|$)", "", m.get("content") or "", flags=re.S)
    if "</think>" in content:
        content = content.split("</think>")[-1]
    filtered = {"content":content, "tool_calls":m.get("tool_calls") or []}
    return {"message":filtered, "finish":choice.get("finish_reason"), "seconds":round(time.monotonic()-start, 3),
            "usage":{k:data.get("usage", {}).get(k) for k in ("prompt_tokens", "completion_tokens")}}


def evaluate(label, weights_hash, exe, weights, env, spec, out, logdir):
    path = out/(label+"-responses.json")
    report = json.loads(path.read_bytes()) if path.is_file() else {
        "label":label, "model_sha256":weights_hash, "protocol_sha256":PROTOCOL_SHA, "rows":[]}
    if report["model_sha256"] != weights_hash or report["protocol_sha256"] != PROTOCOL_SHA:
        raise ValueError("resume provenance mismatch")
    done = {r["id"] for r in report["rows"]}
    cases = [c for c in spec["cases"] if c["id"] not in done]
    if cases:
        with server(exe, weights, env, logdir/(label+"-server.log")) as (port,key):
            def ask(case, history):
                for attempt in range(2):
                    try:
                        return ask_model(case, history, spec, port, key)
                    except (OSError, URLError) as exc:
                        if attempt:
                            raise RuntimeError("incomplete model evaluation at " + case["id"]) from exc
            for case in cases:
                row = run_case(case, spec["system"], ask)
                report["rows"].append(row)
                save(path, report)
                print(label, len(report["rows"]), case["id"], "pass" if row["passed"] else "miss", flush=True)
    if [r["id"] for r in report["rows"]] != [c["id"] for c in spec["cases"]]:
        raise ValueError("incomplete or reordered evaluation")
    return report


def summarize(reports, spec):
    ids = [c["id"] for c in spec["cases"]]
    groups = ("reasoning", "tools")
    scores, pairs = {}, {}
    for label, report in reports.items():
        if [r["id"] for r in report["rows"]] != ids:
            raise ValueError("cannot compare incomplete runs")
        scores[label] = {g:sum(r["passed"] for r in report["rows"] if r["group"]==g) for g in groups}
        scores[label]["total"] = sum(scores[label].values())
    candidate = reports["candidate"]["rows"]
    for label in ("base","research"):
        ref = reports[label]["rows"]
        pairs[label] = {"candidate_wins":[a["id"] for a,b in zip(candidate,ref) if a["passed"] and not b["passed"]],
                        "candidate_losses":[a["id"] for a,b in zip(candidate,ref) if b["passed"] and not a["passed"]]}
    promote = all(all(scores["candidate"][g]>=scores[r][g] for g in groups)
                  and scores["candidate"]["total"] > scores[r]["total"] for r in ("base","research"))
    return {"protocol_sha256":PROTOCOL_SHA, "counts":{g:sum(c["group"]==g for c in spec["cases"]) for g in groups},
            "scores":scores, "paired":pairs, "meets_score_gate":promote, "rule":spec["promotion"]}

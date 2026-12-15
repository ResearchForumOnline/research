"""Repeat the 15 capped template-control items using only the published evaluation and parent weights."""
from pathlib import Path
from statistics import median
from urllib.request import build_opener, ProxyHandler, Request, HTTPRedirectHandler
import argparse
import contextlib
import hashlib
import json
import os
import re
import secrets
import socket
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parent
INPUTS = {
    "grade.py": "32f355ab82bf6258506e8c8c7c0fb093d2ab5f1e9617f93ad1470616531a4185",
    "research-template.jinja": "e1575ed2ff47b7829d5efcdf784e422b6a1e62bb7bf43fc3a3b867b1d585c1ad",
    "release-suite.json": "13410d2acc2ed884762d77d74345890825fe1f0f4298bf88a309c2ad7c74addc",
    "responses.json": "b041441eb54bb039fc835c785858b0466e9c0211fc22203d408cc8d5fa92bd72",
    "repeat.json": "4f2cd7d6538dafd21ca83afbbbf528ecbb1be970968310747f8786636eb83cef",
}
SHARDS = {
    "Qwen4-35B-A3B-UD-IQ3_S-00001-of-00002.gguf":
        "f90fbe8b2910dab37fb5302320f68282c760370834011f3b914f07641f02380b",
    "Qwen4-35B-A3B-UD-IQ3_S-00002-of-00002.gguf":
        "419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4",
}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def check_files(folder, expected):
    for filename, digest in expected.items():
        if sha(folder / filename) != digest:
            raise ValueError(f"SHA-256 mismatch for {filename}")


def plan_replay():
    check_files(ROOT, INPUTS)
    spec = read(ROOT / "release-suite.json")
    prior = read(ROOT / "responses.json")["release-suite"]["Context"]
    capped = {row["id"] for row in prior if row["finish"] == "length"}
    questions = [q for q in spec["cases"] if q["id"] in capped]
    if len(questions) != 15 or spec["max_tokens"] != 42 or any(q["group"] == "tools" for q in questions):
        raise ValueError("Unexpected selection or token budget")
    plan = [(q, n) for i, q in enumerate(questions)
            for n in ((42, 126) if i % 2 == 0 else (126, 42))]
    order = [[q["id"], n] for q, n in plan]
    if order != read(ROOT / "repeat.json")["order"]:
        raise ValueError("Replay order differs from the paper")
    return spec, plan, order


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


@contextlib.contextmanager
def server(exe, model):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    key = secrets.token_urlsafe(32)
    args = [
        str(exe), "-m", str(model), "--alias", "review", "--host", "127.0.0.1", "--port", str(port),
        "--no-webui", "--no-slots", "--jinja", "--parallel", "1", "-c", "2048", "-b", "256",
        "-ub", "128", "--no-warmup", "--log-verbosity", "3", "--fit", "on", "--fit-target", "1024",
        "--reasoning-effort", "off", "--cache-ram", "0", "--chat-template-file", str(ROOT / "research-template.jinja"),
    ]
    keep = {"SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA",
            "APPDATA", "PATH", "LD_LIBRARY_PATH", "CUDA_VISIBLE_DEVICES", "HOME", "LANG"}
    env = {k: v for k, v in os.environ.items() if k.upper() in keep}
    env["LLAMA_API_KEY"] = key
    http = build_opener(ProxyHandler({}), NoRedirect())

    def query(path, body=None, timeout=800):
        req = Request(
            f"http://127.0.0.1:{port}/{path}",
            data=None if body is None else json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "Authorization": "Bearer " + key},
        )
        with http.open(req, timeout=timeout) as res:
            return json.load(res)

    with tempfile.TemporaryFile() as log:
        process = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, env=env,
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            deadline = time.monotonic() + 1200
            while process.poll() is None and time.monotonic() < deadline:
                try:
                    if query("health", timeout=5).get("status") == "ok":
                        break
                except (OSError, ValueError):
                    pass
                time.sleep(2)
            else:
                log.seek(max(0, log.seek(0, 2) - 1000))
                raise RuntimeError(log.read().decode(errors="replace").replace(key, "[redacted]"))
            yield query
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=25)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def ask(query, q, spec, budget):
    body = dict(model="review", messages=[dict(role="user", content=q["prompt"])], stream=False,
                temperature=spec["temperature"], seed=spec["seed"],
                chat_template_kwargs=dict(reasoning_effort=spec["effort"], enable_thinking=spec["effort"] != "off"),
                max_tokens=budget, cache_prompt=True)
    start = time.monotonic()
    result = query("v1/chat/completions", body)
    seconds = time.monotonic() - start
    choice = result["choices"][0]
    message = choice["message"]
    if message.get("tool_calls"):
        raise ValueError("Unexpected tool request")
    text = re.sub(r"<think>.*?(?:</think>|$)", "", message.get("content") or "", flags=re.S)
    timings = result.get("timings") or {}
    return dict(id=q["id"], group=q["group"], content=text.split("</think>")[-1].strip(), calls=[],
                finish=choice["finish_reason"], tokens=result["usage"]["completion_tokens"],
                seconds=round(seconds, 3), tokens_per_second=timings.get("predicted_per_second"),
                prompt_ms=timings.get("prompt_ms"), budget=budget)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exe", nargs="?", type=Path, help="Trusted local llama-server")
    parser.add_argument("weights", nargs="?", type=Path, help="Folder with the two original UD-IQ3_S shards")
    parser.add_argument("--check-plan", action="store_true", help="Verify inputs and replay order offline")
    parser.add_argument("--out", type=Path, default=Path("repeat-local.json"))
    args = parser.parse_args()
    spec, plan, order = plan_replay()
    if args.check_plan:
        print("Verified five inputs, 15 capped items and all 30 requests in their archived order.")
        return
    if not args.exe or not args.weights:
        parser.error("Supply the engine and parent folder or use --check-plan")
    from grade import grade
    data = dict(engine=sha(args.exe), template=INPUTS["research-template.jinja"], inputs=INPUTS,
                parents=SHARDS, order=order, rows=[])
    if args.out.exists():
        prior = read(args.out)
        prefix = [[r["id"], r["budget"]] for r in prior["rows"]]
        if {**prior, "rows": []} != data or prefix != order[:len(prefix)]:
            raise ValueError("Output belongs to a different run")
        data = prior
    print("Checking both parent shards", flush=True)
    check_files(args.weights, SHARDS)
    if len(data["rows"]) < len(plan):
        with server(args.exe.resolve(), (args.weights / next(iter(SHARDS))).resolve()) as query:
            ask(query, dict(id="warm", group="warmup", prompt="Return the single digit 8."), spec, 42)
            for q, n in plan[len(data["rows"]):]:
                row = ask(query, q, spec, n)
                row["passed"] = grade(q, row)
                data["rows"].append(row)
                with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=args.out.parent, delete=False) as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                Path(f.name).replace(args.out)
                print(row["id"], n, row["finish"], row["passed"], flush=True)
    for n in (42, 126):
        rows = [r for r in data["rows"] if r["budget"] == n]
        print(n, "passes", sum(r["passed"] for r in rows), "complete",
              sum(r["finish"] == "stop" for r in rows), "median seconds", median(r["seconds"] for r in rows))


if __name__ == "__main__":
    main()

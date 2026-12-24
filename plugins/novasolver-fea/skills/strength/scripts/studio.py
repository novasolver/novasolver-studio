# /// script
# requires-python = ">=3.10"
# dependencies = ["novasolver-studio==0.8.0.post1"]
# ///
"""Call one NovaSolver Studio tool from a shell: no MCP connection needed.

  uv run studio.py list                              the tools, one line each
  uv run studio.py help update_case                  full description and arguments of one tool
  uv run studio.py import_geometry path=part.step physics=structural
  uv run studio.py update_case @changes.json         arguments as a JSON object from a file ("-" = standard input)
  uv run studio.py run_simulation case_id=c_... --wait 100

Arguments are name=value; a value that parses as JSON is read as JSON, anything else is text. A solver job runs in
the background and survives this command: --wait is how long to wait for it here (seconds). When it is still running,
the command prints the job_status call to repeat. The full structured answer goes to a JSON file and pictures go to
PNG files in --out (default: studio-out in the current folder); their paths are printed.
"""
import argparse
import asyncio
import base64
import json
import sys
import time
from pathlib import Path

STARTS_JOB = {"run_simulation", "check_convergence", "run_genesis"}


def arguments(words: list) -> dict:
    out = {}
    for w in words:
        if w == "-" or w.startswith("@") or w.lstrip().startswith("{"):
            text = sys.stdin.read() if w == "-" else Path(w[1:]).read_text(encoding="utf-8-sig") if w.startswith("@") else w
            try:
                part = json.loads(text)
            except ValueError as e:
                raise SystemExit(f"The arguments are not valid JSON: {e}. In a shell that eats quotes, use @file.json.")
            if not isinstance(part, dict):
                raise SystemExit("The arguments must be a JSON object.")
            out.update(part)
            continue
        name, eq, value = w.partition("=")
        if not eq:
            raise SystemExit(f"Expected name=value, a JSON object or @file.json, got: {w}")
        try:
            out[name] = json.loads(value)
        except ValueError:
            out[name] = value
    return out


def extra(data: dict) -> None:
    """What the tool's text leaves to the structured answer, but the next step needs."""
    bodies = data.get("bodies")
    if isinstance(bodies, dict):
        for k, v in bodies.items():
            print(f"body {k}: {json.dumps(v, ensure_ascii=False)}")
    c = data.get("convergence")
    if isinstance(c, dict) and c.get("levels"):
        num = lambda v: "n/a" if v is None else f"{v:.5g}"
        print(f"mesh study, {c.get('label')}: " + ", ".join(f"{x.get('size')} {num(x.get('value'))}" for x in c["levels"]) + f" {c.get('unit')}; error band (GCI) "
              f"{num(c.get('gci_pct'))} %, limit {num(c.get('tolerance_pct', 5))} % -> {'passed' if c.get('pass') else 'NOT passed'}")


def save(result, tool: str, folder: Path) -> None:
    n = 0
    for c in result.content:
        if c.type == "text":
            print(c.text)
        elif c.type == "image":
            folder.mkdir(parents=True, exist_ok=True)
            n += 1
            f = folder / f"{tool}-{time.strftime('%H%M%S')}-{n}.png"
            f.write_bytes(base64.b64decode(c.data))
            print(f"picture: {f.resolve()}")
    if result.structured_content:
        extra(result.structured_content)
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / f"{tool}.json"
        f.write_text(json.dumps(result.structured_content, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"all values: {f.resolve()}")


async def run(a) -> int:
    from novastudio.mcp_server import mcp
    tools = {t.name: t for t in await mcp.list_tools()}
    if a.tool == "list":
        for t in tools.values():
            print(f"{t.name}: {' '.join(t.description.split())[:150]}")
        return 0
    if a.tool == "help":
        for name in a.args or ["update_case"]:
            if name not in tools:
                raise SystemExit(f"No tool called {name}. Tools: {', '.join(tools)}")
            print(f"{name}\n{tools[name].description}\narguments: "
                  + json.dumps(tools[name].input_schema.get("properties", {}), ensure_ascii=False))
        return 0
    if a.tool not in tools:
        raise SystemExit(f"No tool called {a.tool}. Tools: {', '.join(tools)}")
    args = arguments(a.args)
    known = tools[a.tool].input_schema.get("properties", {})
    unknown = [k for k in args if k not in known]
    if unknown:
        raise SystemExit(f"{a.tool} has no argument {', '.join(unknown)}. It takes: {', '.join(known)}")
    if "language" in known:
        args.setdefault("language", "en")
    end = time.monotonic() + a.wait
    r = await mcp.call_tool(a.tool, args)
    job = (r.structured_content or {}).get("job_id") if a.tool in STARTS_JOB else None
    if job and not r.is_error and not (r.structured_content or {}).get("done"):
        lang = args.get("language", "en")
        while True:
            s = await mcp.call_tool("job_status", {"job_id": job, "language": lang,
                                                   "wait_s": max(0.0, min(60.0, end - time.monotonic()))})
            state = (s.structured_content or {}).get("state")
            if s.is_error or state not in ("queued", "running"):
                break
            if time.monotonic() >= end:
                print(s.content[0].text)
                print(f"Still running. Repeat: job_status job_id={job} wait_s=60   (then get_results case_id={args.get('case_id')})")
                return 0
        save(s, "job_status", a.out)
        if state != "done":
            return 1
    if a.tool in STARTS_JOB and not r.is_error:         # finished within the call or after waiting: the same full answer
        r = await mcp.call_tool("genesis_result" if a.tool == "run_genesis" else "get_results",
                                {"case_id": args["case_id"], "language": args.get("language", "en")})
    save(r, a.tool, a.out)
    return 1 if r.is_error else 0


def main(argv: list | None = None, prog: str | None = None) -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog=prog, description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tool", help="a tool name, or list, or help")
    ap.add_argument("args", nargs="*", help="name=value, a JSON object, @file.json or -")
    ap.add_argument("--wait", type=float, default=100.0, help="seconds to wait for a solver job (default 100)")
    ap.add_argument("--out", type=Path, default=Path("studio-out"), help="folder for JSON and PNG files")
    raise SystemExit(asyncio.run(run(ap.parse_args(argv))))


if __name__ == "__main__":
    main()

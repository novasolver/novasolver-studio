---
name: fatigue
description: Estimate how many load cycles a metal part survives, with finite element stress and the stress-life (S-N, Goodman) method on a STEP, IGES or STL file. Use when a load repeats or reverses and someone asks how long a part will last, whether it will crack after thousands or millions of cycles, or about fatigue life, fatigue safety factor, endurance limit, cyclic or alternating loads on brackets, shafts, levers, hinges or bike and machine parts.
---

# Fatigue under repeated loads

## Run it

Everything goes through `scripts/studio.py` in this skill's folder. It calls one tool of NovaSolver Studio, an open-source (GPL) engineering simulator from PyPI. The solver runs where this command runs; it uploads nothing.

```sh
uv run scripts/studio.py environment_check
```

- The first call downloads `novasolver-studio==0.8.0.post1` and its libraries from PyPI (a few hundred MB). On the person's own computer, say so and ask before that first call. In a sandbox, go ahead.
- Without `uv`: `python -m pip install novasolver-studio==0.8.0.post1` (Python 3.10 or newer, in a virtual environment on the person's computer), then `python scripts/studio.py ...`.
- On Linux, an import error about `libGLU.so.1` or `libGL.so.1` means the mesher's system libraries are missing: `apt-get install -y libglu1-mesa libgl1 libxrender1 libxcursor1 libxft2 libxinerama1`.
- If the package cannot be installed here, say that no simulation was run. Do not replace it with an estimate that reads like a result.

Run it from the folder that holds the part, with the full path of the script: pictures and full answers go to `studio-out` in the current folder. `list` shows the tools, `help TOOL` shows one tool's full description. Arguments are `name=value`. For `update_case`, put all the arguments in a JSON file and pass `"@file.json"` (PowerShell needs the quotes). Add `language=ja` or `language=zh` for Japanese or Chinese.

## Steps

1. **Get the geometry.** `import_geometry path=part.step physics=structural`. STEP keeps the faces, so prefer it to STL; for STL also give `units=mm`, `m` or `inch`. A design made in a chat or in CAD: export it as STEP first. No file yet: `list_templates`, then `create_case template=...` for a simple shape.
2. **Find the faces.** The import prints every face with its normal, area and centre. `render_view case_id=... quantity=faces` draws them with their numbers, and `view=iso_back` shows the other side; look at the picture before you choose. For a file with several parts the import also prints each body with its volume and centre: set `body_materials.<body>` for each.
3. **Set the conditions** with `update_case "@changes.json"`, for example:

```json
{"case_id": "c_...", "expected_revision": 1, "changes": {
  "materials.solid.preset": "steel",
  "boundaries.f1.role": "fixed",
  "boundaries.f8.role": "load", "boundaries.f8.force": "500 N", "boundaries.f8.direction": "-z",
  "physics.fatigue.enabled": true, "physics.fatigue.ratio": -1, "physics.fatigue.surface": "machined"}}
```

   Use the `revision` that the last answer printed. Take loads, material and supports from the person. If one is missing and would change the answer, ask, or state the value you assumed next to the result.
4. **Check the set-up.** `validate_case` repeats it in words: which face is held, which way each load points. Compare that with what the person asked for. A load on the wrong face still gives an answer. Holding a whole face is stiffer than bolts are: say so when the part is bolted.
5. **Solve.** `run_simulation case_id=... mode=preview` uses the built-in solver and needs nothing else installed. It waits 100 seconds, then prints the `job_status` call to repeat. After a failure, fix the reported cause before running again.
6. **Check the mesh** with `check_convergence case_id=...`: life depends steeply on stress, so a small mesh error changes it a lot.
7. **Show where it starts.** `render_view case_id=... quantity=fatigue_life`.

## Set the cycle

- The load you enter is the largest one in the cycle. `physics.fatigue.ratio` is smallest divided by largest: `-1` for a load that fully reverses, `0` for on and off, `0.5` for a load that never drops below half.
- `surface` is `polished`, `ground`, `machined`, `hot-rolled` or `as-forged`. A rough surface shortens life.
- Fatigue data come with `steel`, `alloy_steel`, `titanium`, `aluminium` and `copper`. For another metal give `materials.solid.su` and `materials.solid.se` from its data sheet. There is no fatigue method here for plastics, printed parts or welds: say so instead of borrowing metal data.
- The run must be static and linear. If the peak stress passes yield, the life is not valid; say that the part yields first.

Give life as an order of magnitude. Test lives scatter several times over at the same stress.

## Report

Lead with the answer to the person's question, then the numbers with units, then what was assumed. Keep these apart:

- **ran** and **converged**: the solver finished.
- **mesh convergence**: only when `check_convergence` passed. Otherwise say that the mesh error is unchecked.
- a mesh study that did not pass: give the error band it printed and use the number as a rough one. To improve it, set `mesh.refine.<face>` to a smaller element size at the fillet or hole that matters, and repeat.
- every `WARNING` line, in plain words.

Say what the calculation left out. Do not call a part safe, certified or verified: the calculation does not check the loads, the material or the way the part is made. Where a failure could hurt someone, say that a qualified engineer has to review it.

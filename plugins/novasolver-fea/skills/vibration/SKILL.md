---
name: vibration
description: Find the natural frequencies and vibration shapes of a part or assembly with finite element modal analysis on a STEP, IGES or STL file. Use when something shakes, rattles, hums or resonates, or someone asks whether a motor, fan, pump, propeller or engine speed will excite a bracket, frame, mount, arm or enclosure, or about resonance, natural or eigenfrequency, mode shapes, modal analysis, or how to make a part stiffer against vibration.
---

# Natural frequencies and resonance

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
  "materials.solid.preset": "aluminium",
  "physics.analysis": "modal", "physics.modes": 6,
  "boundaries.f1.role": "fixed"}}
```

   Use the `revision` that the last answer printed. Take loads, material and supports from the person. If one is missing and would change the answer, ask, or state the value you assumed next to the result.
4. **Check the set-up.** `validate_case` repeats it in words: which face is held, which way each load points. Compare that with what the person asked for. A load on the wrong face still gives an answer. Holding a whole face is stiffer than bolts are: say so when the part is bolted.
5. **Solve.** `run_simulation case_id=... mode=preview` uses the built-in solver and needs nothing else installed. It waits 100 seconds, then prints the `job_status` call to repeat. After a failure, fix the reported cause before running again.
6. **Check the mesh** with `check_convergence case_id=...` when a frequency is close to an excitation.
7. **Show the shapes.** `render_view case_id=... quantity=mode mode=1`, then `mode=2` and so on.

## Compare with what shakes it

- A shaft at N rpm shakes at N / 60 Hz. A fan or propeller with B blades also shakes at B x N / 60 Hz. Take the whole speed range, not one speed.
- Report each natural frequency next to those, and the distance between them in per cent. A common first aim is at least 20 % apart; the person's own limit comes first.
- To move a frequency up, add stiffness (ribs, thickness, a closer support) or take mass off the free end. Use `clone_case` and `compare_runs` to test a change.
- Loads do not change this result: it has no amplitude, damping or stress. How far it moves at resonance is not answered here.
- **Ask how heavy the attached motor, fan or load is.** It usually decides the answer, and the part's file does not contain it. There is no point mass here: add a solid block of about the right size in the CAD file, touching the part, export both as one STEP file, and set `body_props.<body>.rho` so that density times volume is its mass. Without the weight, run three or four masses and say in which range it resonates. A result for the bare part alone does not answer the question.

## Report

Lead with the answer to the person's question, then the numbers with units, then what was assumed. Keep these apart:

- **ran** and **converged**: the solver finished.
- **mesh convergence**: only when `check_convergence` passed. Otherwise say that the mesh error is unchecked.
- a mesh study that did not pass: give the error band it printed and use the number as a rough one. To improve it, set `mesh.refine.<face>` to a smaller element size at the fillet or hole that matters, and repeat.
- every `WARNING` line, in plain words.

Say what the calculation left out. Do not call a part safe, certified or verified: the calculation does not check the loads, the material or the way the part is made. Where a failure could hurt someone, say that a qualified engineer has to review it.

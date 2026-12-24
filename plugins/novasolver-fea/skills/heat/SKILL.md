---
name: heat
description: Calculate the temperature inside a part, and the stress when it heats up and cannot expand, with finite element analysis on a STEP, IGES or STL file. Use when someone asks how hot a heat sink, enclosure, bracket, cold plate or electronics mount gets, whether cooling is enough, whether a 3D-printed part will soften, or about heat conduction, convection, thermal simulation, thermal expansion, thermal stress, or heating by electric current in a busbar.
---

# Temperature and thermal stress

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

1. **Get the geometry.** `import_geometry path=part.step physics=thermal`. STEP keeps the faces, so prefer it to STL; for STL also give `units=mm`, `m` or `inch`. A design made in a chat or in CAD: export it as STEP first. No file yet: `list_templates`, then `create_case template=...` for a simple shape.
2. **Find the faces.** The import prints every face with its normal, area and centre. `render_view case_id=... quantity=faces` draws them with their numbers, and `view=iso_back` shows the other side; look at the picture before you choose. For a file with several parts the import also prints each body with its volume and centre: set `body_materials.<body>` for each.
3. **Set the conditions** with `update_case "@changes.json"`, for example:

```json
{"case_id": "c_...", "expected_revision": 1, "changes": {
  "materials.solid.preset": "aluminium",
  "boundaries.f3.role": "heat-flux", "boundaries.f3.flux": "5000 W/m2",
  "boundaries.f7.role": "convection", "boundaries.f7.h": "10 W/m2K", "boundaries.f7.tinf": "25 degC"}}
```

   Use the `revision` that the last answer printed. Take loads, material and supports from the person. If one is missing and would change the answer, ask, or state the value you assumed next to the result.
4. **Check the set-up.** `validate_case` repeats it in words: which face is held, which way each load points. Compare that with what the person asked for. A load on the wrong face still gives an answer. Holding a whole face is stiffer than bolts are: say so when the part is bolted.
5. **Solve.** `run_simulation case_id=... mode=preview` uses the built-in solver and needs nothing else installed. It waits 100 seconds, then prints the `job_status` call to repeat. After a failure, fix the reported cause before running again.
6. **Check the mesh** with `check_convergence case_id=...`.
7. **Show it.** `render_view case_id=... quantity=temp`.

## Set the heat

- Heat enters as a flux: watts divided by the area of the face, which the face list gives. 10 W on 2000 mm2 is 5000 W/m2.
- Every face that touches air needs `convection` with `h` and `tinf`. Faces left alone are insulated, which makes the part too hot. To set many at once, make a group in one `update_case` (`"face_groups.air": ["f1", "f2"]`) and use it in the next (`"boundaries.@air.role": "convection"`).
- `h` is the largest unknown. Still air is about 5 to 10 W/m2K, a small fan about 20 to 50. Solve both ends of the range and report both temperatures.
- Compare the hottest point with the limit of the material or component. PLA softens near 55 to 60 degC, PETG near 75 to 80, ABS near 95 to 105.

## Thermal stress

Import the part again with `physics=structural`, hold it as it is really held, and set `physics.T_ref` (the stress-free temperature) with `physics.thermal_load.mode=uniform` and `.temperature`. With `mode=solve`, the faces take the thermal fields and one run gives both temperature and stress.

This run is steady: the temperature after a long time. It has no radiation and does not compute the air flow, which is why `h` is an input.

## Report

Lead with the answer to the person's question, then the numbers with units, then what was assumed. Keep these apart:

- **ran** and **converged**: the solver finished.
- **mesh convergence**: only when `check_convergence` passed. Otherwise say that the mesh error is unchecked.
- a mesh study that did not pass: give the error band it printed and use the number as a rough one. To improve it, set `mesh.refine.<face>` to a smaller element size at the fillet or hole that matters, and repeat.
- every `WARNING` line, in plain words.

Say what the calculation left out. Do not call a part safe, certified or verified: the calculation does not check the loads, the material or the way the part is made. Where a failure could hurt someone, say that a qualified engineer has to review it.

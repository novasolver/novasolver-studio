"""Write the skills of plugins/novasolver-fea.  Run:  python plugins/make_fea_plugin.py [--check]

Each skill folder must work alone (a chat app may load one skill without the others), so the shared parts are written
into every SKILL.md and backend/novastudio/tool_cli.py is copied into every folder as scripts/studio.py. Edit here, never in the generated files.
The plugin has no MCP server on purpose: chat apps ignore servers that run on the person's computer, skills load everywhere.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "novasolver-fea"
VERSION = "0.8.0.post1"                     # the published PyPI release that every recipe below was run on

SCRIPT_HEAD = f"""# /// script
# requires-python = ">=3.10"
# dependencies = ["novasolver-studio=={VERSION}"]
# ///
"""

RUN = """## Run it

Everything goes through `scripts/studio.py` in this skill's folder. It calls one tool of NovaSolver Studio, an open-source (GPL) engineering simulator from PyPI. The solver runs where this command runs; it uploads nothing.

```sh
uv run scripts/studio.py environment_check
```

- The first call downloads `novasolver-studio=={version}` and its libraries from PyPI (a few hundred MB). On the person's own computer, say so and ask before that first call. In a sandbox, go ahead.
- Without `uv`: `python -m pip install novasolver-studio=={version}` (Python 3.10 or newer, in a virtual environment on the person's computer), then `python scripts/studio.py ...`.
- On Linux, an import error about `libGLU.so.1` or `libGL.so.1` means the mesher's system libraries are missing: `apt-get install -y libglu1-mesa libgl1 libxrender1 libxcursor1 libxft2 libxinerama1`.
- If the package cannot be installed here, say that no simulation was run. Do not replace it with an estimate that reads like a result.

Run it from the folder that holds the part, with the full path of the script: pictures and full answers go to `studio-out` in the current folder. `list` shows the tools, `help TOOL` shows one tool's full description. Arguments are `name=value`. For `update_case`, put all the arguments in a JSON file and pass `"@file.json"` (PowerShell needs the quotes). Add `language=ja` or `language=zh` for Japanese or Chinese.

## Steps

1. **Get the geometry.** `import_geometry path=part.step physics={physics}`. STEP keeps the faces, so prefer it to STL; for STL also give `units=mm`, `m` or `inch`. A design made in a chat or in CAD: export it as STEP first. No file yet: `list_templates`, then `create_case template=...` for a simple shape.
2. **Find the faces.** The import prints every face with its normal, area and centre. `render_view case_id=... quantity=faces` draws them with their numbers, and `view=iso_back` shows the other side; look at the picture before you choose. For a file with several parts the import also prints each body with its volume and centre: set `body_materials.<body>` for each.
3. **Set the conditions** with `update_case "@changes.json"`, for example:

```json
{example}
```

   Use the `revision` that the last answer printed. Take loads, material and supports from the person. If one is missing and would change the answer, ask, or state the value you assumed next to the result.
4. **Check the set-up.** `validate_case` repeats it in words: which face is held, which way each load points. Compare that with what the person asked for. A load on the wrong face still gives an answer. Holding a whole face is stiffer than bolts are: say so when the part is bolted.
5. **Solve.** `run_simulation case_id=... mode=preview` uses the built-in solver and needs nothing else installed. It waits 100 seconds, then prints the `job_status` call to repeat. After a failure, fix the reported cause before running again.
"""

REPORT = """
## Report

Lead with the answer to the person's question, then the numbers with units, then what was assumed. Keep these apart:

- **ran** and **converged**: the solver finished.
- **mesh convergence**: only when `check_convergence` passed. Otherwise say that the mesh error is unchecked.
- a mesh study that did not pass: give the error band it printed and use the number as a rough one. To improve it, set `mesh.refine.<face>` to a smaller element size at the fillet or hole that matters, and repeat.
- every `WARNING` line, in plain words.

Say what the calculation left out. Do not call a part safe, certified or verified: the calculation does not check the loads, the material or the way the part is made. Where a failure could hurt someone, say that a qualified engineer has to review it.
"""

SKILLS = {
    "strength": {
        "title": "Strength of a part or assembly",
        "physics": "structural",
        "description": "Work out whether a mechanical part or a bolted, stacked or press-fitted assembly will hold its load, with finite element "
                       "analysis (FEA) on a STEP, IGES or STL file. Use when someone asks if a bracket, shelf, frame, clamp, shaft or 3D-printed part "
                       "will break, bend, yield, buckle or slip, how much weight it can take, where the stress is highest, or wants a stress "
                       "analysis, safety factor, structural simulation or second opinion on another tool's stress test. Covers contact and "
                       "friction between parts, buckling, plastic yielding, rubber and large bending.",
        "example": '{"case_id": "c_...", "expected_revision": 1, "changes": {\n  "materials.solid.preset": "steel",\n  "boundaries.f1.role": "fixed",\n'
                   '  "boundaries.f8.role": "load", "boundaries.f8.force": "500 N", "boundaries.f8.direction": "-z"}}',
        "body": """6. **Check the mesh.** `check_convergence case_id=...` solves three meshes and gives the error band. Do it before you judge strength.
7. **Show it.** `render_view case_id=... quantity=vm`, and `export_results case_id=... format=report` for a printable report.

## Choose the right calculation

| Question | Set |
|---|---|
| Will it yield or bend too far? | the default static run; compare the peak stress with the yield stress |
| Is it slender and pushed along its length? | `physics.analysis=buckling`; the load factor says how many times the load it takes to buckle |
| Does the peak stress pass yield? | `materials.solid.model=elastoplastic` with `sy` and `H`, and `physics.analysis=nonlinear` |
| Does it bend by more than about its own thickness? | `physics.nonlinear={"large_deformation": true, "steps": "auto"}` with `physics.analysis=nonlinear` |
| Several parts in one STEP file? | `detect_contacts`, then `contacts.<interface>.type` = `bonded`, `frictionless` or `frictional` with `mu` |
| Its own weight, or spinning? | `physics.gravity.enabled`, `physics.rotation.enabled` with `rpm` and `axis` |
| 3D printed in PLA, PETG or ABS? | after the run, `print_check case_id=...` compares print directions |

A stress peak in a sharp inner corner or at the edge of a fixed face grows with every finer mesh. It is not a real stress: read the stress a little away from it with `probe_results`, or model the fillet.
Loads that repeat need the `fatigue` skill, and shaking needs `vibration`. A static result answers neither.
""",
    },
    "fatigue": {
        "title": "Fatigue under repeated loads",
        "physics": "structural",
        "description": "Estimate how many load cycles a metal part survives, with finite element stress and the stress-life (S-N, Goodman) method on a "
                       "STEP, IGES or STL file. Use when a load repeats or reverses and someone asks how long a part will last, whether it will "
                       "crack after thousands or millions of cycles, or about fatigue life, fatigue safety factor, endurance limit, cyclic or "
                       "alternating loads on brackets, shafts, levers, hinges or bike and machine parts.",
        "example": '{"case_id": "c_...", "expected_revision": 1, "changes": {\n  "materials.solid.preset": "steel",\n  "boundaries.f1.role": "fixed",\n'
                   '  "boundaries.f8.role": "load", "boundaries.f8.force": "500 N", "boundaries.f8.direction": "-z",\n'
                   '  "physics.fatigue.enabled": true, "physics.fatigue.ratio": -1, "physics.fatigue.surface": "machined"}}',
        "body": """6. **Check the mesh** with `check_convergence case_id=...`: life depends steeply on stress, so a small mesh error changes it a lot.
7. **Show where it starts.** `render_view case_id=... quantity=fatigue_life`.

## Set the cycle

- The load you enter is the largest one in the cycle. `physics.fatigue.ratio` is smallest divided by largest: `-1` for a load that fully reverses, `0` for on and off, `0.5` for a load that never drops below half.
- `surface` is `polished`, `ground`, `machined`, `hot-rolled` or `as-forged`. A rough surface shortens life.
- Fatigue data come with `steel`, `alloy_steel`, `titanium`, `aluminium` and `copper`. For another metal give `materials.solid.su` and `materials.solid.se` from its data sheet. There is no fatigue method here for plastics, printed parts or welds: say so instead of borrowing metal data.
- The run must be static and linear. If the peak stress passes yield, the life is not valid; say that the part yields first.

Give life as an order of magnitude. Test lives scatter several times over at the same stress.
""",
    },
    "vibration": {
        "title": "Natural frequencies and resonance",
        "physics": "structural",
        "description": "Find the natural frequencies and vibration shapes of a part or assembly with finite element modal analysis on a STEP, IGES or STL "
                       "file. Use when something shakes, rattles, hums or resonates, or someone asks whether a motor, fan, pump, propeller or "
                       "engine speed will excite a bracket, frame, mount, arm or enclosure, or about resonance, natural or eigenfrequency, "
                       "mode shapes, modal analysis, or how to make a part stiffer against vibration.",
        "example": '{"case_id": "c_...", "expected_revision": 1, "changes": {\n  "materials.solid.preset": "aluminium",\n'
                   '  "physics.analysis": "modal", "physics.modes": 6,\n  "boundaries.f1.role": "fixed"}}',
        "body": """6. **Check the mesh** with `check_convergence case_id=...` when a frequency is close to an excitation.
7. **Show the shapes.** `render_view case_id=... quantity=mode mode=1`, then `mode=2` and so on.

## Compare with what shakes it

- A shaft at N rpm shakes at N / 60 Hz. A fan or propeller with B blades also shakes at B x N / 60 Hz. Take the whole speed range, not one speed.
- Report each natural frequency next to those, and the distance between them in per cent. A common first aim is at least 20 % apart; the person's own limit comes first.
- To move a frequency up, add stiffness (ribs, thickness, a closer support) or take mass off the free end. Use `clone_case` and `compare_runs` to test a change.
- Loads do not change this result: it has no amplitude, damping or stress. How far it moves at resonance is not answered here.
- **Ask how heavy the attached motor, fan or load is.** It usually decides the answer, and the part's file does not contain it. There is no point mass here: add a solid block of about the right size in the CAD file, touching the part, export both as one STEP file, and set `body_props.<body>.rho` so that density times volume is its mass. Without the weight, run three or four masses and say in which range it resonates. A result for the bare part alone does not answer the question.
""",
    },
    "heat": {
        "title": "Temperature and thermal stress",
        "physics": "thermal",
        "description": "Calculate the temperature inside a part, and the stress when it heats up and cannot expand, with finite element analysis on a STEP, "
                       "IGES or STL file. Use when someone asks how hot a heat sink, enclosure, bracket, cold plate or electronics mount gets, "
                       "whether cooling is enough, whether a 3D-printed part will soften, or about heat conduction, convection, thermal "
                       "simulation, thermal expansion, thermal stress, or heating by electric current in a busbar.",
        "example": '{"case_id": "c_...", "expected_revision": 1, "changes": {\n  "materials.solid.preset": "aluminium",\n'
                   '  "boundaries.f3.role": "heat-flux", "boundaries.f3.flux": "5000 W/m2",\n'
                   '  "boundaries.f7.role": "convection", "boundaries.f7.h": "10 W/m2K", "boundaries.f7.tinf": "25 degC"}}',
        "body": """6. **Check the mesh** with `check_convergence case_id=...`.
7. **Show it.** `render_view case_id=... quantity=temp`.

## Set the heat

- Heat enters as a flux: watts divided by the area of the face, which the face list gives. 10 W on 2000 mm2 is 5000 W/m2.
- Every face that touches air needs `convection` with `h` and `tinf`. Faces left alone are insulated, which makes the part too hot. To set many at once, make a group in one `update_case` (`"face_groups.air": ["f1", "f2"]`) and use it in the next (`"boundaries.@air.role": "convection"`).
- `h` is the largest unknown. Still air is about 5 to 10 W/m2K, a small fan about 20 to 50. Solve both ends of the range and report both temperatures.
- Compare the hottest point with the limit of the material or component. PLA softens near 55 to 60 degC, PETG near 75 to 80, ABS near 95 to 105.

## Thermal stress

Import the part again with `physics=structural`, hold it as it is really held, and set `physics.T_ref` (the stress-free temperature) with `physics.thermal_load.mode=uniform` and `.temperature`. With `mode=solve`, the faces take the thermal fields and one run gives both temperature and stress.

This run is steady: the temperature after a long time. It has no radiation and does not compute the air flow, which is why `h` is an input.
""",
    },
}


def skill(name: str, s: dict) -> str:
    run = RUN.replace("{version}", VERSION).replace("{physics}", s["physics"]).replace("{example}", s["example"])
    return (f"---\nname: {name}\ndescription: {s['description']}\n---\n\n# {s['title']}\n\n{run}{s['body']}{REPORT}")


def files() -> dict:
    script = SCRIPT_HEAD + (ROOT.parents[1] / "backend" / "novastudio" / "tool_cli.py").read_text(encoding="utf-8").replace(
        "novasolver-studio tool ", "uv run studio.py ")
    out = {}
    for name, s in SKILLS.items():
        out[ROOT / "skills" / name / "SKILL.md"] = skill(name, s)
        out[ROOT / "skills" / name / "scripts" / "studio.py"] = script
    return out


def main() -> None:
    stale = [p for p, text in files().items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
    if "--check" in sys.argv:
        if stale:
            raise SystemExit("Run python plugins/make_fea_plugin.py: " + ", ".join(str(p.relative_to(ROOT)) for p in stale))
        return
    for p in stale:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(files()[p], encoding="utf-8", newline="\n")
    print(f"{len(stale)} file(s) written")


if __name__ == "__main__":
    main()

"""Submit and fetch the Edison literature searches for byu-vcl issue 554 (multiphysics frameworks).

    python edison_tasks.py submit   # writes <slug>/_task_id.json for each query
    python edison_tasks.py wait     # blocks until every task finishes, then writes the artifacts

Reads EDISON_PLATFORM_API_KEY from the environment. Never prints it.
"""

import json
import os
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames

HERE = Path(__file__).resolve().parent
BASE_URL = "https://api.platform.edisonscientific.com"

QUERIES = {
    "coupling-frameworks": (
        JobNames.LITERATURE_HIGH,
        "Which open-source multiphysics simulation frameworks and code-coupling libraries can combine two or more of "
        "the following simulation techniques in one coupled simulation: finite element structural or thermal analysis "
        "(e.g., CalculiX), finite volume CFD (e.g., OpenFOAM, including laser melt-pool solvers such as laserbeamFoam), "
        "the discrete element method for granular or powder flow (e.g., LIGGGHTS), CALPHAD thermodynamics (e.g., "
        "Thermo-Calc, pycalphad, Thermochimica), aqueous geochemistry and speciation (e.g., PHREEQC), rigid or soft "
        "multibody physics engines used in robotics (e.g., MuJoCo, Project Chrono), and circuit simulation (e.g., "
        "SPICE)? For each framework (for example preCICE, MOOSE, Elmer, Kratos Multiphysics, FEniCSx, DuMux, "
        "OpenGeoSys, MUSCLE3, MaMiCo, FMI-based co-simulation, CFDEMcoupling, Project Chrono), state which physics it "
        "couples, whether the coupling is monolithic or partitioned (and which coupling algorithms, e.g., implicit "
        "quasi-Newton), which existing solvers have adapters, its license, maturity and documented validation cases, "
        "and its known limitations. Also identify any coupling framework whose name sounds like 'CISE' and say what "
        "it is. Prefer peer-reviewed software papers and benchmarks from 2010 to 2026.",
    ),
    "am-process-chains": (
        JobNames.LITERATURE_HIGH,
        "For laser powder bed fusion and directed energy deposition of metals, which integrated multiphysics or "
        "multiscale simulation frameworks or workflows chain together (1) powder spreading with the discrete element "
        "method, (2) melt-pool thermal-fluid CFD (e.g., OpenFOAM-based solvers such as laserbeamFoam or AdditiveFOAM, "
        "or FLOW-3D), (3) semi-analytical thermal models (Eagar-Tsai, Rosenthal, 3DThesis), (4) CALPHAD-derived "
        "thermophysical and solidification properties (Thermo-Calc, pycalphad, Scheil), (5) microstructure evolution "
        "(cellular automata such as ExaCA, phase field such as PRISMS-PF or MOOSE, kinetic Monte Carlo such as "
        "SPPARKS), (6) part-scale thermomechanical finite element analysis of residual stress and distortion, and "
        "(7) crystal-plasticity property prediction (ExaConstit, DAMASK)? Candidates include the ExaAM project, "
        "ORNL's Myna workflow tool, MOOSE-based applications, Thermo-Calc's Additive Manufacturing module, and "
        "commercial tools. For each, describe which stages are coupled, how data pass between them (one-way or "
        "two-way), validation against experiments (e.g., NIST AM-Bench), compute cost, and availability and "
        "licensing. Prefer peer-reviewed sources from 2015 to 2026.",
    ),
    "particles-robots": (
        JobNames.LITERATURE,
        "Which open-source frameworks couple discrete element method (DEM) granular simulation with CFD, finite "
        "element structural analysis, and/or multibody or robot dynamics (e.g., CFDEMcoupling with OpenFOAM and "
        "LIGGGHTS, MFiX-DEM, Project Chrono including Chrono::DEM-Engine and Chrono::FSI, Yade coupled to OpenFOAM, "
        "MercuryDPM coupled to oomph-lib, Genesis, NVIDIA Warp and Newton, SOFA, Isaac Sim and PhysX), and how well "
        "have they been validated for fine cohesive powder handling such as auger or screw feeding and powder dosing, "
        "powder spreading for additive manufacturing, and gas atomization? Include the coupling method (resolved or "
        "unresolved CFD-DEM, one-way or two-way), GPU support, license, and maturity.",
    ),
    "chemistry-circuits": (
        JobNames.LITERATURE,
        "Which simulation frameworks couple aqueous geochemistry or electrochemistry codes (e.g., PHREEQC through "
        "PhreeqcRM, Reaktoro, Cantera) with CFD or finite-element transport (e.g., OpenFOAM-based porousMedia4Foam, "
        "OpenGeoSys, MOOSE's geochemistry module, DuMux, COMSOL), and which frameworks co-simulate electrical circuits "
        "(SPICE, ngspice, Xyce or Modelica) together with mechanical, thermal or electromagnetic physics (e.g., through "
        "the Functional Mock-up Interface, OpenModelica, Elmer or preCICE)? For each, describe the coupling approach "
        "(operator splitting, sequential non-iterative or iterative, co-simulation master algorithm), validation "
        "benchmarks, license and maturity.",
    ),
}

TERMINAL = {"success", "fail", "failed", "cancelled", "error"}


def client() -> EdisonClient:
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit() -> None:
    c = client()
    for slug, (job, query) in QUERIES.items():
        out = HERE / slug
        out.mkdir(exist_ok=True)
        if (out / "_task_id.json").exists():
            print(slug, "already submitted")
            continue
        task_id = c.create_task({"name": job, "query": query})
        (out / "_task_id.json").write_text(
            json.dumps(
                {"task_id": str(task_id), "job": job.name, "job_value": job.value, "query": query,
                 "submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                indent=2,
            )
            + "\n"
        )
        print(slug, "submitted", task_id, flush=True)


def _dump(obj):
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    return obj


def wait(poll_s: int = 90, max_s: int = 3300) -> None:
    c = client()
    start = time.time()
    pending = {p.parent.name: json.loads(p.read_text())["task_id"] for p in HERE.glob("*/_task_id.json")
               if not (p.parent / "task_verbose.json").exists()}
    done = {}
    while pending and time.time() - start < max_s:
        for slug, tid in list(pending.items()):
            task = c.get_task(task_id=tid, verbose=True)
            status = str(task.status)
            print(time.strftime("%H:%M:%S"), slug, "status:", status, flush=True)
            if status in TERMINAL:
                done[slug] = task
                pending.pop(slug)
                save(slug, task)
        if pending:
            time.sleep(poll_s)
    print("finished:", sorted(done), "still pending:", sorted(pending), flush=True)


def save(slug: str, task) -> None:
    out = HERE / slug
    data = _dump(task)
    (out / "task_verbose.json").write_text(json.dumps(data, indent=2, default=str) + "\n")
    env = data.get("environment_frame") or {}
    answer = (((env.get("state") or {}).get("state") or {}).get("response") or {}).get("answer") or {}
    if answer.get("answer"):
        (out / "answer.md").write_text(answer["answer"].rstrip() + "\n")
    if answer.get("formatted_answer"):
        (out / "formatted_answer.md").write_text(answer["formatted_answer"].rstrip() + "\n")
    if answer.get("references"):
        (out / "references.md").write_text(answer["references"].rstrip() + "\n")
    for name, body in (answer.get("artifacts") or {}).items():
        (out / f"{name}.md").write_text(str(body).rstrip() + "\n")
    print(slug, "saved; answer chars:", len(answer.get("answer") or ""), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "wait":
        wait(max_s=int(sys.argv[2]) if len(sys.argv) > 2 else 3300)
    else:
        submit()

"""The authors' pKGFN (Buathong, Eriksson, Bakshy and Frazier, "Bayesian optimization of function networks with partial
evaluations", ICML 2024), vendored for the twin's ``pkgfn_authors`` arm (``twin/opt/pkgfn_authors_s0.py``, PR 606).

**Source.** https://github.com/frazier-lab/partial_kgfn at commit 501924b9568f834920e9e5502135107d3be85a02, MIT
license (``LICENSE``, copied unchanged). Everything is simulated.

**Files copied** (into ``partial_kgfn/``, the authors' own package layout, so their absolute imports resolve):

* ``__init__.py``, ``acquisition/__init__.py``, ``models/__init__.py``, ``optim/__init__.py``: unchanged;
* ``acquisition/partial_kgfn.py`` (``PartialKnowledgeGradientFN``): one line changed (below);
* ``acquisition/tsfn.py`` (``ThompsonSamplingFN``): one line changed (below);
* ``models/dag.py`` (``DAG``), ``models/decoupled_gp_network.py`` (``GaussianProcessNetwork``,
  ``MultivariateNormalNetwork``, ``fit_gp_network``, ``initialize_GP``): unchanged;
* ``optim/discrete_kgfn_optim.py`` (``optimize_discrete_acqf_for_function_network``,
  ``retrieve_available_evaluations``): unchanged;
* ``run_one_trial_pkgfn.py``: four functions of their ``run_one_trial.py`` (lines 592-1006:
  ``get_suggested_node_and_input``, ``optimize_posterior_mean``, ``generate_X_fantasies_candidates_RaLo``,
  ``generate_X_fantasies_candidates_TS``), copied unchanged under a new import header. ``run_one_trial.py`` itself
  imports all the authors' test problems, some of which read data files or draw GP samples at import; the header
  imports only what the pKGFN branch uses, and the radius rule's three test-problem classes are stand-ins (the
  twin's problem is none of them, so the radius is the authors' default, 0.2). Only ``algo="pKGFN"`` is supported.

Not copied: their test problems, experiment runners, ``full_kgfn.py``, ``FN_realization.py``, ``utils/`` and the
rest of ``run_one_trial.py``.

**Every change to their code:**

1. ``acquisition/partial_kgfn.py``, ``PartialKnowledgeGradientFN.forward``: ``self.objective(values)`` became
   ``self.objective(values, X=self.X_fantasies_candidates)``;
2. ``acquisition/tsfn.py``, ``ThompsonSamplingFN.forward``: ``self.objective(nodes_samples)`` became
   ``self.objective(nodes_samples, X=X)``.

These are the two lines of digital-alloy-lab PR 656's ``upstream.patch`` (branch claude/issue-655-20261225-0902, head
b9c08a0): the twin's objective has a term that depends on the composition (the mineral burden and its cap), so it
needs X, which the authors' acquisition and Thompson sampler did not pass. Nothing else in their files is edited.

**Compatibility shims** for the installed BoTorch 0.18.1 (the authors pinned 0.8.4), applied by monkeypatching at
import, not in their files: ``compat.py`` (its docstring gives each one and why): ``fit_gpytorch_model``,
``FixedNoiseGP``, ``botorch.utils.gp_sampling.get_gp_samples``, ``condition_on_observations``'s input contract, and a
stand-in for the test problem ``decoupled_gp_network`` imports for an ``isinstance`` check.

What the twin's adapter adds on top (the problem, the inventory of parent outputs, the search effort, the mapping of
a choice to the lab's actions) is in ``twin/opt/pkgfn_authors_s0.py``, not here.

``load()`` applies the shims and imports the vendored package under its own name, ``partial_kgfn`` (an alias of this
directory's ``partial_kgfn``; it refuses to run if another ``partial_kgfn`` is already imported).
"""
from __future__ import annotations

import importlib
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = dict(repo="https://github.com/frazier-lab/partial_kgfn", commit="501924b9568f834920e9e5502135107d3be85a02",
              license="MIT", patch="digital-alloy-lab PR 656 upstream.patch (objective called with X=)")


def load():
    """Shims, then the vendored modules. Returns a namespace of the pieces the adapter uses."""
    from twin.opt.vendor_pkgfn import compat
    compat.install()
    pkg_dir = HERE / "partial_kgfn"
    have = sys.modules.get("partial_kgfn")
    if have is None:
        spec = importlib.util.spec_from_file_location("partial_kgfn", pkg_dir / "__init__.py",
                                                      submodule_search_locations=[str(pkg_dir)])
        mod = importlib.util.module_from_spec(spec)
        sys.modules["partial_kgfn"] = mod
        spec.loader.exec_module(mod)
    elif Path(getattr(have, "__file__", "") or "").resolve().parent != pkg_dir:
        raise ImportError(f"another partial_kgfn is already imported ({getattr(have, '__file__', None)})")
    compat.stand_in_test_functions()
    dgn = importlib.import_module("partial_kgfn.models.decoupled_gp_network")
    compat.patch_vendored(dgn)
    ns = type("PKGFN", (), {})()
    ns.dgn = dgn
    ns.dag = importlib.import_module("partial_kgfn.models.dag")
    ns.pkg = importlib.import_module("partial_kgfn.acquisition.partial_kgfn")
    ns.tsfn = importlib.import_module("partial_kgfn.acquisition.tsfn")
    ns.dko = importlib.import_module("partial_kgfn.optim.discrete_kgfn_optim")
    ns.rot = importlib.import_module("partial_kgfn.run_one_trial_pkgfn")
    ns.shims = compat.SHIMS
    ns.source = dict(SOURCE)
    return ns

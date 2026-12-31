#!/usr/bin/env python3
#
# This source code is licensed under the MIT license found in the
# LICENSE file in the root directory of this source tree.

r"""
Four functions of the authors' ``partial_kgfn/run_one_trial.py`` (frazier-lab/partial_kgfn at commit
501924b9568f834920e9e5502135107d3be85a02), lines 592-1006, copied unchanged: ``get_suggested_node_and_input``,
``optimize_posterior_mean``, ``generate_X_fantasies_candidates_RaLo`` and ``generate_X_fantasies_candidates_TS``.

Only this header differs from their file (vendored for the twin, byu-vcl PR 606). ``run_one_trial.py`` imports the
authors' test problems, some of which read data files or draw GP samples at import, so this module imports only what
the pKGFN branch uses. The radius rule's three test-problem classes are stand-ins (never instantiated, so a problem is
never one of them and the radius is the authors' default, 0.2). The names only the other algorithms' branches use
(their EI, KG, KGFN, EIFN, fast_pKGFN and TSFN paths' ``FullKnowledgeGradientFN``, ``PosteriorMean``,
``FN_realization`` and ``optimize_acqf_and_get_suggested_point``) are not vendored: only ``algo="pKGFN"`` is supported.
"""
import gc
import time
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import torch
from botorch.acquisition import ExpectedImprovement
from botorch.acquisition import qExpectedImprovement
from botorch.acquisition import qKnowledgeGradient as vanillaKG
from botorch.acquisition import qSimpleRegret
from botorch.acquisition.objective import GenericMCObjective, MCAcquisitionObjective
from botorch.logging import logger
from botorch.models.model import Model
from botorch.optim import optimize_acqf as botorch_optimize_acqf
from botorch.optim.optimize import optimize_acqf
from botorch.sampling.normal import SobolQMCNormalSampler
from botorch.test_functions import SyntheticTestFunction
from botorch.utils.sampling import draw_sobol_samples
from torch import Tensor
from torch.distributions.multivariate_normal import MultivariateNormal

from partial_kgfn.acquisition.partial_kgfn import PartialKnowledgeGradientFN
from partial_kgfn.acquisition.tsfn import ThompsonSamplingFN
from partial_kgfn.optim.discrete_kgfn_optim import (
    optimize_discrete_acqf_for_function_network,
)


class AckleyFunctionNetwork:  # stand-in: the authors' test problem (partial_kgfn/test_functions/ackley_sin.py)
    pass


class Freesolv3FunctionNetwork:  # stand-in: partial_kgfn/test_functions/freesolv3.py (reads a data file at import)
    pass


class AckleyMatyasFunctionNetwork:  # stand-in: partial_kgfn/test_functions/ack_mat.py
    pass


tkwargs = {
    "dtype": torch.double,
    "device": torch.device("cpu"),
}


def get_suggested_node_and_input(
    algo: str,
    remaining_budget: float,
    problem: SyntheticTestFunction,
    model: Model,
    best_obs_val: Optional[float] = None,
    best_post_mean: Optional[float] = None,
    best_design: Optional[Tensor] = None,
    objective: Optional[MCAcquisitionObjective] = None,
    impose_assump: Optional[bool] = True,
    X_fantasies_candidates: Optional[Tensor] = None,
) -> Tuple[
    Tensor, Optional[int], Optional[Union[List[Tensor], Tensor]], Optional[List[Tensor]]
]:
    """Optimize an acquisition function and return suggested node(s) and input to be evaluated

    Args:
        algo (str): A string representing the name of the algorithm.
        problem (SyntheticTestFunction): A function network test problem.
        model (Model): A GaussianProcessNetwork class model
        best_obs_val (Optional[Tensor], optional): A value of current best final node output found so far. Defaults to Float.

    Returns:
        Tuple[Tensor, Optional[int], Optional[Union[List[Tensor], Tensor]], Optional[List[Tensor]]]:
        A four-element tuple containing:
            - A tensor of suggested input to be evaluated;
            - A suggested node index to be evaluated;
            - A list of acquisition function values for the optimal candidate at each node;
            - A list of tensors of the optimal candidate for each node (for KGFN only, otherwise return None).
    """
    if algo == "Random":
        new_x = (
            torch.rand([1, problem.dim]) * (problem.bounds[1] - problem.bounds[0])
            + problem.bounds[0]
        )
        return new_x, None, None, None

    elif algo == "EI":
        acquisition_function = ExpectedImprovement(model=model, best_f=best_obs_val)
        new_x, acqf_val = optimize_acqf(
            acq_function=acquisition_function,
            bounds=problem.bounds.to(torch.double),
            q=1,
            num_restarts=20,
            raw_samples=100,
            options={},
        )
        return new_x, None, acqf_val, None

    elif algo == "KG":
        acquisition_function = vanillaKG(
            model=model, num_fantasies=8, current_value=best_post_mean
        )
        new_x, acqf_val = botorch_optimize_acqf(
            acq_function=acquisition_function,
            bounds=problem.bounds.to(torch.double),
            q=1,
            num_restarts=20,
            raw_samples=100,
            options={},
        )
        return new_x, None, acqf_val, None

    elif algo == "KGFN":
        if isinstance(problem, AckleyFunctionNetwork):
            rad = 0.4
        elif isinstance(problem, Freesolv3FunctionNetwork):
            rad = 0.1
        elif isinstance(problem, AckleyMatyasFunctionNetwork):
            rad = 2
        else:
            rad = 0.2
        logger.info(f"Generating initial points for Full-KGFN with radius: {rad}.")
        X_fantasies_candidates_Lo = generate_X_fantasies_candidates_RaLo(
            radius=rad,
            no_random=0,
            no_local=10,
            problem=problem,
            best_design=best_design,
            include_best=True,
        )
        X_fantasies_candidates_TS = generate_X_fantasies_candidates_TS(
            no_points=10,
            model=model,
            problem=problem,
            objective=objective,
        )
        X_fantasies_candidates = torch.cat(
            (X_fantasies_candidates_TS, X_fantasies_candidates_Lo), dim=0
        )
        acquisition_function = FullKnowledgeGradientFN(
            d=problem.dim,
            model=model,
            problem_bounds=problem.bounds.to(torch.double),
            X_fantasies_candidates=X_fantasies_candidates,
            num_fantasies=8,
            inner_sampler=SobolQMCNormalSampler(sample_shape=torch.Size([128])),
            current_value=best_post_mean,
        )
        new_x, acqf_val = botorch_optimize_acqf(
            acq_function=acquisition_function,
            bounds=problem.bounds.to(torch.double),
            q=1,
            num_restarts=10 * problem.dim,
            raw_samples=100 * problem.dim,
            options={"batch_limit": 1},
        )
        return new_x, None, acqf_val, None

    elif algo == "pKGFN":
        logger.info(f"Imposing upstream-downstream restriction: {impose_assump}")
        node_candidate = []
        node_best_acq_vals = []
        if isinstance(problem, AckleyFunctionNetwork):
            rad = 0.4
        elif isinstance(problem, Freesolv3FunctionNetwork):
            rad = 0.1
        elif isinstance(problem, AckleyMatyasFunctionNetwork):
            rad = 2
        else:
            rad = 0.2
        logger.info(
            f"Generating initial points for par-KGFN (Disc) with radius: {rad}."
        )
        X_fantasies_candidates_Lo = generate_X_fantasies_candidates_RaLo(
            radius=rad,
            no_random=0,
            no_local=10,
            problem=problem,
            best_design=best_design,
            include_best=True,
        )
        X_fantasies_candidates_TS = generate_X_fantasies_candidates_TS(
            no_points=10,
            model=model,
            problem=problem,
            objective=objective,
        )
        X_fantasies_candidates = torch.cat(
            (X_fantasies_candidates_TS, X_fantasies_candidates_Lo), dim=0
        )
        for j in model.node_groups:
            eval_cost = [problem.node_costs[k] for k in j]
            eval_cost = sum(eval_cost)
            logger.info(f"Starting DKGFN optimization at node {j}")
            if remaining_budget < eval_cost:
                acqf_val = -torch.inf
                node_candidate.append([])
            else:
                t0 = time.time()
                X_evaluation_mask = torch.zeros(problem.n_nodes, dtype=int)
                X_evaluation_mask[j] = 1
                acq_function = PartialKnowledgeGradientFN(
                    model=model,
                    d=problem.dim,
                    q=1,
                    node_dim=problem.node_dims[j[0]],
                    num_fantasies=8,
                    X_fantasies_candidates=X_fantasies_candidates,
                    problem_bounds=problem.bounds,
                    objective=objective,
                    X_evaluation_mask=X_evaluation_mask,
                    inner_sampler=SobolQMCNormalSampler(torch.Size([64])),
                    current_value=best_post_mean,
                )
                candidate, acqf_val = optimize_discrete_acqf_for_function_network(
                    acq_function=acq_function,
                    bounds=problem.bounds.to(**tkwargs),
                    parent_bounds=problem.parent_bounds,
                    num_restarts=problem.dim * 10,
                    raw_samples=problem.dim * 100,
                    impose_assump=impose_assump,
                )
                del acq_function
                gc.collect()
                logger.info(
                    f"Best candidate {candidate} for node {j} with acqf_val (before divided by cost) {acqf_val:.4f}"
                )
                logger.info(
                    f"pKGFN optimization at node {j} took {time.time()-t0:.4f} seconds"
                )
                node_candidate.append(candidate)
            node_best_acq_vals.append(acqf_val / eval_cost)
        new_node_idx = np.argmax(node_best_acq_vals)
        new_x = node_candidate[new_node_idx]
        new_node = model.node_groups[new_node_idx]
        return new_x, new_node, node_best_acq_vals, node_candidate

    elif algo == "EIFN":
        qmc_sampler = SobolQMCNormalSampler(sample_shape=torch.Size([128]))
        acq_function = qExpectedImprovement(
            model=model,
            best_f=best_obs_val,
            sampler=qmc_sampler,
            objective=objective,
        )
        posterior_mean_function = PosteriorMean(
            model=model,
            sampler=qmc_sampler,
            objective=objective,
        )
        new_x, acqf_val = optimize_acqf_and_get_suggested_point(
            acq_func=acq_function,
            bounds=problem.bounds,
            batch_size=1,
            posterior_mean=posterior_mean_function,
        )
        return new_x, None, acqf_val, None

    elif algo == "fast_pKGFN":
        if impose_assump:
            raise ValueError(f"Imposing upstream-downstream restriction: {impose_assump} - This should be FALSE!")
        # Getting candidate point from EIFN
        t0 = time.time()
        t0_EIFN = time.time()
        qmc_sampler = SobolQMCNormalSampler(sample_shape=torch.Size([128]))
        acq_function = qExpectedImprovement(
            model=model,
            best_f=best_post_mean,
            sampler=qmc_sampler,
            objective=objective,
        )
        posterior_mean_function = PosteriorMean(
            model=model,
            sampler=qmc_sampler,
            objective=objective,
        )
        new_x, _ = optimize_acqf_and_get_suggested_point(
            acq_func=acq_function,
            bounds=problem.bounds,
            batch_size=1,
            posterior_mean=posterior_mean_function,
        )
        logger.info(
            f"Optimization EIFN to get a network candidate took {time.time()-t0_EIFN:.4f} seconds"
        )
        logger.info(f"EIFN candidate {new_x}")
        node_best_acq_vals = []
        node_candidate = []
        inner_sampler = SobolQMCNormalSampler(torch.Size([64]))
        # Generate one realization
        network_realization = FN_realization(model=model, objective=objective)
        outcomes = network_realization(new_x)
        for j in model.node_groups:
            eval_cost = [problem.node_costs[k] for k in j]
            eval_cost = sum(eval_cost)
            logger.info(f"Starting fast_pKGFN optimization at node {j}")
            t0_pKGFN_com = time.time()
            if remaining_budget < eval_cost:
                acqf_val = -torch.inf
                node_candidate.append([])
                node_best_acq_vals.append(acqf_val)
            # Define p-KGFN function
            else:
                X_evaluation_mask = torch.zeros(problem.n_nodes, dtype=int)
                X_evaluation_mask[j] = 1
                acq_function = PartialKnowledgeGradientFN(
                    model=model,
                    d=problem.dim,
                    q=1,
                    node_dim=problem.node_dims[j[0]],
                    num_fantasies=8,
                    X_fantasies_candidates=X_fantasies_candidates,
                    problem_bounds=problem.bounds,
                    objective=objective,
                    X_evaluation_mask=X_evaluation_mask,
                    inner_sampler=inner_sampler,
                    current_value=best_post_mean,
                )
                # check if it is a root node:
                if len(problem.parent_nodes[j[0]]) == 0:
                    candidate = new_x[..., problem.active_input_indices[j[0]]].to(
                        torch.double
                    )
                else:
                    if len(problem.active_input_indices[j[0]]) == 0:
                        candidate = outcomes[..., problem.parent_nodes[j[0]]]
                    else:
                        candidate = torch.cat(
                            (
                                new_x[..., problem.active_input_indices[j[0]]],
                                outcomes[..., problem.parent_nodes[j[0]]],
                            ),
                            dim=-1,
                        )
                node_candidate.append(candidate)
                logger.info(f"Node {j}'s candidate: {candidate}")
                pkgfn_value = acq_function(candidate) / eval_cost
                node_best_acq_vals.append(pkgfn_value.item())
            logger.info(
                f"fast_pKGFN optimization at node {j} took {time.time()-t0_pKGFN_com} secs"
            )
        new_node_idx = np.argmax(node_best_acq_vals)
        new_x_final = node_candidate[new_node_idx]
        new_node = model.node_groups[new_node_idx]
        return new_x_final, new_node, node_best_acq_vals, node_candidate

    elif algo == "TSFN":
        acq_function = ThompsonSamplingFN(model=model, objective=objective)
        new_x, acqf_val = optimize_acqf(
            acq_function=acq_function,
            bounds=problem.bounds,
            q=1,
            num_restarts=10 * problem.dim,
            raw_samples=100 * problem.dim,
            options={"batch_limit": 1},
        )
        return new_x, None, acqf_val, None


def optimize_posterior_mean(
    model: Model,
    problem: SyntheticTestFunction,
    objective: Optional[GenericMCObjective] = None,
):
    """Optimize the posterior mean of the model.

    Args:
        model: A Gaussian process network model.
        problem: A synthetic test function problem instance.

    Returns:
        A two-element tuple containing
        - The design that achieves the best posterior mean for the objective.
        - The best posterior mean for the objective
    """
    qSR = qSimpleRegret(
        model=model,
        sampler=SobolQMCNormalSampler(sample_shape=torch.Size([512])),
        objective=objective,
    )
    best_design, best_post_mean = optimize_acqf(
        acq_function=qSR,
        bounds=problem.bounds,
        q=1,
        num_restarts=20,
        raw_samples=1024,
        return_best_only=True,
    )
    return best_design, best_post_mean


def generate_X_fantasies_candidates_RaLo(
    radius: float,
    no_random: int,
    no_local: int,
    problem: SyntheticTestFunction,
    best_design: Tensor,
    include_best: bool = True,
):
    if no_random == 0 and no_local == 0:
        X_fantasies_candidates = best_design
        return X_fantasies_candidates
    if no_random != 0:
        X_fantasies_candidates_random = draw_sobol_samples(
            bounds=problem.bounds.to(**tkwargs),
            n=no_random,
            q=1,
        ).squeeze(-2)
    if no_local != 0:
        mdist = MultivariateNormal(
            loc=torch.zeros(problem.dim), covariance_matrix=torch.eye(problem.dim)
        )
        random_directions = mdist.sample([no_local])
        random_directions = torch.transpose(
            torch.transpose(random_directions, 0, 1) / random_directions.norm(dim=1),
            0,
            1,
        )
        random_radii = torch.rand([no_local]) ** (1 / problem.dim)
        random_radii = random_radii.unsqueeze(dim=1)
        X_fantasies_candidates_local = (
            radius * (random_directions * random_radii) + best_design
        )

        if no_random != 0:
            X_fantasies_candidates = torch.cat(
                (X_fantasies_candidates_random, X_fantasies_candidates_local),
                dim=0,
            )
        else:
            X_fantasies_candidates = X_fantasies_candidates_local
    else:
        X_fantasies_candidates = X_fantasies_candidates_random
    if include_best:
        X_fantasies_candidates = torch.cat((X_fantasies_candidates, best_design), dim=0)
    for i in range(problem.dim):
        X_fantasies_candidates[..., i][
            X_fantasies_candidates[..., i] < problem.bounds[0, i]
        ] = problem.bounds[0, i].item()
        X_fantasies_candidates[..., i][
            X_fantasies_candidates[..., i] > problem.bounds[1, i]
        ] = problem.bounds[1, i].item()
    return X_fantasies_candidates


def generate_X_fantasies_candidates_TS(
    no_points: int,
    model: Model,
    problem: SyntheticTestFunction,
    objective: Optional[MCAcquisitionObjective] = None,
):
    X_fantasies_candidates = torch.Tensor([])
    for i in range(no_points):
        acq_function = ThompsonSamplingFN(model=model, objective=objective)
        new_x, _ = optimize_acqf(
            acq_function=acq_function,
            bounds=problem.bounds,
            q=1,
            num_restarts=10 * problem.dim,
            raw_samples=100 * problem.dim,
            options={"batch_limit": 1},
        )
        X_fantasies_candidates = torch.cat((X_fantasies_candidates, new_x), dim=0)
    return X_fantasies_candidates


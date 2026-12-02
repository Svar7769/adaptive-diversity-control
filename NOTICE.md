# Notices

## ADiCo code (MIT)

Files whose header reads `SPDX-License-Identifier: MIT` are
Copyright (c) 2026 Svar Rajankumar Patel and are licensed under the MIT License
in [`LICENSE`](LICENSE). This includes the Extremum Seeking Control (ESC)
controller and callback, the task runners, and everything under `experimental/`.

## Code from DiCo (ProrokLab)

ADiCo builds on the code released with:

> M. Bettini, R. Kortvelesy, A. Prorok. *Controlling Behavioral Diversity in
> Multi-Agent Reinforcement Learning.* ICML 2024.
> https://github.com/proroklab/ControllingBehavioralDiversity

The upstream DiCo repository does not include a license file, and its source
files carry the notice `Copyright (c) 2024. ProrokLab. All rights reserved.`
The files below keep that notice. **They are not covered by the MIT License in
this repository**; all rights in them remain with ProrokLab.

Unchanged from DiCo:

- `het_control/__init__.py`
- `het_control/callbacks/snd.py` (upstream `het_control/snd.py`)
- `het_control/callbacks/utils.py` (upstream `het_control/utils.py`)
- `het_control/environments/__init__.py`
- `het_control/models/__init__.py`

Modified from DiCo (each file says so in its header):

- `het_control/callbacks/callback.py` (upstream `het_control/callback.py`)
- `het_control/environments/vmas.py`
- `het_control/models/het_control_mlp_empirical.py`
- `het_control/models/utils.py`
- `het_control/run.py` (`setup` and `get_experiment` follow upstream; `run_experiment` and ESC wiring are new)

Configuration files that originate from DiCo, unchanged or lightly edited:

- `het_control/conf/config.yaml`
- `het_control/conf/algorithm/{iddpg,ippo,maddpg,mappo}.yaml`
- `het_control/conf/experiment/het_control_experiment.yaml`
- `het_control/conf/model/hetcontrolmlpempirical.yaml`
- `het_control/conf/task/vmas/{dispersion,navigation,reverse_transport,sampling,simple_tag}.yaml`
- `het_control/conf/{dispersion_maddpg,navigation_ippo,navigation_same_goal_ippo,reverse_transport_iddpg,sampling_iddpg,tag_ippo}_config.yaml`

## Dependencies (installed separately, not redistributed here)

| Package | License |
|---|---|
| [BenchMARL](https://github.com/facebookresearch/BenchMARL) | MIT, Meta Platforms, Inc. and affiliates |
| [TorchRL](https://github.com/pytorch/rl) | MIT, Meta Platforms, Inc. and affiliates |
| [TensorDict](https://github.com/pytorch/tensordict) | MIT, Meta Platforms, Inc. and affiliates |
| [VMAS](https://github.com/proroklab/VectorizedMultiAgentSimulator) | GPL-3.0, ProrokLab |
| [PyTorch](https://github.com/pytorch/pytorch) | BSD-3-Clause |
| [Hydra](https://github.com/facebookresearch/hydra) | MIT |

ADiCo is tested with forks of BenchMARL, TorchRL, TensorDict and VMAS under
`github.com/Svar7769/`; each fork keeps its upstream license.

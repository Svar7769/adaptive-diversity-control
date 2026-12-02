# ADiCo: Adaptive Diversity Control

Code for **"Optimizing Team Behavior via Extremum-seeking Control in Multi-agent
Reinforcement Learning"** (Svar Rajankumar Patel, Kshitij Jerath; IEEE CDC 2026).

[Paper (arXiv 2610.18808)](https://arxiv.org/abs/2610.18808) ·
[Project page](https://svar7769.github.io/adico/)

ADiCo builds on DiCo ([Bettini et al., ICML 2024](https://openreview.net/forum?id=qQjUgItPq4)),
which holds a team at a fixed behavioral diversity (System Neural Diversity, SND).
ADiCo uses **Extremum Seeking Control (ESC)** to tune that SND target during
training: within each training epoch the policies train at a fixed target; after
each evaluation, ESC estimates the gradient of team reward with respect to the
target and moves it. No grid search over diversity levels is needed.

---

## Quick start (Linux + NVIDIA GPU)

Requirements: [Miniconda](https://docs.anaconda.com/miniconda/), `git`, `g++`
(`sudo apt install build-essential`), and an NVIDIA driver recent enough for
CUDA 12.8 (driver ≥ 570; check with `nvidia-smi`).

```bash
mkdir ADiCo && cd ADiCo
git clone https://github.com/Svar7769/AD2C-Diversity.git adico
cd adico
bash scripts/setup_linux.sh          # ~10-15 min, mostly building TorchRL
conda activate adico
python -m het_control.run_tasks.run_esc_sweep --task navigation --smoke
```

`setup_linux.sh` creates the `adico` conda env (Python 3.12), installs PyTorch
2.10 (CUDA 12.8), clones the four forks ADiCo is tested with (TensorDict,
TorchRL, VMAS, BenchMARL) at pinned commits next to this repo, installs
everything, and runs `scripts/check_env.py`. It is safe to re-run. Options:

| Variable | Default | Meaning |
|---|---|---|
| `ENV_NAME` | `adico` | conda env name |
| `DEPS_DIR` | parent of this repo | where the forks are cloned |
| `TORCH_INDEX` | `https://download.pytorch.org/whl/cu128` | PyTorch wheel index (e.g. `.../cu126` for older drivers) |

The smoke test trains for three tiny ESC updates without any logger and
finishes in a minute or two. If it ends without an error, the install works.
Check the environment again at any time with `python scripts/check_env.py`.

> Run commands from inside `adico/`, not from the parent `ADiCo/` folder: there,
> the `tensordict/` fork folder shadows the installed package.

## Reproduce the paper (Navigation and Balance)

Both runners use the ESC settings from the paper, 12M frames, and save under
`model_checkpoint/`. Without a Weights & Biases account, add the three
`experiment.*` overrides shown (`create_json=true` keeps evaluation, and
therefore ESC, running when no logger is set).

```bash
# Navigation, 3 agents. Number of goals = 3 - agents_with_same_goal + 1
python -m het_control.run_tasks.run_navigation task.agents_with_same_goal=1 seed=0 \
  experiment.create_json=true experiment.render=false 'experiment.loggers=[]'

# Balance, 3 agents, load mass 2, 3 or 4
python -m het_control.run_tasks.run_balance task.n_agents=3 task.package_mass=4 seed=0 \
  experiment.create_json=true experiment.render=false 'experiment.loggers=[]'
```

The paper reports five seeds (`seed=0` to `seed=4`). Other settings can be
appended in the same `group.key=value` form, e.g. `model.desired_snd=0.5`
(initial SND target) or `experiment.sampling_device=cuda:1`.

## Run ADiCo on other VMAS tasks

`run_esc_sweep` works for any VMAS task in `het_control/conf` and derives every
ESC parameter from three choices (dither period `P`, dither amplitude `a`, SND
range) using standard ESC design rules; the rules are documented at the top of
`het_control/run_tasks/run_esc_sweep.py`. Three configurations are built in:

| Config | P | a | Character |
|---|---|---|---|
| A | 6 | 0.20 | baseline |
| B | 6 | 0.30 | faster, larger SND oscillation |
| C | 8 | 0.25 | slower, more averaging |

```bash
python -m het_control.run_tasks.run_esc_sweep --task dispersion --dry-run          # print derived parameters
python -m het_control.run_tasks.run_esc_sweep --task dispersion --config all --seed 0
python -m het_control.run_tasks.run_esc_sweep --task ball_passage --config B --seed 1 --device cuda:1
```

Tasks: `balance`, `ball_passage`, `ball_trajectory`, `buzz_wire`, `discovery`,
`dispersion`, `football`, `navigation`, `reverse_transport`, `sampling`.
The runner refuses configurations whose ESC cannot cross the SND range within
the training budget, and prints why.

## Repository layout

```
het_control/
  callbacks/esc_controller.py   ESC: filters, demodulation, integrator, bounds
  callbacks/esc_callback.py     applies ESC to the DiCo SND target after each evaluation
  models/                       DiCo heterogeneous policy model
  run.py                        builds and runs a BenchMARL experiment with ESC
  run_tasks/                    run_navigation, run_balance (paper), run_esc_sweep (any task)
  conf/                         Hydra configs (tasks, algorithms, model, experiment)
scripts/                        setup_linux.sh, check_env.py
experimental/                   unmaintained variants (PID, adaptive ESC), not installed
```

## Citation

```bibtex
@misc{patel2026adico,
  title         = {Optimizing Team Behavior via Extremum-seeking Control in Multi-agent Reinforcement Learning},
  author        = {Patel, Svar Rajankumar and Jerath, Kshitij},
  year          = {2026},
  eprint        = {2610.18808},
  archivePrefix = {arXiv},
  primaryClass  = {cs.MA},
  url           = {https://arxiv.org/abs/2610.18808}
}
```

Please also cite DiCo:

```bibtex
@inproceedings{bettini2024controlling,
  title     = {Controlling Behavioral Diversity in Multi-Agent Reinforcement Learning},
  author    = {Bettini, Matteo and Kortvelesy, Ryan and Prorok, Amanda},
  booktitle = {Forty-first International Conference on Machine Learning},
  year      = {2024}
}
```

## License

ADiCo's own code is released under the [MIT License](LICENSE). Some files come
from the DiCo codebase, which ProrokLab published without a license; those files
keep ProrokLab's copyright notice and are **not** covered by the MIT License.
[`NOTICE.md`](NOTICE.md) lists them, along with the licenses of the
dependencies (BenchMARL, TorchRL and TensorDict are MIT; VMAS is GPL-3.0).

## Acknowledgements

ADiCo builds on [DiCo](https://github.com/proroklab/ControllingBehavioralDiversity),
[BenchMARL](https://github.com/facebookresearch/BenchMARL),
[TorchRL](https://github.com/pytorch/rl),
[TensorDict](https://github.com/pytorch/tensordict) and
[VMAS](https://github.com/proroklab/VectorizedMultiAgentSimulator).
Thanks to ProrokLab for their foundational work on behavioral diversity in MARL.
Work done at the EXA Lab, University of Massachusetts Lowell.

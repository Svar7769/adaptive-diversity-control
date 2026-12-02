# ADiCo: Adaptive Diversity Control

Extremum seeking control (ESC) tunes the team diversity target of
[DiCo](https://github.com/proroklab/ControllingBehavioralDiversity) during
multi-agent reinforcement learning, so no grid search over diversity levels is needed.

[Paper](https://arxiv.org/abs/2610.18808) · [Project page](https://svar7769.github.io/adico/)

## Install (Linux + NVIDIA GPU)

Needs conda, git and g++.

```bash
mkdir ADiCo && cd ADiCo
git clone https://github.com/Svar7769/adaptive-diversity-control.git
cd adaptive-diversity-control
bash scripts/setup_linux.sh
conda activate adico
python -m adico.run_tasks.paper_exp.navigation --smoke   # 1-minute check
```

Run all commands from inside `adaptive-diversity-control/`.

## Run

```bash
# Paper experiments
python -m adico.run_tasks.paper_exp.navigation --seed 0
python -m adico.run_tasks.paper_exp.balance --seed 0

# Other VMAS tasks, ESC presets A, B and C
python -m adico.run_tasks.experimental.dispersion --config all --seed 0
```

```
adico/run_tasks/
  paper_exp/      navigation.py, balance.py (paper ESC settings)
  experimental/   one file per other VMAS task, plus tag.py
  esc_sweep.py    ESC presets A/B/C and the rules they are derived from
  launcher.py     shared command line and training launch
```

Every runner accepts `--seed`, `--device`, `--smoke`, `--dry-run` and Hydra
overrides such as `task.n_agents=3`.

Without a Weights & Biases account, add
`experiment.create_json=true experiment.render=false 'experiment.loggers=[]'`
to any run command.

## Citation

```bibtex
@misc{patel2026adico,
  title         = {Optimizing Team Behavior via Extremum-seeking Control in Multi-agent Reinforcement Learning},
  author        = {Patel, Svar Rajankumar and Jerath, Kshitij},
  year          = {2026},
  eprint        = {2610.18808},
  archivePrefix = {arXiv},
  primaryClass  = {cs.MA}
}
```

## License

MIT for ADiCo's own code. Files from DiCo keep ProrokLab's notice; see [NOTICE.md](NOTICE.md).

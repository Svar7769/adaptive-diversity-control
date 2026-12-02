#  Copyright (c) 2026 Svar Rajankumar Patel
#  SPDX-License-Identifier: MIT

"""
One-seed ESC sweep for any VMAS task.

Every ESC parameter is derived from three choices per config:
  P  dither period in ESC updates (integer >= 6)
  a  dither amplitude in SND units
  [snd_min, snd_max] the SND range

Time is counted in ESC updates (one update per evaluation, dt = 1), so all
frequencies are in rad/update.

Design rules
  1. omega        = 2*pi / P          integer P: sum(sin) = 0, mean(sin^2) = 1/2 per period
                                      P >= 6: 2*omega <= 2*pi/3 < pi (no aliasing)
  2. omega_h      = omega / 3         HPF passes 83% at omega with 14 deg lead (cos = 0.97)
  3. omega_l      = omega / 3         LPF cuts the 2*omega ripple to 17%, tau ~ 4 updates
  4. norm_beta    = 1 - 1/(2P)        RMS normaliser averages over two dither periods
  5. |k|          = a^2 / (sqrt(2) P) normalised gradient <= sqrt(2)/a, so the setpoint
                                      moves at most one amplitude per dither period
  6. max_step     = a / P             same bound per update, clips noise spikes
  7. feasibility  a >= 2 R P / N      range R crossed in R P / a <= N / 2 updates
  8. bounds       a < R / 2           setpoint lives in [snd_min + a, snd_max - a]
  9. start        theta_0 = centre    minimises worst-case distance to the optimum
 10. objective    discounted, gamma = 1 - 1/max_steps (horizon = episode length)

Usage (from the repo root):
  python -m het_control.run_tasks.run_esc_sweep --task navigation --smoke      # 1-2 min install check
  python -m het_control.run_tasks.run_esc_sweep --task dispersion --config all --seed 0
  python -m het_control.run_tasks.run_esc_sweep --task ball_passage --config B --seed 0 \\
      experiment.loggers=[] experiment.create_json=true experiment.render=false
  python -m het_control.run_tasks.run_esc_sweep --task dispersion --dry-run

Extra key=value arguments starting with model., task. or experiment. are passed
to Hydra unchanged.
"""
import argparse
import math
import os
import sys
import tempfile
from pathlib import Path

import yaml

BASE_DIR = Path(__file__).resolve().parents[2]
CONFIG_DIR = BASE_DIR / "het_control" / "conf"

# Hydra config used for each task (all IPPO)
TASK_CONFIGS = {
    "balance": "balance_ippo_config",
    "ball_passage": "ball_passage_ippo_config",
    "ball_trajectory": "ball_trajectory_ippo_config",
    "buzz_wire": "buzz_wire_ippo_config",
    "discovery": "discovery_ippo_config",
    "dispersion": "dispersion_ippo_config",
    "football": "football_ippo_config",
    "navigation": "navigation_ippo",
    "reverse_transport": "reverse_transport_ippo_config",
    "sampling": "sampling_ippo_config",
}

# The three configs: (dither period P, dither amplitude a)
SWEEP = {
    "A": (6, 0.20),   # baseline
    "B": (6, 0.30),   # larger dither: faster, more SND oscillation
    "C": (8, 0.25),   # slower dither: more averaging, slower
}


def task_max_steps(task: str, default: int = 100) -> int:
    """Episode length from conf/task/vmas/<task>.yaml (used for gamma)."""
    path = CONFIG_DIR / "task" / "vmas" / f"{task}.yaml"
    try:
        with open(path) as f:
            return int((yaml.safe_load(f) or {}).get("max_steps", default))
    except FileNotFoundError:
        return default


def design_esc(P: int, a: float, snd_min: float, snd_max: float,
               n_updates: int, max_steps: int, check_feasible: bool = True) -> dict:
    """Derive all ESC parameters from (P, a, range, N). Raises if infeasible."""
    R = snd_max - snd_min
    if not isinstance(P, int) or P < 6:
        raise ValueError(f"P must be an integer >= 6, got {P}")
    if not 0 < a < R / 2:
        raise ValueError(f"need 0 < a < R/2 = {R / 2:.3f}, got a={a}")
    a_min = 2 * R * P / n_updates
    if check_feasible and a < a_min:
        raise ValueError(
            f"infeasible: a={a} < 2RP/N = {a_min:.3f} "
            f"(range cannot be crossed in N/2 = {n_updates // 2} updates); "
            f"increase a or max_frames, or decrease P"
        )

    omega = 2 * math.pi / P
    return {
        "control_group": "agents",
        "initial_snd": snd_min + R / 2,
        "sampling_period": 1.0,
        "dither_frequency": omega,
        "dither_magnitude": a,
        "high_pass_cutoff": omega / 3,
        "low_pass_cutoff": omega / 3,
        "integrator_gain": -(a ** 2) / (math.sqrt(2) * P),
        "max_step": a / P,
        "norm_beta": 1 - 1 / (2 * P),
        "min_snd": snd_min,
        "max_snd": snd_max,
        "use_adaptive_gain": False,
        "align_phase": True,
        "keep_dither_in_bounds": True,
        "normalize_cost": True,
        "objective": "discounted_return",
        "objective_gamma": 1 - 1 / max_steps,
        "reward_scale": 1.0,
        # passed by run.py as Hydra overrides; matches the task YAMLs
        "use_action_loss": True,
        "action_loss_lr": 0.00003,
    }


def parse_value(v: str):
    """Keep Hydra expressions (lists, null, strings) as text; cast plain numbers/bools."""
    if v.lower() in ("true", "false"):
        return v.lower() == "true"
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        return v


def split_overrides(extra):
    groups = {"model": {}, "task": {}, "experiment": {}}
    for arg in extra:
        if "=" not in arg:
            raise SystemExit(f"Unrecognised argument '{arg}' (expected key=value)")
        key, value = arg.split("=", 1)
        prefix, _, name = key.partition(".")
        if prefix not in groups or not name:
            raise SystemExit(f"Override '{arg}' must start with model., task. or experiment.")
        groups[prefix][name] = parse_value(value)
    return groups["model"], groups["task"], groups["experiment"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--task", required=True, choices=sorted(TASK_CONFIGS))
    parser.add_argument("--config", default="all", choices=["all", *SWEEP])
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--max-frames", type=int, default=12_000_000)
    parser.add_argument("--eval-interval", type=int, default=60_000,
                        help="frames between evaluations = frames per ESC update")
    parser.add_argument("--snd-min", type=float, default=0.0)
    parser.add_argument("--snd-max", type=float, default=3.0)
    parser.add_argument("--save-root", type=str, default=str(BASE_DIR / "model_checkpoint" / "esc_sweep"))
    parser.add_argument("--device", default="auto",
                        help="'auto' (YAML device if CUDA is available, else cpu), 'cpu', or e.g. 'cuda:1'")
    parser.add_argument("--smoke", action="store_true",
                        help="tiny run (3 ESC updates, no loggers) to check the install; ignores --max-frames")
    parser.add_argument("--dry-run", action="store_true", help="print the derived configs and exit")
    args, extra = parser.parse_known_args()

    smoke_overrides = {}
    if args.smoke:
        args.eval_interval = 6_000
        args.max_frames = 3 * args.eval_interval
        if args.config == "all":
            args.config = "A"
        args.save_root = str(BASE_DIR / "model_checkpoint" / "smoke")
        smoke_overrides = {
            "on_policy_collected_frames_per_batch": 6_000,
            "on_policy_n_envs_per_worker": 60,
            "on_policy_n_minibatch_iters": 2,
            "on_policy_minibatch_size": 1_000,
            "evaluation_episodes": 10,
            "loggers": "[]",
            "create_json": True,
            "render": False,
        }

    if args.max_frames % args.eval_interval:
        raise SystemExit("--max-frames must be a multiple of --eval-interval")
    n_updates = args.max_frames // args.eval_interval
    max_steps = task_max_steps(args.task)
    model_ov, task_ov, exp_ov = split_overrides(extra)
    for k, v in smoke_overrides.items():
        exp_ov.setdefault(k, v)
    exp_ov.setdefault("evaluation_interval", args.eval_interval)
    if args.device != "auto":
        exp_ov.setdefault("sampling_device", args.device)
        exp_ov.setdefault("train_device", args.device)
    elif not args.dry_run:
        import torch
        if not torch.cuda.is_available():
            print("CUDA not available: running on cpu (use --device to override)")
            exp_ov.setdefault("sampling_device", "cpu")
            exp_ov.setdefault("train_device", "cpu")

    names = list(SWEEP) if args.config == "all" else [args.config]
    designs = {}
    for name in names:
        P, a = SWEEP[name]
        designs[name] = design_esc(P, a, args.snd_min, args.snd_max, n_updates, max_steps,
                                   check_feasible=not args.smoke)

    print(f"Task: {args.task} | seed {args.seed} | N = {n_updates} ESC updates | max_steps = {max_steps}")
    for name, esc in designs.items():
        P, a = SWEEP[name]
        R = args.snd_max - args.snd_min
        limit = "smoke test, not checked" if args.smoke else f"limit {n_updates // 2}"
        print(f"\n[{name}] P={P}, a={a}, range crossing = {R * P / a:.0f} updates ({limit})")
        for k, v in esc.items():
            print(f"    {k:22s} {v:.6g}" if isinstance(v, float) else f"    {k:22s} {v}")

    if args.dry_run:
        return

    import inspect
    from het_control.run import run_experiment  # heavy import only when training

    sig = inspect.signature(run_experiment)
    accepts = set(sig.parameters)
    print(f"\nrun_experiment{sig}")

    # Settings the older lab run_experiment() may not accept. If one is dropped,
    # check that the YAML already gives the value we need, otherwise stop.
    exp_cfg = {}
    for path in (CONFIG_DIR / "experiment" / "het_control_experiment.yaml",
                 CONFIG_DIR / f"{TASK_CONFIGS[args.task]}.yaml"):
        try:
            with open(path) as f:
                y = yaml.safe_load(f) or {}
        except FileNotFoundError:
            continue
        exp_cfg.update({k: v for k, v in y.items() if k != "experiment"})
        exp_cfg.update(y.get("experiment") or {})
    yaml_seed = exp_cfg.get("seed")
    yaml_eval = exp_cfg.get("evaluation_interval")

    problems = []
    if "model_overrides" not in accepts and model_ov:
        problems.append(f"model overrides {model_ov} given, but run_experiment has no model_overrides")
    if "experiment_overrides" not in accepts:
        extra_exp = {k: v for k, v in exp_ov.items() if k != "evaluation_interval"}
        if extra_exp:
            problems.append(f"experiment overrides {extra_exp} given, but run_experiment has no experiment_overrides")
        if yaml_eval is not None and int(yaml_eval) != args.eval_interval:
            problems.append(f"YAML evaluation_interval={yaml_eval} but --eval-interval={args.eval_interval}; "
                            f"rerun with --eval-interval {yaml_eval}")
    if "seed" not in accepts and yaml_seed is not None and int(yaml_seed) != args.seed:
        problems.append(f"run_experiment has no seed argument; the YAML seed is {yaml_seed}, "
                        f"so run with --seed {yaml_seed} or edit 'seed:' in {TASK_CONFIGS[args.task]}.yaml")
    for required in ("config_path", "config_name", "save_path", "desired_snd", "esc_config_path"):
        if required not in accepts:
            problems.append(f"run_experiment has no '{required}' argument")
    if problems:
        raise SystemExit("Cannot run safely:\n  - " + "\n  - ".join(problems))

    for name, esc in designs.items():
        save_path = Path(args.save_root) / args.task / f"cfg_{name}_seed{args.seed}"
        fd, esc_path = tempfile.mkstemp(prefix=f"esc_{args.task}_{name}_", suffix=".yaml")
        with os.fdopen(fd, "w") as f:
            yaml.safe_dump({"esc_controller": esc}, f)
        candidate = dict(
            config_path=str(CONFIG_DIR),
            config_name=TASK_CONFIGS[args.task],
            save_path=str(save_path),
            max_frames=args.max_frames,
            checkpoint_interval=args.max_frames,
            desired_snd=esc["initial_snd"],
            task_overrides=task_ov,
            model_overrides=model_ov,
            experiment_overrides=exp_ov,
            esc_config_path=esc_path,
            use_esc=True,
            seed=args.seed,
        )
        save_path.mkdir(parents=True, exist_ok=True)
        kwargs = {k: v for k, v in candidate.items() if k in accepts}
        dropped = sorted(set(candidate) - set(kwargs))
        try:
            print(f"\n{'=' * 80}\nRunning {args.task} config {name} seed {args.seed}\n{'=' * 80}")
            if dropped:
                print(f"(run_experiment does not take {dropped}; using YAML values for those)")
            run_experiment(**kwargs)
        finally:
            os.remove(esc_path)

if __name__ == "__main__":
    main()

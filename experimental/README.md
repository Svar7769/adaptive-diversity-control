# Experimental (unmaintained)

Code kept for reference that is **not used by the ADiCo paper results** and is
not part of the installed `het_control` package. It may not run as-is.

| Path | What it was |
|---|---|
| `callbacks/adaptiveEsc.py`, `callbacks/adaptiveEsc_callback.py` | ESC with adaptive dither / gain schedules |
| `callbacks/smartController.py`, `callbacks/smartEscCallback.py` | "Smart" adaptive ESC variant |
| `callbacks/pidController.py`, `callbacks/pidCallback.py` | PID control of the SND target |
| `callbacks/sndESLogger.py`, `callbacks/rollout_collector.py` | Old logging helpers |
| `run_tasks/run_*.py` | Older per-task runners. Several contain machine-specific paths (`BASE_DIR`); edit them before use |
| `run_tasks/run_multi_*.sh` | Old multi-seed loops for the runners above |

For new experiments on any VMAS task use the maintained runner instead:

```bash
python -m het_control.run_tasks.run_esc_sweep --task <task> --config A --seed 0
```

Run anything here from the repository root (`python -m experimental.run_tasks.run_tag ...`)
so that `experimental.*` imports resolve.

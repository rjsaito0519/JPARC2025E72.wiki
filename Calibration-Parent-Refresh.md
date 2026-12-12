# Parent coordinator status refresh

Use `python3 calibration/scripts/ops.py refresh-parent RUN` when a coordinator parent still says `stopped` while one or more saved lanes have already resumed independently. This command updates the parent aggregate only. It never starts or stops a lane, changes approvals, or changes calibration parameters.

Before writing, the command locks the parent and existing lane records. Every lane reported as `running` must have a matching active execution authority, a fresh owner heartbeat, a live local PID when hosted on this node, and a held generation lease. If these checks fail, the refresh is refused. A missing D5 checkpoint remains `pending` only when the saved plan includes D5, the parent already marks it `pending` or `stopped`, and its lane directory has no work artifacts.

The previous parent JSON is archived under `results/calib/runNNNNN/coordinator_parent_refresh_history/`. The refreshed parent status is `running` only when a fenced live lane is present. Use `--dry` to inspect the proposed map without writing. This operation does not create a run-level approval; each lane keeps its existing Slack approval gate.

To start a planned but never-launched D5 after both DC lanes are Slack-approved, resume the saved parent plan with `python3 calibration/scripts/ops.py resume RUN`. First confirm there is no D5 lane checkpoint or matching current LSF job. The native coordinator reuses completed/approved lanes and starts the pending D5 lane. Keep grouped Hodo work separate; a live Hodo worker must not be restarted.

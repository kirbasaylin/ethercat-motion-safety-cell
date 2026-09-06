# Test status

The Python motion and recovery tests run locally and in GitHub Actions. The ST source
has not been compiled in TwinCAT. Timing columns are generated inputs; there are no
measured EtherCAT, distributed-clock or drive traces.

## Reproduce the results

Run `python -m unittest discover -s tests -v`, then `python demo.py` from the repository
root. The saved local log is [verification.txt](../results/verification.txt).
[GitHub Actions](https://github.com/kirbasaylin/ethercat-motion-safety-cell/actions) runs the same commands.

CSV/JSON outputs are model results. The PNG figure summarizes those outputs.
The [design notes](DESIGN.md) record assumptions; the [commissioning plan](COMMISSIONING.md)
lists the hardware work still needed.

No physical commissioning or safety certification has been completed for this project.

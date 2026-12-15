# Coordinator package tests

These checks use the release's original Python programs. They establish repeatability on matched or overlapping archival inputs, not a separate-language replication or scientific acceptance. The R evidence is in the separate replication directory.

1. Check out the public repository and install the dependencies in its requirements file. This pass used Python 3.12.16, NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0. The release tree was pinned before execution.
2. Using the release's collection scripts and registries, assemble an **external** input directory with `us_raw` (original data/raw layout), `wdi.csv`, `imf_sources`, `intl_sources`, `payroll_periods`, `a_raw`, `b_raw`, `c_inputs`, and `d_periods`. Do not commit data files. A requires a pre-existing raw directory before the release's collector can save its first series. Obtain original bytes where the code checks archived hashes; a later provider release is not necessarily the same snapshot.
3. Run `bash run_python_replay.sh REPOSITORY INPUT_ROOT EMPTY_OUTPUT_PATH`. The harness uses a disposable clone to stage the two historically retained WDI checksum sidecars, which the public release omitted. The policy decision is unchanged. No original research file or tag was edited.
4. See `results/python_replay_comparison.json`. Across 12 JSON outputs, matching numeric fields reproduced exactly. Original national hashes refer to six HTML provider tables; replay used generated CSVs and one merged weekly claims file, so byte hashes and key names differ. Separately, `reconcile_national_provenance.py` checks the original HTML hashes and all overlapping numeric observations against the replay CSV. The merged weekly claims archives contain longer histories than the HTML copies.

The frozen R and Lean checks are separate. An algorithm's exact replay, even in two languages, does not independently establish that its statistical assumptions are right or that the tested model is useful.

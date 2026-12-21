# Release checklist

1. Get the operator's permission for every file that is published. Do not commit procurement records, OEM documents or photographs.
2. Copy your main notebook to `code/main_analysis.ipynb` and clear its outputs (Kernel -> Restart and clear outputs) if they contain data.
3. Check that no file name, path or comment in the code reveals names or institutions if the journal uses double-blind review. Use an anonymous mirror or a private repository with a reviewer link in that case.
4. Check that the repository name `golzartehrani-eng/sgt400-inlet-cooling-surrogate` matches the link in `CITATION.cff` and `docs/AVAILABILITY_STATEMENT.md`.
5. Run `python code/sensitivity_stability.py --part life` once on a clean environment to confirm the installation.
6. Create the GitHub release `v1.0.0`; connect the repository to Zenodo before creating the release so that a DOI is issued.
7. Add the DOI to `README.md`, `CITATION.cff` and the manuscript.

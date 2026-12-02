# Sharp seven-day terminal record probabilities for three-day moving sums, including zero rainfall

Research note v0.1, December 2, 2026. Jingkun Zhang, Independent Researcher, ORCID 0009-0002-5055-2527.

For seven iid daily values, we establish the exact open range (27/112,15/56) of the strict terminal three-day moving-sum record probability over atomless laws. A zero-inflated rainfall model admits sharp dry-probability-dependent endpoints and an exact conditional permutation table. The finite chamber certificate uses integer arithmetic, and analytic arguments give sharpness, nonattainment and every interior value. A separate analytic upper bound holds for arbitrary width at its first distribution-dependent length. No all-length conjecture resolution, empirical climate validation, external peer review or certified priority is claimed.

Run `python verify.py` with Python >=3.10 for the full exact seven-day integer certification. Optional `python verify.py --lp-small` additionally requires NumPy and SciPy and corroborates the smaller k<=5 arrangements numerically. The main.tex proof explains the exhaustive certificate invariant, including ties and endpoint constructions. The exact verifier originates from Astra's handoff; ChatGPT independently reviewed it, reproduced the certificate and added the smaller LP corroboration. AI systems are not scholarly authors. Original text CC BY 4.0; original code MIT, to the extent of rights held.

## Published archive (2026-12-01)

- Version DOI: [10.5281/zenodo.24736718](https://doi.org/10.5281/zenodo.24736718)
- Concept DOI: 10.5281/zenodo.24736717
- [GitHub v0.1](https://github.com/kiritozjk/seven-day-moving-sum-record-bounds/releases/tag/v0.1), immutable commit `a78ac6469177e4be7feb29323065d883177488b9`.
- Actual Zenodo ZIP: 167190 bytes; MD5 `5246439417019f41511500adcec2d1a0`; SHA256 `5200919c6f090b67ba37671d708a00c6ad8a66184887202ca744a892795e945f`; 12/12 exact tagged blob matches. No missing, extra or changed files.
- Post-release DOI entry only; tagged README and SHA256SUMS unchanged.

# Trusted document-version gate benchmark v2

See the [v2 protocol and results specification](trusted-document-version-gate-v1.md). This file is the current version of the experiment; the v1 implementation is superseded.

The v2 benchmark adds effective-date and jurisdiction scope, registry availability and attestation validity, and separates answer correctness from evidence admissibility. It reports unsafe continuation and safe coverage independently.

Run:
```powershell
python -m unittest discover -s tests -p "test_versioned_evidence.py" -v
python -m multiagent_ai.versioned_evidence --output results/versioned-evidence-v2.json
```

All ten cases are deterministic synthetic fixtures. They do not validate a real registry or establish statistical safety.

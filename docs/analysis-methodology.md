# Analysis Methodology

IronSleuth is a learning project. Its analysis approach should favor transparent observations over unsupported verdicts.

## Principles

1. Preserve the original APK and record its SHA-256 digest.
2. Inspect archive contents directly where practical; selectively extract only when needed.
3. Treat APK content and all derived artifacts as untrusted.
4. Record where each observation came from and which tool produced it.
5. Separate directly observed facts from inferences and unverified interpretations.
6. Do not treat a permission, API reference, URL, or string as proof of runtime behavior or malicious intent.
7. Never execute the APK during static analysis.
8. Never contact extracted URLs or domains automatically.
9. State what was not inspected and what the analysis cannot establish.

## Early milestone

M1 is limited to input validation, SHA-256 calculation, bounded archive inspection, and basic structured output. More advanced analysis should be added only after the earlier stages are understood and tested.

# Formal limits on interpretation

Nine Lean declarations prove identities relating the B1 windfall term to a mirror predictor, a general positive-part identity used by C01, and the coefficient changes implicit in C02 and B2. Prediction equivalence is not evidence for either economic mechanism. The proof does not use economic data or claim to validate a forecast. No custom axioms or admitted proofs are used; standard Lean foundations appear in the compiler log.

Toolchain: Lean 4.25.2, mathlib pinned in lakefile.toml. After obtaining the dependencies with elan/Lake, run:

    MATHLIB_NO_CACHE_ON_UPDATE=1 lake update
    lake exe cache get $(awk '$1=="import" {print $2}' Identification.lean)
    lake env lean -DwarningAsError=true -j2 Identification.lean

The recorded compiler run used the same pinned Lean and mathlib staged for the v0.2.0 audit. The suite is intentionally small because these models failed screening.

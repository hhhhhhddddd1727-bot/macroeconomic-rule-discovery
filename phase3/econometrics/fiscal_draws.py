"""Candidate lock requires NumPy's PCG stream. No economic data read."""
from pathlib import Path
import numpy as np
out = Path("scratch")
out.mkdir(exist_ok=True)
for length in (2,3):
    rng = np.random.default_rng(41000+length)
    starts = rng.integers(0,11,size=(9999,(11+length-1)//length))
    np.savetxt(out/f"starts_{length}.csv",starts,delimiter=",",fmt="%d")

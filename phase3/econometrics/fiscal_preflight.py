"""Validate one empty-calendar discrepancy without touching frozen code.

Emit the exact runnable diff in scratch. The full holdout object, including
Yemen, stays untouched; only the comparison against historical training
calendar keys changes. All scoring instructions stay byte-for-byte intact.
"""
from pathlib import Path
import hashlib
import difflib
p = Path("fiscal_final.R")
assert hashlib.sha256(p.read_bytes()).hexdigest() in Path("B3_FINAL_LOCK.sha256").read_text()
original = p.read_text()
guard = "stopifnot(identical(as.list(raw),as.list(z)))"
checked = """extra <- z$unit=='YEM'
stopifnot(sum(extra)==33L,all(z$year[extra]==1980:2012),
          all(is.na(z[extra,c('G','b','d')])),
          identical(as.list(raw),as.list(z[!extra,])))"""
assert original.count(guard)==1
patched = original.replace(guard,checked)
Path("scratch/fiscal_checked.R").write_text(patched)
print("".join(difflib.unified_diff(original.splitlines(True),patched.splitlines(True),
                fromfile="fiscal_final.R",tofile="scratch/fiscal_checked.R")))

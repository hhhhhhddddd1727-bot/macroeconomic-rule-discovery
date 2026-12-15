"""Extract only masked PWT 11 source values; no economic transformations.

Dependency-free OOXML reader for use before productivity.R. It never
converts held-out observations to numbers or exports them. PWT workbook
must match the internal screen. Run from this file's directory.
"""
from pathlib import Path
from zipfile import ZipFile
import csv
import hashlib
import sys
from xml.etree import ElementTree as ET

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != "7b337e94f39dfe304bc459e433f8ce0624496c812707ae0c924888f5142b3ab3":
    raise ValueError("PWT 11.0 file SHA256 differs")
out = Path("scratch")
out.mkdir(exist_ok=True)
fields = {"A":"countrycode","D":"year","H":"emp","N":"cgdpo",
          "S":"rgdpna","V":"rnna","W":"rkna"}
seen = set()
with ZipFile(path) as z, (out / "PWT_dev.csv").open("w",newline="") as f:
    sheet = ET.fromstring(z.read("xl/workbook.xml")).find(".//{*}sheet[@name='Data']")
    assert sheet.get("sheetId") == "3"
    strings = ["".join(t.itertext()) for t in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    def value(col):
        if col not in cells:
            return ""
        cell = cells[col]
        raw = cell.findtext("{*}v") or ""
        return strings[int(raw)] if cell.get("t") == "s" else raw
    w = csv.writer(f)
    w.writerow(fields.values())
    for _, node in ET.iterparse(z.open("xl/worksheets/sheet3.xml")):
        if not node.tag.endswith("}row"):
            continue
        cells = {c.get("r").rstrip("0123456789"): c for c in node}
        if not cells: # Workbook contains empty formatting-only rows at end.
            continue
        if node.get("r") == "1":
            assert {k:value(k) for k in fields} == fields
        else:
            country, year = value("A"), int(value("D"))
            if len(country) != 3:
                raise ValueError(country)
            h = hashlib.sha256(country.encode("ascii")).hexdigest()
            if year <= 2006 and sum(int(c,16) for c in h) % 5 != 0:
                assert (country, year) not in seen
                seen.add((country, year))
                w.writerow([value(k) for k in fields])
        node.clear()
print(f"Development-mask calendar rows only: {len(seen)}")

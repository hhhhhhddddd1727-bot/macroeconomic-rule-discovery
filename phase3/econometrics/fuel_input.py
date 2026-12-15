"""Minimal restricted XLS reader for R. No model variables constructed."""
import csv
from pathlib import Path
from hashlib import sha256
import xlrd

src = Path("../theory/gasoline/private")
dst = Path("scratch")
dst.mkdir(exist_ok=True)
files = [
    ("PET_PRI_GND_A_EPMR_PTE_DPGAL_W.xls",
     "a1333b5e02fd235e2e1bbab7dfc1efbfd13083db66c5516ecb67f7b268cb2814",
     {"Data 1":["NUS"],"Data 2":["R10","R20","R30","R40","R50"]},
     "EMM_EPMR_PTE_{}_DPG"),
    ("PET_PRI_SPT_S1_D.xls",
     "d3832a2536762bd5b7ae068dafd210718e510d57387e866e36680f1dae833f33",
     {"Data 2":["RGC","Y35NY"]},"EER_EPMRU_PF4_{}_DPG")]
with (dst/"fuel_source.csv").open("w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["date","series","price"])
    for name,digest,selected,pattern in files:
        path=src/name
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(f"Source hash differs for {name}")
        book=xlrd.open_workbook(str(path),on_demand=True)
        for key,wanted in selected.items():
            s=book.sheet_by_name(key)
            cols={k:s.row_values(1).index(pattern.format(k)) for k in wanted}
            for i in range(3,s.nrows):
                stamp=xlrd.xldate_as_datetime(s.cell_value(i,0),book.datemode).date()
                if not 1993<=stamp.year<=2017:
                    continue
                for code,col in cols.items():
                    if s.cell_type(i,col)==xlrd.XL_CELL_NUMBER:
                        w.writerow([stamp.isoformat(),code,s.cell_value(i,col)])
                    elif s.cell_value(i,col)!="":
                        raise ValueError((stamp,code,s.cell_type(i,col)))
        book.release_resources()

# T2W is only a sensitivity and uses the same bounded source archive.
book=xlrd.open_workbook(str(src/files[1][0]),on_demand=True)
s=book.sheet_by_name("Data 1")
column=s.row_values(1).index("RWTC")
with (dst/"crude_source.csv").open("w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["date","price"])
    for i in range(3,s.nrows):
        stamp=xlrd.xldate_as_datetime(s.cell_value(i,0),book.datemode).date()
        if not 1993<=stamp.year<=2017 or stamp.isoweekday()>5:
            continue
        if s.cell_type(i,column)==xlrd.XL_CELL_NUMBER:
            w.writerow([stamp.isoformat(),s.cell_value(i,column)])
        elif s.cell_value(i,column)!="":
            raise ValueError((stamp,"RWTC",s.cell_type(i,column)))
book.release_resources()

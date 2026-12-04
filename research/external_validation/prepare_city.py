"""Build the two protocol inputs from full publisher downloads."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

import pandas as pd

from prepare_external import aggregate_events, hashfile, normalize_snapshots

SF = "https://dataverse.harvard.edu/api/access/datafile/3128639"
MEL = "https://opendatasoft-s3.s3.amazonaws.com/downloads/archive/7pgd-bdf2.zip"


def sfpark(raw):
    # Dataverse normalizes the deposited CSV's CRLF endings in its tabular export.
    deposited_md5 = hashlib.md5()
    with raw.open("rb") as source:
        for block in iter(lambda: source.read(1048576), b""):
            deposited_md5.update(block.replace(b"\n", b"\r\n"))
        if deposited_md5.hexdigest() != "81a4b41ec84cadabaec4123327fc5308":
            raise ValueError("Dataverse checksum mismatch")
    data = pd.read_csv(raw, sep=";", usecols=["timestamp", "segmentid", "capacity", "occupied"])
    panel, audit = normalize_snapshots(data, "segmentid", "timestamp", "capacity", "occupied", "occupied")
    return panel, dict(source=SF, timezone="America/Los_Angeles (assumed local)", audit=audit)


def melbourne(raw):
    # Build fixed block identities from metadata on the entire file. Drop whole
    # blocks touched by a bay with ambiguous geography, preserving denominators.
    geo = ["StreetId", "BetweenStreet1ID", "BetweenStreet2ID"]
    fields = ["BayId", "ArrivalTime", "DepartureTime", "VehiclePresent", *geo]
    metadata, window = [], []
    raw_rows = 0
    begin, stop = pd.Timestamp("2019-01-01"), pd.Timestamp("2019-02-12")
    with zipfile.ZipFile(raw) as archive, archive.open("On-street_Car_Parking_Sensor_Data_-_2019.csv") as stream:
        for chunk in pd.read_csv(stream, usecols=fields, chunksize=250000, dtype="string"):
            raw_rows += len(chunk)
            metadata.append(chunk[["BayId", *geo]].drop_duplicates())
            # Compare ISO date strings first, retaining both boundary days.
            def date_key(col):
                return col.str.slice(6,10) + col.str.slice(0,2) + col.str.slice(3,5)
            for col in ["ArrivalTime", "DepartureTime"]:
                if not chunk[col].dropna().str.fullmatch(r"\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2} [AP]M").all():
                    raise ValueError("Unexpected event timestamp format")
            rows = chunk.loc[(date_key(chunk.ArrivalTime) <= "20190212") &
                             (date_key(chunk.DepartureTime) >= "20190101"), fields[:4]].copy()
            for col in ["ArrivalTime", "DepartureTime"]:
                rows[col] = pd.to_datetime(rows[col], format="%m/%d/%Y %I:%M:%S %p")
            window.append(rows[(rows.ArrivalTime < stop) & (rows.DepartureTime > begin)])
    meta = pd.concat(metadata).drop_duplicates().dropna(subset=["BayId"])
    left, right = meta[geo[1]], meta[geo[2]]
    swap = left.gt(right)
    meta["site"] = meta.StreetId + "/" + left.where(~swap,right) + "/" + right.where(~swap,left)
    m = meta.rename(columns={"BayId":"bay"})[["bay","site"]].drop_duplicates()
    bad = m.loc[m.site.isna() | m.bay.duplicated(keep=False),"bay"]
    blocked = m.loc[m.bay.isin(bad),"site"]
    m = m.loc[m.site.notna() & ~m.site.isin(blocked)].sort_values(["site","bay"])
    events = pd.concat(window,ignore_index=True)
    mapping = raw.with_name("melbourne_bay_blocks.csv")
    m.to_csv(mapping,index=False)
    panel, audit = aggregate_events(events,m,"BayId","ArrivalTime","DepartureTime","VehiclePresent",
                                    "true","false",begin,stop)
    audit.update(full_rows=raw_rows,ambiguous_bays=int(bad.nunique()),excluded_identified_blocks=int(blocked.nunique()))
    return panel, dict(source=MEL,timezone="Australia/Melbourne",mapping_sha256=hashfile(mapping),audit=audit)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("city",choices=["sfpark","melbourne"])
    parser.add_argument("raw",type=Path)
    parser.add_argument("out",type=Path)
    args = parser.parse_args()
    panel, provenance = (sfpark if args.city == "sfpark" else melbourne)(args.raw)
    panel.to_csv(args.out,index=False)
    provenance.update(raw_file=args.raw.name,raw_sha256=hashfile(args.raw),normalized_sha256=hashfile(args.out))
    args.out.with_suffix(".provenance.json").write_text(json.dumps(provenance,indent=2))
    print(json.dumps(provenance,indent=2))

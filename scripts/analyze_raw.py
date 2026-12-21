"""Reproduction of the capstone's wear and prior-day analysis from Appendix B.
Input is the original UCI CSVs (not bundled). Run with --bronze /path/to/csvs.
This is a retrospective analysis, not a failure prediction model.
"""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bronze", required=True, type=Path)
    parser.add_argument("--out", default=Path("local-output"), type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    ai = pd.read_csv(args.bronze / "ai4i2020.csv")
    assert ai.shape == (10000, 14) and ai.UDI.is_unique and not ai.isna().any().any()
    assert set(ai["Machine failure"]) == {0, 1} and set(ai.Type) == {"L", "M", "H"}
    ai["wear_band"] = pd.cut(ai["Tool wear [min]"], [0, 100, 200, np.inf],
                              labels=["0-99", "100-199", "200+"], right=False)
    wear = ai.groupby(["wear_band", "Type"], observed=True)["Machine failure"].agg(failures="sum", observations="count")
    wear["failure_rate_pct"] = 100 * wear.failures / wear.observations
    wear.to_csv(args.out / "wear.csv")
    path = args.bronze / "metropt3.csv"
    if not path.exists(): path = args.bronze / "MetroPT3(AirCompressor).csv"
    metro = pd.read_csv(path, parse_dates=["timestamp"])
    assert len(metro) == 1516948 and not metro.isna().any().any()
    assert metro.timestamp.is_unique and metro.timestamp.is_monotonic_increasing
    print(f"AI4I: {len(ai):,} rows, {ai['Machine failure'].sum()} failures")
    print("MetroPT-3:", len(metro), "rows, median interval", metro.timestamp.diff().median())
    metro = metro.set_index("timestamp")
    signals = ["Oil_temperature", "Motor_current"]
    events = [(pd.Timestamp(a), pd.Timestamp(b)) for a,b in [
        ("2020-04-18 00:00","2020-04-18 23:59"),
        ("2020-05-29 23:30","2020-05-30 06:00"),
        ("2020-06-05 10:00","2020-06-07 14:30"),
        ("2020-07-15 14:30","2020-07-15 19:00")]]
    hour, day = pd.Timedelta(hours=1), pd.Timedelta(days=1)
    flagged = {d for a,b in events for d in pd.date_range(a.normalize(),b.normalize())}
    daily = metro[signals].resample("D").mean()
    daily["flag"] = daily.index.isin(flagged)
    daily.to_csv(args.out / "daily.csv")
    def hourly(anchor):
        blocks = [metro.iloc[metro.index.searchsorted(anchor+k*hour):metro.index.searchsorted(anchor+(k+1)*hour)][signals] for k in range(-24,4)]
        f = pd.DataFrame([block.mean() for block in blocks],index=range(-24,4))
        f["reads"] = [len(block) for block in blocks]
        return f
    def touches_flag(start,stop):
        return any(d in flagged for d in pd.date_range(start.normalize(),(stop-pd.Timedelta(seconds=1)).normalize()))
    summaries,panel = [],[]
    for i,(start,stop) in enumerate(events,1):
        observed=hourly(start); controls=[]; offsets=[]
        for offset in range(1,8):
            anchor=start-offset*day
            if touches_flag(anchor-day,anchor): continue
            reference=hourly(anchor)
            if not reference.loc[-24:-1,"reads"].gt(0).all():continue
            offsets.append(offset)
            usable=reference.reads.ge(180)
            for k in range(4):
                lo=anchor+k*hour
                if touches_flag(lo,lo+hour):usable.loc[k]=False
            controls.append(reference[signals].where(usable,axis=0))
        baseline=pd.concat(controls).groupby(level=0).mean()
        enough=observed.reads.ge(180)
        paired=enough & baseline[signals[0]].notna()
        pre=(observed.index<0)&paired
        chart=observed.copy()
        chart[signals]=observed[signals].where(enough,axis=0)
        chart=chart.join(baseline.add_suffix("_baseline"))
        chart["reference_count"]=pd.concat(controls)[signals[0]].groupby(level=0).count()
        chart["event"]=i;chart["hour"]=chart.index
        panel.append(chart)
        before=observed.loc[-24:-1];reported=metro.loc[start:stop,signals]
        row=dict(event=i,start=start,stop=stop,prior_days=len(controls),offsets=str(offsets),
                 pre_n=int(before.reads.sum()),observed_pre_hours=int(before.reads.gt(0).sum()),
                 min_nonempty_pre=int(before.loc[before.reads.gt(0),"reads"].min()),
                 paired_hours=int(pre.sum()),post_paired_hours=int(paired.loc[0:3].sum()),reported_n=len(reported))
        for tag,stats in [("pre",observed.loc[pre,signals].mean()),("baseline",baseline.loc[pre].mean()),("during",reported.mean())]:
            row[f"{tag}_oil"],row[f"{tag}_amps"]=stats
        summaries.append(row)
    pd.concat(panel,ignore_index=True).to_csv(args.out / "panel.csv",index=False)
    pd.DataFrame(summaries).to_csv(args.out / "events.csv",index=False)
    print("Observed daily summaries:",daily.dropna(subset=signals).shape[0])
    print(pd.DataFrame(summaries)[["event","prior_days","paired_hours","pre_oil","baseline_oil","during_oil","pre_amps","baseline_amps","during_amps"]].round(3).to_string(index=False))

if __name__ == "__main__":main()

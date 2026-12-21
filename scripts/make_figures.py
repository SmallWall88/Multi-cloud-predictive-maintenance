"""Regenerate portfolio charts using saved, reconciled AWS aggregates."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
data=ROOT/"evidence"
out=ROOT/"docs"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"axes.spines.top":False,"axes.spines.right":False})
q=pd.read_csv(data/"aws_gold_failure_by_quality.csv").set_index("quality_type").loc[["L","M","H"]]
fig,ax=plt.subplots(figsize=(8,3.8),layout="constrained")
ax.barh(q.index,q.failure_rate_pct,color=["#145e75","#4a8498","#8bb8c4"],height=.62)
ax.invert_yaxis();ax.set(xlabel="Observed failure rate (%)",xlim=(0,5.7),title="Recorded machine failures by quality tier")
for i,(_,r) in enumerate(q.iterrows()):
    ax.text(r.failure_rate_pct+.08,i,f"{r.failure_rate_pct:.2f}%  ({int(r.failures):,}/{int(r.units):,})",va="center",fontsize=10)
ax.grid(axis="x",alpha=.18);ax.set_axisbelow(True)
fig.savefig(out/"failure-rates.png",dpi=150);plt.close(fig)
d=pd.read_csv(data/"aws_gold_metropt_daily.csv",parse_dates=["event_date"]).set_index("event_date").asfreq("D")
fig,axs=plt.subplots(2,1,figsize=(10,5.4),sharex=True,layout="constrained")
for ax,col,label,color in zip(axs,["avg_oil_temp_c","avg_motor_current_a"],["Oil temperature (°C)","Motor current (A)"],["#145e75","#8a4b25"]):
    ax.plot(d.index,d[col],color=color,lw=1.4)
    mark=d[d.failure_report_day==1]
    ax.scatter(mark.index,mark[col],marker="x",s=42,color="#b42318",label="Reported leak date",zorder=3)
    ax.grid(axis="y",alpha=.18);ax.set_ylabel(label)
axs[0].set_title("Daily compressor signals · 212 observed days")
axs[0].legend(loc="upper left",frameon=False)
fig.savefig(out/"compressor-signals.png",dpi=150);plt.close(fig)

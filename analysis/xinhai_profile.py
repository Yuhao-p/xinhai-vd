"""辛亥路逐時流量相對值（GitHub Actions收集的北市交控中心VD，每分鐘一筆）
輸出 analysis/xinhai_profile.csv：每支VD、日型（平日＝11/26與11/27平均；週六＝11/28）、每小時的平均每分鐘流量×60，
以及晨峰（07:30至08:30）、昏峰（17:45至18:45）兩個調查時窗的同一量，供 xinhai_ue_so.R 以路口計數校準。
主線VD：ZEFMN60（辛亥路 辛亥隧道往基隆路＝往西）、ZDYN960（辛亥路 基隆路往辛亥隧道＝往東）
匝道VD（敏感度）：Z1001A0（建國快往北 辛亥路上匝道）、Z12G2E0（建國快往南 辛亥路下匝道）
"""
import pandas as pd, glob, sys
out = sys.argv[1] if len(sys.argv) > 1 else "analysis/xinhai_profile.csv"
d = pd.concat([pd.read_csv(f) for f in glob.glob("data/*.csv")]).drop_duplicates(["exchange", "id"])
d["t"] = pd.to_datetime(d["exchange"], format="%Y/%m/%dT%H:%M:%S")
d["date"] = d.t.dt.date.astype(str); d["h"] = d.t.dt.hour; d["m"] = d.t.dt.hour * 60 + d.t.dt.minute
days = {"wd": ["2026-11-26", "2026-11-27"], "sat": ["2026-11-28"]}
rows = []
for vid in ["ZEFMN60", "ZDYN960", "Z1001A0", "Z12G2E0"]:
    for dt, ds in days.items():
        per = []
        for day in ds:
            x = d[(d.id == vid) & (d.date == day)]
            hv = x.groupby("h").total_vol.mean() * 60
            hv["am"] = x[(x.m >= 450) & (x.m < 510)].total_vol.mean() * 60
            hv["pm"] = x[(x.m >= 1065) & (x.m < 1125)].total_vol.mean() * 60
            per.append(hv)
        hv = pd.concat(per, axis=1).mean(axis=1)
        for k, v in hv.items(): rows.append(dict(id=vid, daytype=dt, hour=k, vol=round(v, 1)))
pd.DataFrame(rows).to_csv(out, index=False)
print("ok", len(rows))

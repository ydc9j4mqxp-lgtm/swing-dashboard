"""每天抓 FRED 公開總經資料（不需金鑰），寫成 macro.json 給儀表板第五層用（GitHub Actions 每天跑）。"""
import csv, io, json, subprocess, datetime, time
SERIES = {"DTWEXBGS": "美元指數（廣義，聯準會）", "DGS10": "美債 10 年殖利率 %", "DGS2": "美債 2 年殖利率 %",
          "WALCL": "聯準會資產（百萬美元）", "WTREGEN": "財政部 TGA（百萬美元）", "RRPONTSYD": "逆回購 RRP（十億美元）",
          "NASDAQCOM": "那斯達克綜合指數"}
start = (datetime.date.today() - datetime.timedelta(days=800)).isoformat()
out = {"updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "names": SERIES, "series": {}}
try:
    old = json.load(open("macro.json"))["series"]
except Exception:
    old = {}
for sid in SERIES:
    txt = ""
    for t in range(4):
        r = subprocess.run(["curl", "-sf", "-m", "90", f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={start}"], capture_output=True, text=True)
        if r.returncode == 0 and "," in r.stdout: txt = r.stdout; break
        time.sleep(10 * (t + 1))
    rows = []
    for row in csv.reader(io.StringIO(txt)):
        if len(row) < 2: continue
        try: rows.append([row[0], round(float(row[1]), 4)])
        except ValueError: pass
    out["series"][sid] = rows or old.get(sid, [])   # 抓不到就沿用上次
    print(sid, len(rows), rows[-1] if rows else "（沿用舊資料）")
json.dump(out, open("macro.json", "w"), ensure_ascii=False, separators=(",", ":"))

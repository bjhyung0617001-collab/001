#!/usr/bin/env python3
"""Re-fetch statsapi.mlb.com live and assert every number cited in the three scripts."""
import json, sys, urllib.request

BASE = "https://statsapi.mlb.com/api"
fails, checks = [], 0

def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)

def eq(label, got, want):
    global checks
    checks += 1
    if str(got) != str(want):
        fails.append(f"{label}: API={got!r} SCRIPT={want!r}")

# ---------- games ----------
GAMES = {
    "824718": dict(dt="2026-08-22T23:15:00Z", od="2026-08-22", venue="Fenway Park", vid=3,
                   away="San Francisco Giants", home="Boston Red Sox",
                   ap="Blade Tidwell", hp="Patrick Sandoval"),
    "825044": dict(dt="2026-08-23T00:10:00Z", od="2026-08-22", venue="Chase Field", vid=15,
                   away="Cincinnati Reds", home="Arizona Diamondbacks",
                   ap="Rhett Lowder", hp="Michael Soroka"),
    "824316": dict(dt="2026-08-23T00:10:00Z", od="2026-08-22", venue="Coors Field", vid=19,
                   away="Cleveland Guardians", home="Colorado Rockies",
                   ap="Tanner Bibee", hp="Gabriel Hughes"),
}
for pk, e in GAMES.items():
    d = get(f"{BASE}/v1.1/game/{pk}/feed/live")
    gd = d["gameData"]
    eq(f"{pk} dateTime", gd["datetime"]["dateTime"], e["dt"])
    eq(f"{pk} officialDate", gd["datetime"]["officialDate"], e["od"])
    eq(f"{pk} venue", gd["venue"]["name"], e["venue"])
    eq(f"{pk} venueId", gd["venue"]["id"], e["vid"])
    eq(f"{pk} away", gd["teams"]["away"]["name"], e["away"])
    eq(f"{pk} home", gd["teams"]["home"]["name"], e["home"])
    eq(f"{pk} probAway", gd["probablePitchers"]["away"]["fullName"], e["ap"])
    eq(f"{pk} probHome", gd["probablePitchers"]["home"]["fullName"], e["hp"])
    eq(f"{pk} state", gd["status"]["abstractGameState"], "Preview")
    # lineups must be unposted
    bx = d["liveData"]["boxscore"]["teams"]
    eq(f"{pk} awayBattingOrder(미발표)", len(bx["away"]["battingOrder"]), 0)
    eq(f"{pk} homeBattingOrder(미발표)", len(bx["home"]["battingOrder"]), 0)
    s = get(f"{BASE}/v1/schedule?sportId=1&gamePk={pk}&hydrate=probablePitcher,lineups,team,venue")
    g = s["dates"][0]["games"][0]
    eq(f"{pk} schedule lineups empty(미발표)", bool(g.get("lineups")), False)

# ---------- standings ----------
STAND = {
    137: dict(w=52, l=76, pct=".406", home=(29, 33), away=(23, 43), l10=(3, 7), streak="L2", rs=517, ra=595, rd=-78),
    111: dict(w=69, l=59, pct=".539", home=(32, 32), away=(37, 27), l10=(5, 5), streak="W1", rs=581, ra=484, rd=97),
    113: dict(w=61, l=68, pct=".473", home=(32, 36), away=(29, 32), l10=(4, 6), streak="L2", rs=523, ra=621, rd=-98),
    109: dict(w=68, l=61, pct=".527", home=(37, 27), away=(31, 34), l10=(5, 5), streak="W2", rs=588, ra=575, rd=13),
    114: dict(w=63, l=66, pct=".488", home=(31, 34), away=(32, 32), l10=(5, 5), streak="W2", rs=516, ra=531, rd=-15),
    115: dict(w=50, l=78, pct=".391", home=(27, 36), away=(23, 42), l10=(4, 6), streak="L4", rs=612, ra=742, rd=-130),
}
sd = get(f"{BASE}/v1/standings?leagueId=103,104&season=2026&date=2026-08-22&standingsTypes=regularSeason")
seen = set()
for rec in sd["records"]:
    for t in rec["teamRecords"]:
        tid = t["team"]["id"]
        if tid not in STAND:
            continue
        seen.add(tid)
        e = STAND[tid]
        eq(f"std{tid} W", t["wins"], e["w"]); eq(f"std{tid} L", t["losses"], e["l"])
        eq(f"std{tid} pct", t["winningPercentage"], e["pct"])
        eq(f"std{tid} streak", t["streak"]["streakCode"], e["streak"])
        eq(f"std{tid} RS", t["runsScored"], e["rs"]); eq(f"std{tid} RA", t["runsAllowed"], e["ra"])
        eq(f"std{tid} diff", t["runDifferential"], e["rd"])
        sr = {s["type"]: (s["wins"], s["losses"]) for s in t["records"]["splitRecords"]}
        eq(f"std{tid} home", sr["home"], e["home"])
        eq(f"std{tid} away", sr["away"], e["away"])
        eq(f"std{tid} last10", sr["lastTen"], e["l10"])
eq("standings teams found", len(seen), 6)

# ---------- pitchers: season ----------
PIT = {
    694918: dict(name="Blade Tidwell", hand="R", age=25, g=11, gs=3, w=0, l=0, era="4.33", ip="27.0",
                 h=23, er=13, k=20, bb=10, whip="1.22", avg=".235", k9="6.67", bb9="3.33", hr9="0.67", hr=2),
    663776: dict(name="Patrick Sandoval", hand="L", age=29, g=7, gs=7, w=1, l=2, era="4.76", ip="34.0",
                 h=47, er=18, k=35, bb=16, whip="1.85", avg=".338", k9="9.26", bb9="4.24", hr9="0.79", hr=3),
    695076: dict(name="Rhett Lowder", hand="R", age=24, g=22, gs=19, w=4, l=8, era="5.17", ip="101.0",
                 h=108, er=58, k=82, bb=42, whip="1.49", avg=".268", k9="7.31", bb9="3.74", hr9="1.16", hr=13),
    647336: dict(name="Michael Soroka", hand="R", age=29, g=17, gs=17, w=8, l=3, era="2.93", ip="92.0",
                 h=81, er=30, k=88, bb=21, whip="1.11", avg=".233", k9="8.61", bb9="2.05", hr9="0.59", hr=6),
    676440: dict(name="Tanner Bibee", hand="R", age=27, g=26, gs=26, w=4, l=13, era="4.01", ip="150.1",
                 h=130, er=67, k=117, bb=43, whip="1.15", avg=".233", k9="7.00", bb9="2.57", hr9="1.50", hr=25),
    687312: dict(name="Gabriel Hughes", hand="R", age=25, g=8, gs=7, w=0, l=4, era="6.69", ip="37.2",
                 h=39, er=28, k=33, bb=13, whip="1.38", avg=".267", k9="7.88", bb9="3.11", hr9="0.72", hr=3),
}
for pid, e in PIT.items():
    d = get(f"{BASE}/v1/people/{pid}?hydrate=stats(group=[pitching],type=[season],season=2026)")["people"][0]
    eq(f"{pid} name", d["fullName"], e["name"])
    eq(f"{pid} hand", d["pitchHand"]["code"], e["hand"])
    eq(f"{pid} age", d["currentAge"], e["age"])
    s = d["stats"][0]["splits"][0]["stat"]
    for k, api in [("g","gamesPlayed"),("gs","gamesStarted"),("w","wins"),("l","losses"),("era","era"),
                   ("ip","inningsPitched"),("h","hits"),("er","earnedRuns"),("k","strikeOuts"),
                   ("bb","baseOnBalls"),("whip","whip"),("avg","avg"),("k9","strikeoutsPer9Inn"),
                   ("bb9","walksPer9Inn"),("hr9","homeRunsPer9"),("hr","homeRuns")]:
        eq(f"{pid} {k}", s[api], e[k])
eq("Soroka K/BB", get(f"{BASE}/v1/people/647336?hydrate=stats(group=[pitching],type=[season],season=2026)")
   ["people"][0]["stats"][0]["splits"][0]["stat"]["strikeoutWalkRatio"], "4.19")

# ---------- pitchers: splits ----------
PSPLIT = {
    694918: {"h": dict(g=6, ip="17.0", era="3.71", whip="1.06", avg=".179", hr=1, k=13, bb=8),
             "a": dict(g=5, ip="10.0", era="5.40", whip="1.50", avg=".310", hr=1, k=7, bb=2),
             "vl": dict(ip="12.1", avg=".308", ops=".872", whip="1.95", hr=2),
             "vr": dict(ip="14.2", avg=".152", ops=".358", whip="0.61", hr=0)},
    663776: {"h": dict(g=3, ip="14.2", era="3.68", whip="1.84", avg=".333", hr=1, k=13, bb=7),
             "a": dict(g=4, ip="19.1", era="5.59", whip="1.86", avg=".342", hr=2, k=22, bb=9),
             "vl": dict(ip="6.0", avg=".514", ops="1.324", whip="3.33", hr=2),
             "vr": dict(ip="27.2", avg=".279", ops=".730", whip="1.55", hr=1)},
    695076: {"h": dict(g=11, ip="53.2", era="3.35", whip="1.21", avg=".237", hr=8, k=44, bb=16),
             "a": dict(g=11, ip="47.1", era="7.23", whip="1.80", avg=".301", hr=5, k=38, bb=26),
             "vl": dict(ip="60.2", avg=".265", ops=".823", hr=11, bb=34),
             "vr": dict(ip="40.1", avg=".272", ops=".682", hr=2, bb=8)},
    647336: {"h": dict(g=10, ip="52.2", era="1.88", whip="1.10", avg=".230", hr=4, k=48, bb=13),
             "a": dict(g=7, ip="39.1", era="4.35", whip="1.12", avg=".238", hr=2, k=40, bb=8),
             "vl": dict(ip="54.1", avg=".266", ops=".715", hr=4, bb=13),
             "vr": dict(ip="37.1", avg=".180", ops=".505", hr=2, bb=8)},
    676440: {"h": dict(g=15, ip="86.1", era="3.96", whip="1.10", avg=".225", hr=19, k=68, bb=22),
             "a": dict(g=11, ip="64.0", era="4.08", whip="1.22", avg=".243", hr=6, k=49, bb=21),
             "vl": dict(ip="83.1", avg=".225", ops=".731", hr=19),
             "vr": dict(ip="65.2", avg=".242", ops=".651", hr=6)},
    687312: {"h": dict(g=4, ip="18.2", era="3.86", whip="1.18", avg=".235", hr=1, k=19, bb=6),
             "a": dict(g=4, ip="19.0", era="9.47", whip="1.58", avg=".295", hr=2, k=14, bb=7),
             "vl": dict(ip="22.1", avg=".286", ops=".772", hr=2),
             "vr": dict(ip="14.2", avg=".236", ops=".711", hr=1)},
}
API_KEY = dict(g="gamesPlayed", ip="inningsPitched", era="era", whip="whip", avg="avg",
               hr="homeRuns", k="strikeOuts", bb="baseOnBalls", ops="ops")
for pid, want in PSPLIT.items():
    d = get(f"{BASE}/v1/people/{pid}/stats?stats=statSplits&sitCodes=h,a,vl,vr&group=pitching&season=2026")
    got = {sp["split"]["code"]: sp["stat"] for st in d["stats"] for sp in st["splits"]}
    for code, exp in want.items():
        for k, v in exp.items():
            eq(f"{pid} split[{code}].{k}", got[code][API_KEY[k]], v)

# ---------- pitcher game logs ----------
LOGS = {
    694918: [("2026-08-04","5.0",2),("2026-08-10","5.2",1),("2026-08-16","4.1",6)],
    663776: [("2026-07-24","4.2",0),("2026-07-29","5.0",2),("2026-08-04","5.0",2),("2026-08-11","6.0",2),("2026-08-16","4.0",7)],
    695076: [("2026-07-24","5.0",2),("2026-07-30","6.0",2),("2026-08-05","6.0",2),("2026-08-12","5.1",2),("2026-08-17","6.2",4)],
    647336: [("2026-06-07","7.0",1),("2026-06-13","7.0",1),("2026-06-19","1.0",0),("2026-08-10","4.1",0),("2026-08-16","5.2",2)],
    676440: [("2026-07-25","6.0",3),("2026-07-31","7.1",2),("2026-08-05","5.2",3),("2026-08-11","6.1",5),("2026-08-16","6.0",3)],
    687312: [("2026-07-22","5.0",1),("2026-07-29","5.0",3),("2026-08-04","5.1",5),("2026-08-10","4.0",7),("2026-08-16","4.0",7)],
}
for pid, want in LOGS.items():
    sp = get(f"{BASE}/v1/people/{pid}/stats?stats=gameLog&group=pitching&season=2026")["stats"][0]["splits"]
    by = {g["date"]: g["stat"] for g in sp}
    for date, ip, er in want:
        eq(f"{pid} log {date} IP", by[date]["inningsPitched"], ip)
        eq(f"{pid} log {date} ER", by[date]["earnedRuns"], er)
    # Soroka gap: no appearance between 6/19 and 8/10
    if pid == 647336:
        gap = [g["date"] for g in sp if "2026-06-20" <= g["date"] < "2026-08-10"]
        eq("Soroka 6/19~8/10 공백", gap, [])
    if pid == 676440:
        eq("Bibee 8/5 K", by["2026-08-05"]["strikeOuts"], 10)
        eq("Bibee 8/5 HR", by["2026-08-05"]["homeRuns"], 3)
        eq("Bibee 8/16 HR", by["2026-08-16"]["homeRuns"], 2)
    if pid == 694918:
        eq("Tidwell 8/16 BB", by["2026-08-16"]["baseOnBalls"], 5)

# ---------- team season ----------
TEAM = {
    137: dict(avg=".247", obp=".305", slg=".405", ops=".710", r=517, hr=141, so=1019, bb=338, era="4.36", whip="1.36", pavg=".247", phr=118),
    111: dict(avg=".251", obp=".324", slg=".406", ops=".730", r=581, hr=132, so=1037, bb=409, era="3.53", whip="1.22", pavg=".239", phr=123),
    113: dict(avg=".225", obp=".305", slg=".389", ops=".694", r=523, hr=165, so=1228, bb=461, era="4.51", whip="1.41", pavg=".247", phr=160),
    109: dict(avg=".244", obp=".318", slg=".399", ops=".717", r=588, hr=127, so=940, bb=436, era="4.14", whip="1.28", pavg=".251", phr=149),
    114: dict(avg=".234", obp=".314", slg=".370", ops=".684", r=516, hr=122, so=1051, bb=469, era="3.76", whip="1.27", pavg=".237", phr=147),
    115: dict(avg=".253", obp=".323", slg=".417", ops=".740", r=612, hr=142, so=1107, bb=405, era="5.54", whip="1.52", pavg=".289", phr=179),
}
for tid, e in TEAM.items():
    d = get(f"{BASE}/v1/teams/{tid}/stats?stats=season&group=hitting,pitching&season=2026&sportId=1")
    for st in d["stats"]:
        s = st["splits"][0]["stat"]
        if st["group"]["displayName"] == "hitting":
            for k, api in [("avg","avg"),("obp","obp"),("slg","slg"),("ops","ops"),("r","runs"),
                           ("hr","homeRuns"),("so","strikeOuts"),("bb","baseOnBalls")]:
                eq(f"t{tid} hit {k}", s[api], e[k])
        else:
            eq(f"t{tid} pit era", s["era"], e["era"]); eq(f"t{tid} pit whip", s["whip"], e["whip"])
            eq(f"t{tid} pit avg", s["avg"], e["pavg"]); eq(f"t{tid} pit hr", s["homeRuns"], e["phr"])

# ---------- team pitching splits (sp/rp/h/a) ----------
TPS = {
    137: dict(h=("564.0","4.02"), a=("564.0","4.69"), sp=("679.2","4.46"), rp=("448.1","4.22","1.41",".248")),
    111: dict(h=("584.0","3.62"), a=("554.1","3.43"), sp=("657.0","3.96"), rp=("481.1","2.94","1.13",".221")),
    113: dict(h=("620.0","4.21"), a=("527.0","4.87"), sp=("666.2","4.50"), rp=("480.1","4.55","1.44",".236")),
    109: dict(h=("583.0","3.91"), a=("562.0","4.39"), sp=("705.1","4.19"), rp=("439.2","4.13","1.24",".242")),
    114: dict(h=("593.0","3.66"), a=("549.2","3.88"), sp=("710.0","3.71"), rp=("432.2","3.85","1.33",".236")),
    115: dict(h=("571.0","5.93"), a=("554.2","5.14"), sp=("603.1","6.15"), rp=("522.1","4.84","1.48",".277")),
}
for tid, e in TPS.items():
    d = get(f"{BASE}/v1/teams/{tid}/stats?stats=statSplits&sitCodes=sp,rp,h,a&group=pitching&season=2026&sportId=1")
    got = {sp["split"]["code"]: sp["stat"] for st in d["stats"] for sp in st["splits"]}
    for code in ("h", "a", "sp"):
        eq(f"t{tid} pit {code} IP", got[code]["inningsPitched"], e[code][0])
        eq(f"t{tid} pit {code} ERA", got[code]["era"], e[code][1])
    eq(f"t{tid} rp IP", got["rp"]["inningsPitched"], e["rp"][0])
    eq(f"t{tid} rp ERA", got["rp"]["era"], e["rp"][1])
    eq(f"t{tid} rp WHIP", got["rp"]["whip"], e["rp"][2])
    eq(f"t{tid} rp AVG", got["rp"]["avg"], e["rp"][3])
eq("COL sp HR", get(f"{BASE}/v1/teams/115/stats?stats=statSplits&sitCodes=sp&group=pitching&season=2026&sportId=1")
   ["stats"][0]["splits"][0]["stat"]["homeRuns"], 114)
eq("CLE sp HR", get(f"{BASE}/v1/teams/114/stats?stats=statSplits&sitCodes=sp&group=pitching&season=2026&sportId=1")
   ["stats"][0]["splits"][0]["stat"]["homeRuns"], 99)
eq("COL sp WHIP", get(f"{BASE}/v1/teams/115/stats?stats=statSplits&sitCodes=sp&group=pitching&season=2026&sportId=1")
   ["stats"][0]["splits"][0]["stat"]["whip"], "1.56")
eq("COL sp AVG", get(f"{BASE}/v1/teams/115/stats?stats=statSplits&sitCodes=sp&group=pitching&season=2026&sportId=1")
   ["stats"][0]["splits"][0]["stat"]["avg"], ".299")
eq("COL home pit HR", get(f"{BASE}/v1/teams/115/stats?stats=statSplits&sitCodes=h&group=pitching&season=2026&sportId=1")
   ["stats"][0]["splits"][0]["stat"]["homeRuns"], 101)
eq("CLE home pit HR", get(f"{BASE}/v1/teams/114/stats?stats=statSplits&sitCodes=h&group=pitching&season=2026&sportId=1")
   ["stats"][0]["splits"][0]["stat"]["homeRuns"], 75)
eq("COL home pit WHIP", get(f"{BASE}/v1/teams/115/stats?stats=statSplits&sitCodes=h&group=pitching&season=2026&sportId=1")
   ["stats"][0]["splits"][0]["stat"]["whip"], "1.52")
eq("COL home pit AVG", get(f"{BASE}/v1/teams/115/stats?stats=statSplits&sitCodes=h&group=pitching&season=2026&sportId=1")
   ["stats"][0]["splits"][0]["stat"]["avg"], ".291")

# ---------- team hitting splits (h/a) ----------
TH = {
    137: dict(h=(62,".243",".308",".391",".699",250,60), a=(66,".251",".303",".417",".720",267,81)),
    111: dict(h=(64,".256",".325",".412",".737",290,62), a=(64,".245",".322",".401",".723",291,70)),
    113: dict(h=(68,".218",".309",".391",".700",272,91), a=(61,".232",".300",".386",".686",251,74)),
    109: dict(h=(64,".253",".328",".420",".748",306,66), a=(65,".236",".308",".379",".687",282,61)),
    114: dict(h=(65,".248",".328",".376",".704",266,55), a=(64,".221",".299",".364",".663",250,67)),
    115: dict(h=(63,".269",".334",".441",".775",322,69), a=(65,".238",".312",".394",".706",290,73)),
}
for tid, e in TH.items():
    d = get(f"{BASE}/v1/teams/{tid}/stats?stats=statSplits&sitCodes=h,a&group=hitting&season=2026&sportId=1")
    got = {sp["split"]["code"]: sp["stat"] for st in d["stats"] for sp in st["splits"]}
    for code in ("h", "a"):
        g, avg, obp, slg, ops, r, hr = e[code]
        eq(f"t{tid} hit {code} G", got[code]["gamesPlayed"], g)
        eq(f"t{tid} hit {code} AVG", got[code]["avg"], avg)
        eq(f"t{tid} hit {code} OBP", got[code]["obp"], obp)
        eq(f"t{tid} hit {code} SLG", got[code]["slg"], slg)
        eq(f"t{tid} hit {code} OPS", got[code]["ops"], ops)
        eq(f"t{tid} hit {code} R", got[code]["runs"], r)
        eq(f"t{tid} hit {code} HR", got[code]["homeRuns"], hr)

# ---------- team platoon splits (vl/vr) ----------
TV = {
    137: dict(vl=(1237,".237",".657",27), vr=(3109,".251",".731",114)),
    111: dict(vl=(1095,".257",".762",36), vr=(3193,".249",".719",96)),
    113: dict(vl=(974,".238",".735",40), vr=(3300,".221",".682",125)),
    109: dict(vl=(1193,".279",".796",36), vr=(3139,".231",".687",91)),
    114: dict(vl=(1283,".229",".669",30), vr=(3006,".237",".690",92)),
    115: dict(vl=(1331,".251",".701",31), vr=(3012,".254",".757",111)),
}
for tid, e in TV.items():
    d = get(f"{BASE}/v1/teams/{tid}/stats?stats=statSplits&sitCodes=vl,vr&group=hitting&season=2026&sportId=1")
    got = {sp["split"]["code"]: sp["stat"] for st in d["stats"] for sp in st["splits"]}
    for code in ("vl", "vr"):
        ab, avg, ops, hr = e[code]
        eq(f"t{tid} {code} AB", got[code]["atBats"], ab)
        eq(f"t{tid} {code} AVG", got[code]["avg"], avg)
        eq(f"t{tid} {code} OPS", got[code]["ops"], ops)
        eq(f"t{tid} {code} HR", got[code]["homeRuns"], hr)

# ---------- hitters ----------
HIT = {
    575929: ("Willson Contreras", 117, ".285", ".396", ".541", ".937", 26, 78, 111),
    677800: ("Wilyer Abreu", 125, ".261", ".341", ".474", ".815", 22, 68, 111),
    678882: ("Ceddanne Rafaela", 123, ".285", ".322", ".462", ".784", 16, 64, 111),
    680776: ("Jarren Duran", 120, ".209", ".267", ".365", ".632", 17, 62, 111),
    646240: ("Rafael Devers", 128, ".245", ".321", ".475", ".796", 26, 70, 137),
    808982: ("Jung Hoo Lee", 117, ".291", ".328", ".430", ".758", 9, 46, 137),
    642715: ("Willy Adames", 119, ".227", ".286", ".417", ".703", 20, 50, 137),
    701398: ("Sal Stewart", 129, ".259", ".334", ".473", ".807", 27, 96, 113),
    682829: ("Elly De La Cruz", 110, ".257", ".340", ".463", ".803", 20, 57, 113),
    668709: ("JJ Bleday", 101, ".217", ".330", ".428", ".758", 20, 48, 113),
    553993: ("Eugenio Suárez", 98, ".207", ".291", ".411", ".702", 18, 51, 113),
    672515: ("Gabriel Moreno", 100, ".308", ".385", ".469", ".854", 10, 63, 109),
    682998: ("Corbin Carroll", 125, ".248", ".348", ".486", ".834", 18, 57, 109),
    571448: ("Nolan Arenado", 120, ".243", ".321", ".440", ".761", 20, 64, 109),
    800050: ("Chase DeLauter", 108, ".286", ".359", ".441", ".800", 13, 57, 114),
    608070: ("José Ramírez", 96, ".235", ".336", ".377", ".713", 10, 39, 114),
    680757: ("Steven Kwan", 119, ".265", ".374", ".326", ".700", 2, 25, 114),
    677587: ("Brayan Rocchio", 124, ".251", ".314", ".371", ".685", 10, 52, 114),
    683953: ("Travis Bazzana", 95, ".241", ".333", ".375", ".708", 9, 39, 114),
    664983: ("Jake McCarthy", 113, ".292", ".333", ".485", ".818", 13, 68, 115),
    681198: ("TJ Rumfield", 124, ".291", ".373", ".445", ".818", 13, 60, 115),
    666160: ("Mickey Moniak", 89, ".264", ".307", ".534", ".841", 20, 59, 115),
    691720: ("Kyle Karros", 113, ".265", ".362", ".422", ".784", 10, 44, 115),
    696100: ("Hunter Goodman", 111, ".251", ".320", ".541", ".861", 34, 69, None),  # 10-day IL
}
ROSTERS = {}
for tid in (137, 111, 113, 109, 114, 115):
    ROSTERS[tid] = {p["person"]["id"]: p["status"]["code"]
                    for p in get(f"{BASE}/v1/teams/{tid}/roster?rosterType=active&season=2026")["roster"]}
for pid, (name, g, avg, obp, slg, ops, hr, rbi, tid) in HIT.items():
    d = get(f"{BASE}/v1/people/{pid}?hydrate=stats(group=[hitting],type=[season],season=2026)")["people"][0]
    eq(f"{pid} name", d["fullName"], name)
    s = d["stats"][0]["splits"][0]["stat"]
    eq(f"{pid} G", s["gamesPlayed"], g); eq(f"{pid} AVG", s["avg"], avg)
    eq(f"{pid} OBP", s["obp"], obp); eq(f"{pid} SLG", s["slg"], slg)
    eq(f"{pid} OPS", s["ops"], ops); eq(f"{pid} HR", s["homeRuns"], hr)
    eq(f"{pid} RBI", s["rbi"], rbi)
    if tid:  # must be on active roster to be cited as a lineup factor
        eq(f"{pid} on active roster {tid}", pid in ROSTERS[tid], True)
eq("José Ramírez SB", get(f"{BASE}/v1/people/608070?hydrate=stats(group=[hitting],type=[season],season=2026)")
   ["people"][0]["stats"][0]["splits"][0]["stat"]["stolenBases"], 29)
eq("Elly De La Cruz SB", get(f"{BASE}/v1/people/682829?hydrate=stats(group=[hitting],type=[season],season=2026)")
   ["people"][0]["stats"][0]["splits"][0]["stat"]["stolenBases"], 22)
eq("Ketel Marte OPS", get(f"{BASE}/v1/people/606466?hydrate=stats(group=[hitting],type=[season],season=2026)")
   ["people"][0]["stats"][0]["splits"][0]["stat"]["ops"], ".760")
# players cited as unavailable must NOT be on the active roster
eq("Hunter Goodman NOT active (COL)", 696100 in ROSTERS[115], False)
eq("Ketel Marte NOT active (AZ)", 606466 in ROSTERS[109], False)
eq("Luis Arraez NOT active (SF)", 650333 in ROSTERS[137], False)

# ---------- IL / roster status ----------
IL = {
    111: {"Garrett Crochet": "Injured 60-Day", "Trevor Story": "Injured 60-Day",
          "Triston Casas": "Injured 60-Day", "Roman Anthony": "Injured 60-Day",
          "Tanner Houck": "Injured 60-Day", "Kutter Crawford": "Injured 60-Day",
          "Masataka Yoshida": "Injured 10-Day"},
    137: {"Matt Chapman": "Injured 60-Day", "Harrison Bader": "Injured 60-Day",
          "Hayden Birdsong": "Injured 60-Day", "Randy Rodríguez": "Injured 60-Day",
          "Casey Schmitt": "Injured 10-Day"},
    109: {"Ketel Marte": "Injured 10-Day", "Lourdes Gurriel Jr.": "Injured 10-Day",
          "Tommy Troy": "Injured 10-Day", "Corbin Burnes": "Injured 60-Day",
          "Zac Gallen": "Injured 60-Day", "Ryne Nelson": "Injured 60-Day",
          "A.J. Puk": "Injured 60-Day", "Ryan Thompson": "Injured 15-Day"},
    113: {"Hunter Greene": "Injured 60-Day", "Graham Ashcraft": "Injured 60-Day",
          "Brandon Williamson": "Injured 60-Day", "Carson Spiers": "Injured 60-Day",
          "Luke Holman": "Injured 60-Day", "Spencer Steer": "Injured 10-Day"},
    115: {"Hunter Goodman": "Injured 10-Day", "Tyler Freeman": "Injured 10-Day",
          "Kris Bryant": "Injured 60-Day", "Chase Dollander": "Injured 60-Day",
          "Jose Quintana": "Injured 60-Day", "Ethan Holliday": "Injured 60-Day",
          "Sean Sullivan": "Injured 15-Day"},
    114: {"Rhys Hoskins": "Injured 10-Day", "Slade Cecconi": "Injured 15-Day",
          "Emmanuel Clase": "Restricted List", "Luis Ortiz": "Restricted List",
          "Kyle Manzardo": "Reassigned to Minors"},
}
for tid, want in IL.items():
    got = {p["person"]["fullName"]: p["status"]["description"]
           for p in get(f"{BASE}/v1/teams/{tid}/roster?rosterType=fullRoster&season=2026")["roster"]}
    for n, st in want.items():
        eq(f"IL t{tid} {n}", got.get(n), st)

# ---------- head to head / recent ----------
def sched(url):
    return [g for d in get(url).get("dates", []) for g in d["games"]]

h2h = {g["gamePk"]: g for g in sched(f"{BASE}/v1/schedule?sportId=1&season=2026&teamId=137&opponentId=111&gameType=R")}
eq("SF-BOS 8/21 away", h2h[824721]["teams"]["away"]["score"], 4)
eq("SF-BOS 8/21 home", h2h[824721]["teams"]["home"]["score"], 6)
eq("SF-BOS series len", len(h2h), 3)

h2h2 = {g["gamePk"]: g for g in sched(f"{BASE}/v1/schedule?sportId=1&season=2026&teamId=113&opponentId=109&gameType=R")}
for pk, (a, h) in {824507: (5, 2), 824508: (1, 2), 824506: (5, 3), 825045: (0, 9)}.items():
    eq(f"CIN-AZ {pk} away", h2h2[pk]["teams"]["away"]["score"], a)
    eq(f"CIN-AZ {pk} home", h2h2[pk]["teams"]["home"]["score"], h)
finals = [g for g in h2h2.values() if g["status"]["detailedState"] == "Final"]
az_w = sum(1 for g in finals if (g["teams"]["home"]["team"]["id"] == 109) == (g["teams"]["home"]["score"] > g["teams"]["away"]["score"]))
eq("AZ h2h wins (3승 1패)", (az_w, len(finals) - az_w), (3, 1))

h2h3 = {g["gamePk"]: g for g in sched(f"{BASE}/v1/schedule?sportId=1&season=2026&teamId=114&opponentId=115&gameType=R")}
eq("CLE-COL 8/21 away", h2h3[824317]["teams"]["away"]["score"], 9)
eq("CLE-COL 8/21 home", h2h3[824317]["teams"]["home"]["score"], 1)

col = {g["officialDate"]: g for g in sched(f"{BASE}/v1/schedule?sportId=1&teamId=115&startDate=2026-08-17&endDate=2026-08-21&gameType=R")}
for date, (a, h) in {"2026-08-17": (11, 5), "2026-08-18": (7, 6), "2026-08-19": (6, 4), "2026-08-21": (9, 1)}.items():
    eq(f"COL streak {date} away", col[date]["teams"]["away"]["score"], a)
    eq(f"COL streak {date} home", col[date]["teams"]["home"]["score"], h)
    eq(f"COL streak {date} loss", col[date]["teams"]["home"]["score"] < col[date]["teams"]["away"]["score"], True)

print(f"\nchecks run: {checks}")
if fails:
    print(f"MISMATCHES: {len(fails)}")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL VERIFIED against statsapi.mlb.com")

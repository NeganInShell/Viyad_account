#!/usr/bin/env python3
"""Render polished, branded teacher/student credential pages per class."""
import html
import json
import os

OUT = "/home/negan/Viyad_account"
PRIVATE = "/home/negan/Viyad_account_private"
SCHOOL = "مدرسه فجر دانش"
BRAND = "VIYAD"
SITE = "viyad.ir"

# ── تاریخ شمسی (بدون وابستگی) ──────────────────────────────────────────────
def g2j(gy, gm, gd):
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    if gy > 1600:
        jy, gy = 979, gy - 1600
    else:
        jy, gy = 0, gy - 621
    gy2 = gy + 1 if gm > 2 else gy
    days = (365 * gy) + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 - 80 + gd + g_d_m[gm - 1]
    jy += 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm, jd = 1 + days // 31, 1 + days % 31
    else:
        jm, jd = 7 + (days - 186) // 30, 1 + (days - 186) % 30
    return jy, jm, jd


JY, JM, JD = g2j(2026, 12, 13)
FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
JALALI = f"{JY}/{JM:02d}/{JD:02d}".translate(FA_DIGITS)

# ── امضای رسمی و مهر ───────────────────────────────────────────────────────
LOGO_MARK = """
<svg class="mark" viewBox="0 0 420 300" aria-hidden="true">
  <defs>
    <linearGradient id="bkL" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8B3DFF"/><stop offset="1" stop-color="#2357FF"/></linearGradient>
    <linearGradient id="bkR" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#12E6A2"/><stop offset="1" stop-color="#00A9C7"/></linearGradient>
    <linearGradient id="capG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#A65BFF"/><stop offset="1" stop-color="#12E6A2"/></linearGradient>
  </defs>
  <g transform="translate(20 30)">
    <path d="M22 116 Q22 94 45 102 L143 137 Q177 150 194 182 L194 252 Q168 224 137 215 L43 184 Q22 177 22 155Z" fill="url(#bkL)"/>
    <path d="M366 116 Q366 94 343 102 L245 137 Q211 150 194 182 L194 252 Q220 224 251 215 L345 184 Q366 177 366 155Z" fill="url(#bkR)"/>
    <path d="M61 75 Q105 83 145 112 L194 164 L243 112 Q283 83 327 75 L327 105 Q278 113 239 151 L194 197 L149 151 Q110 113 61 105Z" fill="#040713" opacity=".95"/>
    <circle cx="194" cy="85" r="25" fill="#12E6A2"/>
    <path d="M194 24 L272 53 L194 82 L116 53Z" fill="url(#capG)"/>
    <path d="M266 54 V91" stroke="#12E6A2" stroke-width="6" stroke-linecap="round"/>
    <circle cx="266" cy="96" r="6" fill="#12E6A2"/>
  </g>
</svg>
"""

SIGNATURE = """
<svg class="signature" viewBox="0 0 340 96" aria-hidden="true">
  <path d="M14 66 C 38 16, 56 92, 82 48 S 120 12, 148 56 S 198 22, 232 52 C 252 66, 286 60, 322 28"
        fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>
  <path d="M24 74 C 70 82, 96 70, 128 74" fill="none" stroke="currentColor" stroke-width="1.4" opacity=".55"/>
  <circle cx="326" cy="26" r="3.2" fill="currentColor"/>
</svg>
"""


def seal(label, serial):
    return f"""
<svg class="seal" viewBox="0 0 180 180" role="img" aria-label="مهر رسمی ویاد">
  <defs>
    <path id="ringPath" d="M90,90 m-64,0 a64,64 0 1,1 128,0 a64,64 0 1,1 -128,0"/>
  </defs>
  <circle cx="90" cy="90" r="86" class="seal-outer"/>
  <circle cx="90" cy="90" r="76" class="seal-mid"/>
  <circle cx="90" cy="90" r="52" class="seal-inner"/>
  <text class="seal-ring" dy="4">
    <textPath href="#ringPath" startOffset="2%">VIYAD • OFFICIAL • {BRAND} • {SITE} •</textPath>
  </text>
  <text x="90" y="78" class="seal-top">رسمی</text>
  <text x="90" y="106" class="seal-mid-t">ویاد</text>
  <text x="90" y="130" class="seal-small">{serial.replace('VYD-', '')}</text>
</svg>
"""


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#05070f; --panel:rgba(13,19,33,.72); --panel-2:rgba(255,255,255,.035);
  --line:rgba(255,255,255,.09); --line-2:rgba(255,255,255,.16);
  --ink:#e9efff; --muted:#8b9ab8; --dim:#5f6f8e;
  --g:#12e6a2; --g-soft:rgba(18,230,162,.14); --p:#8b3dff; --p-soft:rgba(139,61,255,.15);
  --b:#2357ff; --amber:#ffc857; --amber-soft:rgba(255,200,87,.13);
  --mono:'SFMono-Regular',ui-monospace,'Cascadia Mono','Courier New',monospace;
  --sans:'Vazirmatn','Segoe UI',Tahoma,system-ui,sans-serif;
  --radius:16px; --shadow:0 24px 60px -24px rgba(0,0,0,.85);
}
html{-webkit-text-size-adjust:100%}
body{
  min-height:100vh; color:var(--ink); line-height:1.85; font-family:var(--sans);
  padding:0 0 48px; background:
    radial-gradient(1200px 620px at 88% -12%, rgba(139,61,255,.20), transparent 62%),
    radial-gradient(1000px 560px at -8% 6%, rgba(18,230,162,.14), transparent 58%),
    radial-gradient(900px 500px at 50% 120%, rgba(35,87,255,.14), transparent 60%),
    var(--bg);
  background-attachment:fixed;
}
body::before{
  content:""; position:fixed; inset:0; z-index:0; pointer-events:none; opacity:.5;
  background-image:
    linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px);
  background-size:56px 56px;
  mask-image:radial-gradient(120% 90% at 50% 0%, #000 35%, transparent 88%);
}
.wrap{position:relative; z-index:1; max-width:940px; margin:0 auto; padding:22px 15px}

/* ── برند ─────────────────────────────────────────────── */
.topbar{display:flex; align-items:center; justify-content:space-between; gap:14px; flex-wrap:wrap; margin-bottom:18px}
.brand{display:flex; align-items:center; gap:11px; text-decoration:none; color:inherit}
.mark{width:46px; height:34px; filter:drop-shadow(0 6px 16px rgba(139,61,255,.35))}
.wordmark{display:flex; flex-direction:column; line-height:1.1}
.wordmark b{
  font-size:20px; letter-spacing:.14em; font-weight:800; font-family:var(--mono);
  background:linear-gradient(100deg,#fff 10%,#12e6a2 55%,#8b3dff 100%);
  -webkit-background-clip:text; background-clip:text; color:transparent;
}
.wordmark span{font-size:10.5px; color:var(--dim); letter-spacing:.24em; font-family:var(--mono)}
.doc-chip{
  display:inline-flex; align-items:center; gap:7px; font-family:var(--mono); font-size:10.5px;
  color:var(--muted); border:1px solid var(--line); border-radius:999px; padding:6px 12px;
  background:rgba(255,255,255,.02); letter-spacing:.08em;
}
.doc-chip i{width:6px; height:6px; border-radius:50%; background:var(--g); box-shadow:0 0 10px var(--g); display:inline-block}

/* ── هدر سند ─────────────────────────────────────────── */
.hd{
  position:relative; overflow:hidden; border:1px solid var(--line-2); border-radius:var(--radius);
  padding:24px 24px 22px; margin-bottom:16px; box-shadow:var(--shadow);
  background:
    linear-gradient(135deg, rgba(139,61,255,.20), rgba(35,87,255,.10) 42%, rgba(18,230,162,.14)),
    rgba(9,13,24,.82);
}
.hd::after{
  content:""; position:absolute; inset:0; pointer-events:none;
  background:linear-gradient(120deg, transparent 30%, rgba(255,255,255,.07) 45%, transparent 60%);
  transform:translateX(-30%);
}
.hd.st{background:linear-gradient(135deg, rgba(18,230,162,.22), rgba(35,87,255,.10) 46%, rgba(139,61,255,.14)), rgba(9,13,24,.82)}
.hd .kicker{font-family:var(--mono); font-size:10.5px; letter-spacing:.22em; color:var(--g); margin-bottom:8px}
.hd.st .kicker{color:var(--g)}
.hd h1{font-size:23px; font-weight:800; line-height:1.5; letter-spacing:-.2px}
.hd h1 em{font-style:normal; color:var(--g)}
.hd .mt{display:flex; gap:8px; flex-wrap:wrap; margin-top:14px}
.chip{
  display:inline-flex; align-items:center; gap:6px; font-size:12px; color:#dfe7ff;
  border:1px solid rgba(255,255,255,.14); background:rgba(255,255,255,.055);
  border-radius:999px; padding:5px 12px; backdrop-filter:blur(6px);
}
.chip b{font-weight:700; color:#fff}
.chip .dot{width:6px; height:6px; border-radius:50%; background:var(--g); box-shadow:0 0 8px var(--g)}

/* ── پنل ─────────────────────────────────────────────── */
.panel{
  position:relative; border:1px solid var(--line); border-radius:var(--radius);
  background:linear-gradient(180deg, var(--panel-2), rgba(255,255,255,.012)), var(--panel);
  backdrop-filter:blur(10px); box-shadow:var(--shadow); padding:18px; margin-bottom:16px;
}
.panel::before,.panel::after{
  content:""; position:absolute; width:14px; height:14px; border:1px solid rgba(18,230,162,.55); pointer-events:none;
}
.panel::before{top:-1px; right:-1px; border-left:0; border-bottom:0; border-radius:0 4px 0 0}
.panel::after{bottom:-1px; left:-1px; border-right:0; border-top:0; border-radius:0 0 0 4px}
.panel-h{display:flex; align-items:center; justify-content:space-between; gap:10px; margin-bottom:14px}
.panel-h h2{font-size:14px; font-weight:700; letter-spacing:.01em}
.panel-h .tag{
  font-family:var(--mono); font-size:10px; letter-spacing:.16em; color:var(--dim);
  border:1px solid var(--line); border-radius:6px; padding:3px 8px;
}

/* ── حساب ────────────────────────────────────────────── */
.cred{display:flex; align-items:center; justify-content:space-between; gap:14px; flex-wrap:wrap}
.cred .who b{display:block; font-size:16px; font-weight:800}
.cred .who small{color:var(--muted); font-size:12px}
.cells{display:flex; gap:8px; flex-wrap:wrap; align-items:center}
.cell{
  display:inline-flex; align-items:stretch; border:1px solid var(--line-2); border-radius:10px; overflow:hidden;
  background:rgba(255,255,255,.03); transition:border-color .18s, transform .18s;
}
.cell:hover{border-color:rgba(18,230,162,.55)}
.cell .k{font-size:10px; color:var(--dim); font-family:var(--mono); padding:9px 9px; border-left:1px solid var(--line);
  display:flex; align-items:center; letter-spacing:.06em}
.cell .v{
  font-family:var(--mono); font-weight:700; font-size:14px; direction:ltr; letter-spacing:.03em;
  padding:9px 12px; cursor:pointer; user-select:all; color:#dff8ef;
}
.cell.pw .v{color:var(--amber)}
.cell.pw{border-color:rgba(255,200,87,.32); background:rgba(255,200,87,.06)}
.cell:active{transform:scale(.985)}
.btn{
  font:inherit; font-size:12.5px; font-weight:700; border-radius:10px; padding:9px 14px; cursor:pointer;
  border:1px solid rgba(18,230,162,.45); color:#04120d;
  background:linear-gradient(135deg,#12e6a2,#0cc9b4); box-shadow:0 8px 22px -10px rgba(18,230,162,.9);
}
.btn.ghost{background:rgba(255,255,255,.04); color:var(--ink); border-color:var(--line-2); box-shadow:none}
.btn:active{transform:translateY(1px)}

/* ── راهنما ───────────────────────────────────────────── */
.tip{
  position:relative; border:1px solid var(--line); border-radius:12px; padding:13px 16px 13px 16px;
  font-size:12.8px; color:var(--muted); margin-bottom:16px; background:rgba(255,255,255,.025);
}
.tip::before{content:""; position:absolute; right:0; top:12px; bottom:12px; width:3px; border-radius:3px;
  background:linear-gradient(180deg,var(--g),var(--b))}
.tip b{color:var(--ink)}
.tip.warn{border-color:rgba(255,200,87,.3); background:rgba(255,200,87,.06)}
.tip.warn::before{background:linear-gradient(180deg,var(--amber),#ff8a3d)}

/* ── ابزار ───────────────────────────────────────────── */
.tools{display:flex; gap:9px; flex-wrap:wrap; margin-bottom:16px}
.search{flex:1; min-width:190px; position:relative}
.search .ic{position:absolute; right:14px; top:50%; transform:translateY(-50%); color:var(--dim); font-size:13px}
.search input{
  width:100%; padding:12px 38px 12px 14px; border-radius:12px; border:1px solid var(--line);
  background:rgba(255,255,255,.035); color:var(--ink); font:inherit; font-size:13.5px; outline:none;
}
.search input::placeholder{color:var(--dim)}
.search input:focus{border-color:rgba(18,230,162,.5); box-shadow:0 0 0 3px rgba(18,230,162,.1)}

/* ── جدول ─────────────────────────────────────────────── */
table{width:100%; border-collapse:separate; border-spacing:0; border:1px solid var(--line);
  border-radius:14px; overflow:hidden; background:rgba(10,15,26,.6)}
thead th{
  background:rgba(255,255,255,.04); color:var(--dim); font-family:var(--mono); font-size:10.5px;
  letter-spacing:.12em; font-weight:600; padding:12px 14px; text-align:right; white-space:nowrap;
}
tbody td{padding:12px 14px; border-top:1px solid var(--line); font-size:13.5px; vertical-align:middle}
tbody tr:hover{background:rgba(18,230,162,.045)}
td.idx{font-family:var(--mono); color:var(--dim); text-align:center; width:44px}
td.nm{font-weight:700; color:#f2f6ff}
tr.searchable{transition:background .15s}

/* ── مهر و امضا ──────────────────────────────────────── */
.stamp{display:flex; align-items:center; justify-content:space-between; gap:22px; flex-wrap:wrap;
  border:1px dashed rgba(18,230,162,.3); border-radius:14px; padding:16px 18px;
  background:linear-gradient(135deg, rgba(18,230,162,.06), rgba(139,61,255,.06))}
.stamp .sign{display:flex; flex-direction:column; gap:4px; min-width:220px}
.stamp .sign .lbl{font-family:var(--mono); font-size:10px; letter-spacing:.2em; color:var(--dim)}
.stamp .sign .name{display:flex; align-items:baseline; gap:8px}
.stamp .sign .name b{font-family:var(--mono); font-size:17px; letter-spacing:.16em; color:#fff}
.stamp .sign .name span{font-size:11.5px; color:var(--muted)}
.signature{width:210px; height:58px; color:var(--g); opacity:.9; filter:drop-shadow(0 0 12px rgba(18,230,162,.35))}
.seal{width:132px; height:132px; flex:0 0 auto; filter:drop-shadow(0 10px 24px rgba(139,61,255,.28))}
.seal-outer{fill:none; stroke:rgba(139,61,255,.65); stroke-width:1.4; stroke-dasharray:4 5}
.seal-mid{fill:rgba(139,61,255,.10); stroke:rgba(18,230,162,.7); stroke-width:1.2}
.seal-inner{fill:rgba(5,8,16,.55); stroke:rgba(255,255,255,.18); stroke-width:.8}
.seal-ring{font-family:var(--mono); font-size:8.4px; fill:rgba(233,239,255,.55); letter-spacing:2.2px}
.seal-top{font-size:10px; fill:var(--g); text-anchor:middle; font-family:var(--mono); letter-spacing:2px}
.seal-mid-t{font-size:17px; fill:#fff; text-anchor:middle; font-weight:700; font-family:var(--sans)}
.seal-small{font-size:8px; fill:var(--dim); text-anchor:middle; font-family:var(--mono); letter-spacing:1.6px}

/* ── پاورقی ──────────────────────────────────────────── */
footer{
  margin-top:22px; padding-top:16px; border-top:1px solid var(--line);
  display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap;
  color:var(--dim); font-size:11px; font-family:var(--mono); letter-spacing:.04em;
}
footer a{color:var(--g); text-decoration:none}
footer .lbl{color:var(--muted); font-family:var(--sans); letter-spacing:0}

/* ── توست ─────────────────────────────────────────────── */
.toast{
  position:fixed; bottom:calc(18px + env(safe-area-inset-bottom)); left:50%;
  transform:translateX(-50%) translateY(120px); background:#0b1220; color:#fff;
  border:1px solid rgba(18,230,162,.45); padding:11px 20px; border-radius:11px; font-size:13px;
  transition:transform .28s cubic-bezier(.2,.9,.3,1.2); z-index:99; max-width:88vw; text-align:center;
  box-shadow:0 18px 40px -16px rgba(0,0,0,.9);
}
.toast.show{transform:translateX(-50%) translateY(0)}

/* ── موبایل ──────────────────────────────────────────── */
@media(max-width:680px){
  .wrap{padding:16px 12px;max-width:100%}
  .stats{grid-template-columns:repeat(3,minmax(0,1fr));max-width:100%}
  .stat{min-width:0;padding:9px 8px}
  .stat b{font-size:16px}
  .cards{grid-template-columns:minmax(0,1fr)}
  .ccard{min-width:0}
  .hd .mt{gap:6px}
  .chip{max-width:100%;overflow-wrap:anywhere}
  .cell .v{overflow-wrap:anywhere;word-break:break-all}
  .topbar{gap:10px}
  .doc-chip{max-width:100%;flex-wrap:wrap}
  .stamp{gap:12px}
  .stamp .sign{min-width:0;flex:1 1 160px}
  .seal{flex:0 0 auto}
  .panel{padding:14px}
  .tip,.warnbox{overflow-wrap:anywhere}
  body{overflow-x:hidden}
  .search input{font-size:16px} /* prevent iOS zoom */
  .search{flex:1 1 100%}
  .tools .btn{flex:1 1 100%}
  .hd{padding:19px 17px}
  .hd h1{font-size:19px}
  table,thead,tbody,tr,td{display:block}
  thead{display:none}
  tbody tr{background:rgba(10,15,26,.55); border-top:1px solid var(--line); padding:12px 14px}
  tbody tr:first-child{border-top:0}
  tbody td{border:0; padding:4px 0; display:flex; align-items:center; gap:9px; flex-wrap:wrap}
  tbody td::before{content:attr(data-l); flex:0 0 66px; color:var(--dim); font-size:10.5px; font-family:var(--mono)}
  td.idx{width:auto; text-align:right}
  td.idx::before{display:none}
  td.nm{font-size:14.5px; padding:3px 0 8px; border-bottom:1px dashed rgba(255,255,255,.1); margin-bottom:5px}
  td.nm::before{display:none}
  .stamp{padding:15px}
  .signature{width:170px}
  .seal{width:112px; height:112px}

  .cred{flex-direction:column; align-items:stretch}
  .cells{justify-content:flex-start; width:100%}
  .cells .cell{flex:1 1 130px}
  .cells .btn{flex:1 1 100%; text-align:center}
}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}


/* ── پولیش نهایی ── */
::selection{background:rgba(18,230,162,.35);color:#fff}
html{scrollbar-color:rgba(18,230,162,.5) transparent}
:focus-visible{outline:2px solid var(--g);outline-offset:3px;border-radius:8px}
@media(hover:hover){.lnk:active,.btn:active{transform:translateY(1px)}}
.ccard::after{content:"";position:absolute;inset:auto -30% -55% auto;width:180px;height:180px;border-radius:50%;
  background:radial-gradient(circle,rgba(139,61,255,.16),transparent 68%);pointer-events:none}
.warnbox{border:1px solid rgba(255,200,87,.45);background:linear-gradient(135deg,rgba(255,200,87,.13),rgba(255,138,61,.06));
  border-radius:14px;padding:16px 18px;margin-bottom:16px;font-size:13.5px;color:#ffe9b8}
.warnbox b{color:#fff}
.warnbox .steps{margin-top:8px;color:var(--muted);font-size:12.8px}
.warnbox .steps li{margin-inline-start:18px}
.scard-link{font-size:11.5px;text-decoration:none;color:#c6ffe9;border:1px solid rgba(18,230,162,.35);
  background:rgba(18,230,162,.08);border-radius:8px;padding:6px 10px;white-space:nowrap}
.scard-link:hover{border-color:rgba(18,230,162,.7);background:rgba(18,230,162,.16)}
.only-me{max-width:520px;margin:0 auto}
.bigcred{display:flex;flex-direction:column;gap:10px}
.bigcred .cell .v{font-size:17px;padding:13px 16px;width:100%}
.bigcred .cell{width:100%}
.bigcred .btn{padding:13px;font-size:14px}
.backlinks{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px}
.backlinks a{font-size:12.5px;text-decoration:none;color:var(--muted);border:1px solid var(--line);
  border-radius:999px;padding:7px 14px;background:rgba(255,255,255,.03)}
.backlinks a:hover{color:#fff;border-color:rgba(18,230,162,.5)}
@media print{.warnbox,.backlinks,.scard-link{display:none!important}}

/* ── چاپ ─────────────────────────────────────────────── */
@media print{
  :root{--bg:#fff;--ink:#0b1220;--muted:#475569;--dim:#64748b;--line:#d7dee9;--line-2:#c3cddd}
  body{background:#fff!important;padding:0;color:#0b1220}
  body::before{display:none}
  .topbar,.tools,.btn,.toast{display:none!important}
  .panel,.hd,.stamp,table{box-shadow:none!important;background:#fff!important;color:#0b1220!important}
  .hd .kicker,.chip{color:#0b1220!important;border-color:#c3cddd!important}
  .hd h1,.hd h1 em,td.nm,.cred .who b{color:#0b1220!important}
  .cell{background:#fff!important;border-color:#c3cddd!important}
  .cell .v{color:#0b1220!important}
  .seal{filter:none}
  .seal-mid{fill:#fff;stroke:#334155}
  .seal-inner{fill:#fff;stroke:#94a3b8}
  .seal-mid-t{fill:#0b1220}
  .seal-ring,.seal-small{fill:#475569}
  .signature{color:#0b1220}
  tbody tr{background:#fff!important}
  a[href]:after{content:""}
}
"""

JS = """
(function(){
  var toast=document.getElementById('toast'),timer;
  function say(m){toast.textContent=m;toast.classList.add('show');clearTimeout(timer);timer=setTimeout(function(){toast.classList.remove('show')},1500)}
  function copy(text,label){
    var done=function(){say(label||'کپی شد')};
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(text).then(done,function(){fb(text);done()})}
    else{fb(text);done()}
  }
  function fb(text){var t=document.createElement('textarea');t.value=text;t.style.position='fixed';t.style.opacity='0';document.body.appendChild(t);t.select();try{document.execCommand('copy')}catch(e){}document.body.removeChild(t)}
  document.addEventListener('click',function(e){
    var el=e.target.closest('[data-copy]');if(!el)return;
    e.preventDefault();copy(el.getAttribute('data-copy'),el.getAttribute('data-label'));
    if(el.classList.contains('btn')){var o=el.textContent;el.textContent='✓ کپی شد';setTimeout(function(){el.textContent=o},1200)}
  });
  function norm(s){return (s||'').toLowerCase().replace(/[\u200c\u200d]/g,'').replace(/ي/g,'ی').replace(/ك/g,'ک').replace(/ؤ/g,'و').replace(/ة/g,'ه').replace(/\s+/g,' ').trim()}
  var q=document.getElementById('q');
  if(q){q.addEventListener('input',function(){
    var v=norm(q.value);
    document.querySelectorAll('tbody tr').forEach(function(tr){
      tr.style.display=!v||norm(tr.getAttribute('data-s')).indexOf(v)>-1?'':'none';
    });
    document.querySelectorAll('.ccard').forEach(function(card){
      card.style.display=!v||norm(card.getAttribute('data-s')).indexOf(v)>-1?'':'none';
    });
    var n=document.getElementById('rescount');
    if(n){var vis=document.querySelectorAll('.ccard:not([style*="display: none"]), tbody tr:not([style*="display: none"])').length;n.textContent=v?('یافته‌ها: '+vis):''}
  });}
})();
"""


def esc(v):
    return html.escape(str(v))


def shell(title, body, serial, cls=""):
    paper = f'''
  <div class="stamp panel">
    <div class="sign">
      <span class="lbl">DIGITAL SIGNATURE · امضای رسمی</span>
      {SIGNATURE}
      <div class="name"><b>VIYAD</b><span>سامانهٔ کلاس آنلاین · {SITE}</span></div>
    </div>
    {seal("", serial)}
  </div>'''
    return f"""<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<meta name="color-scheme" content="dark">
<title>{esc(title)}</title>
<style>{CSS}</style>
</head>
<body class="{cls}">
<div class="wrap">
  <div class="topbar">
    <a class="brand" href="index.html" aria-label="ویاد">
      {LOGO_MARK}
      <span class="wordmark"><b>VIYAD</b><span>CLASS CREDENTIALS</span></span>
    </a>
    <span class="doc-chip"><i></i> سند تأییدشده · {esc(serial)}</span>
  </div>
{body}
{paper}
  <footer>
    <span class="lbl">{esc(SCHOOL)} · سند محرمانه — فقط برای افراد همین کلاس</span>
    <span>{esc(serial)} · {esc(JALALI)} · <a href="index.html">فهرست کلاس‌ها</a></span>
  </footer>
</div>
<div class="toast" id="toast"></div>
<script>{JS}</script>
</body>
</html>
"""


def border_cells(username, password):
    return f"""
      <div class="cells">
        <span class="cell"><span class="k">USER</span>
          <span class="v" data-copy="{esc(username)}" data-label="نام کاربری کپی شد">{esc(username)}</span></span>
        <span class="cell pw"><span class="k">PASS</span>
          <span class="v" data-copy="{esc(password)}" data-label="رمز کپی شد">{esc(password)}</span></span>
        <button class="btn ghost" data-copy="{esc(username)}&#10;{esc(password)}" data-label="نام کاربری و رمز کپی شد">کپی هر دو</button>
      </div>"""


def teacher_page(c):
    serial = f"VYD-{JY}-{c['code']}-T"
    body = f"""
  <header class="hd">
    <div class="kicker">TEACHER ACCESS · دسترسی معلم</div>
    <h1>اعتبارنامهٔ کلاس <em>{esc(c['classTitle'])}</em></h1>
    <div class="mt">
      <span class="chip">👩‍🏫 {esc(c['teacherName'])}</span>
      <span class="chip"><span class="dot"></span> <b>{len(c['students'])}</b> دانش‌آموز</span>
      <span class="chip">🏫 {esc(SCHOOL)}</span>
    </div>
  </header>

  <div class="tip warn">🔒 این سند فقط برای معلم است. اعتبارنامهٔ دانش‌آموزان در فایل
    <b>{esc(c['studentsFile'])}</b> جدا شده است؛ همان را به کلاس بدهید و این فایل را نگه دارید.</div>

  <section class="panel">
    <div class="panel-h"><h2>حساب ورود معلم</h2><span class="tag">OWNER</span></div>
    <div class="cred">
      <div class="who"><b>{esc(c['teacherName'])}</b><small>معلم کلاس {esc(c['classTitle'])}</small></div>
      {border_cells(c['teacherUsername'], c['teacherPassword'])}
    </div>
  </section>

  <div class="warnbox" role="note">
    🔐 <b>مهم — برای امنیت بیشتر:</b> پس از اولین ورود، حتماً رمز عبور خود را تغییر دهید.
    <ol class="steps">
      <li>وارد سامانهٔ ویاد شوید.</li>
      <li>از قسمت <b>تنظیمات</b>، گزینهٔ تغییر رمز عبور را باز کنید.</li>
      <li>رمز اولیه را با یک رمز قوی و شخصی جایگزین کنید و آن را جای دیگری ننویسید.</li>
    </ol>
  </div>
"""
    return shell(f"ورود معلم — {c['classTitle']} — {c['teacherName']}", body, serial, "page-teacher")


def students_page(c):
    serial = f"VYD-{JY}-{c['code']}-S"
    rows, lines = [], []
    for i, s in enumerate(c["students"], 1):
        search = f"{s['name']} {s['username']}".lower()
        lines.append(f"{s['name']} — {s['username']} / {s['password']}")
        rows.append(f"""
      <tr class="searchable" data-s="{esc(search)}">
        <td class="idx" data-l="#">{i:02d}</td>
        <td class="nm" data-l="دانش‌آموز">{esc(s['name'])}</td>
        <td data-l="نام کاربری">
          <span class="cell"><span class="k">USER</span>
            <span class="v" data-copy="{esc(s['username'])}" data-label="نام کاربری کپی شد">{esc(s['username'])}</span></span>
          <button class="btn ghost" data-copy="{esc(s['username'])}" data-label="نام کاربری کپی شد">کپی</button></td>
        <td data-l="رمز">
          <span class="cell pw"><span class="k">PASS</span>
            <span class="v" data-copy="{esc(s['password'])}" data-label="رمز کپی شد">{esc(s['password'])}</span></span>
          <button class="btn ghost" data-copy="{esc(s['password'])}" data-label="رمز کپی شد">کپی</button></td>
        <td data-l="کارت جدا"><a class="scard-link" href="students/{esc(s['file'])}">🎫 کارت من</a></td>
      </tr>""")

    body = f"""
  <header class="hd st">
    <div class="kicker">STUDENT ACCESS · دسترسی دانش‌آموزان</div>
    <h1>اعتبارنامهٔ کلاس <em>{esc(c['classTitle'])}</em></h1>
    <div class="mt">
      <span class="chip">👩‍🏫 معلم: {esc(c['teacherName'])}</span>
      <span class="chip"><span class="dot"></span> <b>{len(c['students'])}</b> دانش‌آموز</span>
      <span class="chip">🏫 {esc(SCHOOL)}</span>
    </div>
  </header>

  <div class="tip">📌 روی هر نام کاربری یا رمز بزنید تا کپی شود. رمز عبور این کلاس است و پس از اولین ورود باید تغییر کند. حساب معلم در این سند نیست.</div>
  <div class="warnbox" role="note">🔐 <b>برای امنیت بیشتر:</b> هر دانش‌آموز پس از ورود، از قسمت <b>تنظیمات</b> رمز عبور خود را تغییر دهد. روی «کارت من» بزنید تا فقط اطلاعات همان دانش‌آموز جدا نمایش داده شود.</div>

  <div class="tools">
    <div class="search"><span class="ic">⌕</span>
      <input id="q" type="search" placeholder="جست‌وجوی نام یا نام کاربری…" autocomplete="off"></div>
    <button class="btn" data-copy="{esc(chr(10).join(lines))}" data-label="اعتبارنامهٔ همهٔ دانش‌آموزان کپی شد">📋 کپی همه</button>
  </div>

  <table>
    <thead><tr><th>#</th><th>دانش‌آموز</th><th>نام کاربری</th><th>رمز عبور</th><th>کارت جدا</th></tr></thead>
    <tbody>{''.join(rows)}
    </tbody>
  </table>
"""
    return shell(f"دانش‌آموزان — {c['classTitle']} — {c['teacherName']}", body, serial, "page-students")


def student_card_page(c, s):
    serial = f"VYD-{JY}-{c['code']}-S-{esc(s['username'])}"
    base = f"{c['code']}-{c['teacherUsername'].split('.')[0] if False else ''}"
    students_file = c.get("studentsFile","")
    back = f"../{students_file}" if students_file else "../index.html"
    body = f"""
  <div class="backlinks">
    <a href="../index.html">🏠 فهرست کلاس‌ها</a>
    <a href="{esc(back)}">🎒 همهٔ دانش‌آموزان این کلاس</a>
  </div>
  <header class="hd st">
    <div class="kicker">STUDENT CARD · کارت جدا — فقط یک دانش‌آموز</div>
    <h1>کارت ورود <em>{esc(s['name'])}</em></h1>
    <div class="mt">
      <span class="chip">🏫 کلاس: <b>{esc(c['classTitle'])}</b></span>
      <span class="chip">👩‍🏫 معلم: {esc(c['teacherName'])}</span>
      <span class="chip"><span class="dot"></span> فقط برای همین دانش‌آموز</span>
    </div>
  </header>
  <div class="warnbox" role="note">🔐 <b>برای امنیت بیشتر:</b> پس از ورود، از قسمت <b>تنظیمات</b> رمز عبور خود را تغییر دهید. این کارت را به دیگران ندهید.</div>
  <section class="panel only-me">
    <div class="panel-h"><h2>نام کاربری و رمز شما</h2><span class="tag">ONLY YOU</span></div>
    <div class="bigcred">
      <div><small style="color:var(--muted);font-size:12px">نام کاربری</small>
        <span class="cell"><span class="k">USER</span><span class="v" data-copy="{esc(s['username'])}" data-label="نام کاربری کپی شد">{esc(s['username'])}</span></span></div>
      <div><small style="color:var(--muted);font-size:12px">رمز عبور</small>
        <span class="cell pw"><span class="k">PASS</span><span class="v" data-copy="{esc(s['password'])}" data-label="رمز کپی شد">{esc(s['password'])}</span></span></div>
      <button class="btn" data-copy="{esc(s['username'])}&#10;{esc(s['password'])}" data-label="نام کاربری و رمز کپی شد">📋 کپی هر دو</button>
    </div>
    <p style="color:var(--muted);font-size:12.5px;margin-top:14px">کلاس {esc(c['classTitle'])} · معلم {esc(c['teacherName'])} · مدرسه فجر دانش</p>
  </section>
"""
    return shell(f"کارت دانش‌آموز — {s['name']} — {c['classTitle']}", body, serial, "page-student-card")

def index_page(classes):
    total = sum(len(c["students"]) for c in classes)
    cards = []
    for c in classes:
        search_key = f"{c['classTitle']} {c['teacherName']} {c['code']} {c.get('classSlug','')}".lower()
        cards.append(f"""
      <article class="ccard" data-s="{esc(search_key)}">
        <div class="ccard-top"><span class="ccode">{esc(c['code'])}</span><span class="cdoc">VYD-{JY}-{esc(c['code'])}</span></div>
        <h3>{esc(c['classTitle'])}</h3>
        <p>{esc(c['teacherName'])} · {len(c['students'])} دانش‌آموز</p>
        <div class="clinks">
          <a class="lnk s" href="{esc(c['studentsFile'])}">🎒 نام کاربری و رمز دانش‌آموزان و اولیا</a>
        </div>
        <p style="margin-top:8px;font-size:11px;color:var(--dim)">اعتبارنامهٔ معلم در این سایت منتشر نشده است.</p>
      </article>""")

    extra = """
.hero{position:relative; overflow:hidden; border:1px solid var(--line-2); border-radius:20px; padding:30px 26px;
  margin-bottom:18px; box-shadow:var(--shadow);
  background:linear-gradient(135deg, rgba(139,61,255,.22), rgba(35,87,255,.10) 45%, rgba(18,230,162,.16)), rgba(9,13,24,.84)}
.hero .kicker{font-family:var(--mono); font-size:10.5px; letter-spacing:.26em; color:var(--g); margin-bottom:10px}
.hero h1{font-size:clamp(22px,4.6vw,32px); font-weight:800; line-height:1.4}
.hero h1 em{font-style:normal; background:linear-gradient(100deg,#12e6a2,#8b3dff); -webkit-background-clip:text; background-clip:text; color:transparent}
.hero .sub{color:var(--muted); font-size:13.5px; margin-top:10px; max-width:62ch}
.stats{display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:9px; margin-top:18px; max-width:460px}@media(max-width:420px){.stats{grid-template-columns:repeat(3,minmax(0,1fr))}.stat{padding:8px 10px;min-width:0}.stat b{font-size:17px}}
.stat{border:1px solid var(--line-2); background:rgba(255,255,255,.04); border-radius:12px; padding:10px 14px; min-width:112px}
.stat b{display:block; font-family:var(--mono); font-size:20px; letter-spacing:.02em}
.stat span{font-size:11px; color:var(--dim); letter-spacing:.08em}
.cards{display:grid; grid-template-columns:repeat(auto-fill,minmax(268px,1fr)); gap:13px}
.ccard{position:relative; border:1px solid var(--line); border-radius:16px; padding:16px;
  background:linear-gradient(180deg, rgba(255,255,255,.045), rgba(255,255,255,.012)); box-shadow:var(--shadow);
  transition:transform .2s, border-color .2s}
.ccard:hover{transform:translateY(-3px); border-color:rgba(18,230,162,.45)}
.ccard-top{display:flex; justify-content:space-between; font-family:var(--mono); font-size:10px; color:var(--dim); letter-spacing:.12em}
.ccode{width:26px; height:26px; display:grid; place-items:center; border-radius:7px; border:1px solid rgba(18,230,162,.4);
  color:var(--g); background:rgba(18,230,162,.08)}
.ccard h3{font-size:16.5px; margin:9px 0 3px; font-weight:800}
.ccard p{color:var(--muted); font-size:12.5px}
.clinks{display:flex; flex-direction:column; gap:7px; margin-top:12px}
.lnk{display:flex; align-items:center; justify-content:space-between; text-decoration:none; font-size:12.5px; font-weight:600;
  border-radius:9px; padding:9px 12px; border:1px solid transparent}
.lnk.t{background:rgba(139,61,255,.14); color:#d9c7ff; border-color:rgba(139,61,255,.35)}
.lnk.s{background:rgba(18,230,162,.1); color:#c6ffe9; border-color:rgba(18,230,162,.32)}
.lnk:hover{border-color:rgba(255,255,255,.35)}
"""
    body = f"""
  <header class="hero">
    <div class="kicker">VIYAD · OFFICIAL CREDENTIAL REGISTRY</div>
    <h1>اعتبارنامهٔ <em>دانش‌آموزان و اولیا</em></h1>
    <p class="sub">در این سایت فقط نام کاربری و رمز دانش‌آموزان و اولیاست. نام کاربری و رمز معلم‌ها در این سایت نیست. برای هر دانش‌آموز یک کارت جدا هم هست. نام معلم هر کلاس روی کارت نوشته شده تا سریع پیدا شود.</p>
    <div class="stats">
      <div class="stat"><b>{len(classes)}</b><span>کلاس</span></div>
      <div class="stat"><b>{total}</b><span>دانش‌آموز</span></div>
      <div class="stat"><b>{total}</b><span>کارت دانش‌آموز</span></div>
    </div>
  </header>
  <div class="tip warn">🔐 در این سایت فقط نام کاربری و رمز دانش‌آموزان و اولیاست؛ نام کاربری و رمز معلم‌ها منتشر نشده است. نام کاربری و رمز هر کلاس بر اساس نام همان کلاس ساخته شده است.</div>
  <div class="warnbox" role="note">🔐 <b>برای امنیت بیشتر:</b> هر دانش‌آموز پس از اولین ورود، از قسمت <b>تنظیمات</b> رمز عبور خود را تغییر دهد.</div>
  <div class="tools">
    <div class="search"><span class="ic">⌕</span>
      <input id="q" type="search" placeholder="جست‌وجو: نام معلم، نام کلاس یا کد کلاس… (مثلاً شجاعت یا پاک‌نژاد)" autocomplete="off"></div>
    <span id="rescount" style="font-size:12px;color:var(--muted);align-self:center"></span>
  </div>
  <div class="cards">{''.join(cards)}
  </div>
"""
    # ایندکس پروتکل معلم ندارد؛ مهر کوچک برای حس رسمی
    html_out = shell("اعتبارنامهٔ دانش‌آموزان و اولیا — ویاد", body, f"VYD-{JY}-IDX", "page-index")
    html_out = html_out.replace("<style>", f"<style>{extra}", 1)
    return html_out


def main():
    seed_path = os.path.join(PRIVATE, "seed-data.json")
    if not os.path.exists(seed_path):
        seed_path = os.path.join(OUT, "seed-data.json")
    data = json.load(open(seed_path, encoding="utf-8"))
    classes = data["classes"]
    for c in classes:
        slug = c.get("classSlug") or c["code"]
        c["teacherFile"] = f"{c['code']}-{slug}-teacher.html"
        c["studentsFile"] = f"{c['code']}-{slug}-students.html"
        for s in c["students"]:
            s["file"] = f"{c['code']}-{s['username']}.html"
        os.makedirs(PRIVATE, exist_ok=True)
        with open(os.path.join(PRIVATE, c["teacherFile"]), "w", encoding="utf-8") as fh:
            fh.write(teacher_page(c))
        # فایل معلم نباید در سایت منتشرشده باشد
        _old = os.path.join(OUT, c["teacherFile"])
        if os.path.exists(_old):
            os.remove(_old)
        with open(os.path.join(OUT, c["studentsFile"]), "w", encoding="utf-8") as fh:
            fh.write(students_page(c))
        sdir = os.path.join(OUT, "students")
        os.makedirs(sdir, exist_ok=True)
        for s in c["students"]:
            with open(os.path.join(sdir, s["file"]), "w", encoding="utf-8") as fh:
                fh.write(student_card_page(c, s))
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(index_page(classes))
    n_students = sum(len(c["students"]) for c in classes)
    print("wrote", len(classes)*2+1, "class/index files +", n_students, "student cards ·", JALALI)


if __name__ == "__main__":
    main()

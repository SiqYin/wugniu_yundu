# -*- coding: utf-8 -*-
"""苏沪混合腔韵图 —— 生成 index.html（数据驱动单页应用）

页面结构与分韵方案（scheme.json，静态）内嵌于 HTML，字音数据有两条来源：
  1. 线上字音库（实时抓取 https://siqyin.github.io/wugniu_zyinzozin/data/DB_suhu.json）
  2. 内建快照（snapshot.json，离线兜底）
两条来源解析出的结果结构相同，全部渲染由 JS 完成，因此线上字音一更新，本页随之更新。

界面文字支持三语：wu（吴语，繁体中文，默认）／en／ja，词表见 i18n_data.py。
首次访问按「手动选择 > 浏览器语言 > IP 归属地 > 英文兜底」自动判定。

输出：index.html
"""
import json, os

from i18n_data import I18N, GLOSS

HERE = os.path.dirname(os.path.abspath(__file__))
SCHEME = json.load(open(os.path.join(HERE, "scheme.json"), encoding="utf-8"))
SNAP = json.load(open(os.path.join(HERE, "snapshot.json"), encoding="utf-8"))

N_FINALS = len(SCHEME["finals"])
N_INITIALS = len(SCHEME["initial_order"])
N_CHARS = SNAP["chars"]
N_RECORDS = SNAP["records"]
N_SYLL = SNAP["syllables"]

SCHEME_JSON = json.dumps(SCHEME, ensure_ascii=False, separators=(",", ":"))
SNAP_JSON = json.dumps(SNAP, ensure_ascii=False, separators=(",", ":"))
I18N_JSON = json.dumps(I18N, ensure_ascii=False, separators=(",", ":"))
GLOSS_JSON = json.dumps(GLOSS, ensure_ascii=False, separators=(",", ":"))


def _read_file(name):
    """讀一段原文照搬的 HTML —— 音系浮窗正文，取自字音查詢網站的同一份內容。"""
    p = os.path.join(HERE, name)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


PHON_WU = _read_file("phon_wu.html")
PHON_EN = _read_file("phon_en.html")
PHON_JA = _read_file("phon_ja.html")

CSS = """
/* ============================================================
   Material You (M3 Expressive) theme — 與字音查詢站同一套設計
   ============================================================ */
:root{
  --md-primary:#2d5f8b;
  --md-on-primary:#ffffff;
  --md-primary-container:#d3e4ff;
  --md-on-primary-container:#001d36;
  --md-secondary:#516070;
  --md-on-secondary:#ffffff;
  --md-secondary-container:#d5e3f6;
  --md-on-secondary-container:#0e1c2a;
  --md-tertiary:#8a5a2b;
  --md-on-tertiary:#ffffff;
  --md-tertiary-container:#ffdcb7;
  --md-on-tertiary-container:#2e1500;
  --md-surface:#f6f8fd;
  --md-surface-container-lowest:#ffffff;
  --md-surface-container-low:#f0f3fa;
  --md-surface-container:#e9edf5;
  --md-surface-container-high:#e3e7ef;
  --md-on-surface:#191c20;
  --md-on-surface-variant:#42474e;
  --md-outline:#72777f;
  --md-outline-variant:#c2c7cf;
  --md-error:#b3261e;
  --md-error-container:#ffdad6;
  --md-on-error-container:#410002;
  --ease-spring:cubic-bezier(.34,1.36,.64,1);
  --ease-emphasized:cubic-bezier(.2,0,0,1);
  --ease-soft:cubic-bezier(.4,0,.2,1);
  --shadow-1:0 1px 2px rgba(16,32,54,.10), 0 1px 3px 1px rgba(16,32,54,.05);
  --shadow-2:0 2px 6px 2px rgba(16,32,54,.08), 0 1px 2px rgba(16,32,54,.08);
  --shadow-3:0 10px 30px rgba(16,32,54,.12), 0 2px 6px rgba(16,32,54,.05);
  /* 舊變數名指向新色調 */
  --ink:#191c20;--ink2:#42474e;--ink3:#6b717a;
  --line:#c2c7cf;--line2:#e1e5ec;
  --bg:#f6f8fd;--card:#ffffff;
  --yin:#e8f1fc;--yinb:#2d5f8b;
  --yang:#e3f3ea;--yangb:#2e7d4f;
  --ru:#ffebe5;--rub:#c0503a;
  --te:#fdf1dc;--teb:#a67c2e;
  --sys:#2d5f8b;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;}
body{
  margin:0;color:var(--md-on-surface);
  font-family:var(--wk);
  font-size:14.5px;line-height:1.7;
  background:
    radial-gradient(1100px 620px at 6% -14%, rgba(160,202,253,.55), transparent 62%),
    var(--md-surface);
  background-attachment:fixed;
  -webkit-tap-highlight-color:transparent;
  overflow-x:hidden;
}
button,input,select,textarea{font-family:inherit;font-size:100%;}
button{-webkit-appearance:none;appearance:none;}
a{color:var(--md-primary);}
::selection{background:var(--md-primary-container);color:var(--md-on-primary-container);}
:focus-visible{outline:3px solid rgba(45,95,139,.50);outline-offset:2px;}
.wrap{max-width:1440px;margin:0 auto;padding:16px 22px 70px;position:relative}

/* ───── Header ───── */
header.top{
  display:grid;
  grid-template-columns:minmax(0,1fr) auto;
  grid-template-areas:"title topbar" "intro intro" "sub sub" "tools tools";
  align-items:start;gap:6px 20px;padding:10px 2px 20px;
}
h1{grid-area:title;color:var(--md-on-surface);font-size:clamp(1.65rem,3.2vw,2.2rem);
  margin:0;letter-spacing:.05em;font-weight:700;line-height:1.25;}
h1 small{font-size:.54em;color:var(--md-on-surface-variant);font-weight:400;letter-spacing:0;line-height:1.4;display:block;margin-top:2px;}
.clnote{font-size:.56em;color:var(--md-on-surface-variant);font-weight:400;letter-spacing:0;}
.topbar{grid-area:topbar;position:static;justify-self:end;display:flex;align-items:center;gap:8px;flex-wrap:wrap;justify-content:flex-end;}
.pill-btn{
  position:relative;overflow:hidden;font-family:inherit;font-size:.84rem;font-weight:700;
  padding:9px 16px;border:1px solid rgba(194,199,207,.4);background:var(--md-surface-container-lowest);
  border-radius:999px;cursor:pointer;color:var(--md-on-surface);white-space:nowrap;
  box-shadow:var(--shadow-1);
  transition:background .25s var(--ease-soft),color .25s var(--ease-soft),border-color .25s,transform .2s var(--ease-spring),box-shadow .25s;
}
.pill-btn:hover{background:var(--md-primary-container);color:var(--md-on-primary-container);border-color:transparent;transform:translateY(-1px);box-shadow:var(--shadow-2);}
.pill-btn:active{transform:scale(.96);}
.phonintro{grid-area:intro;margin:4px 0 0;font-size:.84rem;color:var(--md-on-surface-variant);line-height:1.75;}
.phonintro a,.sub a{color:var(--md-primary);text-decoration:none;border-bottom:1px dotted rgba(45,95,139,.5);}
.phonintro a:hover,.sub a:hover{border-bottom-style:solid;}
.phonintro strong{color:var(--md-on-surface);}
.sub{grid-area:sub;justify-self:start;display:inline-block;margin:4px 0 0;padding:5px 15px;border-radius:20px;
  background:var(--md-secondary-container);color:var(--md-on-secondary-container);
  font-size:.84rem;line-height:1.6;max-width:100%;text-wrap:pretty;
  min-height:calc(1.6em * 2 + 10px);}
.tools{grid-area:tools;display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 0;}
.tools button{
  position:relative;overflow:hidden;border:1px solid rgba(194,199,207,.4);
  background:var(--md-surface-container-low);border-radius:999px;
  min-height:38px;padding:6px 16px;font-size:.82rem;font-weight:700;cursor:pointer;
  color:var(--md-on-surface);display:inline-flex;align-items:center;justify-content:center;gap:6px;
  text-align:center;line-height:1.3;
  transition:background .25s var(--ease-soft),color .25s var(--ease-soft),border-color .25s,transform .2s var(--ease-spring),box-shadow .25s;
}
.tools button:hover{background:var(--md-primary-container);color:var(--md-on-primary-container);border-color:transparent;transform:translateY(-1px);box-shadow:var(--shadow-2);}
.tools button:active{transform:scale(.96);}

/* ───── Language segmented control ───── */
.lang-switcher{position:relative;z-index:120;}
.lang-btn{display:none;}
.lang-menu{
  position:relative;display:flex;align-items:center;gap:2px;padding:5px;
  border-radius:999px;background:var(--md-surface-container-high);
  box-shadow:inset 0 1px 2px rgba(16,32,54,.07),var(--shadow-1);
}
.lang-bubble{
  position:absolute;top:5px;bottom:5px;left:0;width:0;border-radius:999px;
  background:var(--md-primary);box-shadow:0 2px 8px rgba(45,95,139,.35);
  transform:translateX(0);transition:transform .52s var(--ease-spring),width .52s var(--ease-spring);
  will-change:transform,width;pointer-events:none;z-index:0;
}
.lang-menu.no-anim .lang-bubble{transition:none!important;}
.lang-menu button{
  position:relative;z-index:1;border:0;background:transparent;padding:8px 15px;border-radius:999px;
  color:var(--md-on-surface-variant);font-size:.86rem;font-weight:700;letter-spacing:.02em;
  white-space:nowrap;cursor:pointer;overflow:hidden;
  transition:color .34s var(--ease-soft),transform .2s var(--ease-spring);
}
.lang-menu button:hover{color:var(--md-on-surface);}
.lang-menu button.cur{color:var(--md-on-primary);}
.lang-menu button:active{transform:scale(.95);}

/* ───── Typography & common blocks ───── */
h2{
  display:flex;align-items:center;flex-wrap:wrap;gap:6px 10px;
  font-size:1.22rem;margin:26px 0 10px;letter-spacing:.04em;font-weight:700;color:var(--md-on-surface);
}
h2::before{content:"";width:9px;height:9px;border-radius:50%;flex:none;background:var(--md-primary);box-shadow:0 0 0 4px rgba(45,95,139,.14);}
h2 small{font-weight:400;font-size:.78rem;color:var(--md-on-surface-variant);margin-left:2px;letter-spacing:0;}
h2.cstitle{padding:8px 16px;border-radius:16px;background:var(--md-surface-container-low);}
h2.cls-shu{background:var(--md-primary-container);color:var(--md-on-primary-container);}
h2.cls-shu::before{background:var(--md-primary);}
h2.cls-ru{background:var(--ru);color:#6b2a1a;}
h2.cls-ru::before{background:var(--rub);}
h2.cls-te{background:var(--te);color:#5e4512;}
h2.cls-te::before{background:var(--teb);}
section.broad{margin-bottom:40px;}
section{margin-bottom:20px;}
p.broadnote,.mhint{
  margin:4px 0 8px;font-size:.84rem;color:var(--md-on-surface-variant);
  background:var(--md-surface-container-low);border-left:4px solid var(--md-outline-variant);
  padding:9px 14px;border-radius:4px 16px 16px 4px;line-height:1.7;
}
h3.subcls{
  font-size:.98rem;margin:22px 0 6px;padding:7px 16px;border-radius:16px;
  letter-spacing:.06em;font-weight:700;border-left:0!important;
  display:flex;width:fit-content;max-width:100%;align-items:center;gap:8px;
  background:var(--md-secondary-container);color:var(--md-on-secondary-container);
}
h3.subcls small{font-weight:400;font-size:.76rem;color:var(--md-on-surface-variant);letter-spacing:0;}
h3.subcls.cls-yin{background:var(--md-primary-container);color:var(--md-on-primary-container);}
h3.subcls.cls-yang{background:var(--yang);color:#174a30;}
h3.rname{font-size:1.1rem;margin:26px 0 4px;letter-spacing:.05em;scroll-margin-top:12px;}
h3.rname small{font-size:.78rem;color:var(--md-on-surface-variant);font-weight:400;}
p.rsrc{margin:0 0 10px;font-size:.78rem;color:var(--md-on-surface-variant);font-family:var(--wk);}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 6px;}
.stat{
  background:var(--md-surface-container-lowest);border:1px solid rgba(194,199,207,.36);
  border-radius:20px;padding:10px 16px;min-width:112px;box-shadow:var(--shadow-1);
}
.stat b{display:block;font-size:1.35rem;line-height:1.25;color:var(--md-primary);}
.stat span{font-size:.76rem;color:var(--md-on-surface-variant);}
.prose{
  background:var(--md-surface-container-lowest);border:1px solid rgba(194,199,207,.36);
  border-radius:24px;padding:16px 20px 16px 38px;margin:12px 0;font-size:.9rem;box-shadow:var(--shadow-1);
}
.prose li{margin:8px 0;}
.prose p{margin:8px 0;}
code{
  background:var(--md-surface-container-high);border:1px solid var(--md-surface-container-high);
  border-radius:7px;padding:0 5px;font-family:var(--mono);font-size:.86em;color:var(--md-primary);
}

/* ───── Tables ───── */
.tw{
  overflow:auto;border:1px solid rgba(194,199,207,.36);border-radius:22px;
  background:var(--md-surface-container-lowest);
  box-shadow:0 8px 26px rgba(27,52,84,.07), 0 1px 3px rgba(27,52,84,.04);
  -webkit-overflow-scrolling:touch;
}
table{border-collapse:separate;border-spacing:0;width:100%;font-family:var(--wk);}
table.fenyun th,table.fenyun td,table.units th,table.units td{
  border-bottom:1px solid var(--md-surface-container-high);
  border-right:1px solid var(--md-surface-container-high);
  padding:6px 8px;font-size:.82rem;vertical-align:top;text-align:center;font-family:var(--wk);
}
table.fenyun thead th,table.units thead th{
  background:var(--md-primary-container);color:var(--md-on-primary-container);
  font-weight:700;position:sticky;top:0;z-index:3;white-space:nowrap;
}
table.fenyun td.core,table.units td.core{font-family:var(--wk);color:var(--md-on-surface-variant);white-space:nowrap;}
table.fenyun th.rn a,table.units th.rn a{font-family:var(--wk);font-size:1.02rem;font-weight:700;color:var(--md-on-surface);text-decoration:none;white-space:nowrap;}
td.yes{background:#f2faf6;}
td.yes .hu-t{display:block;font-size:.72rem;color:var(--md-on-surface-variant);}
td.no{color:#c9d2dc;background:#f8fbff;}
.ipa{color:var(--md-on-surface-variant);font-family:var(--ipa);}
td.lab{font-family:var(--wk);font-size:.95rem;white-space:nowrap;}
td.lab .rd{display:block;font-family:var(--ipa);font-size:.72rem;color:var(--md-on-surface-variant);}
td.num{color:var(--md-on-surface-variant);}
td.hu{white-space:nowrap;font-weight:600;}
td.fin,td.rn{white-space:nowrap;}
td.fin{font-weight:700;}
tr.div td{
  background:var(--md-secondary-container);color:var(--md-on-secondary-container);
  font-weight:700;font-size:.78rem;text-align:left;padding:7px 12px;letter-spacing:.05em;font-family:var(--wk);
}
button.cnt,button.sys{
  border-radius:999px;cursor:pointer;font-size:.74rem;font-weight:700;padding:2px 9px;margin:3px 2px 0;
  line-height:1.5;font-family:var(--wk);transition:background .2s,transform .15s,box-shadow .2s;
}
button.cnt{border:1px solid transparent;background:var(--md-primary-container);color:var(--md-on-primary-container);}
button.sys{border:1px solid transparent;background:var(--md-tertiary-container);color:var(--md-on-tertiary-container);}
button.cnt:hover{background:var(--md-primary);color:var(--md-on-primary);transform:translateY(-1px);}
button.sys:hover{background:var(--md-tertiary);color:#fff;transform:translateY(-1px);}

/* 聲母表 */
table.itbl{width:auto;border-collapse:separate;border-spacing:0;margin:6px 0 4px;font-family:var(--wk);}
table.itbl td{border-bottom:1px solid var(--md-surface-container-high);border-right:1px solid var(--md-surface-container-high);
  text-align:center;vertical-align:middle;padding:6px 8px;white-space:nowrap;}
table.itbl td.iwei{background:var(--md-primary-container);color:var(--md-on-primary-container);font-weight:700;font-size:.82rem;letter-spacing:.05em;padding:5px 12px;}
table.itbl td.icell{min-width:3.2em;}
table.itbl span.iname{display:block;font-weight:700;font-size:.98rem;color:var(--md-on-surface);font-family:var(--wk);line-height:1.25;}
table.itbl span.ilab{display:block;font-family:var(--ipa);font-size:.78rem;color:var(--md-on-surface-variant);line-height:1.25;}
table.itbl td.izero{background:var(--md-surface-container-low);}
table.itbl tr.iznote td{background:var(--md-surface-container-low);color:var(--md-on-surface-variant);font-size:.8rem;text-align:left;letter-spacing:0;line-height:1.65;border:0;}

/* ───── Hero: position lookup ───── */
section.posfind{
  max-width:900px;margin:0 auto 26px;padding:20px 24px 16px;background:var(--md-surface-container-lowest);
  border:1px solid rgba(194,199,207,.36);border-radius:30px;
  box-shadow:0 10px 32px rgba(27,52,84,.09), 0 1px 3px rgba(27,52,84,.05);
}
section.posfind h3.subcls{background:var(--md-primary-container);color:var(--md-on-primary-container);margin:0 auto 12px;}
.sameform{display:flex;gap:10px;justify-content:center;align-items:center;flex-wrap:wrap;max-width:720px;margin:0 auto;}
.sameform input{
  flex:1 1 0;min-width:0;max-width:620px;width:auto;padding:11px 20px;font-size:1rem;font-family:var(--wk);
  color:var(--md-on-surface);background:var(--md-surface-container-high);
  border:2px solid transparent;border-radius:999px;outline:none;
  transition:background .25s var(--ease-soft),border-color .25s var(--ease-soft),box-shadow .25s var(--ease-soft);
}
.sameform input:focus{background:#fff;border-color:var(--md-primary);box-shadow:0 0 0 4px rgba(45,95,139,.13);}
.sameform button{
  font-family:inherit;font-size:.9rem;font-weight:700;padding:11px 28px;min-width:92px;
  border:0;background:var(--md-primary);color:var(--md-on-primary);border-radius:999px;cursor:pointer;
  box-shadow:0 2px 9px rgba(45,95,139,.28);white-space:nowrap;
  transition:background .22s,transform .2s var(--ease-spring),box-shadow .25s;
}
.sameform button:hover{background:#264f77;transform:translateY(-1px);box-shadow:0 4px 14px rgba(45,95,139,.34);}
.sameform button:active{transform:scale(.96);}
.samehint{text-align:center;font-size:.8rem;color:var(--md-on-surface-variant);margin:10px 0 0;line-height:1.65;}
.sameonly{
  text-align:center;font-size:.8rem;color:var(--md-on-tertiary-container);background:var(--md-tertiary-container);
  border-radius:16px;padding:8px 14px;margin:14px auto 0;max-width:640px;
}
#pfout{margin-top:2px;}
#i-pf-hint{min-height:1.65em;}
#i-pf-only{min-height:1.65em;}
.pfres{margin:14px 0 6px;display:flex;flex-direction:column;gap:8px;}
.pfchar{font-size:1.55rem;font-weight:700;color:var(--md-on-surface);letter-spacing:.04em;}
.pfchar small{font-size:.78rem;font-weight:400;color:var(--md-on-surface-variant);margin-left:8px;letter-spacing:0;}
.pfrow{
  display:flex;align-items:baseline;gap:12px;padding:9px 14px;flex-wrap:wrap;
  background:var(--md-surface-container-low);border-radius:16px;
  transition:background .2s,box-shadow .2s;
}
.pfrow.hit{background:var(--md-tertiary-container);box-shadow:inset 4px 0 0 var(--md-tertiary);}
.pfrow.hit .pfsyl code{background:#fff;}
.pfpos{font-weight:700;font-size:.94rem;color:var(--md-primary);min-width:9em;letter-spacing:.03em;}
.pfsyl{font-family:var(--mono);font-size:.9rem;color:var(--md-on-surface);}
.pfipa{color:var(--md-on-surface-variant);font-family:var(--ipa);font-size:.86rem;}
.pfnone{font-size:.84rem;color:var(--md-on-surface-variant);padding:6px 4px;}
table.mtbl{width:100%;border-collapse:collapse;font-family:var(--wk);}
table.mtbl tr.msysrow{cursor:pointer;}
table.mtbl tr.msysrow:hover{background:var(--md-surface-container-low);}
table.mtbl tr.msysrow td{border-bottom:1px solid var(--md-surface-container-high);}
table.mtbl td{border-bottom:1px solid var(--md-surface-container-high);padding:7px 9px;font-size:.82rem;vertical-align:top;}
table.mtbl td.mi{width:96px;white-space:nowrap;color:var(--md-on-surface-variant);font-family:var(--ipa);}
table.mtbl td.mp{width:180px;white-space:nowrap;font-family:var(--ipa);color:var(--md-primary);}
table.mtbl td.mc{font-family:var(--wk);font-size:1rem;line-height:1.9;letter-spacing:.16em;word-break:break-all;}
table.mtbl td.mn{width:88px;text-align:right;color:var(--md-on-surface-variant);font-size:.74rem;white-space:nowrap;}
table.mtbl .dim{color:var(--md-on-surface-variant);font-size:.84rem;}
.syschars{
  margin:6px 0 10px;background:var(--md-surface-container-low);border-radius:16px;padding:12px 14px;
  font-family:var(--wk);font-size:1.3rem;line-height:2.1;letter-spacing:.18em;word-break:break-all;
}
.mback{
  border:1px solid rgba(194,199,207,.4);background:var(--md-surface-container-low);border-radius:999px;
  padding:5px 14px;cursor:pointer;font-size:.78rem;font-weight:700;color:var(--md-on-surface);white-space:nowrap;
}
.mback:hover{background:var(--md-primary-container);color:var(--md-on-primary-container);}

/* ───── Rhyme accordion ───── */
.rh{
  border:1px solid rgba(194,199,207,.36);border-radius:24px;background:var(--md-surface-container-lowest);
  margin:12px 0;overflow:hidden;scroll-margin-top:14px;
  box-shadow:0 6px 20px rgba(27,52,84,.06), 0 1px 3px rgba(27,52,84,.04);
  transition:box-shadow .25s var(--ease-soft);
}
.rh-head{
  display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;cursor:pointer;
  padding:12px 18px;background:var(--md-surface-container-low);
  transition:background .25s var(--ease-soft);
}
.rh-head:hover{background:var(--md-primary-container);}
.rh.on>.rh-head{background:var(--md-primary-container);color:var(--md-on-primary-container);}
.rh-caret{font-size:.72rem;color:var(--md-on-surface-variant);width:12px;flex:none;display:inline-block;transition:transform .32s var(--ease-spring),color .25s;}
.rh.on .rh-caret{color:var(--md-primary);transform:rotate(90deg);}
.rh-name{font-size:1.04rem;font-weight:700;letter-spacing:.05em;flex:none;}
.rh-meta{font-size:.76rem;color:var(--md-on-surface-variant);flex:1 1 auto;min-width:0;white-space:normal;}
.rh-hus{font-size:.76rem;color:var(--md-on-surface-variant);display:flex;gap:6px;flex-wrap:wrap;}
.rh-hus .rh-hu{background:rgba(255,255,255,.72);border-radius:999px;padding:1px 9px;white-space:nowrap;}
.rh-hus .rh-hu b{font-family:var(--ipa);color:var(--md-primary);}
.rh-go{margin-left:auto;font-size:.76rem;font-weight:700;color:var(--md-primary);flex:none;}
.rh-body{display:grid;grid-template-rows:0fr;padding:0 16px;overflow:hidden;
  transition:grid-template-rows .36s var(--ease-soft),padding .36s var(--ease-soft);}
.rh.on>.rh-body{grid-template-rows:1fr;padding:14px 16px 8px;}
.rh-inner{min-height:0;overflow:hidden;}
/* ᵝ／ᶽ 回退 */
sup.mod,.mod{font-size:.74em;vertical-align:.46em;line-height:0;font-family:var(--wk);}

/* ───── Yuntu tables ───── */
.yt{margin:14px 0 22px;}
.yt-h{display:flex;align-items:baseline;gap:12px;padding:0 2px 8px;flex-wrap:wrap;}
.yt-t{font-size:1.02rem;font-weight:700;letter-spacing:.05em;}
.yt-t i{font-style:normal;font-size:.78rem;color:var(--md-on-surface-variant);margin-left:5px;font-weight:400;}
.yt-f{font-family:var(--ipa);font-size:.88rem;color:var(--md-on-surface-variant);}
.yt-s{margin-left:auto;display:flex;gap:7px;align-items:baseline;}
table.yuntu th,table.yuntu td{border-bottom:1px solid var(--md-surface-container-high);border-right:1px solid var(--md-surface-container-high);padding:3px 5px;text-align:center;}
table.yuntu thead th{background:var(--md-primary-container);color:var(--md-on-primary-container);font-size:.72rem;font-weight:700;position:sticky;top:0;z-index:2;white-space:nowrap;}
table.yuntu thead th .pt{display:block;font-weight:400;color:var(--md-on-surface-variant);font-size:.66rem;}
table.yuntu th.corner{background:var(--md-secondary-container);min-width:96px;position:sticky;left:0;z-index:4;font-size:.72rem;color:var(--md-on-secondary-container);}
table.yuntu tr.grp th{background:var(--md-surface-container-low);font-size:.68rem;color:var(--md-on-surface-variant);text-align:left;letter-spacing:.12em;padding:2px 7px;font-weight:500;}
table.yuntu tr.inirow.alle{opacity:.3;}
table.yuntu th.ini{background:var(--md-surface-container-low);position:sticky;left:0;z-index:1;font-family:var(--ipa);font-size:.78rem;font-weight:700;white-space:nowrap;color:var(--md-on-surface);}
table.yuntu th.ini .iv{display:block;font-size:.64rem;color:var(--md-on-surface-variant);font-weight:400;}
table.yuntu td.c{min-width:53px;cursor:default;transition:background .15s;}
table.yuntu td.c .ch{display:block;font-family:var(--wk);font-size:.94rem;line-height:1.3;}
table.yuntu td.c .py{display:block;font-family:var(--ipa);font-size:.6rem;color:var(--md-on-surface-variant);line-height:1.1;white-space:nowrap;}
table.yuntu td.c:hover{background:var(--md-primary-container);}
table.yuntu td.e{color:#c9d6e4;font-size:.64rem;}
#tip{
  position:fixed;pointer-events:none;background:var(--md-inverse-surface,#2e3135);color:#eff0f7;
  border-radius:14px;padding:8px 12px;font-size:.78rem;max-width:460px;line-height:1.55;display:none;z-index:199;
  box-shadow:var(--shadow-3);
}
.bars{margin:8px 0 4px;}
.bar-row{display:flex;align-items:center;gap:8px;font-size:.78rem;margin:4px 0;}
.bar-row .bl{width:140px;text-align:right;color:var(--md-on-surface-variant);}
.bar-row .bl i{font-style:normal;font-family:var(--ipa);color:var(--md-on-surface-variant);margin-left:3px;}
.bar-row .bt{flex:1;height:12px;background:var(--md-surface-container-high);border-radius:999px;overflow:hidden;}
.bar-row .bt i{display:block;height:100%;background:linear-gradient(90deg,#8db8e6,var(--md-primary));border-radius:999px;}
.bar-row .bn{width:38px;color:var(--md-on-surface-variant);font-family:var(--ipa);}

footer{
  margin-top:34px;padding:18px 0 4px;border-top:1px dashed rgba(114,119,127,.25);
  font-size:.78rem;color:var(--md-on-surface-variant);line-height:1.9;
}
footer a{color:var(--md-primary);text-decoration:none;font-weight:600;}
footer a:hover{text-decoration:underline;}

/* ───── Overlays & dialogs ───── */
#modal{
  position:fixed;inset:0;background:rgba(25,28,32,.45);display:none;
  align-items:flex-start;justify-content:center;z-index:300;padding:6vh 16px 28px;overflow:auto;
  backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);
}
#modal.on{display:flex;}
.mbox{
  background:var(--md-surface-container-lowest);border-radius:28px;max-width:1080px;width:100%;
  box-shadow:0 24px 64px rgba(16,32,54,.28);overflow:hidden;animation:pop-in .34s var(--ease-spring) both;
}
.mhead{
  display:flex;align-items:baseline;gap:12px;padding:16px 20px;
  border-bottom:1px solid var(--md-surface-container-high);background:var(--md-surface-container-low);
  position:sticky;top:0;z-index:2;
}
.mhead b{font-size:1.2rem;letter-spacing:.04em;}
.mhead .ms{font-size:.78rem;color:var(--md-on-surface-variant);}
.mhead button{border:0;background:var(--md-surface-container-high);border-radius:999px;padding:6px 14px;cursor:pointer;font-size:.78rem;font-weight:700;color:var(--md-on-surface);white-space:nowrap;transition:background .2s;}
.mhead #mclose{margin-left:auto;}
.mhead button:hover{background:var(--md-primary);color:var(--md-on-primary);}
.mbody{padding:16px 20px 22px;}
.mtone{margin:14px 0 4px;font-size:.94rem;font-weight:700;color:var(--md-on-surface);border-left:4px solid var(--md-primary);padding-left:10px;}
.mtone small{font-weight:400;color:var(--md-on-surface-variant);font-size:.78rem;margin-left:6px;}

/* 同韻查詢 / 歌詞押韻查詢 */
#same,#song{
  position:fixed;inset:0;background:rgba(25,28,32,.45);display:none;z-index:400;
  overflow:auto;padding:5vh 16px 48px;
  backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);
}
#same.on,#song.on{display:block;}
.samebox{
  background:var(--md-surface-container-lowest);border-radius:28px;max-width:1180px;margin:0 auto;
  box-shadow:0 24px 64px rgba(16,32,54,.28);overflow:hidden;
  animation:pop-in .34s var(--ease-spring) both;
}
.samehead{
  display:flex;align-items:baseline;gap:12px;padding:16px 22px;
  border-bottom:1px solid var(--md-surface-container-high);background:var(--md-surface-container-low);flex-wrap:wrap;
}
.samehead b{font-size:1.22rem;letter-spacing:.04em;}
.samehead .ss{font-size:.78rem;color:var(--md-on-surface-variant);flex:1;min-width:220px;}
.samehead button{
  margin-left:auto;border:0;background:var(--md-surface-container-high);border-radius:999px;
  padding:6px 15px;cursor:pointer;font-size:.78rem;font-weight:700;color:var(--md-on-surface);white-space:nowrap;
  transition:background .2s,color .2s;
}
.samehead button:hover{background:var(--md-primary);color:var(--md-on-primary);}
.samebody{padding:22px 22px 28px;}
.samebody .search-box-like{}
#sameout,#songout{margin-top:6px;}
.srchar{border:1px solid rgba(194,199,207,.36);border-radius:22px;margin:16px 0 0;overflow:hidden;background:#fff;box-shadow:var(--shadow-1);}
.srchar>h3{
  display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 9px;
  margin:0;padding:11px 18px;background:var(--md-primary-container);color:var(--md-on-primary-container);
  font-size:1.05rem;letter-spacing:.04em;font-weight:700;
}
.srchar>h3 small{font-weight:400;font-size:.76rem;color:var(--md-on-surface-variant);letter-spacing:0;}
.srread{padding:12px 16px 14px;border-top:1px solid var(--md-surface-container-high);}
.srread .hd{font-size:.8rem;color:var(--md-on-surface-variant);margin-bottom:8px;line-height:1.7;}
.srread .hd b{color:var(--md-on-surface);font-size:.94rem;letter-spacing:.04em;}
.srread .hd code{font-size:.78rem;}
.srchars{
  background:var(--md-surface-container-low);border-radius:16px;padding:6px 12px 8px;
  font-size:1.2rem;line-height:1.35;letter-spacing:0;font-family:var(--wk);
  display:flex;flex-wrap:wrap;align-items:flex-end;
}
.srchars .sc{display:inline-flex;flex-direction:column;align-items:center;cursor:pointer;padding:0 2px 1px;border-radius:8px;letter-spacing:.13em;transition:background .18s var(--ease-soft),color .18s,transform .18s var(--ease-spring);}
.srchars .sc:active{transform:scale(.94);}
.srchars .sc::before{content:attr(data-py);display:block;height:13px;font-size:.6rem;line-height:13px;color:var(--md-on-surface-variant);font-family:var(--ipa);letter-spacing:0;white-space:nowrap;}
.srchars .sc:hover{background:var(--md-primary-container);}
.srchars .sc.on{background:var(--md-primary);color:#fff;}
.rname{cursor:pointer;border-bottom:1px dashed var(--md-on-surface-variant);transition:background .2s var(--ease-soft),color .2s,border-color .2s;}
a.rname{text-decoration:none;color:inherit;}
.rname:hover{color:var(--md-primary);border-bottom-color:var(--md-primary);}
.rname.on{color:var(--md-primary);border-bottom-color:var(--md-primary);background:var(--md-primary-container);border-radius:6px;}
.cphint{font-size:.8rem;color:var(--md-on-surface-variant);margin:12px 0 0;line-height:1.7;}

/* 字音卡浮窗 */
#chinfo{
  position:fixed;z-index:620;display:none;background:var(--md-surface-container-lowest);
  border:1px solid rgba(194,199,207,.42);border-radius:22px;
  box-shadow:0 18px 46px rgba(16,32,54,.24);padding:12px 16px 14px;
  max-width:min(340px,92vw);color:var(--md-on-surface);
}
#chinfo.on{display:block;animation:pop-in .22s var(--ease-spring) both;}
#chinfo .cih{display:flex;align-items:baseline;gap:9px;padding:0 0 8px;margin-bottom:8px;border-bottom:1px solid var(--md-surface-container-high);}
#chinfo .cih b{font-family:var(--wk);font-size:1.32rem;letter-spacing:.05em;color:var(--md-primary);}
#chinfo .cih span{font-size:.78rem;color:var(--md-on-surface-variant);flex:1;}
#chinfo .cih button{border:0;background:none;color:var(--md-on-surface-variant);font-size:1rem;cursor:pointer;padding:2px 6px;line-height:1;border-radius:999px;}
#chinfo .cih button:hover{background:var(--md-surface-container-high);color:var(--md-on-surface);}
#chinfo .cir+.cir{margin-top:10px;padding-top:10px;border-top:1px dashed rgba(114,119,127,.25);}
#chinfo dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:2px 12px;font-size:.8rem;line-height:1.8;}
#chinfo dt{color:var(--md-on-surface-variant);white-space:nowrap;}
#chinfo dd{margin:0;}
#chinfo code{font-family:var(--ipa);}
.srerr{padding:12px 16px;color:var(--md-on-error-container);background:var(--md-error-container);border-radius:16px;margin:14px 0 0;font-size:.82rem;}

/* 近韻相押表 */
.nearhelp{margin:15px auto 0;max-width:900px;border:1px solid rgba(194,199,207,.36);border-radius:18px;background:var(--md-surface-container-low);}
.nearhelp>summary{cursor:pointer;padding:10px 16px;font-size:.82rem;color:var(--md-primary);font-weight:700;list-style:none;}
.nearhelp>summary::-webkit-details-marker{display:none;}
.nearhelp>summary::before{content:"▶ ";display:inline-block;font-size:.6em;color:var(--md-primary);transition:transform .28s var(--ease-spring);transform-origin:center;}
.nearhelp[open]>summary::before{transform:rotate(90deg);}
.nearhelp[open]>summary{border-bottom:1px solid var(--md-surface-container-high);}
.nearhelp>div{padding:12px 18px 16px;font-size:.8rem;line-height:1.9;color:var(--md-on-surface-variant);}
.nearhelp[open]>div{animation:details-in .28s var(--ease-soft) both;}
.nearhelp>div b{color:var(--md-on-surface);}
.nearhelp>div p{margin:0 0 8px;}
.nearhelp>div p:last-child{margin-bottom:0;}
.nearhelp>div ul{margin:4px 0 9px;padding-left:21px;}
.nearhelp>div li{margin:2px 0;}
.nearbox{border:1px solid rgba(194,199,207,.36);border-radius:20px;margin:16px 0 0;overflow:hidden;background:#fff;}
.nearhead{display:flex;align-items:baseline;gap:11px;padding:11px 16px;background:var(--md-surface-container-low);border-bottom:1px solid var(--md-surface-container-high);flex-wrap:wrap;}
.nearhead b{font-size:.92rem;letter-spacing:.04em;}
.nearhead .nn{font-size:.76rem;color:var(--md-on-surface-variant);flex:1;min-width:190px;}
.nearhead button{margin-left:auto;border:0;background:var(--md-surface-container-high);border-radius:999px;padding:6px 14px;font-size:.76rem;font-weight:700;cursor:pointer;color:var(--md-on-surface);white-space:nowrap;transition:background .2s;}
.nearhead button:hover{background:var(--md-primary);color:var(--md-on-primary);}
.nrrow{display:flex;align-items:center;gap:12px;padding:8px 16px;border-top:1px solid var(--md-surface-container-high);flex-wrap:wrap;}
.nrrow:first-child{border-top:0;}
.nrrow label{display:flex;align-items:center;gap:7px;cursor:pointer;}
.nrrow .nrl{font-size:.9rem;letter-spacing:.04em;font-family:var(--wk);}
.nrrow .nrn{font-size:.76rem;color:var(--md-on-surface-variant);}
.nrrow input.nrcb{width:16px;height:16px;cursor:pointer;accent-color:var(--md-primary);margin:0;}
.nrcx{display:block;padding:10px 16px 14px;}
.nrhd{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:8px;}
.nrmx{display:flex;gap:24px;align-items:center;flex-wrap:wrap;}
.cxrow{display:flex;gap:18px;flex-wrap:wrap;}
.cxrow .nrl{font-size:.94rem;}
.nrtip{font-size:.76rem;color:var(--md-on-surface-variant);line-height:1.8;max-width:560px;margin:0;flex:1;min-width:260px;}
.srread.near{background:#fffaf2;}
.srread.near .hd b{color:#5e4512;}
.ntag{font-style:normal;display:inline-block;font-size:.7rem;background:var(--md-tertiary-container);color:var(--md-on-tertiary-container);border-radius:999px;padding:1px 7px;margin-right:7px;letter-spacing:0;}

/* 音系浮窗 */
#phon{
  position:fixed;inset:0;background:rgba(25,28,32,.45);display:none;z-index:500;
  overflow:auto;padding:5vh 16px 48px;
  backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);
}
#phon.on{display:block;}
.phon-panel{
  max-width:830px;margin:0 auto;background:var(--md-surface-container-lowest);border-radius:28px;
  box-shadow:0 24px 64px rgba(16,32,54,.28);padding:28px 34px 30px;position:relative;
  animation:pop-in .34s var(--ease-spring) both;
}
.phon-panel h2{font-size:1.25rem;color:var(--md-primary);margin:0 0 14px;padding:0 60px 10px 0;border-bottom:1px solid var(--md-surface-container-high);letter-spacing:.02em;}
.phon-panel h2::before{display:none;}
.phon-panel>div{font-family:var(--ipa);color:var(--md-on-surface);font-size:.9rem;line-height:1.85;}
.phon-close{
  position:absolute;top:16px;right:16px;width:40px;height:40px;display:grid;place-items:center;
  background:var(--md-surface-container-high);color:var(--md-on-surface-variant);border:0;
  border-radius:50%;cursor:pointer;font-size:0;line-height:0;overflow:hidden;
  transition:background .22s,color .22s,transform .3s var(--ease-spring);
}
.phon-close::before{content:"×";font-size:20px;line-height:1;font-family:var(--wk);}
.phon-close:hover{background:var(--md-primary);color:var(--md-on-primary);transform:rotate(90deg);}

/* ───── Utilities & animation ───── */
.ripple-ink{position:absolute;border-radius:50%;background:currentColor;opacity:.24;transform:scale(0);pointer-events:none;animation:ripple-out .62s var(--ease-emphasized) forwards;}
@keyframes ripple-out{to{transform:scale(1);opacity:0;}}
@keyframes pop-in{from{opacity:0;transform:translateY(10px) scale(.97);}to{opacity:1;transform:none;}}
@keyframes details-in{from{opacity:0;transform:translateY(-5px);}to{opacity:1;transform:none;}}

#tbl-initials{display:block;width:fit-content;max-width:100%;overflow-x:auto;margin:10px auto 8px;}
#i-ini-note{display:table;margin:0 auto!important;text-align:center;}
.tw.tone-wrap{display:block;width:fit-content!important;max-width:100%;overflow-x:auto;margin:14px auto 6px;padding:0;}
.tw.tone-wrap table{width:auto;}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(126px,1fr));gap:10px;}
.phon-btn{
  position:relative;overflow:hidden;
  display:inline-flex;align-items:center;gap:4px;font-family:inherit;font-size:.78rem;font-weight:700;
  padding:4px 14px;border:0;border-radius:999px;vertical-align:middle;
  background:var(--md-secondary-container);color:var(--md-on-secondary-container);
  box-shadow:inset 0 0 0 1px rgba(255,255,255,.4);cursor:pointer;
  transition:background .25s var(--ease-soft),color .25s var(--ease-soft),transform .2s var(--ease-spring),box-shadow .25s;
}
.phon-btn:hover{background:var(--md-primary-container);color:var(--md-on-primary-container);transform:translateY(-1px);box-shadow:var(--shadow-2);}
.phon-btn:active{transform:scale(.96);}
.phon-panel{max-width:920px;}
.phon-tables{display:flex;flex-direction:column;gap:18px;}
.phon-lead,.phon-para,.phon-desc{font-family:var(--ipa);font-size:.9rem;line-height:1.85;color:var(--md-on-surface);white-space:pre-wrap;margin:0;}
.phon-desc{font-size:.84rem;color:var(--md-on-surface-variant);}
.phon-sec h3{font-size:1rem;font-weight:700;color:var(--md-primary);margin:0 0 8px;letter-spacing:.03em;display:flex;align-items:center;gap:8px;}
.phon-sec h3::before{content:"";width:8px;height:8px;border-radius:50%;flex:none;background:var(--md-primary);box-shadow:0 0 0 3px rgba(45,95,139,.14);}
.phon-scroll{overflow-x:auto;border:1px solid rgba(194,199,207,.36);border-radius:18px;background:var(--md-surface-container-lowest);-webkit-overflow-scrolling:touch;}
.phon-table{width:100%;border-collapse:separate;border-spacing:0;font-family:var(--wk);font-size:.88rem;line-height:1.7;}
.phon-table td{padding:8px 12px;border-bottom:1px solid var(--md-surface-container-high);border-right:1px solid var(--md-surface-container-high);text-align:center;vertical-align:middle;white-space:nowrap;}
.phon-table tr:last-child td{border-bottom:0;}
.phon-table td:last-child{border-right:0;}
.phon-table tr:nth-child(even) td{background:rgba(240,243,250,.55);}
.phon-table.phon-grid td{font-family:var(--ipa);}
.phon-table.phon-tone td:first-child,.phon-table.phon-sandhi td:first-child,.phon-table.phon-diac td:first-child,.phon-table.phon-simp td:first-child{font-weight:700;color:var(--md-primary);}
.phon-table.phon-sandhi td:last-child,.phon-table.phon-diac td:last-child,.phon-table.phon-simp td:last-child{text-align:left;white-space:normal;color:var(--md-on-surface-variant);font-size:.84rem;}
.phon-table.phon-simp td:last-child{color:var(--md-on-surface);}
.phon-table.phon-notes td{border:0;text-align:left;white-space:normal;padding:7px 10px;vertical-align:top;font-size:.86rem;line-height:1.75;}
.phon-table.phon-notes td.phon-num{width:2em;text-align:right;color:var(--md-primary);font-weight:700;white-space:nowrap;padding-right:4px;}
.phon-table.phon-notes tr:nth-child(even) td{background:transparent;}
.phon-table.phon-notes tr+tr td{border-top:1px dashed rgba(114,119,127,.2);}


/* ───── 音系總覽：聲母表 + 聲調表並排 ───── */
.phon-overview>.stats{margin:0 0 14px;}
.phon-pair{display:grid;grid-template-columns:1fr 1fr;gap:16px;align-items:stretch;}
.phon-card{
  background:var(--md-surface-container-lowest);border:1px solid rgba(194,199,207,.36);
  border-radius:26px;padding:18px 20px 18px;min-width:0;display:flex;flex-direction:column;
  box-shadow:0 10px 30px rgba(27,52,84,.08), 0 1px 3px rgba(27,52,84,.05);
}
.phon-card h3.subcls{margin:0 0 12px;background:var(--md-primary-container)!important;color:var(--md-on-primary-container);}
.phon-card h2{margin:0 0 12px;font-size:1.12rem;}
.phon-card #tbl-initials{
  display:block;width:100%;max-width:100%;margin:0;border:0;border-radius:0;
  box-shadow:none;background:transparent;overflow-x:auto;
}
.phon-card #tbl-initials table.itbl{width:100%;}
.phon-card #tbl-initials td{padding:9px 7px;}
.phon-card #tbl-initials span.iname{font-size:1.04rem;}
.phon-card #tbl-initials span.ilab{font-size:.86rem;}
.phon-card #tbl-initials td.iwei{padding:7px 9px;font-size:.86rem;}
.phon-card #tbl-initials tr.iznote td{font-size:.86rem;padding:9px;line-height:1.65;}
.phon-card #i-ini-note{margin:12px auto 0!important;display:table;text-align:center;font-size:.82rem;}
.phon-card .tw.tone-wrap{
  display:block;width:100%!important;max-width:100%;margin:0;border:0;border-radius:0;
  box-shadow:none;background:transparent;overflow-x:auto;padding:0;
}
.phon-card .tone-wrap table{width:100%!important;}
.phon-card #i-tonetable th,.phon-card #i-tonetable td{font-size:.96rem;padding:9px 12px;}
.phon-card .broadnote{margin:12px 0 0;font-size:.82rem;border-radius:16px;}
.phon-overview>.prose{margin-top:16px;}

/* ───── Responsive ───── */
@media (min-width:1000px) and (max-width:1279px){
  h1{min-height:3.4em;}
}
@media (max-width:999px){
  header.top{
    grid-template-columns:minmax(0,1fr);
    grid-template-areas:"title" "topbar" "intro" "sub" "tools";
    justify-items:center;gap:8px;padding:8px 0 20px;text-align:center;
  }
  h1{font-size:clamp(1.55rem,4vw,2.05rem);min-height:3.4em;}
  .topbar{justify-self:center;justify-content:center;}
  .phonintro{min-height:calc(1.75em * 2 + 2px);}
  .sub{justify-self:center;font-size:.82rem;min-height:calc(1.6em * 2 + 10px);text-align:center;}
  .tools{justify-self:stretch;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;}
  .tools button{min-height:44px;}
  #i-pf-hint{min-height:calc(1.65em * 2);}
  section.posfind .sameform{gap:8px;}
  .pfrow{gap:4px 10px;}
  .pfpos{min-width:0;flex:1 0 100%;}
}
@media (max-width:860px){
  .phon-pair{grid-template-columns:1fr;}
  h1{min-height:4.2em;}
  .phonintro{min-height:calc(1.75em * 2 + 2px);}
  .sub{min-height:calc(1.6em * 3 + 10px);}
}
@media (max-width:720px){
  .wrap{padding:8px 14px 48px;}
  header.top{padding:6px 0 18px;gap:8px;}
  h1{font-size:clamp(1.1rem,5.2vw,1.7rem);letter-spacing:.03em;min-height:3.3em;}
  h1 small{font-size:.52em;}
  .pill-btn{font-size:.78rem;padding:8px 13px;}
  .lang-menu button{padding:8px 13px;font-size:.82rem;}
  .phonintro{font-size:.78rem;min-height:calc(1.75em * 2 + 4px);}
  .sub{font-size:.76rem;padding:4px 12px;border-radius:18px;min-height:calc(1.6em * 2 + 10px);}
  .tools button{font-size:.78rem;padding:6px 10px;height:66px;min-height:0;}
  #i-pf-hint{min-height:calc(1.65em * 2);}
  section.posfind{padding:16px 14px 12px;border-radius:24px;}
  .sameform input{font-size:.94rem;padding:10px 16px;}
  .sameform button{font-size:.84rem;padding:10px 20px;min-width:0;}
  h2{font-size:1.08rem;margin:22px 0 10px;}
  h3.subcls{font-size:.9rem;padding:6px 13px;}
  .phon-card{padding:14px 12px;border-radius:22px;}
  .stat{padding:8px 12px;min-width:96px;}
  .prose{padding:14px 14px 14px 30px;font-size:.84rem;border-radius:20px;}
  .tw{border-radius:18px;}
  table.fenyun th,table.fenyun td,table.units th,table.units td{font-size:.76rem;padding:5px 6px;}
  .rh{border-radius:20px;}
  .rh-head{padding:10px 12px;gap:6px 8px;}
  .rh-name{font-size:.94rem;}
  .rh-body{padding:0 10px;}
  .rh.on>.rh-body{padding:10px 10px 6px;}
  .samebox,.mbox,.phon-panel{border-radius:24px;}
  .samehead,.mhead{padding:13px 14px;}
  .samebody,.mbody{padding:16px 14px 20px;}
  .phon-panel{padding:22px 18px 24px;}
  .phon-panel h2{font-size:1.1rem;}
  .phon-table{font-size:.82rem;}
  .phon-table td{padding:6px 8px;}
  .phon-lead,.phon-para,.phon-desc{font-size:.84rem;}
  .srchar{border-radius:18px;}
  .srchar>h3{padding:9px 13px;font-size:.96rem;}
  .srread{padding:10px 12px 12px;}
  .srchars{font-size:1.05rem;padding:5px 8px 7px;border-radius:14px;}
  footer{font-size:.74rem;}
}
@media (max-width:660px){
  h1{min-height:4.1em;}
  .phonintro{min-height:calc(1.75em * 3);}
  .sub{min-height:calc(1.6em * 3 + 10px);}
}
@media (max-width:540px){
  .phonintro{min-height:calc(1.75em * 4);}
}
@media (max-width:470px){
  .sub{min-height:calc(1.6em * 4 + 10px);}
  #i-pf-hint{min-height:calc(1.65em * 3);}
}
@media (max-width:460px){
  h1{min-height:4.1em;}
}
@media (max-width:440px){
  .sub{min-height:calc(1.6em * 5 + 10px);}
}
@media (max-width:420px){
  h1{min-height:5.4em;}
}
@media (max-width:380px){
  .wrap{padding:6px 10px 40px;}
  h1{font-size:clamp(1rem,4.9vw,1.5rem);min-height:4.3em;}
  .lang-menu button{padding:7px 10px;font-size:.76rem;}
  .pill-btn{font-size:.74rem;padding:7px 10px;}
  .sub{font-size:.72rem;}
}
@media (max-width:370px){
  h1{min-height:4.3em;}
}
@media (max-width:340px){
  #i-pf-hint{min-height:calc(1.65em * 4);}
  #i-pf-only{min-height:calc(1.65em * 2);}
  .tools button{height:70px;}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.001ms !important;animation-iteration-count:1 !important;transition-duration:.001ms !important;scroll-behavior:auto !important;}
}

"""

# ---------------- 字體：霞鶩文楷（自託管 woff2 分片） ----------------
# make_font.py 產出 fonts/*.woff2 與 font_report.json；此處依報告生成 @font-face。
#
# 三片的 unicode-range 都是「精確」的（由各檔自身 cmap 壓縮而成，彼此不重疊）：
#   wk-ui   首屏就要用到的字        —— 訪客第一個下載的就是這一片
#   wk-dict 展開韻圖／開彈窗才用到的字 —— 使用者真的展開某個韻時才下載
#   wk-ext  霞鶩文楷收的全部 CJK 字形 —— 只有出現前兩片沒有的字時才會下載
# 精確範圍的好處：霞鶩文楷根本沒有的字（本頁有 104 個擴展 B 生僻字、2 個上游 PUA 佔位字）
# 不會誤觸 wk-ext，瀏覽器會直接交給系統字型，省掉 5 MB 的無謂下載。
FONT_FACES = []
_rep = os.path.join(HERE, "font_report.json")
if os.path.exists(_rep):
    for _it in json.load(open(_rep, encoding="utf-8")):
        # local() 優先：若使用者電腦已安裝霞鶩文楷就直接用，不必下載
        FONT_FACES.append(
            '@font-face{font-family:"%s";font-style:normal;font-weight:400;'
            'font-display:swap;src:local("LXGW WenKai"),local("霞鶩文楷"),'
            'url("fonts/%s?v=1530b") format("woff2");unicode-range:%s}'
            % (_it["family"], _it["file"], ",".join(_it["range"])))
FONTFACE_CSS = "\n".join(FONT_FACES)

# 字體棧：霞鶩文楷（兩片）放最前，其後接完整字集（回退）；
# 再後面接幾個「系統自帶、專門收擴展 B 區」的字型名稱，讓霞鶩文楷缺的生僻字也能好好顯示，
# 最後才是通用的宋體／襯線字族。
_EXTB = ('"SimSun-ExtB","MingLiU-ExtB","MiSans L3","I.Ming",'
         '"HanaMinB","BabelStone Han",')
FONT_VARS = """
:root{
--wk:"LXGW WenKai","LXGW WenKai Fallback",%s"Songti SC","Source Han Serif SC","Noto Serif CJK SC",Georgia,"SimSun",serif;
--ui:"LXGW WenKai","LXGW WenKai Fallback",%ssystem-ui,-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;
--ipa:"LXGW WenKai","LXGW WenKai Fallback",Georgia,"Times New Roman",serif;
--mono:"LXGW WenKai","LXGW WenKai Fallback","SFMono-Regular",Consolas,"Courier New",monospace}
""" % (_EXTB, _EXTB)
_STACK_MAP = [
    ('"Songti SC","Source Han Serif SC","Noto Serif CJK SC",Georgia,"SimSun",serif', 'var(--wk)'),
    ('"Songti SC","SimSun",serif', 'var(--wk)'),
    ('system-ui,-apple-system,"Segoe UI","Microsoft YaHei",sans-serif', 'var(--ui)'),
    ('system-ui,-apple-system,"Segoe UI",sans-serif', 'var(--ui)'),
    ('"SFMono-Regular",Consolas,monospace', 'var(--mono)'),
    ('Georgia,serif', 'var(--ipa)'),
]
for _a, _b in _STACK_MAP:
    CSS = CSS.replace(_a, _b)
CSS = FONTFACE_CSS + "\n" + FONT_VARS + CSS

# ---------------- 首訪語言自動判定 ----------------
LANGDETECT = r"""
/* 首訪語言自動判斷：手選（localStorage 或 ?lang=） > 瀏覽器語言 > IP 歸屬地 > 英文兜底。
   單頁站，直接 setLang 切換，不產生跳轉。 */
(function () {
  var KEY = 'wugniu-yuntu-lang';
  var REGIONS = { wu: ['CN', 'HK', 'MO', 'TW'], ja: ['JP'] };
  var GEO = 'https://api.country.is/';
  var GEO_ALT = 'https://www.cloudflare.com/cdn-cgi/trace';
  var LANGS = { wu: 1, en: 1, ja: 1 };
  var setter = null, pending = null, manual = false, done = false;

  function saved() { try { var v = localStorage.getItem(KEY); return LANGS[v] ? v : null; } catch (e) { return null; } }
  function toLang(c) {
    c = String(c || '').toUpperCase();
    for (var k in REGIONS) { if (REGIONS[k].indexOf(c) >= 0) return k; }
    return 'en';
  }
  function apply(l) {
    if (!l || !LANGS[l]) return;
    if (!setter) { pending = l; return; }
    if (done) return;
    done = true; setter(l);
  }
  function fixed() { return done || !!pending; }

  var forced = null;
  try {
    var q = /[?&]lang=([a-z]+)/i.exec(location.search);
    if (q) {
      forced = q[1].toLowerCase();
      if (forced === 'auto') { try { localStorage.removeItem(KEY); } catch (e) {} forced = null; }
    }
  } catch (e) {}
  if (forced && LANGS[forced]) { manual = true; apply(forced); }

  /* 本機開啟、本機預覽不自動判斷 */
  var H = location.hostname;
  var online = location.protocol !== 'file:' && H && H !== 'localhost' && H !== '127.0.0.1' && H !== '::1';
  /* 爬蟲維持頁面預設（漢語），免得搜尋引擎收錄到英文版 */
  var isBot = /bot|crawler|spider|slurp|yandex|baiduspider|googlebot|bingbot/i.test(navigator.userAgent || '');

  if (!fixed() && !manual && online && !isBot) {
    var pick = saved();
    if (pick) { manual = true; apply(pick); }
    if (!fixed()) {
      var ls = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language || ''];
      for (var i = 0; i < ls.length && !fixed(); i++) {
        var l = String(ls[i] || '').toLowerCase();
        if (/^zh(-|$)/.test(l)) apply('wu');
        else if (/^ja(-|$)/.test(l)) apply('ja');
        else if (/^en(-|$)/.test(l)) apply('en');
      }
    }
    if (!fixed()) {
      var giveUp = function () { if (!manual) apply('en'); };
      var alt = function () {
        try {
          var y = new XMLHttpRequest();
          y.open('GET', GEO_ALT, true); y.timeout = 1500;
          y.onload = function () {
            if (manual) return;
            var mm = /(?:^|\n)loc=([A-Za-z]{2})/.exec(y.responseText || '');
            apply(mm ? toLang(mm[1]) : 'en');
          };
          y.onerror = y.ontimeout = giveUp; y.send();
        } catch (e) { giveUp(); }
      };
      try {
        var x = new XMLHttpRequest();
        x.open('GET', GEO, true); x.timeout = 1500;
        x.onload = function () {
          if (manual) return;
          try { apply(toLang(JSON.parse(x.responseText).country)); } catch (e) { alt(); }
        };
        x.onerror = x.ontimeout = alt; x.send();
      } catch (e) { alt(); }
    }
  }

  window.__yuntuLang = {
    ready: function (fn) {
      setter = fn;
      if (pending) { var p = pending; pending = null; apply(p); return true; }
      return done;
    },
    pick: function (l) { manual = true; done = true; try { localStorage.setItem(KEY, l); } catch (e) {} }
  };
})();
"""

JS = r"""
var SCHEME = JSON.parse(document.getElementById('scheme').textContent);
var SNAP   = JSON.parse(document.getElementById('snapshot').textContent);
var I18N   = JSON.parse(document.getElementById('i18n').textContent);
var GLOSS  = JSON.parse(document.getElementById('gloss').textContent);

function esc(s){return String(s).replace(/[&<>"]/g,function(c){
  return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}

/* ---------- 三語 ---------- */
var LANG = 'wu';
function t(k){
  var d = I18N[LANG] || {};
  return (d[k] !== undefined) ? d[k] : (I18N.wu[k] !== undefined ? I18N.wu[k] : k);
}
function n(k, o){
  return t(k).replace(/\{(\w+)\}/g, function(m, x){
    return (o && o[x] !== undefined) ? o[x] : m;
  });
}
var LANG_LABEL = {wu:'lang_wu', en:'lang_en', ja:'lang_ja'};
function langLabel(l){ return t(LANG_LABEL[l]); }

/* 把 [[读音, 代表字], …] 排成「讀音「字」」並以該語言的頓號相連 */
function sylList(list){
  var op = (LANG === 'en') ? ' ' : '「', cl = (LANG === 'en') ? '' : '」';
  return list.map(function(x){
    return '<code>'+esc(x[0])+'</code>' + (x[1] ? op+esc(x[1])+cl : '');
  }).join(t('list_sep'));
}

/* 霞鶩文楷缺 U+1D5D（ᵝ）與 U+1DBD（ᶽ）兩個修飾字母。
   早期版本把它們換成 β／ɐ 呈現，導致韻母 i 顯示成 [iʐ]、[iɐ] 之類，
   與音系表的 [iᶽ] 不符。現在保留原字符，只縮小成上標顯示，
   並由 .mod 的 font-family 回退到系統中含這些字形的字體。 */
var MODMAP = {'\u1d5d':'ᵝ', '\u1dbd':'ᶽ'};
function coreCell(v){
  /* 韻基欄。兩讀的韻（雪 iɪʔ~ieʔ）顯示完整的兩讀，
     讀者一眼看得出這個韻母有兩個值；其餘韻就是單值。 */
  return '['+esc(v)+']';
}
function plainMod(s){
  /* 不再在此替換 ᵝ/ᶽ——保留原字符，交由 fixMods 統一包成 .mod（縮小上標）。
     以前在這裡換成 β/全尺寸 ʐ，導致查詢結果與字音卡顯示 [iʐ] 而非 [iᶽ]。 */
  return String(s);
}
function fixMods(root){
  if (!root) root = document.body;
  var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), list=[], n_;
  while ((n_ = w.nextNode())){
    var p = n_.parentNode; if (!p) continue;
    var tag = p.nodeName;
    if (tag==='SCRIPT'||tag==='STYLE'||tag==='TITLE') continue;
    if (/\u1d5d|\u1dbd/.test(n_.nodeValue)) list.push(n_);
  }
  list.forEach(function(node){
    var s = node.nodeValue, frag = document.createDocumentFragment(), buf='', i, c, sp;
    for (i=0;i<s.length;i++){
      c = s.charAt(i);
      if (MODMAP[c] !== undefined){
        if (buf){ frag.appendChild(document.createTextNode(buf)); buf=''; }
        sp = document.createElement('span'); sp.className='mod';
        sp.textContent = MODMAP[c]; frag.appendChild(sp);
      } else buf += c;
    }
    if (buf) frag.appendChild(document.createTextNode(buf));
    node.parentNode.replaceChild(frag, node);
  });
}

/* ---------- 音節解析 ---------- */
var FINALS = {}; SCHEME.finals.forEach(function(f){FINALS[f]=1;});
var PAL = SCHEME.pal_map, ZERO = SCHEME.zero_map, PLAIN = SCHEME.plain;
var PAL_INIS = ['chi','shi','ci','ji'];
var HU_ORDER = SCHEME.hu_order;
var HU_KEY = {'開':'hu_kai','合':'hu_he','齊':'hu_qi','撮':'hu_cuo','特':'hu_te'};
var HU_GROUP = {};                    /* 韻 -> 陰聲/陽聲/入聲/特例 */
SCHEME.groups.forEach(function(g, gi){
  var nm = {'唇音':'grp_唇音','舌音':'grp_舌音','牙音':'grp_牙音',
            '腭音':'grp_腭音','齒音':'grp_齒音','喉音':'grp_喉音'}[g[0]] || g[0];
  SCHEME.groups[gi] = [nm, g[1]];
});
function huFull(hu){ return t(HU_KEY[hu]) + (hu==='特' ? '' : t('hu_suffix')); }
function huShort(hu){ var s = t(HU_KEY[hu]); return LANG==='en' ? s : s.charAt(0); }
var RH = SCHEME.rhymes;
/* 調類一律由 scheme.json 推出，不再手寫，免得數字跟實際調數脫節 */
var TONES_ALL = Object.keys(SCHEME.tone_info);
var TONES_SHU = SCHEME.shu_tones, TONES_RU = SCHEME.ru_tones;

/* 韵母 -> [韵序, 呼] */
var SLOT = {};
RH.forEach(function(rh, ri){
  rh.hus.forEach(function(h){
    h.finals.forEach(function(f){ SLOT[f.final] = [ri, h.hu]; });
  });
});

function parseSyl(s){
  if (s==='m'||s==='n'||s==='ng') return ['', s];
  for (var i=0;i<PAL_INIS.length;i++){
    var p=PAL_INIS[i];
    if (s.indexOf(p)===0){ var r=s.slice(p.length); return [p, PAL[r]!==undefined?PAL[r]:r]; }
  }
  for (var j=0;j<PLAIN.length;j++){
    var q=PLAIN[j];
    if (s.indexOf(q)===0) return [q, s.slice(q.length)];
  }
  if (ZERO[s]!==undefined) return ['', ZERO[s]];
  if (FINALS[s]) return ['', s];
  return null;
}

/* ---------- 两种数据源 -> 统一的小韵表 ---------- */
var CELLS = [], CELLKEY = {};
var META = {chars:0, records:0, syllables:0, skipped:0};

function addReading(syl, tone, ipa, ch){
  var p = parseSyl(syl);
  if (!p) { META.skipped++; return; }
  var ini=p[0], fin=p[1], slot=SLOT[fin];
  if (!slot) { META.skipped++; return; }
  var key = slot[0]+'|'+slot[1]+'|'+fin+'|'+ini+'|'+tone;
  var c = CELLKEY[key];
  if (!c){
    c = {ri:slot[0], hu:slot[1], fin:fin, ini:ini, tone:tone,
         ipa:[], chars:[], syl:syl+tone};
    CELLKEY[key]=c; CELLS.push(c);
  }
  if (c.ipa.indexOf(ipa)<0) c.ipa.push(ipa);
  if (ch && c.chars.indexOf(ch)<0) c.chars.push(ch);
}

function loadFromSnapshot(){
  CELLS=[]; CELLKEY={};
  META = {chars:SNAP.chars, records:SNAP.records, syllables:SNAP.syllables||0, skipped:0,
          untone:SNAP.untone||[], words:SNAP.words||[], strings:SNAP.strings||0};
  SNAP.cells.forEach(function(row){
    var ini=row[0], fin=row[1], tone=row[2], ipa=row[3], chars=row[4];
    var slot=SLOT[fin]; if(!slot) return;
    /* 聲母尾與韻首都是 i 時（如 shi＋io、tshi＋i）只留一個，否則會拼出 shiio1 這類非法音節 */
    var sylBase = ini + fin;
    if (ini && fin && ini.charAt(ini.length-1) === fin.charAt(0)) sylBase = ini + fin.slice(1);
    var c = {ri:slot[0], hu:slot[1], fin:fin, ini:ini, tone:tone,
             ipa:[ipa], chars:Array.from(chars), syl:sylBase+tone};
    CELLKEY[slot[0]+'|'+slot[1]+'|'+fin+'|'+ini+'|'+tone]=c; CELLS.push(c);
  });
  META.cells = CELLS.length;
  META.single = META.syllables + META.untone.length;
}

/* 读音串去重后分三类：单音节带调（＝格位）／单音节无调／非单音节。
   无调与非单音节的条目单独收起来，供补充说明逐条列出。 */
function finishMeta(){
  var all = Object.keys(META.strSeen), unt=[], wrd=[];
  META.strings = all.length;
  all.forEach(function(s){
    var chars = META.strChars[s].join(''), mm = /^(.*?)([0-9])$/.exec(s);
    if (!mm) unt.push([s, chars]);
    else {
      var p = parseSyl(mm[1]);
      if (!p || !SLOT[p[1]]) wrd.push([s, chars]);
    }
  });
  function bySyl(a,b){ return a[0] < b[0] ? -1 : (a[0] > b[0] ? 1 : 0); }
  META.untone = unt.sort(bySyl); META.words = wrd.sort(bySyl);
  META.single = META.syllables + META.untone.length;
}

function loadFromLive(db){
  CELLS=[]; CELLKEY={};
  /* 口径同 build_data：多字条目不算「字」，收字／读音／合法音节只看单字条目。 */
  var single = db.filter(function(r){ return Array.from(String(r.character||'')).length === 1; });
  META = {chars:single.length, records:0, syllables:0, skipped:0,
          strSeen:{}, strChars:{}, baseSyl:{}};
  single.forEach(function(rec){
    var ch = rec.character, ms = rec.meaning || [];
    META.records += ms.length;
    ms.forEach(function(m){
      var s = String(m[0]);
      META.baseSyl[s.replace(/[0-9]$/, '')] = 1;
      if (META.strSeen[s] === undefined){ META.strSeen[s]=1; META.strChars[s]=[]; }
      if (META.strChars[s].indexOf(ch) < 0) META.strChars[s].push(ch);
      var mm = /^(.*?)([0-9])$/.exec(s);
      if (!mm) { META.skipped++; return; }
      addReading(mm[1], mm[2], m[1]||'', ch);
    });
  });
  META.syllables = Object.keys(META.baseSyl).length;
  META.cells = CELLS.length;
  finishMeta();
}

/* ---------- 代表字：按小韵字数升序贪心分配，尽量不重复 ---------- */
function assignReps(){
  /* 指定代表字：與 build_data.py 的 REP_OVERRIDE 保持一致 */
  var REP_OVERRIDE = {"yin2":"寅","bi2":"鈹","pin3":"餅","ho1":"花",'gue6':'愧', 'jiu6':'跪', 'ji6':'忌', 'tsoe3':'展', 'seu3':'溲', 'faon5':'放', 'shie1':'掀', 'tsen1':'爭', 'i3':'匽', 'zoq8':'璹'};
  var order = CELLS.slice().sort(function(a,b){return a.chars.length-b.chars.length;});
  var used = {};
  for (var _k in REP_OVERRIDE) used[REP_OVERRIDE[_k]] = 1;
  order.forEach(function(c){
    var rep = null;
    for (var i=0;i<c.chars.length;i++) if(!used[c.chars[i]]){rep=c.chars[i];break;}
    if (rep===null) rep = c.chars[0] || '';
    c.rep = rep; used[rep]=1;
  });
  CELLS.forEach(function(c){ if(!c.rep) c.rep = c.chars[0]||''; });
  CELLS.forEach(function(c){
    var v = REP_OVERRIDE[c.syl];
    if (v && c.chars.indexOf(v) >= 0) c.rep = v;
  });
}

/* ---------- 呼位（韵 × 呼）索引 ---------- */
var UNIT = [];
function buildUnits(){
  UNIT = [];
  RH.forEach(function(rh, ri){
    rh.hus.forEach(function(h){
      var cells = CELLS.filter(function(c){return c.ri===ri && c.hu===h.hu;});
      var seen = {}, chars = [];
      cells.forEach(function(c){
        c.chars.forEach(function(x){ if(!seen[x]){seen[x]=1; chars.push(x);} });
      });
      UNIT.push({ri:ri, hu:h.hu, fin:h.finals[0].final, ipa:h.finals[0].ipa,
                 cells:cells, chars:chars, nSys:cells.length, nChar:chars.length});
    });
  });
}
function unitOf(ri,hu){
  for (var i=0;i<UNIT.length;i++) if(UNIT[i].ri===ri && UNIT[i].hu===hu) return UNIT[i];
  return null;
}
function huCount(){
  var c = {}; UNIT.forEach(function(u){ c[u.hu] = (c[u.hu]||0) + 1; }); return c;
}

/* ---------- 韻目名稱與中古來源 ---------- */
function rhName(rh){ return rh.name + t('word_rhyme'); }
function glossOf(ri){
  var g = GLOSS[LANG];
  return (g && g[ri]) ? g[ri] : RH[ri].src;
}

/* ---------- 静态骨架文字 ---------- */
function renderChrome(){
  document.title = t('page_title');
  document.getElementById('i-h1').innerHTML = t('h1')
    + ' <small>' + t('tagline') + '</small>';
  document.getElementById('i-based').innerHTML = n('based_on', {
    dict: '<a href="'+SCHEME.dict_url+'" target="_blank">'+esc(t('link_dict'))+'</a>',
    rime: '<a href="https://github.com/SiqYin/wugniu_suwu" target="_blank">'+esc(t('link_rime'))+'</a>',
    chars: META.chars, records: META.records, syll: META.syllables
  });

  document.getElementById('btnSame').textContent = t('btn_same');
  document.getElementById('btnSong').textContent = t('btn_song');
  document.getElementById('i-phonintro').innerHTML = t('phon_intro');
  document.getElementById('btnSync').textContent = t('btn_sync');
  document.getElementById('btnAll').textContent  = ALLOPEN ? t('btn_collapse') : t('btn_expand');
  document.getElementById('btnTop').textContent  = t('btn_top');
  document.getElementById('btnE').textContent    = hideEmpty ? t('btn_show') : t('btn_hide');
  /* 語言選單的三個名稱一律用同一個詞表（漢語／English／日本語），
     不管當前介面是哪一語，選項名稱都保持不變。 */
  document.getElementById('langMenu').querySelectorAll('button[data-lang]').forEach(function(b){
    b.textContent = langLabel(b.dataset.lang);
  });

  document.getElementById('i-sec-overview').textContent = t('sec_overview');
  document.getElementById('i-sec-rhymes').textContent   = t('sec_rhymes');
  document.getElementById('i-sec-units').textContent    = t('sec_units');
  document.getElementById('i-sec-yuntu').textContent    = t('sec_yuntu');
  document.getElementById('i-sec-bars').textContent     = t('sec_bars');
  document.getElementById('i-sec-notes').textContent    = t('sec_notes');
  document.getElementById('i-ini-title').textContent    = t('ini_title');
  document.getElementById('i-tone-title').textContent   = t('tone_title');
  document.getElementById('i-ini-note').textContent     = n('ini_24_note', {n: SCHEME.initial_order.length});
  renderPfChrome();

  function stat(v, label){ return '<div class="stat"><b>'+v+'</b><span>'+esc(label)+'</span></div>'; }
  document.getElementById('i-stats').innerHTML =
      stat(SCHEME.initial_order.length, t('st_initials'))
    + stat(SCHEME.finals.length, t('st_finals'))
    + stat(RH.length, t('st_rhymes'))
    + stat(UNIT.length, t('st_units'))
    + stat(TONES_ALL.length, n('st_tones', {shu: TONES_SHU.length, ru: TONES_RU.length}))
    + stat(META.syllables, t('st_cells'));

  /* 聲調表 */
  document.getElementById('i-tonetable').innerHTML =
    '<thead><tr><th>'+esc(t('th_no'))+'</th><th>'+esc(t('th_cls'))+'</th>'
    + '<th>'+esc(t('th_val'))+'</th><th>'+esc(t('th_kind'))+'</th></tr></thead><tbody>'
    + TONES_ALL.map(function(tn){
        var info = SCHEME.tone_info[tn], shu = info[2]==='舒';
        return '<tr><td class="num">'+tn+'</td><td>'+esc(t('tone_'+tn))+'</td>'
          + '<td class="ipa">'+info[1]+'</td><td style="background:'
          + (shu?'#e8f0f8':'#fdeeea')+'">'+esc(shu?t('kind_shu'):t('kind_ru'))+'</td></tr>';
      }).join('') + '</tbody>';
  document.getElementById('i-tonenote').textContent = n('tone_note', {total: TONES_ALL.length});

  /* 音系總覽要點 */
  var hc = huCount();
  var ovv = {rhymes:RH.length, units:UNIT.length, syll:META.syllables, chars:META.chars,
             strings:META.strings, n_untone:META.untone.length, n_word:META.words.length,
             n_single:META.single,
             list_untone:sylList(META.untone), list_word:sylList(META.words),
             n_kai:hc['開']||0, n_he:hc['合']||0, n_qi:hc['齊']||0,
             n_cuo:hc['撮']||0, n_te:hc['特']||0, btn_expand:t('btn_expand')};
  document.getElementById('i-ovlist').innerHTML =
    ['ov1','ov2','ov3','ov3b','ov4','ov5','ov6','ov7','ov8','ov9']
      .map(function(k){ return '<li>'+n(k, ovv)+'</li>'; }).join('');

  document.getElementById('i-rt-note').innerHTML = t('rt_note');
  document.getElementById('i-ut-note').innerHTML = t('ut_note');
  document.getElementById('i-yt-note').innerHTML = n('ov9', ovv);
  document.getElementById('i-barsnote').textContent = t('bars_note');

  document.getElementById('i-notelist').innerHTML =
    ['n2','n3','n4','n5','n6','n7','n8','n9']
      .map(function(k){ return '<p>'+n(k, ovv)+'</p>'; }).join('');

  document.getElementById('i-footer').innerHTML = n('footer', {
    rhymes: RH.length, units: UNIT.length, finals: SCHEME.finals.length,
    link: '<a href="'+SCHEME.dict_url+'?lang='+LANG+'" target="_blank">'+esc(t('link_dict'))+'</a>'
  });

}

/* ---------- 表格按钮 ---------- */
function cntBtn(ri,hu,label){
  return '<button class="cnt" data-ri="'+ri+'" data-hu="'+hu+'">'+esc(label)+'</button>';
}
function sysBtn(ri,hu,label){
  return '<button class="sys" data-ri="'+ri+'" data-hu="'+hu+'">'+esc(label)+'</button>';
}
function unitBtns(ri,hu,u){
  return sysBtn(ri,hu,u.nSys+' '+t('word_sys')) + cntBtn(ri,hu,u.nChar+' '+t('word_chars'));
}

function renderRhymeTable(){
  var rows = [], lastBroad = null;
  RH.forEach(function(rh, ri){
    var broad = rh.cls==='入聲韻' ? '入' : (rh.cls==='特例韻' ? '特' : '舒');
    if (broad !== lastBroad){
      lastBroad = broad;
      rows.push('<tr class="div"><td colspan="12">'
        + esc(t({'舒':'div_shu','入':'div_ru','特':'div_te'}[broad])) + '</td></tr>');
    }
    var cells='', nSys=0, nChar=0, nHu=0;
    HU_ORDER.forEach(function(hu){
      var u = unitOf(ri,hu);
      if (u){
        nHu++; nSys+=u.nSys; nChar+=u.nChar;
        cells += '<td class="yes"><span class="hu-t">'+esc(huFull(hu))+'</span><b>'+u.fin
               + '</b> <span class="ipa">['+u.ipa+']</span>'
               + '<span style="display:block">' + unitBtns(ri,hu,u) + '</span></td>';
      } else cells += '<td class="no">—</td>';
    });
    var clsShort = {'陰聲韻':'cls_yin','陽聲韻':'cls_yang','入聲韻':'cls_ru','特例韻':'cls_te'}[rh.cls];
    var vtag = rh.variant ? '<span class="rd">'+esc(t('rh_variant'))+'</span>' : '';
    rows.push('<tr><th class="rn"><a class="rname" data-ri="'+ri+'" data-ch="'+esc(RH[ri].name)+'" href="#r-'+ri+'">'+esc(rhName(rh))+vtag+'</a></th>'
      + '<td class="core">'+coreCell(rh.core_full)+'</td><td>'+esc(t(clsShort))+'</td>'
      + '<td class="lab">'+esc(rh.name)+'<span class="rd">'+esc(rh.label_read)+'</span></td>'
      + cells + '<td class="num">'+nHu+'</td><td class="num">'+nSys+'</td>'
      + '<td class="num">'+nChar+'</td></tr>');
  });
  document.getElementById('tbl-rhymes').innerHTML =
    '<table class="fenyun"><thead>'
    + '<tr><th rowspan="2">'+esc(t('word_rhyme').trim())+'</th>'
    + '<th rowspan="2">'+esc(t('lbl_core'))+'</th><th rowspan="2">'+esc(t('th_class'))+'</th>'
    + '<th rowspan="2">'+esc(t('rh_label'))+'</th>'
    + '<th colspan="5">'+esc(t('rt_hu4'))
    + '</th><th rowspan="2">'+esc(t('lbl_hu'))+'</th>'
    + '<th rowspan="2">'+esc(t('lbl_sys'))+'</th>'
    + '<th rowspan="2">'+esc(t('lbl_chars'))+'</th></tr>'
    + '<tr>' + HU_ORDER.map(function(h){return '<th>'+esc(huFull(h))+'</th>';}).join('') + '</tr>'
    + '</thead><tbody>' + rows.join('') + '</tbody></table>';
}

function renderUnitTable(){
  var rows = [], lastBroad = null;
  UNIT.forEach(function(u, i){
    var cls = RH[u.ri].cls;
    var broad = cls==='入聲韻' ? '入' : (cls==='特例韻' ? '特' : '舒');
    if (broad !== lastBroad){
      lastBroad = broad;
      rows.push('<tr class="div"><td colspan="9">'
        + esc(t({'舒':'div_shu_short','入':'div_ru_short','特':'div_te_short'}[broad]))
        + '</td></tr>');
    }
    var clsShort = {'陰聲韻':'cls_yin','陽聲韻':'cls_yang','入聲韻':'cls_ru','特例韻':'cls_te'}[cls];
    rows.push('<tr><td class="num">'+(i+1)+'</td>'
      + '<td class="rn"><a class="rname" data-ri="'+u.ri+'" data-ch="'+esc(RH[u.ri].name)+'" href="#r-'+u.ri+'-'+u.hu+'">'+esc(rhName(RH[u.ri]))+'</a></td>'
      + '<td class="core">'+coreCell(RH[u.ri].core_full)+'</td><td>'+esc(t(clsShort))+'</td>'
      + '<td class="hu">'+esc(huFull(u.hu))+'</td><td class="fin">'+u.fin+'</td>'
      + '<td class="ipa">['+u.ipa+']</td>'
      + '<td class="num">'+sysBtn(u.ri,u.hu,u.nSys)+'</td>'
      + '<td class="num">'+cntBtn(u.ri,u.hu,u.nChar)+'</td></tr>');
  });
  document.getElementById('tbl-units').innerHTML =
    '<table class="units"><thead><tr><th>#</th>'
    + '<th>'+esc(t('word_rhyme').trim())+'</th><th>'+esc(t('lbl_core'))+'</th>'
    + '<th>'+esc(t('th_class'))+'</th><th>'+esc(t('lbl_hu'))+'</th>'
    + '<th>'+esc(t('st_finals'))+'</th><th>IPA</th>'
    + '<th>'+esc(t('lbl_sys'))+'</th><th>'+esc(t('lbl_chars'))+'</th></tr></thead>'
    + '<tbody>' + rows.join('') + '</tbody></table>';
}

/* ---------- 韻圖 ---------- */
function toneList(rh){ return (rh.cls==='入聲韻') ? SCHEME.ru_tones : SCHEME.shu_tones; }

function yuntuTable(u){
  var rh = RH[u.ri];
  var tones = toneList(rh);
  var body = [];
  SCHEME.groups.forEach(function(g){
    body.push('<tr class="grp"><th colspan="'+(tones.length+1)+'">'+esc(t(g[0]))+'</th></tr>');
    g[1].forEach(function(ini){
      var tds = [], empty = true;
      tones.forEach(function(tn){
        var c = null;
        for (var i=0;i<u.cells.length;i++)
          if (u.cells[i].ini===ini && u.cells[i].tone===tn){c=u.cells[i];break;}
        if (c){
          empty = false;
          var tip = c.rep+'　'+c.syl+'　['+c.ipa.join('/')+']　'
                  + n('md_n_chars', {n:c.chars.length}) + '：'+c.chars.slice(0,80).join('');
          tds.push('<td class="c" data-tip="'+esc(tip)+'"><span class="ch">'+esc(c.rep)
                 + '</span><span class="py">'+esc((c.syl[0]||'').slice(0,-1))+'</span></td>');
        } else tds.push('<td class="e">·</td>');
      });
      body.push('<tr class="inirow'+(empty?' alle':'')+'"><th class="ini">'+esc(ini||'∅')
        + '<span class="iv">'+SCHEME.initials[ini][2]+'</span></th>'+tds.join('')+'</tr>');
    });
  });
  return '<div class="yt" id="r-'+u.ri+'-'+u.hu+'"><div class="yt-h">'
    + '<span class="yt-t">'+esc(rh.name)+'<i>'+esc(huFull(u.hu))+'</i></span>'
    + '<span class="yt-f">'+u.fin+' <b>['+u.ipa+']</b></span>'
    + '<span class="yt-s">' + unitBtns(u.ri,u.hu,u) + '</span></div>'
    + '<div class="tw"><table class="yuntu"><thead><tr><th class="corner">'
    + esc(t('yt_corner'))+'</th>'
    + tones.map(function(tn){return '<th>'+esc(t('tone_'+tn))+'<span class="pt">'
        + SCHEME.tone_info[tn][1]+'</span></th>';}).join('')
    + '</tr></thead><tbody>'+body.join('')+'</tbody></table></div></div>';
}

function rhymeBlock(rh, ri){
  var nu = rh.hus.length, nSys = 0, nChar = 0;
  rh.hus.forEach(function(h){
    var u = unitOf(ri, h.hu); nSys += u.nSys; nChar += u.nChar;
  });
  var hus = rh.hus.map(function(h){
    var u = unitOf(ri, h.hu);
    return '<span class="rh-hu">'+esc(huFull(h.hu))+' <b>'+u.fin+'</b> [<span class="ipa">'
      + u.ipa + '</span>]</span>';
  }).join('');
  return '<div class="rh" id="rh-'+ri+'">'
    + '<div class="rh-head" data-ri="'+ri+'">'
    + '<span class="rh-caret">▶</span>'
    + '<span class="rh-name"><span class="rname" data-ri="'+ri+'" data-ch="'+esc(rh.name)+'">'+esc(rhName(rh))+'</span></span>'
    + '<span class="rh-meta">'+esc(t('lbl_core'))+' '+coreCell(rh.core_full)+' ・ '
    + esc(t({'陰聲韻':'div_shu_short','陽聲韻':'div_shu_short',
              '入聲韻':'div_ru_short','特例韻':'div_te_short'}[rh.cls]))+' ・ '
    + esc(t('lbl_hu'))+' '+nu+' ・ '+esc(t('lbl_sys'))+' '+nSys
    + ' ・ '+esc(t('lbl_chars'))+' '+nChar+'</span>'
    + '<span class="rh-hus">'+hus+'</span>'
    + '<span class="rh-go">'+esc(t('rh_open'))+' ▼</span>'
    + '</div>'
    + '<div class="rh-body"><div class="rh-inner" id="rhb-'+ri+'"></div></div></div>';
}

/* 韻圖預設收合，展開時才即時繪製 */
var rhOpen = {}, ALLOPEN = false;

function renderRhymeBody(ri){
  var box = document.getElementById('rhb-'+ri);
  if (!box || box.dataset.done === '1') return;
  var rh = RH[ri], html = '';
  rh.hus.forEach(function(h){ html += yuntuTable(unitOf(ri, h.hu)); });
  box.innerHTML = '<p class="rsrc">'+esc(t('rh_label'))+'：<b>'+esc(rh.name)+'</b> ＝ '
    + esc(rh.label_read)+'；'+esc(t('rh_src'))+'：'+esc(glossOf(ri))+'</p>' + html;
  box.dataset.done = '1';
  applyHideEmpty(box);
  fixMods(box);
}

function expandRhyme(ri, noScroll){
  var d = document.getElementById('rh-'+ri);
  if (!d) return;
  renderRhymeBody(ri);
  d.classList.add('on'); rhOpen[ri] = 1;
  if (!noScroll) d.scrollIntoView({block:'nearest'});
}

function collapseRhyme(ri){
  var d = document.getElementById('rh-'+ri);
  if (!d) return;
  d.classList.remove('on'); rhOpen[ri] = 0;
}

function toggleRhyme(ri){
  var d = document.getElementById('rh-'+ri);
  if (!d) return;
  if (d.classList.contains('on')) collapseRhyme(ri); else expandRhyme(ri, true);
}

function allRhymes(open){
  RH.forEach(function(rh, ri){ if (open) expandRhyme(ri, true); else collapseRhyme(ri); });
  ALLOPEN = open;
  document.getElementById('btnAll').textContent = open ? t('btn_collapse') : t('btn_expand');
  return false;
}

function goUnit(ri, hu){
  expandRhyme(ri, true);
  var el = document.getElementById('r-'+ri+'-'+hu);
  if (el) el.scrollIntoView({block:'start'});
}

function renderYuntu(){
  var parts = [];
  function pick(cls){
    var a=[]; RH.forEach(function(r,i){ if(r.cls===cls) a.push([r,i]); }); return a;
  }
  function sum(arr){
    var cnt=arr.length, hu=0, sy=0, ch=0;
    arr.forEach(function(x){
      hu += x[0].hus.length;
      x[0].hus.forEach(function(h){
        var u = unitOf(x[1], h.hu); sy += u.nSys; ch += u.nChar;
      });
    });
    return {n:cnt, hu:hu, sy:sy, ch:ch};
  }
  var yin=pick('陰聲韻'), yang=pick('陽聲韻'), ru=pick('入聲韻'), te=pick('特例韻');
  var su = sum(yin.concat(yang));
  function meta(o){ return ' ・ ' + esc(t('lbl_hu')) + ' ' + o.hu + ' ・ '
    + esc(t('lbl_sys')) + ' ' + o.sy + ' ・ ' + esc(t('lbl_chars')) + ' ' + o.ch; }

  parts.push('<section class="sect broad"><h2 class="cstitle cls-shu">'+esc(t('yt_shu'))
    + ' <small>' + su.n + ' ・ ' + esc(t('div_shu_short')) + meta(su) + '</small></h2>'
    + '<p class="broadnote">' + t('yt_shu_note') + '</p>');

  [['陰聲韻','yt_yin','yt_yin_note','yin',yin],
   ['陽聲韻','yt_yang','yt_yang_note','yang',yang]].forEach(function(g){
    var s = sum(g[4]);
    parts.push('<h3 class="subcls cls-'+g[3]+'">'+esc(t(g[1]))
      + ' <small>'+esc(t(g[2]))+' ・ ' + s.n + meta(s) + '</small></h3>');
    g[4].forEach(function(x){ parts.push(rhymeBlock(x[0], x[1])); });
  });
  parts.push('</section>');

  var sru = sum(ru);
  parts.push('<section class="sect broad"><h2 class="cstitle cls-ru">'+esc(t('yt_ru'))
    + ' <small>' + sru.n + meta(sru) + '</small></h2>'
    + '<p class="broadnote">' + t('yt_ru_note') + '</p>');
  ru.forEach(function(x){ parts.push(rhymeBlock(x[0], x[1])); });
  parts.push('</section>');

  var ste = sum(te);
  parts.push('<section class="sect broad"><h2 class="cstitle cls-te">'+esc(t('yt_te'))
    + ' <small>' + ste.n + meta(ste) + '</small></h2>'
    + '<p class="broadnote">' + t('yt_te_note') + '</p>');
  te.forEach(function(x){ parts.push(rhymeBlock(x[0], x[1])); });
  parts.push('</section>');

  document.getElementById('sections').innerHTML = parts.join('');
}

/* ---------- 聲母表（27 聲母） ----------
   零聲母分清濁：陰調 1 3 5 7 為清零，陽調 2 6 8 為濁零（用戶 2026-10-07 定）。 */
function renderInitials(){
  var lab = SCHEME.initial_label || {}, rows = [], ncol = 0;
  /* 五音行序（上→下）：唇、舌、牙、腭、齒、喉 */
  var weis = ['唇', '舌', '牙', '腭', '齒', '喉'], byWei = {};
  weis.forEach(function(w){ byWei[w] = []; });
  (SCHEME.initial_table_order || SCHEME.initial_order || []).forEach(function(k){
    var v = SCHEME.initials[k]; if (!v) return;
    if (!byWei[v[0]]) { byWei[v[0]] = []; weis.push(v[0]); }
    byWei[v[0]].push(k);
  });
  weis.forEach(function(w){ if (byWei[w].length > ncol) ncol = byWei[w].length; });
  weis.forEach(function(w){
    var tds = ['<td class="iwei">' + esc(w) + '</td>'];
    byWei[w].forEach(function(k){
      var v = SCHEME.initials[k];
      tds.push('<td class="icell' + (k === '' ? ' izero' : '') + '">'
        + '<span class="iname">' + esc(v[1]) + '</span>'
        + '<span class="ilab">' + esc(lab[k] || v[2]) + '</span></td>');
    });
    for (var i = byWei[w].length; i < ncol; i++) tds.push('<td class="icell iempty"></td>');
    rows.push('<tr>' + tds.join('') + '</tr>');
  });
  /* 零聲母的清濁說明放在表末一整行（含清濁定義與濁零聲母說明；\n 換成 <br>） */
  rows.push('<tr class="iznote"><td colspan="' + (ncol + 1) + '">' + esc(t('ini_zero_note')).replace(/\n/g, '<br>') + '</td></tr>');
  document.getElementById('tbl-initials').innerHTML =
      '<table class="itbl"><tbody>' + rows.join('') + '</tbody></table>';
}

function renderBars(){
  var top = UNIT.slice().sort(function(a,b){return b.nChar-a.nChar;}).slice(0,24);
  var max = top.length ? top[0].nChar : 1;
  document.getElementById('bars').innerHTML = top.map(function(u){
    return '<div class="bar-row"><span class="bl">'+esc(rhName(RH[u.ri]))+esc(huShort(u.hu))
      + '<i>'+u.fin+'</i></span><span class="bt"><i style="width:'
      + (u.nChar/max*100).toFixed(1)+'%"></i></span><span class="bn">'+u.nChar
      + '</span></div>';
  }).join('');
}

/* ---------- 交互：收合、錨點 ---------- */
var hideEmpty = false;
function applyHideEmpty(scope){
  (scope || document).querySelectorAll('table.yuntu tr.inirow').forEach(function(tr){
    tr.style.display = (hideEmpty && tr.classList.contains('alle')) ? 'none' : '';
  });
}
function toggleEmpty(){
  hideEmpty = !hideEmpty;
  applyHideEmpty(document);
  document.getElementById('btnE').textContent = hideEmpty ? t('btn_show') : t('btn_hide');
  return false;
}
function toggleLangMenu(){
  var m = document.getElementById('langMenu');
  m.classList.toggle('on');
  return false;
}
function pickLang(l){
  window.__yuntuLang.pick(l);
  document.getElementById('langMenu').classList.remove('on');
  applyLang(l);
  return false;
}

/* ---------- 彈窗：呼位 → 小韻一覽 → 某個小韻的全部字 ---------- */
function iniByOrder(a, b){
  return SCHEME.initial_order.indexOf(a.ini) - SCHEME.initial_order.indexOf(b.ini);
}

function showSysList(ri, hu){
  var u = unitOf(ri, hu), rh = RH[ri];
  var html = '<p class="mhint">' + n('md_hint_sys', {
    rhyme: esc(rhName(rh)), hu: esc(huFull(hu)), fin: u.fin, ipa: u.ipa,
    nsys: u.nSys }) + '</p>';
  toneList(rh).forEach(function(tn){
    var cs = u.cells.filter(function(c){return c.tone===tn;}).sort(iniByOrder);
    if (!cs.length) return;
    var cnt = 0; cs.forEach(function(c){ cnt += c.chars.length; });
    html += '<div class="mtone">' + n('md_tone_head', {
      name: esc(t('tone_'+tn)), no: tn, val: SCHEME.tone_info[tn][1],
      nsys: cs.length, nchars: cnt
    }) + '</div><table class="mtbl"><tbody>';
    cs.forEach(function(c){
      html += '<tr class="msysrow" data-ri="'+ri+'" data-hu="'+hu+'" data-ini="'
        + c.ini+'" data-tone="'+c.tone+'">'
        + '<td class="mi">'+esc(c.ini||'∅')+'<br><span style="font-size:10.5px;color:#7a99b5">'
        + SCHEME.initials[c.ini][2]+'</span></td>'
        + '<td class="mp">'+esc(c.syl)+'<br><span style="font-size:11px;color:#7a99b5">['
        + esc(c.ipa.join('/'))+']</span></td>'
        + '<td class="mc">'+esc(c.chars.slice(0,14).join(' '))
        + (c.chars.length>14 ? ' <span class="dim">'+esc(t('md_etc'))+'</span>' : '')+'</td>'
        + '<td class="mn">' + c.chars.length + ' ' + esc(t('word_char')) + '</td></tr>';
    });
    html += '</tbody></table>';
  });
  openModal(rhName(rh) + ' ' + huFull(hu),
            n('md_sys_sub', {fin:u.fin, ipa:u.ipa, nchars:u.nChar, nsys:u.nSys}), html, true);
  MODAL = {kind:'syslist', ri:ri, hu:hu};
}

function showSysChars(ri, hu, ini, tone){
  var u = unitOf(ri, hu), rh = RH[ri], c = null;
  for (var i=0;i<u.cells.length;i++)
    if (u.cells[i].ini===ini && u.cells[i].tone===tone){c=u.cells[i];break;}
  if (!c) return;
  var html = '<div class="mtone">'+esc(t('md_allchars'))
    + '<small>'+n('md_n_chars',{n:c.chars.length})+'</small></div>'
    + '<div class="syschars">'+esc(c.chars.join(' '))+'</div>';
  openModal(rhName(rh) + ' ' + huFull(hu) + '　' + c.syl,
            n('md_direct_sub', {nchars:c.chars.length}), html, false);
  MODAL = {kind:'syschars', ri:ri, hu:hu, ini:ini, tone:tone};
}

function showUnitAllChars(ri, hu){
  var u = unitOf(ri, hu), rh = RH[ri];
  var html = '<div class="mtone">' + n('md_allchars_head', {nchars:u.nChar, nsys:u.nSys})
    + '</div><div class="syschars">'+esc(u.chars.join(' '))+'</div>';
  toneList(rh).forEach(function(tn){
    var cs = u.cells.filter(function(c){return c.tone===tn;}).sort(iniByOrder);
    if (!cs.length) return;
    var cnt = 0; cs.forEach(function(c){ cnt += c.chars.length; });
    html += '<div class="mtone">' + n('md_tone_head', {
      name: esc(t('tone_'+tn)), no: tn, val: SCHEME.tone_info[tn][1],
      nsys: cs.length, nchars: cnt
    }) + '</div><table class="mtbl"><tbody>';
    cs.forEach(function(c){
      html += '<tr><td class="mi">'+esc(c.ini||'∅')
        + '<br><span style="font-size:10.5px;color:#7a99b5">'+SCHEME.initials[c.ini][2]
        + '</span></td><td class="mp">'+esc(c.syl)
        + '<br><span style="font-size:11px;color:#7a99b5">['
        + esc(c.ipa.join('/'))+']</span></td>'
        + '<td class="mc">'+esc(c.chars.join(' '))+'</td>'
        + '<td class="mn">'+c.chars.length+' '+esc(t('word_char'))+'</td></tr>';
    });
    html += '</tbody></table>';
  });
  openModal(rhName(rh) + ' ' + huFull(hu),
            n('md_sys_sub', {fin:u.fin, ipa:u.ipa, nchars:u.nChar, nsys:u.nSys}), html, false);
  MODAL = {kind:'unitall', ri:ri, hu:hu};
}

var CUR = null;            /* 目前彈窗所在的呼位，供「返回」用 */
var MODAL = null;          /* 目前彈窗的層級，供切換語言時重繪 */
function reopenModal(){
  if (!MODAL) return;
  if (MODAL.kind === 'syslist') showSysList(MODAL.ri, MODAL.hu);
  else if (MODAL.kind === 'unitall') showUnitAllChars(MODAL.ri, MODAL.hu);
  else showSysChars(MODAL.ri, MODAL.hu, MODAL.ini, MODAL.tone);
}
function openModal(title, sub, bodyHtml, isList){
  document.getElementById('mtitle').textContent = title;
  document.getElementById('msub').textContent = sub;
  document.getElementById('mbody').innerHTML = bodyHtml;
  document.getElementById('mback').style.display = isList ? 'none' : '';
  document.getElementById('mback').textContent = t('md_back');
  document.getElementById('mclose').textContent = t('md_close');
  document.getElementById('modal').classList.add('on');
  fixMods(document.getElementById('mbody'));
}
function closeModal(){ document.getElementById('modal').classList.remove('on'); }

/* ---------- 音系浮窗：正文與字音查詢網站同一份，三語各一份 ---------- */
var PHON = {};
['wu','en','ja'].forEach(function(l){
  var el = document.getElementById('phon-'+l);
  if (el) PHON[l] = el.textContent;
});
function openPhon(){
  document.getElementById('phonClose').textContent = t('sr_close');
  document.getElementById('phonBody').innerHTML = PHON[LANG] || PHON.wu || '';
  document.getElementById('phon').classList.add('on');
  fixMods(document.getElementById('phonBody'));
  return false;
}
function closePhon(){ document.getElementById('phon').classList.remove('on'); }

/* ---------- 同韻查詢 ----------
   輸入漢字 -> 逐一取其在韻圖裡的每個讀音 -> 列出該讀音所屬韻的全部字（不分呼）。
   簡繁對照表 s2t.json 只在第一次打開時抓一次，抓不到就只支援繁體輸入。 */
var S2T = null, S2T_P = null, SAME_LAST = '', SAME_TOKEN = 0;
function loadS2T(){
  if (!S2T_P){
    S2T_P = fetch('s2t.json', {cache:'force-cache'}).then(function(r){
      if (!r.ok) throw new Error('HTTP '+r.status);
      return r.json();
    }).then(function(j){ S2T = j || {}; return S2T; })
      .catch(function(){ S2T = {}; return S2T; });   /* 抓不到就只支援繁體輸入 */
  }
  return S2T_P;
}

/* 一個字在韻圖裡的全部讀音（每個讀音就是一個小韻格） */
function readingsOf(ch){
  return CELLS.filter(function(c){ return c.chars.indexOf(ch) >= 0; });
}

/* 一個韻底下的全部字（開合齊撮都收，按字去重） */
var RH_CHARS = [];
function rhymeChars(ri){
  if (RH_CHARS[ri]) return RH_CHARS[ri];
  var seen = {}, out = [];
  CELLS.forEach(function(c){
    if (c.ri !== ri) return;
    c.chars.forEach(function(x){ if (!seen[x]){ seen[x]=1; out.push(x); } });
  });
  RH_CHARS[ri] = out;
  return out;
}

/* 簡體 -> 繁體候選；一簡對多繁時全部展開，來源字本身也保留 */
function expandInput(str){
  var out = [], seen = {};
  Array.from(str).forEach(function(c){
    if (!/\S/.test(c) || seen[c]) return;
    seen[c] = 1;
    var tg = (S2T && S2T[c]) || [];
    if (!tg.length){ out.push({ch:c}); return; }
    if (tg.indexOf(c) >= 0) out.push({ch:c});
    tg.forEach(function(x){
      if (x === c || seen[x]) return;
      seen[x] = 1;
      out.push({ch:x, from:c});
    });
  });
  return out;
}

function renderSameChrome(){
  document.getElementById('btnSame').textContent = t('btn_same');
  document.getElementById('srClose').textContent = t('sr_close');
  document.getElementById('i-sr-title').textContent = t('sr_title');
  document.getElementById('i-sr-sub').textContent = t('sr_sub');
  document.getElementById('srInput').placeholder = t('sr_ph');
  document.getElementById('srGo').textContent = t('sr_go');
  document.getElementById('i-sr-hint').textContent = t('sr_hint');
  document.getElementById('i-sr-only').textContent = t('sr_only');
}
function openSame(){
  loadS2T(); renderSameChrome();
  document.getElementById('same').classList.add('on');
  setTimeout(function(){
    var i = document.getElementById('srInput');
    if (i) i.focus();
  }, 40);
  return false;
}
function closeSame(){ closeCharInfo(); document.getElementById('same').classList.remove('on'); return false; }

function doSame(){
  var raw = (document.getElementById('srInput').value || '').trim();
  SAME_LAST = raw;
  var out = document.getElementById('sameout');
  var cs = Array.from(raw).filter(function(c){ return /\S/.test(c); });
  if (!cs.length){ out.innerHTML = '<div class="srerr">'+esc(t('sr_empty'))+'</div>'; return false; }
  if (cs.length > 8){ out.innerHTML = '<div class="srerr">'+esc(t('sr_max'))+'</div>'; return false; }
  /* 簡繁對照表是非同步抓的，必須等它到位才能展開簡體字，否則第一次查簡體字會誤報「查不到」 */
  var token = ++SAME_TOKEN;
  out.innerHTML = '<div class="srerr">'+esc(t('sr_loading'))+'</div>';
  loadS2T().then(function(){
    if (token !== SAME_TOKEN) return;          /* 期間又查了別的，這次作廢 */
    renderSame(raw, out);
  });
  return false;
}

function renderSame(raw, out){
  closeCharInfo();
  var html = '', any = false;
  expandInput(raw).forEach(function(item){
    var c = item.ch, rs = readingsOf(c);
    if (!rs.length){
      if (!item.from) html += '<div class="srerr">'+esc(n('sr_none', {c:c}))+'</div>';
      return;
    }
    any = true;
    html += '<div class="srchar"><h3>'+esc(c)
          + (item.from ? '<small>'+esc(n('sr_conv', {c:item.from}))+'</small>' : '')
          + '</h3>';
    var byR = {};
    rs.forEach(function(cc){ (byR[cc.ri] = byR[cc.ri] || []).push(cc); });
    Object.keys(byR).sort(function(a,b){ return a-b; }).forEach(function(k){
      var ri = +k, group = byR[k], chs = rhymeChars(ri);
      var seenSyl = {}, syls = [];
      group.forEach(function(cc){
        if (seenSyl[cc.syl]) return;
        seenSyl[cc.syl] = 1;
        syls.push('<code>'+esc(cc.syl)+'</code> ['+esc(plainMod(cc.ipa.join('/')))+']');
      });
      html += '<div class="srread"><div class="hd">'
            + '<b>'+esc(rhName(RH[ri]))+'</b> ・ ' + syls.join(' ・ ')
            + ' ・ ' + esc(n('sr_words', {n: chs.length}))
            + '</div><div class="srchars">'+charSpans(chs, ri)+'</div></div>';
    });
    html += '</div>';
  });
  out.innerHTML = (any ? '<p class="cphint">'+esc(t('cp_hint'))+'</p>' : '')
                + (html || '<div class="srerr">'+esc(t('sr_empty'))+'</div>');
  fixMods(out);
}

/* ---------- 漢字韻圖位置查詢 ----------
   輸入漢字 -> 取其每個讀音 -> 依「韻圖位置」（聲母／韻目／呼／聲調）分條列出，
   每條後面註該位置的讀音串與音標。同一位置有多個讀音時並列在一條。
   例：聲 san1 → 心陽開陰平，sen1 → 心真開陰平。 */
var PF_TOKEN = 0, PF_LAST = '', PF_HL = '';

/* 位置字串：聲母（或清零／濁零）＋韻目＋呼＋聲調名。
   特例四韻（呼位「特」）不能按常規小韻強行區分聲母和韻母，不標清零／濁零，
   「特」改置於末尾括注：韻目＋聲調（特），如 而陰平（特）。
   聲母名、韻目、呼、調名都是韻圖本身的專有名，三語一律不譯，
   所以這裡直接取 SCHEME 裡的中文，不走 t()。 */
function posLabel(c){
  if (c.hu === '特')
    return RH[c.ri].name + SCHEME.tone_info[c.tone][0] + '（特）';
  var ini = c.ini ? SCHEME.initials[c.ini][1]
                  : (SCHEME.clear_zero_tones.indexOf(c.tone) >= 0 ? '清零' : '濁零');
  return ini + RH[c.ri].name + c.hu + SCHEME.tone_info[c.tone][0];
}

/* 把每個讀音按位置分組；回傳 [{pos, cells:[...]}]，順序依讀音首次出現 */
function groupByPos(cells){
  var order = [], by = {};
  cells.forEach(function(c){
    var p = posLabel(c);
    if (!by[p]){ by[p] = []; order.push(p); }
    by[p].push(c);
  });
  return order.map(function(p){ return {pos:p, cells:by[p]}; });
}

function renderPfChrome(){
  document.getElementById('i-pf-title').textContent = t('pf_title');
  document.getElementById('pfInput').placeholder  = t('pf_ph');
  document.getElementById('pfGo').textContent     = t('pf_go');
  document.getElementById('i-pf-hint').textContent = t('pf_hint');
  document.getElementById('i-pf-only').textContent = t('pf_only');
}

function doPosFind(){
  var raw = (document.getElementById('pfInput').value || '').trim();
  PF_LAST = raw;
  var out = document.getElementById('pfout');
  var cs = Array.from(raw).filter(function(c){ return /\S/.test(c); });
  if (!cs.length){ out.innerHTML = '<div class="srerr">'+esc(t('pf_empty'))+'</div>'; return false; }
  if (cs.length > 8){ out.innerHTML = '<div class="srerr">'+esc(t('pf_max'))+'</div>'; return false; }
  var token = ++PF_TOKEN;
  out.innerHTML = '<div class="srerr">'+esc(t('pf_loading'))+'</div>';
  loadS2T().then(function(){
    if (token !== PF_TOKEN) return;
    renderPosFind(raw, out);
  });
  return false;
}

function renderPosFind(raw, out){
  var html = '', any = false;
  expandInput(raw).forEach(function(item){
    var c = item.ch, rs = readingsOf(c);
    if (!rs.length){
      if (!item.from) html += '<div class="srerr">'+esc(n('pf_none', {c:c}))+'</div>';
      return;
    }
    any = true;
    /* 同一個讀音只算一次（CELLS 裡一個格位一條，不會重複，但保險） */
    var seen = {}, uniq = [];
    rs.forEach(function(cc){ if (!seen[cc.syl]){ seen[cc.syl] = 1; uniq.push(cc); } });
    html += '<div class="pfres"><div class="pfchar">'+esc(c)
          + (item.from ? '<small>'+esc(n('sr_conv', {c:item.from}))+'</small>' : '')
          + '</div>';
    groupByPos(uniq).forEach(function(g){
      html += '<div class="pfrow"><span class="pfpos">'+esc(g.pos)+'</span>'
            + '<span class="pfsyl">'+g.cells.map(function(cc){
                return '<code data-syl="'+esc(cc.syl)+'">'+esc(cc.syl)+'</code> ['
                     + esc(plainMod(cc.ipa.join('/')))+']';
              }).join(' ・ ')
            + '</span></div>';
    });
    html += '</div>';
  });
  out.innerHTML = html || '<div class="srerr">'+esc(t('pf_empty'))+'</div>';
  fixMods(out);
  /* 從字音查詢網站跳過來時（?pf=<字>&syl=<讀音>）把對應那一條標出來 */
  if (PF_HL){
    var hl = PF_HL; PF_HL = '';
    var hit = out.querySelector('code[data-syl="' + hl + '"]');
    if (hit){
      var row = hit.closest('.pfrow');
      if (row) row.classList.add('hit');
      hit.scrollIntoView({block:'center'});
    }
  }
}

/* ---------- 歌詞押韻查詢（同韻查詢 ＋ 近韻相押） ----------
   近韻相押：有星韻讀音接近，勒勿同人个語感裡向可能通押——有人押，有人勿押。
   前四組（襪麥／打黨／麻湖／資支）是固定个兩韻組合，勾一个就當伊拉相押。
   第五組「微余仙侵雲雪月」一韻一格：勾起來个韻混作一組、彼此相押；
   沒勾个就各論各个。無論勾著啥，結果一律仍按韻分列。 */
var NEAR_FIX = [['襪','麥'],['打','黨'],['麻','湖'],['資','支']];
var NEAR_CX  = ['衣','余','煙','侵','雲','雪','月'];
var NEAR_ON  = {};                       /* 'f0'..'f3' -> true：前四組勾了沒 */
var NEAR_SEL = {};                       /* '微' -> true：第五組勾起來个韻 */
var SONG_LAST = '', SONG_TOKEN = 0;
var RH_IX = null;

function rhIndex(){
  if (!RH_IX){ RH_IX = {}; RH.forEach(function(r,i){ RH_IX[r.name] = i; }); }
  return RH_IX;
}

/* 查某一韻時，連帶要列出个韻（含本身） */
function nearSet(name){
  var out = [name], ix = rhIndex(), add = function(n){
    if (ix[n] == null || out.indexOf(n) >= 0) return;
    out.push(n);
  };
  NEAR_FIX.forEach(function(p, i){
    if (!NEAR_ON['f' + i]) return;           /* 沒勾就當勿相押 */
    if (p[0] === name) add(p[1]);
    else if (p[1] === name) add(p[0]);
  });
  if (NEAR_SEL[name]){                       /* 第五組：勾起來个全部混作一組 */
    NEAR_CX.forEach(function(nm){ if (NEAR_SEL[nm]) add(nm); });
  }
  return out;
}

function syncNearBoxes(){
  document.querySelectorAll('#nearrows input.nrcb').forEach(function(b){
    var r = b.dataset.rhyme;
    b.checked = r ? !!NEAR_SEL[r] : !!NEAR_ON['f' + b.dataset.fix];
  });
}
function buildNear(){
  var ix = rhIndex(), html = '';
  NEAR_FIX.forEach(function(p, i){
    html += '<div class="nrrow"><label><input type="checkbox" class="nrcb" data-fix="'+i
          + '"><span class="nrl">'
          + esc(rhName(RH[ix[p[0]]]) + '／' + rhName(RH[ix[p[1]]]))
          + '</span></label><span class="nrn">' + esc(t(i < 2 ? 'sg_g_often' : 'sg_g_tend'))
          + '</span></div>';
  });
  /* 第五組：微余仙侵雲雪月，一韻一格 */
  var box = '';
  NEAR_CX.forEach(function(nm){
    box += '<label><input type="checkbox" class="nrcb" data-rhyme="'+esc(nm)+'">'
         + '<span class="nrl">'+esc(nm)+'</span></label>';
  });
  html += '<div class="nrrow nrcx"><div class="nrhd">'
        + '<span class="nrl">'+esc(NEAR_CX.join('／'))+'</span>'
        + '<span class="nrn">'+esc(t('sg_g_mixed'))+'</span></div>'
        + '<div class="nrmx"><div class="cxrow">'+box+'</div>'
        + '<p class="nrtip">'+esc(t('sg_tip'))+'</p></div></div>';
  document.getElementById('nearrows').innerHTML = html;
  syncNearBoxes();
}
function clearNear(){
  NEAR_ON = {}; NEAR_SEL = {}; syncNearBoxes();
  if (SONG_LAST) doSong();
}

function renderSongChrome(){
  document.getElementById('btnSong').textContent = t('btn_song');
  document.getElementById('i-sg-title').textContent = t('sg_title');
  document.getElementById('i-sg-sub').textContent = t('sg_sub');
  document.getElementById('sgInput').placeholder = t('sg_ph');
  document.getElementById('sgGo').textContent = t('sg_go');
  document.getElementById('i-sg-hint').textContent = t('sg_hint');
  document.getElementById('i-sg-near').textContent = t('sg_near');
  document.getElementById('i-sg-nearnote').textContent = t('sg_nearnote');
  document.getElementById('sgClear').textContent = t('sg_clear');
  document.getElementById('i-sg-only').textContent = t('sg_only');
  document.getElementById('i-sg-help').textContent = t('sg_help');
  document.getElementById('i-sg-helpbody').innerHTML = t('sg_helpbody');
  buildNear();
}
function openSong(){
  loadS2T(); renderSongChrome();
  document.getElementById('song').classList.add('on');
  setTimeout(function(){
    var i = document.getElementById('sgInput');
    if (i) i.focus();
  }, 40);
  return false;
}
function closeSong(){ closeCharInfo(); document.getElementById('song').classList.remove('on'); return false; }

function doSong(){
  var raw = (document.getElementById('sgInput').value || '').trim();
  SONG_LAST = raw;
  var out = document.getElementById('songout');
  var cs = Array.from(raw).filter(function(c){ return /\S/.test(c); });
  if (!cs.length){ out.innerHTML = '<div class="srerr">'+esc(t('sr_empty'))+'</div>'; return false; }
  if (cs.length > 8){ out.innerHTML = '<div class="srerr">'+esc(t('sr_max'))+'</div>'; return false; }
  var token = ++SONG_TOKEN;
  out.innerHTML = '<div class="srerr">'+esc(t('sr_loading'))+'</div>';
  loadS2T().then(function(){
    if (token !== SONG_TOKEN) return;
    renderSong(raw, out);
  });
  return false;
}

/* 一個韻一截；本韻照讀音資訊，近韻另外標出來 */
function readBlock(ri, group, isNear){
  var chs = rhymeChars(ri), syls = [], seen = {};
  (group || []).forEach(function(cc){
    if (seen[cc.syl]) return;
    seen[cc.syl] = 1;
    syls.push('<code>'+esc(cc.syl)+'</code> ['+esc(plainMod(cc.ipa.join('/')))+']');
  });
  return '<div class="srread'+(isNear ? ' near' : '')+'"><div class="hd">'
       + (isNear ? '<i class="ntag">'+esc(t('sg_tag'))+'</i>' : '')
       + '<b><span class="rname" data-ri="'+ri+'" data-ch="'+esc(RH[ri].name)+'">'+esc(rhName(RH[ri]))+'</span></b>'
       + (syls.length ? ' ・ ' + syls.join(' ・ ') : '')
       + ' ・ ' + esc(n('sr_words', {n: chs.length}))
       + '</div><div class="srchars">'+charSpans(chs, ri)+'</div></div>';
}

function renderSong(raw, out){
  closeCharInfo();
  var html = '', any = false, ix = rhIndex();
  expandInput(raw).forEach(function(item){
    var c = item.ch, rs = readingsOf(c);
    if (!rs.length){
      if (!item.from) html += '<div class="srerr">'+esc(n('sr_none', {c:c}))+'</div>';
      return;
    }
    any = true;
    html += '<div class="srchar"><h3>'+esc(c)
          + (item.from ? '<small>'+esc(n('sr_conv', {c:item.from}))+'</small>' : '')
          + '</h3>';
    var byR = {}, order = [];
    rs.forEach(function(cc){
      if (!byR[cc.ri]){ byR[cc.ri] = []; order.push(cc.ri); }
      byR[cc.ri].push(cc);
    });
    order.sort(function(a,b){ return a - b; });
    var own = {}, extra = [];
    order.forEach(function(ri){ own[ri] = 1; });
    order.forEach(function(ri){
      nearSet(RH[ri].name).forEach(function(nm){
        var j = ix[nm];
        if (j == null || own[j] || extra.indexOf(j) >= 0) return;
        extra.push(j);
      });
    });
    extra.sort(function(a,b){ return a - b; });
    order.forEach(function(ri){ html += readBlock(ri, byR[ri], false); });
    extra.forEach(function(ri){ html += readBlock(ri, null, true); });
    html += '</div>';
  });
  out.innerHTML = (any ? '<p class="cphint">'+esc(t('cp_hint'))+'</p>' : '')
                + (html || '<div class="srerr">'+esc(t('sr_empty'))+'</div>');
  fixMods(out);
}

/* ---------- 結果裡的字：拼音標注 ＋ 點擊看字音 ----------
   標注：只有多音字（全圖有兩個以上小韻）才在字的上方標出**它在本韻裡的讀音**；
   只標拼音，不加備註和音標——目的就是讓使用者看清是哪一個音壓得上。
   點擊：只有點了才顯示字音卡（韻、呼、韻母、聲母、聲調、拼音、音值），不點不顯示。 */
var CH_IX = null, CI_ON = null;
function charCells(ch){
  if (!CH_IX){
    CH_IX = {};
    CELLS.forEach(function(c){
      c.chars.forEach(function(x){ (CH_IX[x] = CH_IX[x] || []).push(c); });
    });
  }
  return CH_IX[ch] || [];
}
function cellsInRhyme(ch, ri){
  return charCells(ch).filter(function(c){ return c.ri === ri; });
}
/* 這個字在本韻裡的讀音（拼音，去重） */
function rhymePys(ch, ri){
  var seen = {}, out = [];
  cellsInRhyme(ch, ri).forEach(function(c){
    if (!seen[c.syl]){ seen[c.syl] = 1; out.push(c.syl); }
  });
  return out;
}
/* 全圖有兩個以上讀音（＝多音字）才標，其餘不標 */
function charPy(ch, ri){
  return charCells(ch).length > 1 ? rhymePys(ch, ri).join('/') : '';
}
function charSpans(chs, ri){
  var h = '';
  chs.forEach(function(ch){
    var py = charPy(ch, ri);
    h += '<span class="sc" data-ri="' + ri + '"'
       + (py ? ' data-py="' + esc(py) + '"' : '') + '>' + esc(ch) + '</span>';
  });
  return h;
}
/* 韻母音值：取自該呼位的韻母表（＝音系表的值） */
function finalIpa(ri, hu, fin){
  var hus = RH[ri].hus;
  for (var i = 0; i < hus.length; i++){
    if (hus[i].hu !== hu) continue;
    for (var j = 0; j < hus[i].finals.length; j++)
      if (hus[i].finals[j].final === fin) return hus[i].finals[j].ipa;
  }
  return '';
}
function closeCharInfo(){
  var box = document.getElementById('chinfo');
  if (box) box.classList.remove('on');
  if (CI_ON){ CI_ON.classList.remove('on'); CI_ON = null; }
}
function ciRow(k, v){ return '<dt>' + esc(k) + '</dt><dd>' + v + '</dd>'; }
function showCharInfo(sp){
  var ch = sp.dataset.ch || sp.textContent, ri = +sp.dataset.ri, box = document.getElementById('chinfo');
  if (!box) return;
  var cs = cellsInRhyme(ch, ri);
  if (!cs.length){
    box.innerHTML = '<div class="cih"><b>' + esc(ch) + '</b></div><div class="cir">'
                  + esc(t('cp_none')) + '</div>';
  } else {
    var html = '<div class="cih"><b>' + esc(ch) + '</b><span>' + esc(rhName(RH[ri]))
             + '</span><button type="button" id="ciClose">✕</button></div>';
    cs.forEach(function(c){
      html += '<div class="cir"><dl">'
            + ciRow(t('cp_hu'), esc(huFull(c.hu)))
            + ciRow(t('cp_fin'), '<code>' + esc(c.fin) + '</code> ['
                     + esc(plainMod(finalIpa(c.ri, c.hu, c.fin))) + ']')
            + ciRow(t('cp_ini'), c.ini ? esc(c.ini) + ' [' + esc(SCHEME.initials[c.ini][2]) + ']'
                                       : '∅')
            + ciRow(t('cp_tone'), n('cp_toneval', {name: t('tone_' + c.tone),
                     val: SCHEME.tone_info[c.tone][1]}))
            + ciRow(t('cp_syl'), '<code>' + esc(c.syl) + '</code>')
            + ciRow(t('cp_ipa'), '[' + esc(plainMod(c.ipa.join('/'))) + ']')
            + '</dl></div>';
    });
    box.innerHTML = html;
  }
  box.classList.add('on');
  fixMods(box);
  if (CI_ON) CI_ON.classList.remove('on');
  CI_ON = sp; sp.classList.add('on');
  var r = sp.getBoundingClientRect(), b = box.getBoundingClientRect();
  var x = r.left + r.width / 2 - b.width / 2, y = r.bottom + 8;
  x = Math.max(8, Math.min(x, window.innerWidth - b.width - 8));
  if (y + b.height > window.innerHeight - 8) y = Math.max(8, r.top - b.height - 8);
  box.style.left = Math.round(x) + 'px'; box.style.top = Math.round(y) + 'px';
  var cb = document.getElementById('ciClose');
  if (cb) cb.onclick = function(){ closeCharInfo(); };
}

document.addEventListener('click', function(e){
  var sp = e.target.closest('.srchars .sc');
  if (sp){ if (sp === CI_ON) closeCharInfo(); else showCharInfo(sp); return; }
  /* 韻目名點擊 → 該韻目字的字音卡 */
  var rn = e.target.closest('.rname');
  if (rn){
    e.preventDefault();
    if (rn === CI_ON) closeCharInfo(); else showCharInfo(rn);
    return;
  }
  if (!e.target.closest('#chinfo')) closeCharInfo();

  var hd = e.target.closest('.rh-head');
  if (hd && !e.target.closest('button')){ toggleRhyme(+hd.dataset.ri); return; }

  var an = e.target.closest('a[href^="#r-"]');
  if (an){
    var m = an.getAttribute('href').match(/^#r-(\d+)(?:-(.+))?$/);
    if (m){
      e.preventDefault();
      if (m[2]) goUnit(+m[1], m[2]); else expandRhyme(+m[1]);
      return;
    }
  }
  var b = e.target.closest('button.sys');
  if (b){
    CUR = {ri:+b.dataset.ri, hu:b.dataset.hu};
    showSysList(CUR.ri, CUR.hu); return;
  }
  var c = e.target.closest('button.cnt');
  if (c){
    CUR = {ri:+c.dataset.ri, hu:c.dataset.hu};
    showUnitAllChars(CUR.ri, CUR.hu); return;
  }
  var row = e.target.closest('tr.msysrow');
  if (row){
    CUR = {ri:+row.dataset.ri, hu:row.dataset.hu};
    showSysChars(CUR.ri, row.dataset.hu, row.dataset.ini, row.dataset.tone); return;
  }
  if (e.target.closest('#mback')){
    if (CUR) showSysList(CUR.ri, CUR.hu);
    return;
  }
  if (e.target.id==='modal' || e.target.closest('#mclose')) closeModal();
});
document.addEventListener('keydown', function(e){
  if (e.key === 'Escape'){ closeModal(); closeSame(); closeSong(); closePhon(); }
});
/* 字音卡是固定定位的，浮層一捲動就會跟字分家，索性關掉 */
window.addEventListener('scroll', function(){ closeCharInfo(); }, true);
window.addEventListener('resize', function(){ closeCharInfo(); });

document.addEventListener('mouseover', function(e){
  var td = e.target.closest('td.c');
  if (!td) return;
  var tip = document.getElementById('tip');
  tip.textContent = td.dataset.tip; fixMods(tip); tip.style.display = 'block';
});
document.addEventListener('mousemove', function(e){
  var tip = document.getElementById('tip');
  if (tip.style.display !== 'block') return;
  var x = e.clientX+14, y = e.clientY+16, r = tip.getBoundingClientRect();
  if (x+r.width > innerWidth-10) x = e.clientX-r.width-14;
  if (y+r.height > innerHeight-10) y = e.clientY-r.height-16;
  tip.style.left = x+'px'; tip.style.top = y+'px';
});
document.addEventListener('mouseout', function(e){
  if (e.target.closest('td.c')) document.getElementById('tip').style.display='none';
});


function fmtDate(s){
  if (!s) return '';
  var d = new Date(s);
  if (isNaN(d.getTime())) return s;
  function p(x){ return (x<10?'0':'')+x; }
  return d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate())+' '
       + p(d.getHours())+':'+p(d.getMinutes());
}

function sync(){
  loadFromSnapshot(); renderAll();
}

var SNAP_CHARS = null;
function snapCharSet(){
  if (!SNAP_CHARS){
    SNAP_CHARS = {};
    SNAP.cells.forEach(function(row){
      Array.from(row[4]).forEach(function(c){ SNAP_CHARS[c] = 1; });
    });
    if (SNAP.extra_chars) Array.from(SNAP.extra_chars).forEach(function(c){ SNAP_CHARS[c] = 1; });
  }
  return SNAP_CHARS;
}

/* 線上字庫是不是「內建快照的真子集」？是的話就代表線上那份是舊版
   （字典網站的 Pages 還在部署，或 CDN 還在端十分鐘前的快取），
   此時頁面寧可顯示較新的內建快照，也不要讓數字往回走。
   若線上少了某些字、卻又多了快照沒有的字，那就不是舊版，照用線上。 */
function liveOlderThanSnapshot(db){
  if (!(SNAP.chars > db.length)) return false;
  var have = snapCharSet();
  /* 字典的 key 有多音節詞（如「如何」「如何然」）與兩字合收的條目（如「介兒」），
     所以逐字比對；字串一律用 Array.from 按碼點切，才不會把擴展 B 區的字拆成代理對。 */
  for (var i=0;i<db.length;i++){
    var cs = Array.from(db[i].character);
    for (var j=0;j<cs.length;j++) if (!have[cs[j]]) return false;
  }
  return true;
}

/* ---------- 渲染與語言切換 ---------- */
function renderAll(){
  assignReps(); buildUnits();
  RH_CHARS = [];              /* 資料源換了（線上／內建快照），韻→字的快取要重算 */
  renderChrome(); renderRhymeTable(); renderUnitTable(); renderYuntu(); renderInitials(); renderBars();
  fixMods(document.body);
}

function applyLang(l){
  if (!I18N[l]) l = 'wu';
  LANG = l;
  document.documentElement.lang = (l === 'wu') ? 'zh-Hant' : l;
  /* 已展開的韻圖要重繪（文字換語言） */
  var opened = [];
  RH.forEach(function(rh, ri){ if (rhOpen[ri]) opened.push(ri); });
  RH.forEach(function(rh, ri){
    var box = document.getElementById('rhb-'+ri);
    if (box){ box.dataset.done = '0'; box.innerHTML = ''; }
  });
  document.querySelectorAll('#langMenu button').forEach(function(b){
    b.classList.toggle('cur', b.dataset.lang === l);
  });
  renderAll();
  if(typeof moveLangBubble === 'function') requestAnimationFrame(function(){ moveLangBubble(BUBBLES_READY); });
  opened.forEach(function(ri){ expandRhyme(ri, true); });
  if (document.getElementById('modal').classList.contains('on')) reopenModal();
  /* 同韻查詢、歌詞押韻查詢與音系浮窗的文字也要跟著換語言 */
  renderSameChrome();
  renderSongChrome();
  if (SAME_LAST) doSame();
  if (SONG_LAST) doSong();
  if (PF_LAST) doPosFind();
  if (document.getElementById('phon').classList.contains('on')) openPhon();
}

/* 先把內建快照渲染出來，再嘗試聯網更新；語言同步判定 */
loadFromSnapshot();
buildUnits(); assignReps();
if (!window.__yuntuLang.ready(applyLang)) applyLang('wu');
sync();

/* 從「蘇滬混合腔字音查詢」的「歌詞押韻查詢」按鈕跳過來時，直接開浮層。
   網址寫 ?song=1（或 #song）即可，不必先載入頁面再手動點按鈕。 */
if (/[?&]song\b/i.test(location.search) || /^#song$/i.test(location.hash)) openSong();

/* 從字音查詢網站點「韻圖位置」跳過來：?pf=<漢字>&syl=<讀音>&lang=<語言>
   自動填入並查詢，且把該讀音那一條標出來。syl 可省略，只查字。 */
(function(){
  var q = new URLSearchParams(location.search);
  var w = q.get('pf');
  if (!w) return;
  var box = document.getElementById('pfInput');
  if (!box) return;
  box.value = w;
  PF_HL = q.get('syl') || '';
  if (PF_HL) doPosFind();
  else loadS2T().then(function(){
    var o = document.getElementById('pfout');
    renderPosFind(w, o);
    PF_LAST = w;
  });
})();

/* 同韻查詢、歌詞押韻查詢：輸入框按 Enter 直接查；三個浮層點背景關閉 */
(function(){
  [['srInput', doSame], ['sgInput', doSong], ['pfInput', doPosFind]].forEach(function(p){
    var box = document.getElementById(p[0]);
    if (box) box.addEventListener('keydown', function(e){
      if (e.key === 'Enter'){ e.preventDefault(); p[1](); }
    });
  });
  /* 近韻相押个勾選：改動就重出結果 */
  var nr = document.getElementById('nearrows');
  if (nr) nr.addEventListener('change', function(e){
    var b = e.target.closest('input.nrcb');
    if (!b) return;
    var r = b.dataset.rhyme;
    if (r){ if (b.checked) NEAR_SEL[r] = 1; else delete NEAR_SEL[r]; }
    else { var k = 'f' + b.dataset.fix;
           if (b.checked) NEAR_ON[k] = 1; else delete NEAR_ON[k]; }
    if (SONG_LAST) doSong();
  });
  [['same', closeSame], ['song', closeSong], ['phon', closePhon]].forEach(function(pair){
    var el = document.getElementById(pair[0]);
    if (el) el.addEventListener('click', function(e){
      if (e.target === el) pair[1]();
    });
  });
})();

/* ============================ Material You 動效：氣泡指示器與漣漪 ============================ */
function moveLangBubble(animate){
  var menu=document.getElementById('langMenu'), bubble=document.getElementById('langBubble');
  if(!menu||!bubble) return;
  var active=menu.querySelector('button.cur');
  if(!active) return;
  if(animate===false) menu.classList.add('no-anim');
  var mr=menu.getBoundingClientRect(), ar=active.getBoundingClientRect();
  bubble.style.width=ar.width+'px';
  bubble.style.transform='translateX('+(ar.left-mr.left)+'px)';
  if(animate===false){ void bubble.offsetWidth; menu.classList.remove('no-anim'); }
}
var BUBBLES_READY=false;
function initLangBubble(){
  moveLangBubble(false);
  BUBBLES_READY=true;
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(function(){ moveLangBubble(false); });
  window.addEventListener('resize', function(){ moveLangBubble(false); });
  window.addEventListener('load', function(){ moveLangBubble(false); });
  document.addEventListener('pointerdown', function(e){
    if(e.pointerType==='mouse' && e.button!==0) return;
    var host=e.target.closest ? e.target.closest('.pill-btn,.phon-btn,.tools button,.lang-menu button,.sameform button,.rh-head,.mhead button,.samehead button,.nearhead button,.cnt,.sys,.phon-close,#chinfo .cih button,.mback') : null;
    if(!host) return;
    var rect=host.getBoundingClientRect(), size=Math.max(rect.width,rect.height)*2.1;
    var ink=document.createElement('span'); ink.className='ripple-ink';
    ink.style.width=size+'px'; ink.style.height=size+'px';
    ink.style.left=(e.clientX-rect.left-size/2)+'px'; ink.style.top=(e.clientY-rect.top-size/2)+'px';
    host.appendChild(ink);
    ink.addEventListener('animationend', function(){ ink.remove(); });
    window.setTimeout(function(){ if(ink.parentNode) ink.remove(); }, 800);
  }, {passive:true});
}
initLangBubble();

"""

HTML = """<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<link rel="icon" href="favicon.ico" sizes="16x16 32x32 48x48 64x64">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="theme-color" content="#1a5276">
<style>__CSS__</style>
<script>__LANGDETECT__</script>
</head><body>
<div class="wrap">

<div class="topbar">
<button type="button" class="pill-btn" id="btnSame" onclick="openSame()"></button>
<button type="button" class="pill-btn" id="btnSong" onclick="openSong()"></button>
<div class="lang-switcher">
<div class="lang-menu" id="langMenu" role="group">
<span class="lang-bubble" id="langBubble" aria-hidden="true"></span>
<button type="button" data-lang="wu" onclick="pickLang('wu')">漢語</button>
<button type="button" data-lang="en" onclick="pickLang('en')">English</button>
<button type="button" data-lang="ja" onclick="pickLang('ja')">日本語</button>
</div>
</div>
</div>

<header class="top">
<h1 id="i-h1"></h1>
<p class="phonintro" id="i-phonintro"></p>
<p class="sub" id="i-based"></p>
<div class="tools">
<button id="btnSync" onclick="sync()"></button>
<button id="btnAll" onclick="return allRhymes(!ALLOPEN)"></button>
<button id="btnTop" onclick="window.scrollTo({top:0,behavior:'smooth'})"></button>
<button id="btnE" onclick="return toggleEmpty()"></button>
</div>
</header>

<section class="posfind">
<h3 class="subcls" id="i-pf-title"></h3>
<div class="sameform">
  <input type="text" id="pfInput" maxlength="30" autocomplete="off">
  <button id="pfGo" class="samebtn" onclick="return doPosFind()"></button>
</div>
<p class="samehint" id="i-pf-hint"></p>
<p class="samehint" id="i-pf-only"></p>
<div id="pfout"></div>
</section>

<section class="phon-overview">
<h2 id="i-sec-overview"></h2>
<div class="stats" id="i-stats"></div>
<div class="phon-pair">
<div class="phon-card">
<h3 class="subcls" id="i-ini-title"></h3>
<div class="tw" id="tbl-initials"></div>
<p class="sub" id="i-ini-note"></p>
</div>
<div class="phon-card">
<h3 class="subcls" id="i-tone-title"></h3>
<div class="tw tone-wrap">
<table class="units" id="i-tonetable"></table>
</div>
<p class="broadnote" id="i-tonenote"></p>
</div>
</div>
<ol class="prose" id="i-ovlist"></ol>
</section>

<section>
<h2 id="i-sec-rhymes"></h2>
<div class="tw" id="tbl-rhymes"></div>
<p class="sub" id="i-rt-note" style="margin-top:8px"></p>
</section>

<section>
<h2 id="i-sec-units"></h2>
<div class="tw" style="max-height:640px" id="tbl-units"></div>
<p class="sub" id="i-ut-note" style="margin-top:8px"></p>
</section>

<section>
<h2 id="i-sec-yuntu"></h2>
<p class="broadnote" id="i-yt-note"></p>
<div id="sections"></div>
</section>

<section>
<h2 id="i-sec-bars"></h2>
<div class="bars" id="bars"></div>
<p class="sub" id="i-barsnote"></p>
</section>

<section>
<h2 id="i-sec-notes"></h2>
<div class="prose" id="i-notelist"></div>
</section>

<footer id="i-footer"></footer>
</div>

<div id="modal"><div class="mbox">
<div class="mhead"><b id="mtitle"></b><span class="ms" id="msub"></span>
<button class="mback" id="mback" style="display:none"></button>
<button id="mclose"></button></div>
<div class="mbody" id="mbody"></div>
</div></div>
<div id="tip"></div>
<div id="chinfo"></div>

<div id="same"><div class="samebox">
<div class="samehead">
<b id="i-sr-title"></b>
<span class="ss" id="i-sr-sub"></span>
<button id="srClose" onclick="closeSame()"></button>
</div>
<div class="samebody">
<div class="sameform">
<input id="srInput" type="text" maxlength="30" autocomplete="off" spellcheck="false">
<button id="srGo" onclick="doSame()"></button>
</div>
<p class="samehint" id="i-sr-hint"></p>
<p class="sameonly" id="i-sr-only"></p>
<div id="sameout"></div>
</div>
</div></div>

<div id="song"><div class="samebox">
<div class="samehead">
<b id="i-sg-title"></b>
<span class="ss" id="i-sg-sub"></span>
<button id="sgClose" onclick="closeSong()"></button>
</div>
<div class="samebody">
<div class="sameform">
<input id="sgInput" type="text" maxlength="30" autocomplete="off" spellcheck="false">
<button id="sgGo" onclick="doSong()"></button>
</div>
<p class="samehint" id="i-sg-hint"></p>
<details class="nearhelp">
<summary id="i-sg-help"></summary>
<div id="i-sg-helpbody"></div>
</details>
<div class="nearbox">
<div class="nearhead"><b id="i-sg-near"></b><span class="nn" id="i-sg-nearnote"></span>
<button id="sgClear" onclick="clearNear()"></button></div>
<div id="nearrows"></div>
</div>
<p class="sameonly" id="i-sg-only"></p>
<div id="songout"></div>
</div>
</div></div>

<div id="phon"><div class="phon-panel">
<button class="phon-close" id="phonClose" onclick="closePhon()"></button>
<div id="phonBody"></div>
</div></div>

<script id="phon-wu" type="text/html">__PHON_WU__</script>
<script id="phon-en" type="text/html">__PHON_EN__</script>
<script id="phon-ja" type="text/html">__PHON_JA__</script>

<script id="scheme" type="application/json">__SCHEME__</script>
<script id="snapshot" type="application/json">__SNAP__</script>
<script id="i18n" type="application/json">__I18N__</script>
<script id="gloss" type="application/json">__GLOSS__</script>
<script>__JS__</script>
</body></html>"""

OUT = (HTML.replace("__CSS__", CSS)
           .replace("__LANGDETECT__", LANGDETECT)
           .replace("__SCHEME__", SCHEME_JSON)
           .replace("__SNAP__", SNAP_JSON)
           .replace("__I18N__", I18N_JSON)
           .replace("__GLOSS__", GLOSS_JSON)
           .replace("__PHON_WU__", PHON_WU)
           .replace("__PHON_EN__", PHON_EN)
           .replace("__PHON_JA__", PHON_JA)
           .replace("__JS__", JS)
           .replace("__TITLE__", I18N["wu"]["page_title"]))

open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(OUT)
print("written index.html", len(OUT.encode("utf-8")), "bytes (%d chars)" % len(OUT))

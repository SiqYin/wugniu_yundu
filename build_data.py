# -*- coding: utf-8 -*-
"""
苏沪混合腔 分韵构拟韵图 —— 数据构建脚本（第二版：严格按韵基分韵，四呼逐一列出）

数据源：https://siqyin.github.io/wugniu_zyinzozin/  (data/DB_suhu.json)
       https://github.com/SiqYin/wugniu_suwu     (wugniu_suwu.dict.yaml)

分韵原则
--------
1. 韵 = 韵基（主元音＋韵尾）。韵基不同者，即便中古同摄，亦分立为韵。
   例：an[ã]／ian[iã] 同韵基，为一韵之开・齐；en[ən]／in[in]／iun[yn] 分立三韵。
   入声六韵：襪 aʔ、麥 ɑʔ、質 əʔ、雪 iɪʔ、月 yɪʔ、屋 oʔ；
   其中 iq[iɪʔ] 归雪韵、iuq[yɪʔ] 归月韵。
   注：本页的音标一律标【音值】（实际读音），不列音位；
   分韵说明只陈述事实，不拿音值去推理由。
2. 呼 = 介音或主元音之性质：有 u 介音或主元音为 u 者合口，i 介音或
   主元音为 i 者为齐齿，iu 介音或主元音为 iu（[y]）者为撮口，余为开口。
   y[ɿ] 与 yu[ʮ] 两个韵都视作开口。
3. 一韵之内，四呼各占若干位；凡所占者，逐一列出。
4. 韵目取字，必取本韵内实际读音相符之字（脚本自动校验）。

输出：yuntu_data.json
"""
import json, re, collections, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "DB_suhu.json")

# ---------------- 音系定义 ----------------
FINALS = ("a ua ia o io y yu i u iu ie e ue au iau eu ieu oe uoe ioe "
          "an uan ian aon uaon iaon on ion en uen in iun "
          "aeq uaeq iaeq iuaeq aq iaq eq ueq iq iuq oq ioq er n m ng ou").split()

# 韵母音值：一律照字音查询网站「蘇滬混合腔——音韻體系」的韻母表（48 隻），
# 不再从字典的 IPA 栏归纳。凡音系表写「~」的，是**同一个韵母按条件分工之异值**，
# 本表照样保留两值，条件写在 i18n 的 n4 里（三语）：
#   u   [uᵝ~əuᵝ]  脣音声母 p ph b m f v 与零声母（[wu]）后读 uᵝ，其余声母后读 əuᵝ（可拼作 ou）
#   iq  [iɪʔ~ieʔ] ciq chiq jiq shiq iq/yiq gniq 读 ieʔ，其余情况读 iɪʔ
# 音系表注 4 的行文把 eu／ieu 写作 [ɤ]／[iɤ]，与主表 [ɤɯ]／[iɤɯ] 不一致；
# 本表以主表（48 隻韻母那一段）为准。
# 【易错】改这里的值只需 build_data.py -> generate_html.py，不必重跑字型。
IPA_OF_FINAL = {
    "a": "ɑ", "ua": "uɑ", "ia": "iɑ",
    "o": "o̝", "io": "io̝",
    "y": "ɿ", "yu": "ʮ",
    "i": "iᶽ", "u": "uᵝ", "iu": "y", "ou": "əuᵝ",
    "ie": "i",
    "e": "e̞", "ue": "ue̞",
    "au": "ɔ", "iau": "iɔ",
    "eu": "ɤɯ", "ieu": "iɤɯ",
    "oe": "ø", "uoe": "uø", "ioe": "iø",
    "an": "ã", "uan": "uã", "ian": "iã",
    "aon": "ɑ̃", "uaon": "uɑ̃", "iaon": "iɑ̃",
    "on": "oŋ", "ion": "ioŋ",
    "en": "ən", "uen": "uən", "in": "iɲ", "iun": "yɲ",
    "aeq": "aʔ", "uaeq": "uaʔ", "iaeq": "iaʔ", "iuaeq": "yaʔ",
    "aq": "ɑʔ", "iaq": "iɑʔ",
    "eq": "əʔ", "ueq": "uəʔ", "iq": "iɪʔ~ieʔ", "iuq": "yeʔ",
    "oq": "oʔ", "ioq": "ioʔ",
    "er": "əl", "n": "n̩", "m": "m̩", "ng": "ŋ̩",
}

# 声母：字素 -> (五音, 中古字母, 音值)
# 聲母名依用戶 2026-10-07 定案：p幫 ph滂 b並 m明 f非 v奉／t端 th透 d定 n儂 l來／
# k該 kh開 g搿 ng牙 h好 gh匣／c見 ch溪 j群 sh曉 gn娘／ts精 tsh親 s心 z邪／∅零。
# 語法鍵「gn」是為了匹配字典寫法與 PLAIN 表，**顯示層**才寫成 ȵ（見 `INITIAL_LABEL`）。
INITIALS = {
    "":   ("喉", "零", "∅"),
    "p":  ("唇", "幫", "p"),   "ph": ("唇", "滂", "pʰ"), "b": ("唇", "並", "b"),
    "m":  ("唇", "明", "m"),   "f":  ("唇", "非", "f"),  "v": ("唇", "奉", "v"),
    "t":  ("舌", "端", "t"),   "th": ("舌", "透", "tʰ"), "d": ("舌", "定", "d"),
    "n":  ("舌", "儂", "n"),   "l":  ("舌", "來", "l"),
    "k":  ("牙", "該", "k"),   "kh": ("牙", "開", "kʰ"), "g":  ("牙", "搿", "ɡ"),
    "ng": ("牙", "牙", "ŋ"),
    "ts": ("齒", "精", "ts"), "tsh": ("齒", "親", "tsʰ"),
    "s":  ("齒", "心", "s"),  "z":   ("齒", "邪", "z"),
    "ci": ("腭", "見", "tɕ"), "chi": ("腭", "溪", "tɕʰ"),
    "ji": ("腭", "群", "dʑ"), "shi": ("腭", "曉", "ɕ"),
    "gn": ("腭", "娘", "ȵ"),
    "h":  ("喉", "好", "h"),   "gh": ("喉", "匣", "ɦ"),
}

# 零聲母分清濁（用戶 2026-10-07）：陰調 1 3 5 7 為清零，陽調 2 6 8 為濁零。
# 只用於判定，不寫進韻母音值。
CLEAR_ZERO_TONES = ("1", "3", "5", "7")      # 陰平・陰上・陰去・陰入 → 清零
MURDUR_ZERO_TONES = ("2", "6", "8")           # 陽平・陽上去・陽入 → 濁零

INITIAL_ORDER = ["", "p", "ph", "b", "m", "f", "v",
                 "t", "th", "d", "n", "l", "gn",
                 "k", "kh", "g", "ng",
                 "ci", "chi", "ji", "shi",
                 "ts", "tsh", "s", "z",
                 "h", "gh"]

# 聲母表的排列順序，用戶 2026-10-07 明文給的清單順序：
#   p幫 ph滂 b並 m明 f非 v奉／t端 th透 d定 n儂 l來／k該 kh開 g搿 ng牙 h好 gh匣／
#   c見 ch溪 j群 sh曉 gn娘／ts精 tsh親 s心 z邪／零。
# 與 INITIAL_ORDER（韻圖格位的排序基準）分開，不要合併。
INITIAL_TABLE_ORDER = ["p", "ph", "b", "m", "f", "v",
                       "t", "th", "d", "n", "l",
                       "k", "kh", "g", "ng", "h", "gh",
                       "ci", "chi", "ji", "shi", "gn",
                       "ts", "tsh", "s", "z",
                       ""]

# 聲母注音的顯示字形：語法鍵 gn 一律寫成 ȵ
INITIAL_LABEL = {"": "∅", "gn": "ȵ"}

PAL_MAP = {"": "i", "a": "ia", "aeq": "iaeq", "an": "ian", "aon": "iaon",
           "aq": "iaq", "au": "iau", "e": "ie", "eu": "ieu", "n": "in",
           "o": "io", "oe": "ioe", "on": "ion", "oq": "ioq", "q": "iq",
           "u": "iu", "un": "iun", "uq": "iuq"}

ZERO_MAP = {"ya": "ia", "yaeq": "iaeq", "yan": "ian", "yaon": "iaon",
            "yaq": "iaq", "yau": "iau", "ye": "ie", "yeu": "ieu",
            "yi": "i", "yin": "in", "yiq": "iq", "yo": "io", "yoe": "ioe",
            "yon": "ion", "yoq": "ioq", "yu": "iu", "yuaeq": "iuaeq",
            "yun": "iun", "yuq": "iuq",
            "wa": "ua", "waeq": "uaeq", "wan": "uan", "waon": "uaon",
            "we": "ue", "wen": "uen", "weq": "ueq", "woe": "uoe", "wu": "u"}

PLAIN = ["tsh", "gn", "kh", "ng", "gh", "ph", "ts", "th",
         "p", "b", "m", "f", "v", "t", "d", "n", "l", "k", "g", "h", "s", "z"]

# 音图行分组（唇舌牙腭齿喉）
GROUPS = [("唇音", ["p", "ph", "b", "m", "f", "v"]),
          ("舌音", ["t", "th", "d", "n", "l", "gn"]),
          ("牙音", ["k", "kh", "g", "ng"]),
          ("腭音", ["ci", "chi", "ji", "shi"]),
          ("齒音", ["ts", "tsh", "s", "z"]),
          ("喉音", ["", "h", "gh"])]

TONE_INFO = {
    "1": ("陰平", "44", "舒"), "2": ("陽平", "223", "舒"),
    "3": ("陰上", "51", "舒"), "5": ("陰去", "523", "舒"),
    "6": ("陽上去", "231", "舒"),
    "7": ("陰入", "43", "入"), "8": ("陽入", "23", "入"),
}
SHU_TONES = ["1", "2", "3", "5", "6"]
RU_TONES = ["7", "8"]

HU_ORDER = ["開", "合", "齊", "撮", "特"]
HU_DESC = {"開": "開口", "合": "合口", "齊": "齊齒", "撮": "撮口", "特": "特例"}

# ---------------- 分韵（28 韵 · 49 呼位） ----------------
# 湖韻（原歌韻）與河韻互為變體（湖＝合口、河＝開口），不構成對立，總韻數 28 不變
# （河為變體韻目，不計入韻數統計，見 VARIANT_RHYMES）。
# (韵目, 韵基, 韵目取字之读音, 中古大概来源（仅供参考）, {呼: [韵母]})
VARIANT_RHYMES = {"河"}
RHYME_TABLE = [
    # —— 陰聲韻（無韻尾）——
    ("皆", "ɑ",   "tha5",  "蟹攝泰佳皆夬（開合）＋假攝麻韻見系（齊齒）＋果攝歌韻白讀",
     {"開": ["a"], "合": ["ua"], "齊": ["ia"]}),
    ("麻", "o̝",   "mo2",   "假攝麻韻洪音；兼收果攝戈韻",
     {"開": ["o"], "齊": ["io"]}),
    ("灰", "e̞",  "hue1",  "蟹攝咍泰一等＋止攝合口白讀",
     {"開": ["e"], "合": ["ue"]}),
    ("豪", "ɔ",   "ghau2", "效攝豪肴宵蕭",
     {"開": ["au"], "齊": ["iau"]}),
    ("侯", "ɤɯ",  "gheu2", "流攝侯尤幽",
     {"開": ["eu"], "齊": ["ieu"]}),
    ("寒", "ø",   "ghoe2", "山攝寒桓＋咸攝覃談＋止攝合口",
     {"開": ["oe"], "合": ["uoe"], "齊": ["ioe"]}),
    ("湖", "uᵝ",  "wu2",   "遇攝模魚虞洪音＋果攝歌戈",
     {"合": ["u"]}),
    ("河", "əuᵝ", "ghou2", "湖韻變體（與湖韻不構成對立）——遇攝模魚虞洪音＋果攝歌戈",
     {"開": ["ou"]}),
    ("余", "y",   "yu2",   "遇攝魚虞細音",
     {"撮": ["iu"]}),
    ("支", "ʮ",   "tsyu1", "止攝支脂之知照日組＋遇攝魚虞知照組",
     {"開": ["yu"]}),
    ("資", "ɿ",   "tsy1",  "止攝支脂之精組",
     {"開": ["y"]}),
    ("衣", "iᶽ",  "i1",    "止攝支脂之微開口＋蟹攝齊祭",
     {"齊": ["i"]}),
    ("煙", "i",   "ie1",   "咸攝鹽嚴添＋山攝仙元先三四等（鼻尾脫落）",
     {"齊": ["ie"]}),
    # —— 陽聲韻（鼻尾／鼻化）——
    ("陽", "ã",   "tan3",  "梗攝庚耕白讀＋宕攝陽唐白讀",
     {"開": ["an"], "合": ["uan"], "齊": ["ian"]}),
    ("江", "ɑ̃",   "taon5", "宕攝唐陽＋江攝江",
     {"開": ["aon"], "合": ["uaon"], "齊": ["iaon"]}),
    ("真", "ən",  "tsen1", "臻攝痕魂＋真諄知照組＋曾梗攝一二等",
     {"開": ["en"], "合": ["uen"]}),
    ("侵", "iɲ",  "tshin1","深攝侵＋臻攝真＋曾梗攝三四等",
     {"齊": ["in"]}),
    ("雲", "yɲ",  "yun2",  "臻攝諄文合口三等見系",
     {"撮": ["iun"]}),
    ("東", "oŋ",  "ton1",  "通攝東冬鍾",
     {"開": ["on"], "齊": ["ion"]}),
    # —— 入聲韻（喉塞尾）——
    ("襪", "aʔ",  "maeq8", "山攝曷黠鎋薛＋咸攝合盍洽狎葉帖",
     {"開": ["aeq"], "合": ["uaeq"], "齊": ["iaeq"], "撮": ["iuaeq"]}),
    ("麥", "ɑʔ",  "maq8",  "梗攝陌麥＋宕攝藥鐸二三等",
     {"開": ["aq"], "齊": ["iaq"]}),
    ("質", "əʔ",  "tseq7", "臻攝質術物＋曾攝德職＋梗攝陌麥文讀＋深攝緝",
     {"開": ["eq"], "合": ["ueq"]}),
    ("雪", "iɪʔ",  "siq7",  "山攝屑薛細音＋梗攝錫＋深攝緝細音（齊齒）",
     {"齊": ["iq"]}),
    ("月", "yeʔ", "yuq8",  "山攝月屑薛細音＋臻攝物迄＋梗攝錫（撮口）",
     {"撮": ["iuq"]}),
    ("屋", "oʔ",  "oq7",   "通攝屋沃燭＋宕攝鐸",
     {"開": ["oq"], "齊": ["ioq"]}),
    # —— 特例四韻（不分開合齊撮）——
    ("嘸", "m̩",   "m2",    "明母白讀，成音節唇鼻音",
     {"特": ["m"]}),
    ("唔", "n̩",   "n6",    "泥母白讀，成音節舌尖鼻音",
     {"特": ["n"]}),
    ("五", "ŋ̩",   "ng6",   "疑母白讀，成音節舌根鼻音",
     {"特": ["ng"]}),
    ("而", "əl",  "er6",   "止攝日母「兒爾二」等；今讀捲舌元音",
     {"特": ["er"]}),
]

# 韵类四分（陰聲／陽聲／入聲／特例）
# 陽聲＝韻腹或韻尾帶鼻音成分。口诀：鼻尾 n ɲ ŋ、鼻化 ã ɑ̃ 者為陽聲；
# 帶喉塞尾 q 者為入聲；m̩ n̩ ŋ̩ er 四個自成一套者為特例；其餘為陰聲。
# 這裡比對的是 core 字面串，所以 core 隨音系表更新時（如 侵 in→iɲ、
# 雲 yn→yɲ）要同步補進下面那一串，否則會被誤判成陰聲韻。
CLASS_OF = {}
for _n, _c, _r, _s, _h in RHYME_TABLE:
    if "特" in _h:
        CLASS_OF[_n] = "特例韻"
    elif any(f.endswith("q") for f in sum(_h.values(), [])):
        CLASS_OF[_n] = "入聲韻"
    elif _c in ("ã", "ɑ̃", "ən", "iɲ", "yɲ", "oŋ"):
        CLASS_OF[_n] = "陽聲韻"
    else:
        CLASS_OF[_n] = "陰聲韻"
CLASS_ORDER = ["陰聲韻", "陽聲韻", "入聲韻", "特例韻"]


def parse_syllable(syl):
    """把拼音音节切成 (声母, 韵母)。返回 None 表示非单音节合法音节。"""
    if syl in ("m", "n", "ng"):
        return ("", syl)
    for p in ("chi", "shi", "ci", "ji"):
        if syl.startswith(p):
            return (p, PAL_MAP.get(syl[len(p):], syl[len(p):]))
    for p in PLAIN:
        if syl.startswith(p):
            return (p, syl[len(p):])
    if syl in ZERO_MAP:
        return ("", ZERO_MAP[syl])
    if syl in FINALS:
        return ("", syl)
    return None


def main():
    db = json.load(open(DB, encoding="utf-8"))

    inst = collections.defaultdict(lambda: {"ipa": set(), "chars": []})
    raw_syllables = set()
    bad = []

    for rec in db:
        ch = rec["character"]
        for m in rec["meaning"]:
            mm = re.match(r"^(.*?)([0-9])$", m[0])
            if not mm:
                bad.append((ch, m[0], "非單音節條目"))
                continue
            syl, tone = mm.group(1), mm.group(2)
            p = parse_syllable(syl)
            if p is None:
                bad.append((ch, m[0], "無法解析"))
                continue
            ini, fin = p
            if fin not in FINALS:
                bad.append((ch, m[0], "韵母不在表内: " + fin))
                continue
            raw_syllables.add(syl)
            # 用戶 2026-11-16 定案：韻圖格子只放「一字一音」的單字，
            # 多字條目（如何／如何然／介兒）即使讀音合某一格也不入圖，
            # 免得格子裡出現兩三個字組成的詞。字典本身仍保留這些條目。
            if len(ch) != 1:
                continue
            inst[(ini, fin, tone)]["ipa"].add(m[1])
            inst[(ini, fin, tone)]["chars"].append((ch, syl))

    # ---- 全部读音串的口径统计（供页面说明用） ----
    # 字典里的读音串去重后分三类：①单音节且带调（＝图里的小韵格位）
    # ②单音节但没标声调（入不了按声调排的格子）③不是单音节（多音节词）
    str_chars = collections.defaultdict(set)
    for rec in db:
        for m in rec["meaning"]:
            str_chars[m[0]].add(rec["character"])

    def _splits(s):
        mm = re.match(r"^(.*?)([0-9])$", s)
        if not mm:
            return None
        p = parse_syllable(mm.group(1))
        return p if (p and p[1] in FINALS) else False

    str_tones, str_untone, str_words = [], [], []
    for s in sorted(str_chars):
        if _splits(s) is None:
            str_untone.append(s)
        elif _splits(s) is False:
            str_words.append(s)
        else:
            str_tones.append(s)
    assert len(str_tones) == len(inst), (len(str_tones), len(inst))

    def _pair(s):
        return [s, "".join(sorted(str_chars[s]))]

    # 韵母 -> (韵目, 呼)
    fin_slot = {}
    for name, core, ref, src, hus in RHYME_TABLE:
        for hu, fl in hus.items():
            for f in fl:
                fin_slot[f] = (name, hu)
    missing = [f for f in FINALS if f not in fin_slot]
    assert not missing, missing

    # ---- 校验韵目取字确在本韵之内 ----
    lab_check = []
    for name, core, ref, src, hus in RHYME_TABLE:
        ok = False
        for rec in db:
            for m in rec["meaning"]:
                if m[0] != ref:
                    continue
                p = parse_syllable(re.match(r"^(.*?)([0-9])$", m[0]).group(1))
                if p and fin_slot.get(p[1], (None,))[0] == name:
                    ok = True
        lab_check.append((name, ref, ok))
        if not ok:
            print("!! 韵目取字不在本韵内：", name, ref, file=sys.stderr)

    def core_full(core, hus):
        """韻基欄要顯示的音值。

        一般韻就等於 core（主元音＋韻尾）。但若該韻的韻母本身帶 `~` 兩讀
        （按音系表只有 u[uᵝ~əuᵝ] 與 iq[iɪʔ~ieʔ] 兩個），就顯示完整的兩讀，
        例如雪韻顯示 iɪʔ~ieʔ（湖韻已按音節拆分為湖〔uᵝ〕與河〔əuᵝ〕兩韻目寫法，不再兩讀）。

        **不是**把各呼位格位的音值都列出來：像泰韻的 ɑ / uɑ / iɑ 是開口／合口／
        齊齒三個格位各自的值，不是「同一韻母的兩讀」，那屬於韻圖格位表裡的內容。
        """
        for f in sum(hus.values(), []):
            v = IPA_OF_FINAL[f]
            if "~" in v and v.split("~")[0] == core:
                return v
        return core

    CORE_FULL = {name: core_full(core, hus)
                 for name, core, ref, src, hus in RHYME_TABLE}

    # ---- 「音节 → 韻圖位置」對照表（給字音查詢網站與本站搜索條用）----
    # 位置串格式：<聲母><韻目><呼><聲調>，如 san1 → 心打開陰平、yuq8 → 濁零月撮陽入。
    # 聲母部分：零聲母要分清濁（陰調 1357 清零、陽調 268 濁零），非零聲母直接用名稱。
    # 特例四韻（韻母 m／n／ng／er）不能按常規小韻強行區分聲母和韻母：不標清零／濁零，
    # 呼位「特」改置於末尾括注（如 er1 → 而陰平（特））。
    SPECIAL_FINALS = {"m", "n", "ng", "er"}
    def ini_label(ini, fin, tone):
        if ini:
            return INITIALS[ini][1]
        if fin in SPECIAL_FINALS:
            return ""
        return "清零" if tone in CLEAR_ZERO_TONES else "濁零"

    syl_pos = {}
    for (ini, fin, tone), v in inst.items():
        name, hu = fin_slot[fin]
        if fin in SPECIAL_FINALS:
            pos = name + TONE_INFO[tone][0] + "（特）"
        else:
            pos = ini_label(ini, fin, tone) + name + hu + TONE_INFO[tone][0]
        for _c, s in v["chars"]:
            key = s + tone
            if pos not in syl_pos.setdefault(key, []):
                syl_pos[key].append(pos)

    # ---- 构建韵图结构 ----
    by_rhyme = collections.OrderedDict()
    for name, core, ref, src, hus in RHYME_TABLE:
        by_rhyme[name] = {"name": name, "core": core, "core_full": CORE_FULL[name],
                          "label_read": ref,
                          "src": src, "cls": CLASS_OF[name],
                          "variant": name in VARIANT_RHYMES,
                          "hus": collections.OrderedDict()}
        for hu in HU_ORDER:
            if hu not in hus:
                continue
            entry = {"hu": hu, "desc": HU_DESC[hu], "finals": []}
            for f in hus[hu]:
                entry["finals"].append({"final": f, "ipa": IPA_OF_FINAL[f]})
            by_rhyme[name]["hus"][hu] = entry

    for (ini, fin, tone), v in inst.items():
        name, hu = fin_slot[fin]
        h = by_rhyme[name]["hus"][hu]
        for fe in h["finals"]:
            if fe["final"] == fin:
                fe.setdefault("cells", []).append({
                    "ini": ini, "tone": tone,
                    "ipa": "/".join(sorted(v["ipa"])),
                    "chars": [c for c, s in v["chars"]],
                    "syl": sorted({s + tone for c, s in v["chars"]}),
                })
                break

    # 统计
    # 口径：多字条目（如「如何」「如何然」「介兒」）不算「字」，计数一律排除。
    single_db = [r for r in db if len(r["character"]) == 1]
    stats = {
        "chars": len(single_db),
        "records": sum(len(r["meaning"]) for r in single_db),
        "distinct_tone_syllables": len(inst),
        "distinct_base_syllables": len({(i, f) for (i, f, t) in inst}),
        "legal_syllables": len({re.sub(r"[0-9]$", "", m[0]) for r in single_db for m in r["meaning"]}),
        "rhymes": len(RHYME_TABLE) - len(VARIANT_RHYMES),
        "hu_units": sum(len(h) for _, _, _, _, h in RHYME_TABLE),
        "finals": len(FINALS),
        "initials": len(INITIALS),
        "strings_all": len(str_chars),
        "strings_syllable": len(str_tones),
        "strings_untone": [_pair(s) for s in str_untone],
        "strings_word": [_pair(s) for s in str_words],
        "single_total": len(str_tones) + len(str_untone),
        "bad": bad,
    }
    assert len(str_tones) + len(str_untone) + len(str_words) == len(str_chars)

    # ---- 校验：舒声韵只含 1/2/3/5/6，入声韵只含 7/8 ----
    tone_violation = []
    for rh in by_rhyme.values():
        tones = set()
        for h in rh["hus"].values():
            for fe in h["finals"]:
                for c in fe.get("cells", []):
                    tones.add(c["tone"])
        if rh["cls"] == "入聲韻":
            if tones - set(RU_TONES):
                tone_violation.append((rh["name"], "入聲韻含舒聲調", sorted(tones)))
        else:
            if tones & set(RU_TONES):
                tone_violation.append((rh["name"], "舒聲韻含入聲調", sorted(tones)))
    stats["tone_violation"] = tone_violation

    # ---- 代表字 ----
    all_cells = []
    for rh in by_rhyme.values():
        for h in rh["hus"].values():
            for fe in h["finals"]:
                for c in fe.get("cells", []):
                    all_cells.append(c)
    # 指定代表字：用戶點名某格用哪個字，先把這些字占住，貪心就不會再分給別的格。
    REP_OVERRIDE = {"yin2": "寅", "bi2": "鈹", "pin3": "餅", "ho1": "花", "gue6": "愧", "jiu6": "跪",
                    "ji6": "忌", "tsoe3": "展", "seu3": "溲", "faon5": "放",
                    "shie1": "掀", "tsen1": "爭", "i3": "匽", "zoq8": "璹"}
    used = set(REP_OVERRIDE.values())
    for c in sorted(all_cells, key=lambda x: len(x["chars"])):
        rep = next((ch for ch in c["chars"] if ch not in used), c["chars"][0])
        c["rep"] = rep
        used.add(rep)
    for c in all_cells:
        c.setdefault("rep", c["chars"][0])
    for c in all_cells:
        for _syl, _ch in REP_OVERRIDE.items():
            if _syl in c["syl"] and _ch in c["chars"]:
                c["rep"] = _ch

    cells_seen = sum(len(fe.get("cells", []))
                     for rh in by_rhyme.values()
                     for h in rh["hus"].values() for fe in h["finals"])
    stats["cells_built"] = cells_seen
    assert cells_seen == len(inst), (cells_seen, len(inst))

    # ---- 呼位一览（韵 × 呼，逐条列出） ----
    hu_units = []
    for name, core, ref, src, hus in RHYME_TABLE:
        rh = by_rhyme[name]
        for hu in HU_ORDER:
            if hu not in hus:
                continue
            fe_list = rh["hus"][hu]["finals"]
            n = sum(len(fe.get("cells", [])) for fe in fe_list)
            hu_units.append({
                "rhyme": name, "core": core, "core_full": CORE_FULL[name],
                "cls": CLASS_OF[name],
                "hu": hu, "desc": HU_DESC[hu],
                "finals": [fe["final"] for fe in fe_list],
                "ipa": [fe["ipa"] for fe in fe_list],
                "count": n,
            })

    # 韻基必須是該韻某個韻母音值的成員（含 `A~B` 兩讀中的任一個），
    # 也就是音系表更新 IPA_OF_FINAL 時要同步更新 RHYME_TABLE 第 2 欄。
    # 同時產出 core_full：把該韻所有格位的完整音值依「core 在前」排序，
    # 兩讀的韻（雪 iɪʔ~ieʔ）在總表就顯示兩個值，不只顯示主元音。
    # 湖韻已按音節拆分（湖〔uᵝ〕／河〔əuᵝ〕變體），總表不再顯示兩讀。
    core_bad = []
    for name, core, ref, src, hus in RHYME_TABLE:
        vals = set()
        for f in sum(hus.values(), []):
            vals |= set(IPA_OF_FINAL[f].replace("~", "|").split("|"))
        if core not in vals:
            core_bad.append((name, core))
            print("!! 韵基与韵母音值不符：", name, core, sorted(vals), file=sys.stderr)

    out = {
        "meta": {
            "source": ["https://siqyin.github.io/wugniu_zyinzozin/",
                       "https://github.com/SiqYin/wugniu_suwu"],
            "initials": INITIALS, "initial_order": INITIAL_ORDER,
            "initial_table_order": INITIAL_TABLE_ORDER,
            "initial_label": INITIAL_LABEL,
            "finals": FINALS, "ipa_of_final": IPA_OF_FINAL,
            "tone_info": TONE_INFO, "shu_tones": SHU_TONES, "ru_tones": RU_TONES,
            "hu_order": HU_ORDER, "hu_desc": HU_DESC,
            "class_order": CLASS_ORDER,
            "stats": stats,
        },
        "rhymes": list(by_rhyme.values()),
        "hu_units": hu_units,
        "syl_pos": syl_pos,
        "label_check": lab_check,
    }
    json.dump(out, open(os.path.join(HERE, "yuntu_data.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))

    # ---- 供网页使用的两部分：分韵方案（静态）+ 紧凑字音快照（离线兜底） ----
    scheme = {
        "initials": INITIALS, "initial_order": INITIAL_ORDER,
        "initial_table_order": INITIAL_TABLE_ORDER,
        "initial_label": INITIAL_LABEL,
        "clear_zero_tones": list(CLEAR_ZERO_TONES),
        "groups": GROUPS,
        "tone_info": TONE_INFO, "shu_tones": SHU_TONES, "ru_tones": RU_TONES,
        "hu_order": HU_ORDER, "hu_desc": HU_DESC, "class_order": CLASS_ORDER,
        "finals": FINALS, "ipa_of_final": IPA_OF_FINAL,
        "zero_map": ZERO_MAP, "pal_map": PAL_MAP, "plain": PLAIN,
        "rhymes": [{"name": n, "core": c, "core_full": CORE_FULL[n],
                    "cls": CLASS_OF[n], "label_read": r, "src": s,
                    "hus": [{"hu": hu, "finals": [{"final": f, "ipa": IPA_OF_FINAL[f]}
                                                  for f in hus[hu]]}
                            for hu in HU_ORDER if hu in hus]}
                   for n, c, r, s, hus in RHYME_TABLE],
        "live_url": "https://siqyin.github.io/wugniu_zyinzozin/data/DB_suhu.json",
        "dict_url": "https://siqyin.github.io/wugniu_zyinzozin/",
    }
    json.dump(scheme, open(os.path.join(HERE, "scheme.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))

    snap_cells = []
    for rh in by_rhyme.values():
        for h in rh["hus"].values():
            for fe in h["finals"]:
                for c in fe.get("cells", []):
                    seen_c, chars = set(), []
                    for ch in c["chars"]:
                        if ch not in seen_c:
                            seen_c.add(ch)
                            chars.append(ch)
                    snap_cells.append([c["ini"], fe["final"], c["tone"], c["ipa"],
                                       "".join(chars)])

    in_cells = set()
    for row in snap_cells:
        in_cells.update(row[4])
    db_chars = set()
    for rec in db:
        db_chars.update(rec["character"])
    extra_chars = "".join(sorted(db_chars - in_cells))

    snapshot = {
        "source": "builtin",
        "chars": stats["chars"], "records": stats["records"],
        "syllables": stats["legal_syllables"],
        "cells_count": stats["distinct_tone_syllables"],
        "strings": len(str_chars),
        "untone": [_pair(s) for s in str_untone],
        "words": [_pair(s) for s in str_words],
        # 有收字、但因為沒有可入格的讀音而一個格子都沒進的字（例如只有無調讀音的「吧」）。
        # 頁面要比對「線上抓回來的字庫是不是本快照的舊版子集」，需要完整的收字清單。
        "extra_chars": extra_chars,
        "cells": snap_cells,
        # 音節 → 韻圖位置，給「漢字韻圖位置查詢」離線用
        "syl_pos": syl_pos,
    }
    json.dump(snapshot, open(os.path.join(HERE, "snapshot.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))

    # ---- 給字音查詢網站用的位置表（複製過去後由那邊單獨抓）----
    # 形狀 {"san1": "心打開陰平", ...}；字音站查字時在蘇滬混合腔那一欄把位置標在音標後面。
    pos_map = {k: v[0] for k, v in syl_pos.items() if v}
    json.dump(pos_map, open(os.path.join(HERE, "yuntu_pos.json"), "w", encoding="utf-8"),
              ensure_ascii=False, separators=(",", ":"))
    print("位置表(音節→位置):", len(pos_map), "條 -> yuntu_pos.json")
    print("字符数(单字)     :", stats["chars"])
    print("读音条目(单字)   :", stats["records"])
    print("合法音节(不带调) :", stats["legal_syllables"])
    print("小韵格位(带调)   :", stats["distinct_tone_syllables"])
    print("表内韵母音节     :", stats["distinct_base_syllables"])
    print("分韵数           :", stats["rhymes"], " / 呼位数:", stats["hu_units"],
          " / 韵母:", stats["finals"])
    print("构拟格位         :", stats["cells_built"])
    print("读音串(去重)     :", stats["strings_all"],
          "= 单音节带调", stats["strings_syllable"],
          "+ 单音节无调", len(str_untone),
          "+ 非单音节", len(str_words))
    print("  无调单音节     :", [_pair(s) for s in str_untone])
    print("  非单音节       :", [_pair(s) for s in str_words])
    print("无法归韵/非单音节:", len(bad))
    for b in bad[:15]:
        print("   ", b)
    print("韵目取字校验:")
    for n, r, ok in lab_check:
        print("   ", n, r, "OK" if ok else "FAIL")


if __name__ == "__main__":
    main()

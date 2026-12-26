#!/usr/bin/env python3
"""Step 4 of the design preview: the pre-launch report page and the five-second test page.

usage: python3 make_step4.py <lighthouse dir, new> <lighthouse dir, current> <contrast.json> <artifact dir>

Reads what lh.sh and contrast.js wrote and writes <artifact dir>/step4/index.html (the report, in Chinese) and
<artifact dir>/step4/test.html (the timed test, in English, from fivesec.tmpl). The four pictures
step4/img/{new,current}-{phone,desktop}.webp are made separately (first screen of each home page).
Nothing here is a result of the five-second test: that needs real participants.
"""
import collections
import glob
import html
import json
import os
import statistics
import sys

NEW, CUR, CONTRAST, OUT = sys.argv[1:5]
HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = [('home', '首頁', '/'), ('about', '關於', '/about/'), ('methods', '方法', '/methods/'),
         ('facts', '城市重點資料', '/toronto/facts/'), ('areas', '分區索引', '/toronto/areas/'),
         ('article', '文章', '/insights/counting-churches/')]


def median_run(d, label, mode):
    runs = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(d, f'{label}-{mode}-*.json')))]
    runs = [r for r in runs if r.get('categories', {}).get('performance', {}).get('score') is not None]
    if not runs:
        return None
    runs.sort(key=lambda r: r['categories']['performance']['score'])
    r = runs[len(runs) // 2]
    a = r['audits']
    return {'n': len(runs), 'perf': round(r['categories']['performance']['score'] * 100),
            'a11y': round(r['categories']['accessibility']['score'] * 100),
            'bp': round(r['categories']['best-practices']['score'] * 100), 'seo': round(r['categories']['seo']['score'] * 100),
            'lcp': a['largest-contentful-paint']['numericValue'] / 1000, 'cls': a['cumulative-layout-shift']['numericValue'],
            'tbt': a['total-blocking-time']['numericValue'], 'kb': a['total-byte-weight']['numericValue'] / 1024}


def lh_rows():
    out = []
    for label, name, path in PAGES:
        for mode, mname in (('mobile', '手機'), ('desktop', '桌面')):
            n, c = median_run(NEW, label, mode), median_run(CUR, label, mode)
            if not n:
                continue
            def cell(k, fmt):
                new = fmt.format(n[k])
                return f'<td class="num">{new}</td><td class="num old">{fmt.format(c[k]) if c else "未量度"}</td>'
            out.append(f'<tr><th scope="row">{name}<br><span class="path">{path}</span></th><td>{mname}</td>'
                       + cell('perf', '{}') + cell('lcp', '{:.1f} 秒') + cell('cls', '{:.3f}') + cell('kb', '{:.0f} KB')
                       + f'<td class="num">{n["a11y"]} / {n["bp"]} / {n["seo"]}</td></tr>')
    return '\n'.join(out)


def lum(hexc):
    v = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def ratio(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


TOKENS = [('Ink 內文', '#10263F', 'Paper 頁面', '#F7F6EF'), ('Slate 輔助文字', '#455C72', 'Paper 頁面', '#F7F6EF'),
          ('Marine 連結', '#1D426F', 'Paper 頁面', '#F7F6EF'), ('Ink 內文', '#10263F', 'Mist 選取面板', '#E4EDF7'),
          ('Slate 輔助文字', '#455C72', '白色面板', '#FFFFFF'), ('白色文字', '#FFFFFF', 'Marine 頁首及按鈕', '#1D426F'),
          ('Mist 文字', '#E4EDF7', 'Marine 頁首', '#1D426F'), ('Ink 文字', '#10263F', 'Amber 主要按鈕', '#FFBD58'),
          ('Amber 焦點框', '#FFBD58', 'Marine 頁首', '#1D426F'), ('Paper 文字', '#F7F6EF', 'Ink 頁尾及深色頁面', '#10263F'),
          ('Mist 連結', '#E4EDF7', '深色面板', '#183451'), ('Amber 連結及按鈕', '#FFBD58', '深色面板', '#183451'),
          ('線條 #D5DCE3（非文字）', '#D5DCE3', 'Paper 頁面', '#F7F6EF')]


def token_rows():
    out = []
    for fn, f, bn, b in TOKENS:
        r = ratio(f, b)
        deco = '線條' in fn
        verdict = '裝飾線，不適用' if deco else ('AAA' if r >= 7 else 'AA' if r >= 4.5 else '只合大字' if r >= 3 else '不合格')
        out.append(f'<tr><td><span class="sw" style="background:{b};color:{f}">Aa</span></td><td>{fn} <code>{f}</code></td>'
                   f'<td>{bn} <code>{b}</code></td><td class="num">{r:.2f} : 1</td><td>{verdict}</td></tr>')
    return '\n'.join(out)


C = json.load(open(CONTRAST, encoding='utf-8'))
rows = C['rows']
tot = {k: sum(r[k] for r in rows) for k in ('pass', 'fail', 'unmeasured')}
npages = len({r['path'] for r in rows})
# a menu link that is not drawn at phone width reports its own colour as its background: leave those out
pairs = [p for p in C['pairs'] if p['fg'] != p['bg']]
low = '\n'.join(f'<tr><td>{"淺色" if p["scheme"] == "light" else "深色"}</td><td><span class="sw" style="background:{p["bg"]};color:{p["fg"]}">Aa</span> '
                f'<code>{p["fg"]}</code> 於 <code>{p["bg"]}</code></td><td class="num">{p["ratio"]:.2f} : 1</td><td class="num">{p["count"]:,}</td>'
                f'<td class="path">{html.escape(p["example"][:70])}</td></tr>' for p in pairs[:8])
why = collections.Counter()
for r in rows:
    for w in r['unmeasuredWhy']:
        why[w] += 1
WHY = {'elmPartiallyObscured': '文字被捲動框裁去一部分（闊表格）', 'shortTextContent': '只有一個字元', 'imgNode': '背景含圖片',
       'bgOverlap': '背景被其他元素覆蓋', 'pseudoContent': '背景含偽元素（圖例色塊）', 'elmPartiallyObscuring': '與其他元素部分重疊',
       'emptyValue': '空白選項', 'bgGradient': '漸變背景', 'bgImage': '背景圖片', 'nonBmp': '圖示字元', 'complexTextShadows': '文字陰影'}
whytxt = '、'.join(WHY.get(k, k) for k, _ in why.most_common())
lowest = min(p['ratio'] for p in pairs)

DOC = f'''<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>第四步：上線前報告</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;font:16px/1.7 system-ui,-apple-system,"Segoe UI","Noto Sans TC","PingFang TC","Microsoft JhengHei",sans-serif;color:#10263F;background:#F7F6EF}}
main{{max-width:1040px;margin:0 auto;padding:32px 20px 96px}}
h1{{font-size:30px;line-height:1.3;margin:0 0 8px}}
h2{{font-size:22px;line-height:1.35;margin:56px 0 12px;padding-top:24px;border-top:1px solid #10263F}}
h3{{font-size:17px;margin:28px 0 8px}}
p,li{{max-width:44em}}
.lead{{color:#455C72;margin:0 0 24px}}
.state{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin:24px 0;padding:0;list-style:none}}
.state li{{border-top:3px solid #1D426F;padding-top:12px;max-width:none}}
.state b{{display:block;font-size:17px}}
.state span{{color:#455C72;font-size:15px}}
.scroll{{overflow-x:auto;margin:12px 0 8px}}
table{{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums}}
th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid #D5DCE3;vertical-align:top}}
thead th{{font-size:14px;color:#455C72;border-bottom:1px solid #10263F;white-space:nowrap}}
.num{{text-align:right;white-space:nowrap}}
.old{{color:#455C72}}
.path{{font:13px/1.5 ui-monospace,Menlo,Consolas,monospace;color:#455C72;overflow-wrap:anywhere}}
code{{font:13px ui-monospace,Menlo,Consolas,monospace}}
.sw{{display:inline-block;min-width:44px;text-align:center;padding:2px 8px;border:1px solid #D5DCE3;border-radius:6px;font-weight:700}}
.todo{{background:#E4EDF7;border-radius:6px;padding:16px 20px;margin:16px 0}}
.todo p{{margin:0 0 8px}}.todo p:last-child{{margin:0}}
a{{color:#1D426F;text-underline-offset:3px}}
.btn{{display:inline-block;background:#1D426F;color:#fff;font-weight:700;text-decoration:none;padding:10px 18px;border-radius:6px;margin:4px 12px 4px 0}}
a:focus-visible{{outline:3px solid #10263F;outline-offset:2px}}
@media(max-width:600px){{main{{padding:24px 16px 64px}}h1{{font-size:24px}}}}
</style>
</head>
<body>
<main>
<h1>第四步：上線前報告</h1>
<p class="lead">量度對象是工作分支上的新版本，尚未上線。三項之中，兩項已有客觀量度；五秒測試必須由真人完成，這裏只備妥測試工具和預先訂明的合格標準。</p>
<ul class="state">
<li><b>效能</b><span>已量度（本機 Lighthouse，每頁三次取中位數）。Google PageSpeed 尚欠公開網址和 API 金鑰。</span></li>
<li><b>對比度</b><span>已量度：{npages} 頁、淺色和深色、手機和桌面，共 {tot["pass"]:,} 個文字元素。</span></li>
<li><b>五秒測試</b><span>尚未進行。測試頁和評分規則已備妥，需要最少 15 位真人參加者。</span></li>
</ul>

<h2>一、效能</h2>
<p>每格左邊是新版本，右邊灰色是現行網站（main 分支，同一部機器、同一設定）。分數只可在同一欄內比較。</p>
<div class="scroll" tabindex="0"><table>
<thead><tr><th>頁面</th><th>裝置</th><th colspan="2" class="num">效能分數</th><th colspan="2" class="num">LCP</th><th colspan="2" class="num">CLS</th><th colspan="2" class="num">傳輸量</th><th class="num">無障礙 / 最佳做法 / SEO</th></tr></thead>
<tbody>
{lh_rows()}
</tbody></table></div>
<div class="todo">
<p><b>與 PageSpeed Insights 的分別。</b>PageSpeed 用的是同一套 Lighthouse，但在 Google 的伺服器上、經真實網絡量度，分數通常比本機低幾分。它只能量度公開網址，而新版本現時只存在於工作分支。</p>
<p>可行做法有兩個：上線後立即量度並保留還原路徑；或先把分支放到一個臨時公開網址再量度。兩者都需要一條 PageSpeed API 金鑰，因為免金鑰的配額已用完。</p>
</div>

<h2>二、對比度</h2>
<h3>品牌顏色配對（按 WCAG 2.2 公式計算）</h3>
<div class="scroll" tabindex="0"><table>
<thead><tr><th>樣本</th><th>前景</th><th>背景</th><th class="num">對比</th><th>等級</th></tr></thead>
<tbody>
{token_rows()}
</tbody></table></div>
<p>內文需要 4.5 : 1，大字（24 px 或 18.66 px 粗體以上）和介面元件需要 3 : 1。</p>
<h3>實際頁面量度</h3>
<p>以 axe-core 逐個文字元素量度 {npages} 頁，每頁四個情況（淺色及深色、390 及 1440 px）：合格 {tot["pass"]:,} 個，不合格 {tot["fail"]} 個，無法自動量度 {tot["unmeasured"]:,} 個。量得的最低對比是 {lowest:.2f} : 1。</p>
<div class="scroll" tabindex="0"><table>
<thead><tr><th>模式</th><th>最低的顏色配對</th><th class="num">對比</th><th class="num">出現次數</th><th>例子</th></tr></thead>
<tbody>
{low}
</tbody></table></div>
<p>無法自動量度的原因：{whytxt}。這些元素用的仍是上表的顏色配對，但工具不能確定它們背後的像素，所以不計入合格數字。全站沒有文字疊在照片上。</p>
<p>城市地圖頁（例如 /toronto/）不在這次改動範圍內，表中的 <code>#5d6278</code> 屬於地圖頁原有顏色。</p>

<h2>三、五秒測試</h2>
<div class="todo"><p><b>尚未有任何結果。</b>以下是測試方法和預先訂明的標準。標準在收集答案之前訂定，之後不會更改。</p></div>
<h3>做法</h3>
<ol>
<li>找最少 15 位沒有看過新設計的人，最好是網站的目標讀者：教會領袖、植堂者、宣教機構同工。</li>
<li>請對方用自己的手機或電腦開啟測試頁。頁面顯示首頁第一屏 5 秒，然後問六條問題，全程約兩分鐘。</li>
<li>測試頁不記錄姓名或電郵，也不會把答案傳送到任何地方。對方完成後把畫面上的文字複製給你。</li>
<li>如想與現行設計比較，用隨機版本的連結，並把人數增至每個版本最少 15 人。</li>
</ol>
<p><a class="btn" href="test.html?v=new">開啟測試頁（新設計）</a><a class="btn" href="test.html">開啟測試頁（隨機版本）</a></p>
<p>這個預覽頁只有你可以開啟。要讓參加者使用，可當面把你的裝置交給對方，或把 <code>step4/test.html</code> 和 <code>step4/img/</code> 放到任何靜態網址。</p>
<h3>合格標準</h3>
<div class="scroll" tabindex="0"><table>
<thead><tr><th>問題</th><th>答案算作正確的條件</th><th class="num">合格線</th></tr></thead>
<tbody>
<tr><td>1. 這個網站是做甚麼的？</td><td>同時提到教會，以及地圖、地點或城市</td><td class="num">最少 80%</td></tr>
<tr><td>2. 你會先做甚麼？</td><td>提到搜尋或輸入城市、國家，或選一個城市</td><td class="num">最少 60%</td></tr>
<tr><td>3. 網站叫甚麼名字？</td><td>ChurchMaps 或 Church Maps（不計大小寫）</td><td class="num">最少 50%</td></tr>
<tr><td>4. 你認為是為誰而設？</td><td>不設合格線，只作記錄</td><td class="num">不適用</td></tr>
<tr><td>5. 三個形容外觀的詞</td><td>不設合格線；「沉悶」、「boring」或同義詞不多於 20%</td><td class="num">最多 20%</td></tr>
<tr><td>6. 信任程度（1 至 5）</td><td>中位數</td><td class="num">最少 4</td></tr>
<tr><td>安全檢查（第 1、4 題）</td><td>把網站理解為「哪裏沒有教會」或「屬靈需要排名」</td><td class="num">最多 10%</td></tr>
</tbody></table></div>
<h3>評分方法</h3>
<ul>
<li>兩個人各自按上表為每份答案評分，互不參考；意見不同的答案逐份討論，並記下不一致的數目。</li>
<li>顯示時間不在 4.8 至 5.5 秒之間的答案作廢（測試頁會記錄實際顯示時間）。</li>
<li>15 人的樣本誤差很大：15 人中 12 人答對是 80%，但 95% 置信區間約為 55% 至 93%。結果只能說明「沒有明顯問題」，不能證明細微差別。</li>
<li>任何一項不合格，先修改設計或文字，再找一批新的參加者重做，不重用已看過的人。</li>
</ul>
</main>
</body>
</html>
'''
os.makedirs(os.path.join(OUT, 'step4'), exist_ok=True)
open(os.path.join(OUT, 'step4', 'index.html'), 'w', encoding='utf-8').write(DOC)
open(os.path.join(OUT, 'step4', 'test.html'), 'w', encoding='utf-8').write(open(os.path.join(HERE, 'fivesec.tmpl'), encoding='utf-8').read())
print('step4: report', len(DOC), 'bytes; pages', npages, tot, 'lowest', round(lowest, 2))

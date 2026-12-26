#!/usr/bin/env python3
"""Write the overview page of the design preview: both boards, the comparison, the reference study and the checks.

usage: make_overview.py <study.json from refstudy.js> <out dir>/overview
The pictures (board-a.webp, board-b.webp, ref/<id>-d.webp, ref/<id>-p.webp) are put there beforehand.
Figures about the reference sites come from study.json, not from this file.
"""
import html, json, sys

study = json.load(open(sys.argv[1], encoding='utf-8'))
out = sys.argv[2]
E = html.escape

# what each site is noted for: (take, leave, directions that borrow)
NOTES = {
 'owid': ('深色品牌頁首配搜尋欄，搜尋欄內以實例提示可查甚麼。', '以數量標籤作賣點；業主已決定首頁不顯示城市數目。', 'A'),
 'evictionlab': ('一張紀實照片配一句具體發現作標題；深色區塊上以大數字呈現各地數據。', '首屏沒有搜尋入口。', 'A、B'),
 'opportunityatlas': ('地圖本身就是首屏畫面；青綠色數據色階；只有一個主要操作。', '全大寫加寬字距的標題。', 'A'),
 'censusreporter': ('紙色底配單一深色；首屏第一件事是選地方；全頁只有約十種文字樣式。', '內文 14 px 偏小。', 'A、B'),
 'trustforlondon': ('襯線標題配無襯線內文；以大數字作獨立段落；淺色色塊卡片。', '首屏沒有搜尋入口。', 'A、B'),
 'joshuaproject': ('同類宣教數據網站；深淺區塊交替分段。', '首屏用輪播，首要操作不明確；文字樣式多達四十餘種。', '—'),
 'acny': ('搜尋面板浮於照片之上，標題同時是搜尋欄的標籤。', '照片拼貼中有可辨認的會眾；橙色按鈕配白字對比不足。', 'B'),
 'lausanne': ('報告式分段；桌面內文 20 px；深色字配琥珀色按鈕。', '首屏沒有搜尋入口。', 'B'),
 'pew': ('以圖表和地圖作配圖，而非圖庫照片；主題標籤列。', '長列表式首頁，手機頁長逾一萬像素。', 'A'),
}
PARTIAL = {'joshuaproject': '主視覺圖片所在主機未能連線，影像佔比僅供參考。', 'pew': '標題字體（Typekit）未能載入，截圖顯示後備字體；字體名稱取自樣式表。',
           'trustforlondon': '部分圖片未能載入。'}


def body_px(m):
    return m['body'].split(' ')[-2].replace('px/' + m['body'].split('/')[-1].split(' ')[0], '') if m.get('body') else '—'


def site_card(k, v):
    d, p = v['views']['desktop']['m'], v['views']['phone']['m']
    take, leave, who = NOTES[k]
    fam = '、'.join([f[0] for f in d['families'] if 'Icon' not in f[0] and 'Symbol' not in f[0]][:2])
    body = d['body'].split(' ')
    bsize = next((x.split('px')[0] for x in body if 'px/' in x), '—')
    search = '有' if d.get('search') else '沒有'
    note = f'<p class="partial">{E(PARTIAL[k])}</p>' if k in PARTIAL else ''
    return f'''<article class="site">
 <div class="caps"><img src="ref/{k}-d.webp" width="720" height="450" loading="lazy" alt="{E(v['name'])} 桌面首屏截圖">
 <img src="ref/{k}-p.webp" width="208" height="450" loading="lazy" alt="{E(v['name'])} 手機首屏截圖"></div>
 <h3>{E(v['name'])}</h3><p class="url">{E(v['views']['desktop'].get('finalUrl', v['url']))}</p>
 <dl><div><dt>字體</dt><dd>{E(fam)}</dd></div>
 <div><dt>標題字級</dt><dd>{d['display']['size']:g} px（手機 {p['display']['size']:g}）</dd></div>
 <div><dt>內文字級</dt><dd>{E(bsize)} px</dd></div>
 <div><dt>文字樣式</dt><dd>{d['styleCount']} 種</dd></div>
 <div><dt>首屏影像</dt><dd>{d['pictureShare']}%（手機 {p['pictureShare']}%）</dd></div>
 <div><dt>首屏搜尋欄</dt><dd>{search}</dd></div></dl>
 <p><b>借鑑</b>{E(take)}</p><p><b>不取</b>{E(leave)}</p><p class="who">採用方向：{E(who)}</p>{note}
</article>'''


cards = '\n'.join(site_card(k, v) for k, v in study.items() if k in NOTES)

PAGE = '''<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ChurchMaps 視覺升級：第一步總覽</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lora:wght@400;500&family=DM+Sans:wght@400;700&family=Noto+Serif+TC:wght@600&display=swap">
<style>
:root{--marine:#1D426F;--ink:#10263F;--paper:#F7F6EF;--mist:#E4EDF7;--slate:#455C72;--amber:#FFBD58;--line:#CFD6DE}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:400 17px/1.75 "DM Sans","PingFang TC","Noto Sans TC","Microsoft JhengHei",sans-serif}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header{background:var(--marine);color:#fff;padding:48px 0 40px}
h1,h2,h3{font-family:Lora,"Noto Serif TC",serif;font-weight:600;line-height:1.3;margin:0}
h1{font-size:clamp(28px,4vw,42px)}header p{margin:12px 0 0;max-width:40em;color:var(--mist)}
.state{display:inline-block;margin-bottom:16px;padding:2px 10px;border:1px solid var(--amber);border-radius:6px;color:var(--amber);font-size:14px}
nav{background:var(--ink)}nav .wrap{display:flex;flex-wrap:wrap;gap:4px 20px;padding-block:6px}
nav a{color:#fff;font-size:15px;min-height:44px;display:inline-flex;align-items:center}
section{padding:56px 0;border-bottom:1px solid var(--line)}h2{font-size:28px;margin-bottom:16px}h3{font-size:20px}
p{margin:0 0 12px;max-width:42em}a{color:var(--marine)}a:focus-visible,button:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
header a:focus-visible,nav a:focus-visible{outline-color:var(--amber)}
.two{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:32px}
.dir img{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:6px;margin:12px 0}
.btn{display:inline-flex;align-items:center;min-height:44px;padding:0 20px;background:var(--marine);color:#fff;border-radius:6px;font-weight:700;text-decoration:none}
table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.6}th,td{text-align:left;vertical-align:top;padding:12px;border-top:1px solid var(--line)}
thead th{border-top:0;font-family:Lora,"Noto Serif TC",serif;font-size:18px}tbody th{width:9em;color:var(--slate);font-weight:700}
.tw{overflow-x:auto}ul{padding-left:1.2em;max-width:42em}li{margin-bottom:8px}
.sites{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin-top:24px}
.site{background:#fff;border:1px solid var(--line);border-radius:6px;padding:16px;font-size:15px;line-height:1.65}
.caps{display:grid;grid-template-columns:minmax(0,3.46fr) minmax(0,1fr);gap:8px;margin-bottom:12px}
.caps img{width:100%;height:auto;border:1px solid var(--line);display:block}
.url{color:var(--slate);font-size:13px;word-break:break-all}.site dl{margin:8px 0 12px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 12px}
.site dt{color:var(--slate);font-size:13px}.site dd{margin:0;font-weight:700}.site b{margin-right:.6em;color:var(--marine)}
.who{font-weight:700}.partial{color:var(--slate);font-size:13px}.small{color:var(--slate);font-size:15px}
footer{padding:32px 0;color:var(--slate);font-size:15px}
@media (max-width:900px){.two{grid-template-columns:minmax(0,1fr)}.sites{grid-template-columns:minmax(0,1fr)}section{padding:40px 0}}
</style></head><body>
<header><div class="wrap"><span class="state">預覽稿，尚未上線</span>
<h1>ChurchMaps 視覺升級<br>第一步：參考研究與兩個視覺方向</h1>
<p>2026 年 12 月 25 日。請選定方向 A 或 B；選定後才進入第二步。網站現時沒有任何改動。</p></div></header>
<nav aria-label="本頁內容"><div class="wrap"><a href="#directions">兩個方向</a><a href="#compare">比較</a><a href="#today">現況</a><a href="#study">參考研究</a><a href="#decide">待決定事項</a><a href="#checks">驗證紀錄</a></div></nav>
<main>
<section id="directions"><div class="wrap"><h2>兩個方向</h2>
<div class="two">
<div class="dir"><h3>方向 A「地圖集」</h3><p>深藍頁首配世界地圖，城市縮圖改用品牌的青綠色階，像一本可以查閱的城市地圖集。幾乎不依賴照片。</p>
<img src="board-a.webp" width="1974" height="1902" alt="方向 A 首頁設計稿：左為桌面 1440 px，右為手機 390 px"><a class="btn" href="../a/index.html" data-view="a">開啟方向 A 實機預覽</a></div>
<div class="dir"><h3>方向 B「街坊」</h3><p>以街景照片開場，搜尋面板浮於照片之上，像由街坊帶路的導覽。斜紋方格是照片的預留位置，照片待第三步確定。</p>
<img src="board-b.webp" width="1974" height="1902" alt="方向 B 首頁設計稿：左為桌面 1440 px，右為手機 390 px"><a class="btn" href="../b/index.html" data-view="b">開啟方向 B 實機預覽</a></div>
</div></div></section>

<section id="compare"><div class="wrap"><h2>比較</h2><div class="tw"><table>
<thead><tr><th></th><th>A 地圖集</th><th>B 街坊</th></tr></thead><tbody>
<tr><th>首屏主角</th><td>深藍頁首、世界地圖和搜尋欄</td><td>街景照片、標題和浮動搜尋面板</td></tr>
<tr><th>影像</th><td>以數據圖版代替照片</td><td>照片為主，圖版為輔</td></tr>
<tr><th>全站所需照片</th><td>約 5 至 6 張（初步估算）</td><td>約 18 至 22 張（初步估算）</td></tr>
<tr><th>手機效能</th><td>97 分，LCP 2.4 秒，首次載入 553 KB</td><td>97 分，LCP 2.4 秒，527 KB（未含照片，加入照片後會增加）</td></tr>
<tr><th>桌面效能</th><td>100 分，LCP 0.6 秒，819 KB</td><td>100 分，795 KB（未含照片）</td></tr>
<tr><th>無障礙</th><td>axe 無違規；對比無不合格</td><td>axe 無違規；照片位置上的文字像素對比最低 11.2:1（以預留方格量度，換上照片後須重測）</td></tr>
<tr><th>手機首張卡片位置</th><td>785 至 820 px（規定不超過 900）</td><td>823 至 858 px（規定不超過 900）</td></tr>
<tr><th>手機精簡列高度</th><td>360 及 390 px 闊時最高 115 px（規定不超過 120）</td><td>360 及 390 px 闊時最高 114 px</td></tr>
<tr><th>主要風險</th><td>縮圖改為青綠色後，與城市地圖頁的黃紅色不一致，須由業主決定</td><td>照片的授權、安全審查和效能成本；成敗取決於照片質素</td></tr>
<tr><th>較適合</th><td>重視數據可信度、上線快、維護成本低</td><td>重視親切感，並能持續供應合規照片</td></tr>
</tbody></table></div>
<p class="small">效能數字為本機 Lighthouse 12 三次取中位數，並非 Google PageSpeed；PageSpeed 須待有公開網址後於第四步提交。</p></div></section>

<section id="today"><div class="wrap"><h2>現況：為何顯得平淡</h2><ul>
<li>首頁八成文字是灰藍色（Slate），深淺對比弱。</li>
<li>最常見的文字是 14 px，九個參考網站的中位數是 16 px。</li>
<li>內容欄闊 1040 px，品牌指引訂明為 1280 px、12 欄。</li>
<li>全頁有 21 至 23 種文字樣式；兩個方向均減至 14 至 15 種。</li>
<li>首頁沒有照片，縮圖沿用黃紅色，與 Marine 版配色不一致。</li>
<li>效能和無障礙已經很好（手機 96 分、無障礙 100 分），升級後不得倒退。</li></ul></div></section>

<section id="study"><div class="wrap"><h2>參考研究</h2>
<p>2026 年 12 月 25 日以瀏覽器於 1440×900 及 390×844 開啟各網站的實際頁面，截取首屏，並讀取計算後的樣式。第十個網站 Redeemer City to City 未能量度（該站拒絕請求），故不納入。</p>
<ul><li><b>首屏分成兩類。</b>四個網站以數據為主（影像佔 0 至 45%），五個以影像為主（81 至 100%）。兩個方向各對應一類。</li>
<li><b>標題字級</b>中位數為 42 px（32 至 48）；ChurchMaps 現為 56 px，已符合品牌指引，毋須加大。</li>
<li><b>襯線配無襯線。</b>九個之中五個同時使用兩類字體，與品牌的 Lora 配 DM Sans 一致。</li>
<li><b>首屏搜尋欄。</b>五個網站有，其中三個以選地方或搜尋作首要操作。</li>
<li><b>按鈕對比。</b>琥珀或橙色按鈕配深色字的量得 10:1 以上，配白字的只有 2.2:1，印證品牌「琥珀色不配白字」的規定。</li></ul>
<div class="sites">
%CARDS%
</div></div></section>

<section id="decide"><div class="wrap"><h2>待業主決定的事項</h2><ol>
<li>選定方向 A、方向 B，或指明混合方式。</li>
<li>首頁縮圖是否改用青綠色階。城市地圖頁按既有決定維持黃紅色。</li>
<li>是否把內容欄由 1040 px 加闊至品牌指引的 1280 px。</li>
<li>是否接受以 Lora 大數字顯示每萬人教會數目；只顯示公共建築的城市不使用。</li>
<li>覆蓋程度是否改用三格深藍標記，取代現有的彩色圓點。</li>
<li>方向 A 桌面版是否把世界地圖放入頁首；手機版維持預設收起。</li>
<li>320 px 闊的手機上，個別城市名稱較長，精簡列會超過 120 px（現行網站亦然），是否接受。</li></ol></div></section>

<section id="checks"><div class="wrap"><h2>驗證紀錄</h2><div class="tw"><table>
<thead><tr><th>檢查</th><th>工具</th><th>結果</th></tr></thead><tbody>
<tr><th>效能</th><td>Lighthouse 12，本機，三次取中位數</td><td>現行首頁手機 96；A 手機 97；B 手機 97（未含照片）</td></tr>
<tr><th>無障礙</th><td>axe-core 4，深淺模式，390 及 1440 px</td><td>現行頁面、A、B 均無違規</td></tr>
<tr><th>對比</th><td>計算樣式對比；照片上文字另作像素量度</td><td>A 無不合格；B 照片位置上的文字最低 11.2:1</td></tr>
<tr><th>版面</th><td>320、390、768、1024、1440 px</td><td>A、B 均無橫向溢出；按鈕及輸入欄不小於 44 px</td></tr>
<tr><th>業主手機規定</th><td>實際量度卡片位置和高度</td><td>A、B 於 360 及 390 px 均符合</td></tr>
<tr><th>尚未進行</th><td>Google PageSpeed、五秒測試</td><td>分別需要公開網址和真人受試者，於第四步進行</td></tr>
</tbody></table></div>
<p class="small">另發現現行網站一項缺陷：/toronto/facts/ 在 390 px 闊的手機上頁面闊 551 px，會橫向捲動。建議於第二步一併修正。</p></div></section>
</main>
<footer><div class="wrap">參考網站截圖僅供設計研究，版權屬各網站所有。</div></footer>
<script>
document.addEventListener('click', function (e) {
  var a = e.target.closest ? e.target.closest('a[data-view]') : null;
  if (!a || window.parent === window) return;
  e.preventDefault();
  window.parent.postMessage({ previewView: a.getAttribute('data-view') }, '*');
});
</script>
</body></html>
'''
open(out + '/index.html', 'w', encoding='utf-8').write(PAGE.replace('%CARDS%', cards))
print('overview written,', len(cards), 'bytes of site cards')

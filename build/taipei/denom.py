# Name-based denomination / network rules for Taipei + New Taipei churches.
# Each rule: (regex on name+nick, family code, network English, network Chinese)
import re
EXCLUDE=[(r'(?<!神)召會|福音書房|主恢復','Local Church (Witness Lee) – left out'),(r'真耶穌','True Jesus Church – left out'),(r'新約教會|錫安山','New Testament Church – left out'),
 (r'耶和華見證|守望台','Jehovah’s Witnesses – left out'),(r'後期聖徒|摩門','Latter-day Saints – left out'),(r'統一教|統一家庭|世界和平統一','Unification – left out'),
 (r'上帝的教會世界福音宣教|安商洪|上帝的教會','World Mission Society Church of God – left out'),(r'全能神|東方閃電','Church of Almighty God – left out'),(r'新天地|耶穌教會聖殿|帳幕聖殿','Shincheonji – left out'),(r'基督科學','Christian Science – left out'),
 (r'一貫道|佛|宮$|廟$|寺$|道教|天理|巴哈伊|清真|回教|天上聖母|媽祖|慈惠堂|萬善|福德|祠|YMCA|避難小屋','not Christian or not a congregation')]
R=[
 (r'天主教|天主堂|聖母堂|總鐸|主教座堂','C','Catholic Archdiocese of Taipei','天主教台北總教區'),
 (r'東正教|正教會','O','Orthodox Church in Taiwan','台灣東正教會'),
 (r'聖公會','E','Taiwan Episcopal Church','台灣聖公會'),
 (r'台灣基督長老教會|臺灣基督長老教會|基督長老教會|長老教會.{0,6}[（(](七星|北中|台北|星中|泰中|新中|東部|中布|泰雅|阿美|太平洋|北部)','P','Presbyterian Church in Taiwan','台灣基督長老教會'),
 (r'中華基督教長老會|國語禮拜堂.*長老|長老會國語','R','Chinese Christian Presbyterian Church','中華基督教長老會'),
 (r'改革宗','R','Christian Reformed Presbyterian Church','基督教改革宗長老會'),
 (r'道生長老','R','Taosheng Presbyterian Church','台灣基督教道生長老會'),
 (r'聖約長老|正統長老|長老會','R','Presbyterian (other bodies)','長老會（其他）'),
 (r'信義會|路德','L','Lutheran churches (Taiwan Lutheran Church and others)','信義會'),
 (r'衛理公會|循道','W','Methodist Church in the Republic of China','中華基督教衛理公會'),
 (r'循理會','W','Free Methodist Church (Chinese Free Methodist)','基督教中華循理會'),
 (r'聖教會','W','Holiness Church of Taiwan','台灣聖教會'),
 (r'拿撒勒人','W','Church of the Nazarene','基督教拿撒勒人會'),
 (r'聖潔會','W','Chinese Holiness Church','中華聖潔會'),
 (r'歸正福音','R','Reformed Evangelical Church (Stephen Tong)','歸正福音教會'),
 (r'萬民長老','R','Presbyterian (other bodies)','長老會（其他）'),
 (r'全備福音','T','Full Gospel and Pentecostal churches','純福音及五旬節教會'),
 (r'神的教會','T','Church of God','神的教會'),
 (r'新生教團','K','New Life Mission (Shinsei)','基督教新生教團'),
 (r'台灣福音會','K','Taiwan Gospel Church','基督教台灣福音會'),
 (r'佳美宣教團','K','Jiamei Mission churches','佳美宣教團'),
 (r'中華傳道會','K','Chinese Evangelistic Association churches','中華傳道會'),
 (r'卓越','K','Evangelical Covenant Church of Taiwan','中華基督教行道會'),
 (r'救世軍','S','Salvation Army','救世軍'),
 (r'浸宣|浸信宣道','B','Chinese Baptist Convention (Baptist Mission)','中華浸信宣道會'),
 (r'浸信會|浸禮','B','Baptist churches (Taiwan Baptist Convention and others)','浸信會'),
 (r'貴格會|教友會','Q','Friends (Quaker) Church in Taiwan','台灣基督教貴格會'),
 (r'門諾','N','Mennonite Church in Taiwan','台灣基督教門諾會'),
 (r'安息日','A','Seventh-day Adventist Church','基督復臨安息日會'),
 (r'靈糧','G','Bread of Life churches','靈糧堂'),
 (r'行道會','K','Evangelical Covenant Church of Taiwan','中華基督教行道會'),
 (r'宣道會','K','Christian and Missionary Alliance','宣道會'),
 (r'台福','K','Evangelical Formosan Church','台福基督教會'),
 (r'崇真','K','Tsung Tsin Mission (Hakka)','基督教台灣崇真會'),
 (r'中華福音道|福音道','K','Chinese Evangelical Gospel Church','中華福音道'),
 (r'協同會','K','Alliance (Evangelical Alliance Mission) churches','基督教協同會'),
 (r'播道會','K','Evangelical Free Church','播道會'),
 (r'宣教會|中國佈道會|佈道會','K','Mission and evangelistic bodies','宣教與佈道會'),
 (r'基督教會臺灣|基督的教會|基督教會（基督|Church of Christ','K','Churches of Christ','基督的教會'),
 (r'神召會','T','Assemblies of God','神召會'),
 (r'四方福音|四方教會','T','Foursquare Gospel Church','四方福音會'),
 (r'純福音|全福|五旬節|使徒信心','T','Full Gospel and Pentecostal churches','純福音及五旬節教會'),
 (r'611|真道|旌旗|基督之家|新生命小組|新店行道|勝利之光|榮耀|豐收|錫安堂|權能|復興|火把','X',None,None),
 (r'聚會處|聚會所|基督徒.{0,6}(禮拜堂|會堂|聚會)|福音中心.*禮拜堂|禮拜堂','H','Christian assemblies (Brethren tradition, local assembly halls)','基督徒聚會處（禮拜堂）'),
 (r'中華基督教會|基督教會.{0,4}(台北|新北)','K','Church of Christ in China','中華基督教會'),
 (r'國際教會|International|Mandarin|English Church|Fellowship','I','International and expatriate churches','國際及外語教會'),
]
# named networks without a word for the denomination (looked up from network websites)
NET=[(r'約書亞','V','Joshua Team churches','約書亞團隊'),(r'淡江教會','V','Tamkang Church network','淡江教會'),(r'恩友中心|恩友教會','Q','Friends (Quaker) Church in Taiwan','台灣基督教貴格會'),
 (r'大衛帳幕','T','Tabernacle of David churches','大衛帳幕'),(r'佳美','K','Jiamei Mission churches','佳美宣教團'),(r'JCT','V','JCT churches','JCT教會'),(r'鎮海','V','Zhenhai churches','鎮海教會'),
 (r'基督國度','T','Kingdom of Christ churches','基督國度'),(r'新恩堂','V','Xin En Tang churches','新恩堂'),(r'台灣基督傳道會','K','Taiwan Christian Evangelistic Association','台灣基督傳道會'),
 (r'鄉村福音佈道','K','Rural Gospel Mission','鄉村福音佈道團'),(r'聖召會','W','Holiness bodies (Sheng Zhao Hui)','聖召會'),(r'聖經聖潔','W','Bible Holiness Church','聖經聖潔會'),(r'禮賢會','R','Rhenish Church','禮賢會'),
 (r'美好基督教會','V','Meihao churches','美好基督教會'),(r'基督愛教會','V','Christ Love churches','基督愛教會'),(r'信福先鋒','V','Xinfu Pioneer churches','信福先鋒教會'),(r'興起教會','T','Arise churches','興起教會'),(r'新榮耀堂','V','New Glory churches','新榮耀堂'),(r'復興堂','T','Revival Hall churches','復興堂'),
 (r'611|晨星','T','611 Bread of Life (Lingliang) network','611靈糧堂'),(r'旌旗','T','Banner Church network','旌旗教會'),(r'基督之家','V','Christ’s Home (Jidu Zhi Jia) churches','基督之家'),
 (r'新生命小組','T','New Life cell churches','新生命小組教會'),(r'勝利之光','T','Victory Light churches','勝利之光')]
def classify(text):
    for p,why in EXCLUDE:
        if re.search(p,text): return ('x',why,None)
    for p,f,en,zh in R:
        if re.search(p,text,re.I):
            if f=='X': break
            return (f,en,zh)
    for p,f,en,zh in NET:
        if re.search(p,text,re.I): return (f,en,zh)
    return ('U',None,None)

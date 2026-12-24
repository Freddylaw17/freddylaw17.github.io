import re
EXCL=re.compile(r"jehova|koninkrijkszaal|kingdom hall|mormon|heiligen der laatste|latter[- ]day|christian science|christ_scientist|nieuw[- ]apostolisch|new_apostolic|hersteld apostolisch|apostolisch genootschap|^apostolic$|christengemeenschap|quaker|vrienden \(quakers\)|liberal_catholic|vrij-katholiek|unitari|theosof|spiritual|universele kerk van het rijk|universal church of the kingdom|iglesia ni cristo|shincheonji|church of god the mother|witness lee|local church|branham|united pentecostal",re.I)
R=[('K',r'oud[- ]katholiek|old_catholic|old catholic'),
('O',r'orthodox|koptisch|coptic|armeens|armenian|syrisch|syriac|ethiopi|eritre|tewahedo|byzantijns|russisch'),
('C',r'rooms|roman_catholic|katholiek|catholic|parochie|r\.k\.|\brk\b|tridentijn|fssp|kapel van onze lieve vrouw'),
('S',r'leger des heils|salvation'),('A',r'advent'),('E',r'anglica|episcopal|christ church|english church'),
('W',r'methodist|wesley'),('V',r'broedergemeente|hernhut|moravian'),('L',r'luther'),('M',r'doopsgezind|mennonit|mennonite'),
('B',r'baptist|cama'),
('R',r'gereformeerd|reformed|presbyterian|ngk|cgk|presbyteriaans|calvin'),
('T',r'pinkster|pentecost|charismat|revival|full gospel|volle evangelie|miracle|deliverance|ministr|redeemed christian|mountain of fire|deeper life|chapel|assembl|assembleia|vineyard|hillsong|elim|bethel|new covenant|kingdom|apostolic church|church of pentecost|wereldzending|faith'),
('F',r'evangel|vrije|free church|bijbel|bible|christengemeente|icf|international christian|alliance|chinese|gemeente'),
('P',r'protestant|hervormd|pkn|waals|walloon|remonstrant|engelse hervormde|english reformed|molukse|gereja|kerk$|kerk\b')]
def fam(*texts):
    t=' | '.join(x for x in texts if x)
    for k,p in R:
        if re.search(p,t,re.I): return k
    return 'I'
def excluded(*texts):
    return bool(EXCL.search(' | '.join(x for x in texts if x)))

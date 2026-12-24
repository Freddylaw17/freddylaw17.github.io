# Last pass over the final list: drop a church whose display name (from OpenStreetMap or Overture)
# shows it is non-mainstream, another religion, or not a place of worship. Rewrites work/sp_churches.pkl.
import pickle,collections,sys
sys.path.insert(0,'build');from classify import classify
C=pickle.load(open('work/sp_churches.pkl','rb'))
import re
from classify import norm
# offices, shops, firms and other faiths that turned up under church-like names (mostly Overture listings)
NOT=re.compile(r'ADVOCACIA|ADVOGADOS|MINISTERIO PUBLICO|\bEDITORA\b|LIVRARIA|BARBER|LOJAS? ROUPAS|\bMODAS\b|ESCRITORIO|\bESCR\b|^DIOCESE|^ARQUIDIOCESE DE SP MISS|^ADMINISTRACAO|ISRAELITA|CENTRO ESPI|JESUS CRISTO DOS SANTOS|FEIRA VOCACIONAL|ASSOCIACAO DOS SERVIDORES|ASSOCIACAO PAULISTA DO MINISTERIO|ASSOCIACAO EDUCACIONAL|ESCOLAS ADVENTISTAS|^ASSOCIACAO PAULISTA LESTE|^ASSOCIACAO PAULISTANA DA IASD|COMUNIDADE HOSPITALAR|^ASSOCIACAO CULTURAL|KOLPING|ESCOLA BIBLICA|AMAS JABAQUARA|DIOCESE DO ESTADO|AYAHUASQ|\bDAIME\b|BUDIST|\bSINAGOGA')
bad=lambda n:((classify(n) or '?')[0]=='X' and classify(n)!='XU') or bool(NOT.search(norm(n)))
drop=[c['n'] for c in C if bad(c['n'])]
C=[c for c in C if not bad(c['n'])]
print('dropped',len(drop),collections.Counter(drop).most_common(10),'kept',len(C))
pickle.dump(C,open('work/sp_churches.pkl','wb'))

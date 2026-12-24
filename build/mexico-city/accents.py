import re
W="""Ampliación Nicolás Tomás José María Martín Juárez Jesús Asunción Concepción Sección Jardín Anáhuac México Revolución Constitución Álvaro Obregón Benito Héroes Unión Ángel Ángeles Andrés Matías Simón Ramón Agustín Sebastián Bartolomé Lázaro Inés Bárbara Lucía Mónica Verónica Cristóbal Fátima Belén Moisés Ascensión Purísima Guadalupe Tláhuac Coyoacán Tlalpan Iztacalco Azcapotzalco Cuauhtémoc Xochimilco Pedregal Ejército Nación Independencia Nápoles Narvarte Mixcóac Tacubaya Santa Úrsula Colonia Industrial Pantitlán Peñón Baños Aragón Tepeyac Zacatenco Ticomán Cuchilla Valle Gómez Pérez Hernández Martínez Rodríguez González Sánchez Ramírez López Díaz Gutiérrez Jiménez Vázquez Álvarez Fernández Domínguez Ruíz Ortíz Ruiz Cortés Hidalgo Galeana Guerrero Morelos Zaragoza Allende Victoria Ciénega Cañada Montaña Señora Señor Niño Espíritu Corazón Oración Misión Evangélica Católica Cristiana Pentecostés Bíblica Bautista Metodista Presbiteriana Apostólica Adventista Día Séptimo Pacífico Atlántico Rosario Ecatepec Tlatelolco Xóchitl Tepito Lagunilla Ixtapalapa Iztapalapa Culhuacán Churubusco Tlacopac Chimalistac Copilco Ajusco Tepepan Topilejo Tulyehualco Mixquic Tecómitl Oztotepec Atocpan Ostotepec Míxquic Tecomitl Zapotitlán Tlaltenco Tláhuac Ixtayopan Nopalera Olivar Plateros Florida Alpes Lomas Cerro Ermita Pueblo Barrio Estación Línea Teléfonos Ferrocarril Petróleos Electricistas Periodistas Escuadrón Policía Agrícola Oriental Jardines Nezahualcóyotl Moctezuma Cuitláhuac Tláloc Quetzalcóatl Xólotl Ixtlahuacán Tolán Tenochtitlán Huipulco Ocotepec Santiaguito Ánimas Mártires Apóstol Pío Mateo Pablo Pedro Lucas Bernabé Esteban Isidro Juárez Ignacio Joaquín Cosmé Damián Felipe Jerónimo Germán Ánimas Pentecostal Evangelio Edén Jerusalén Belén Sión Sinaí Hebrón Betél Getsemaní Galilea Nazaret Jordán Génesis Éxodo Emaús Ebenézer Shalóm Agrupación Comunión Reunión Salvación Restauración Visión Bendición Adoración Bíblico Bíblica Evangélico Católico Apostólico Santísima Santísimo Resurrección Transfiguración Purificación Anunciación Encarnación Visitación Exaltación Redención Rocío Río Josué Efraín Rubén Isaías Jeremías Elías Zacarías Nehemías Mesías Congregación Asociación Fundación Educación Habitación Población Generación Liberación Renovación Unción Pasión Sanación Intercesión Alianza Misiones Pentecostés Cristóbal Teresita Pío Lázaro Ángeles Policía Teología Jesucristo Fraternidad Oración Comisión Sabiduría Edificación Evangelización Glorificación"""
M={}
for w in W.split():
    import unicodedata
    b=''.join(ch for ch in unicodedata.normalize('NFD',w) if unicodedata.category(ch)!='Mn')
    if b!=w: M[b.lower()]=w
BAD={'sion':None,'betel':None,'shalom':None,'ruiz':None,'ortiz':None,'pablo':None,'pedro':None}
for k in ['sion','betel','shalom','ruiz','ortiz']: M.pop(k,None)
M['sion']='Sión'
def acc(s):
    if not s: return s
    def f(m):
        w=m.group(0); r=M.get(w.lower())
        if not r: return w
        if w.isupper(): return r.upper()
        if w[0].isupper(): return r[0].upper()+r[1:]
        return r.lower()
    r=re.sub(r"[A-Za-z]+",f,s)
    r=re.sub(r"\b(\d+)(A|Ra|Er|O|Ro|Va|Ta|Da|Ma|Na)\b",lambda m:m.group(1)+m.group(2).lower(),r)
    return r.replace("Evangelical Unión","Evangelical Union").replace("Union Church","Union Church")
if __name__=='__main__':
    for t in ['Ampliacion Nativitas 3','Pueblo San Nicolas Totolapan','Iglesia de Jesus Nazareno','Calle Jose Maria Morelos 12','Mision Evangelica Sion','Seccion 16']: print(acc(t))

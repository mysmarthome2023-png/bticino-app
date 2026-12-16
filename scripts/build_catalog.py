import openpyxl,json,sys
wb=openpyxl.load_workbook(sys.argv[1],data_only=True)
names={'LivingNow':'Living Now','LivingLight':'Living Light','LightNow':'Light Now','Idrobox':'Idrobox','Axolute':'Axolute','Classia':'Classia','Luna':'Luna','Matix':'Matix'}
out=[];bad=0
for ws in wb:
  s=names.get(ws.title,ws.title)
  for r in ws.iter_rows(min_row=2,values_only=True):
    c,d,p=(r+(None,None,None))[:3]
    if not c: continue
    c=str(c).strip(); d=str(d or '').strip()
    try: p=round(float(p),2)
    except: p=None; bad+=1
    out.append([c,d,p,s])
W={'W':'לבן','M':'חול','G':'שחור'}
def tri(base,desc,price,mod=''):
  return [[f'K{k}{base}',f'{desc} {W[k]}{mod}',price,'Living Now חכם'] for k in 'WMG']
S=[
 ['K4500C','מתאם רשת Netatmo 2 מודול + פנל תרחיש כניסה/יציאה',2160.9],
 ['K4510C','מתאם רשת Netatmo 2 מודול + מפסק סוללה תרחיש כניסה/יציאה',2160.9],
 ['K4531C','יחידת מיתוג 16A Netatmo 1 מודול',882.3],
 ['K4003C','מפסק יחיד/חילוף Netatmo 250W 1 מודול',899.9],
 ['K4027C','מפסק תריס Netatmo 1 מודול',1075.2],
 ['K4027CIL','לחצן תריס Netatmo 1 מודול',1075.2],
 ['K4411C','דימר אוניברסלי Netatmo 1 מודול',1575.6],
 ['K4003CWI','מפסק סוללה לתאורה 1 מודול (אלחוטי)',829.7],
 ['K4570CWI','מפסק סוללה תרחיש כניסה/יציאה 1 מודול',829.7],
 ['K4574CWI','מפסק סוללה תרחיש בוקר/לילה טוב 1 מודול',829.7],
 ['K4027CWI','מפסק סוללה לתריס 1 מודול',829.7],
 ['K4007CWI','מפסק סוללה RGB לתאורה 1 מודול',1233.8],
 ['K4003CW','לוח אלחוטי עה"ט הדלקה/כיבוי (למסגרת 55)',857.0],
 ['K4003DCW','לוח אלחוטי עה"ט 2 הדלקות תאורה (למסגרת 55)',1133.6],
 ['K4027CW','לוח אלחוטי עה"ט עלה/ירד (למסגרת 55)',899.9],
 ['K4575CW','לוח אלחוטי עה"ט 4 תרחישים (למסגרת 55)',1129.2],
 ['K4574CW','לוח אלחוטי עה"ט תרחיש בוקר/לילה טוב (למסגרת 55)',1129.2],
 ['K4570CW','לוח אלחוטי עה"ט תרחיש כניסה/יציאה (למסגרת 55)',1028.4],
 ['FC80CC','מגען 20A Netatmo לפס דין, 1 מודול',2021.8],
 ['FC80GT','מתאם אפליקציה Netatmo לפס דין, 2 מודול',1788.1],
 ['FC80RC','מפסק לוח Netatmo עד 16A לפס דין, 1 מודול',1175.3],
 ['FC80GCS','ממסר מדידה וניהול אנרגיה 20A Netatmo לפס דין',81.9],
]
smart=[[c,d,p,'Living Now חכם'] for c,d,p in S]
for base,desc,p in [('30M2','כיסוי למתאם רשת Netatmo 2 מודול',52.7),('40M2','מנענע 2 מודול תרחיש כניסה/יציאה',52.7),('40','מנענע 1 מודול תרחיש כניסה/יציאה',61.5),('31','כיסוי ליחידת מיתוג 16A',39.5),('39','מנענע למפסק RGB 1 מודול',46.1),('41','מנענע 1 מודול תרחיש בוקר/לילה טוב',105.3),('05','כיסוי למפסק תריס/דימר Netatmo 1 מודול',37.4),('01','מנענע למפסק חכם 1 מודול',59.9),('36M2','מנענע ללוח אלחוטי 2 הדלקות',105.5),('01M2','מנענע רחב 2 מודול ללוח אלחוטי',57.0),('43M2','מנענע ללוח אלחוטי עלה/ירד',52.7),('37M2','מנענע ללוח אלחוטי 4 תרחישים',105.3),('41M2','מנענע ללוח אלחוטי בוקר/לילה טוב',65.8)]:
  smart+=tri(base,desc,p)
import os
ex=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'extras.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),'extras.json')) else []
have={x[0].upper() for x in smart+out}
ex=[x for x in ex if x[0].upper() not in have]
allc=smart+out+ex
json.dump({'date':'10.06.2026','items':allc},open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
print(len(out),len(smart),len(ex),bad)

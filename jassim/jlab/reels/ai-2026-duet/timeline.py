import json,wave
def dur(id):
    w=wave.open(f'build/{id}.wav');return w.getnframes()/w.getframerate()
TXT={"01m":"الذكاء الاصطناعي فضحني!","01s":"شوف شنو قال عني!","03":"ستوب ستوب! واحد واحد","04":"زين، بس أنا أول!",
"05":"وآخر شي قاله لي... ما توقعته أبد","06":"ههه! ما توقعت منك غير هالشي!","07":"انتظر انتظر... شوف لقبك أول",
"08":"الأكل؟! سنة كاملة؟","09":"شنو أسوي، الذكاء الاصطناعي طباخي!","10":"منو أحسن؟","11":"قال إن 2027...",
"12":"لا لا لا! لا تقولين! خلهم يجربونه بنفسهم","13":"تابعنا وعلّق 2026، ويوصلك بالخاص!","14":"بس انتظر... الذكاء الاصطناعي شنو قال عنك إنت؟"}
lines=[];sfx=[]
def L(id,at,who,cap=None,files=None):
    files=files or [id];d=max(dur(f) for f in files)
    lines.append(dict(id=id,start=round(at,3),dur=round(d,3),who=who,text=TXT[cap or id],files=files));return at+d
S=[0,3.0,7.0,12.0,18.1,23.9,28.6,34.5,40.0]
L("01m",.2,"M");L("01s",.45,"S")
sfx+= [("boom",0.0,.5),("pop",.3,.5),("pop",.7,.5)]
sfx+= [("whistle",3.0,.7),("stop",3.05,.5),("pop",3.3,.6)]
e=L("03",3.5,"M");L("04",e+.1,"S")
sfx+=[("whoosh",e+.05,.5)]
sfx+=[("whoosh",7.0,.6),("riser",9.9,.5),("pop",7.4,.5)]
L("05",7.3,"S")
sfx+=[("whoosh",12.0,.6),("ding",12.35,.6),("pop",12.6,.4),("pop",12.8,.4)]
e=L("06",12.8,"M");L("07",e+.15,"S");sfx+=[("whoosh",e+.1,.5)]
sfx+=[("whoosh",18.1,.6),("ding",18.45,.6)]+[("pop",18.7+i*.18,.45) for i in range(4)]
e=L("08",18.9,"S");L("09",e+.1,"M");sfx+=[("whoosh",e+.05,.5)]
sfx+=[("whoosh",23.9,.6),("ding",24.1,.7),("ding",25.0,.7),("whoosh",25.85,.5)]
L("10",25.9,"B",files=["10m","10s"])
sfx+=[("riser",27.2,.35),("whoosh",28.6,.6),("break",28.85,.8),("boom",28.85,.7)]
e=L("11",29.8,"S");L("12",e-.25,"M");sfx+=[("stop",e-.25,.5)]
sfx+=[("whoosh",34.5,.6),("click",34.95,.8),("pop",35.05,.5)]+[("key",35.5+i*.13,.6) for i in range(4)]+[("fly",36.2,.6),("ding",36.75,.5)]
L("13",35.6,"B",files=["13m","13s"])
sfx+=[("whoosh",40.0,.6)]
e=L("14",40.05,"S")
total=round(e+.12,3)
json.dump(dict(total=total,scenes=S,lines=lines,sfx=[dict(n=a,t=round(b,3),v=c) for a,b,c in sfx]),open('build/timeline.json','w'),ensure_ascii=False,indent=1)
print(total);[print(l['id'],l['start'],round(l['start']+l['dur'],2)) for l in lines]

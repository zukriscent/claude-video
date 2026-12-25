import json
W=json.load(open("words.json"));t=0;S=[]
for k,ws in W.items():
    lead=.18;d=lead+ws[-1][2]+(.28 if k!="outro" else 1.8)
    w=[[a,round(t+lead+b,3),round(t+lead+c,3)] for a,b,c in ws]
    ch=[];cur=[]
    for x in w:
        if cur and (len(" ".join(y[0] for y in cur))+len(x[0])+1>18 or len(cur)>=3):ch.append(cur);cur=[]
        cur.append(x)
        if x[0][-1] in ".,?":ch.append(cur);cur=[]
    if cur:ch.append(cur)
    # merge lone short leftovers is unnecessary; sentence starts for reveals
    ss=[w[0][1]]+[w[i+1][1] for i in range(len(w)-1) if w[i][0][-1] in ".?"]
    S.append(dict(id=k,t=round(t,3),d=round(d,3),vo=round(t+lead,3),ch=ch,ss=ss));t+=d
json.dump(S,open("tl.json","w"),ensure_ascii=False);open("tl.js","w").write("const TL="+json.dumps(S,ensure_ascii=False));print(t)

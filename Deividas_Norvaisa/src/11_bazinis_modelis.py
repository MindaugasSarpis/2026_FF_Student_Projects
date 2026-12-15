# 11 zingsnis: bazinis "issisukinejimo" modelis (NKA: teksto vektorizavimas + teksto klasifikavimas)
# uzduotis: is (klausimas, atsakymas) nuspeti atsakymo aiskuma: Clear Reply / Ambivalent / Clear Non-Reply
# palyginimui keli modeliai, kad matytume, ar modelis ismoksta daugiau nei atsakymo ilgi (pamoka is Johnsono)
import pathlib, numpy as np, pandas as pd, joblib
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import f1_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
ROOT=pathlib.Path(__file__).resolve().parents[1]; EXT=ROOT/"data"/"external"; MOD=ROOT/"models"; MOD.mkdir(exist_ok=True)
SEED=80085
tr=pd.read_csv(EXT/"clarity_train.csv"); te=pd.read_csv(EXT/"clarity_test.csv")
def paruosti(d):
    d=d.copy(); d["q"]=d["question"].fillna(d["interview_question"]).astype(str); d["a"]=d["interview_answer"].fillna("").astype(str)
    d["y"]=d["clarity_label"].replace({"Ambivalent Reply":"Ambivalent"}); return d[d.y.notna()]
tr,te=paruosti(tr),paruosti(te)
print("Mokymo klases:",tr.y.value_counts().to_dict()); print("Testo klases:",te.y.value_counts().to_dict())

from pozymiai import Pozymiai   # klase atskirame faile, kad issaugota modeli butu galima ikelti kitur
LR=lambda:LogisticRegression(C=2.0,max_iter=3000,class_weight="balanced")
MODELIAI={
 "dazniausia klase":Pipeline([("f",Pozymiai(False,True)),("m",DummyClassifier(strategy="most_frequent"))]),
 "tik ilgis+taisykles":Pipeline([("f",Pozymiai(False,True)),("m",LR())]),
 "TF-IDF":Pipeline([("f",Pozymiai(True,False)),("m",LR())]),
 "TF-IDF+ilgis+taisykles":Pipeline([("f",Pozymiai(True,True)),("m",LR())])}
X,y=list(zip(tr.q,tr.a)),tr.y.to_numpy(dtype=object); Xt,yt=list(zip(te.q,te.a)),te.y.to_numpy(dtype=object)
cv=StratifiedKFold(5,shuffle=True,random_state=SEED); rez=[]
for v,m in MODELIAI.items():
    p=cross_val_predict(m,X,y,cv=cv); m.fit(X,y); pt=m.predict(Xt)
    rez.append((v,f1_score(y,p,average="macro"),f1_score(yt,pt,average="macro")))
print("\n=== Macro-F1 (5 dalių kryžminė patikra mokymo rinkinyje | testo rinkinys) ===")
for v,a,b in rez: print(f"  {v:25s} CV={a:.3f}  testas={b:.3f}")
geriausias=MODELIAI["TF-IDF+ilgis+taisykles"]; pt=geriausias.predict(Xt)
print("\nTF-IDF+ilgis+taisykles testo rinkinyje:\n",classification_report(yt,pt,digits=3))
lab=["Clear Reply","Ambivalent","Clear Non-Reply"]
print("Painiavos matrica (eilutes = tikra, stulpeliai = spejimas):",lab); print(confusion_matrix(yt,pt,labels=lab))
joblib.dump(geriausias,MOD/"clarity_bazinis.joblib"); print("\nModelis issaugotas: models/clarity_bazinis.joblib")
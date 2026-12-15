# 4 zingsnis: rankinio zymejimo imtis (validacija)
# sluoksniai pagal tai, ar metodai sutaria: abu "nukrypo", tik sbert, tik tfidf, ne vienas
# zymejimo failas AKLAS: jame nera metodu ivertinimu, kad zymedamas nebutum paveiktas (blind analysis)
import pathlib, numpy as np, pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"
N_SLUOKSNIUI=15; rng=np.random.default_rng(80085)
sb=pd.read_csv(RES/"nukrypimas_sbert.csv"); tf=pd.read_csv(RES/"nukrypimas_tfidf.csv")
d=sb[["qa_id","sesija","klausejas","klausimas","atsakymas","tikras_klausimas","nukrypo","rangas"]].rename(columns={"nukrypo":"sbert","rangas":"rangas_sbert"})
d=d.merge(tf[["qa_id","nukrypo","rangas"]].rename(columns={"nukrypo":"tfidf","rangas":"rangas_tfidf"}),on="qa_id")
d=d[d.tikras_klausimas]
d["sluoksnis"]=np.select([d.sbert&d.tfidf,d.sbert&~d.tfidf,~d.sbert&d.tfidf],["abu","tik_sbert","tik_tfidf"],"nei_vienas")
dydziai=d.sluoksnis.value_counts(); print("Sluoksniu dydziai (populiacija):\n",dydziai.to_string())
imtis=pd.concat([g.sample(min(N_SLUOKSNIUI,len(g)),random_state=80085) for _,g in d.groupby("sluoksnis")])
imtis["svoris"]=imtis.sluoksnis.map(dydziai)/imtis.sluoksnis.map(imtis.sluoksnis.value_counts())   # tikimybes atvirkstinis dydis
imtis=imtis.sample(frac=1,random_state=1)   # sumaisom, kad sluoksniai nesimatytu is eiles
raktas=imtis[["qa_id","sluoksnis","sbert","tfidf","rangas_sbert","rangas_tfidf","svoris"]]
raktas.to_csv(RES/"zymejimo_raktas.csv",index=False)   # NEATIDARYTI kol nebaigtas zymejimas
z=imtis[["qa_id","sesija","klausimas","atsakymas"]].copy(); z["mano_zyme"]=""; z["komentaras"]=""
z.to_csv(RES/"zymejimas.csv",index=False,sep=";",encoding="utf-8-sig")   # ; ir utf-8-sig: kad Excel atidarytu gerai
print(f"\nZymejimui: results/zymejimas.csv ({len(z)} poru). mano_zyme: 1 = nukrypo, 0 = atsake, ? = neaisku")
# bendri pozymiai issisukinejimo modeliams (naudoja 11 zingsnis ir analizes irankis)
import re, numpy as np, scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.base import BaseEstimator, TransformerMixin
class Pozymiai(BaseEstimator,TransformerMixin):
    """TF-IDF atsakymui + TF-IDF klausimui + paprasti pozymiai (ilgis, zodziu sutapimas, taip/ne pradzia)"""
    def __init__(self,tekstas=True,ilgis=True): self.tekstas,self.ilgis=tekstas,ilgis
    def _papr(self,X):
        zod=lambda t:set(re.findall(r"[a-z']+",t.lower()))
        f=[[np.log1p(len(a.split())),len(zod(q)&zod(a))/max(len(zod(q)),1),
            float(bool(re.match(r"^\W*(yes|no|yeah|absolutely|of course|i do|i did|i don't|i didn't)\b",a.lower()))),
            float(bool(re.search(r"\b(i don't know|i don't recall|i can't remember|not aware)\b",a.lower()))),
            float(bool(re.search(r"\b(i'm not going to|i won't|i can't comment|not going to comment)\b",a.lower())))] for q,a in X]
        return sp.csr_matrix(np.array(f))
    def fit(self,X,y=None):
        if self.tekstas:
            self.ta=TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=30000,sublinear_tf=True).fit([a for q,a in X])
            self.tq=TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=10000,sublinear_tf=True).fit([q for q,a in X])
        return self
    def transform(self,X):
        m=[]
        if self.tekstas: m+=[self.ta.transform([a for q,a in X]),self.tq.transform([q for q,a in X])]
        if self.ilgis: m.append(self._papr(X))
        return sp.hstack(m).tocsr()
# 12 zingsnis: apmoko clarity_v2 modeli (RoBERTa-base, 9 atsakymo strategijos) is viesu QEvasion duomenu
# nustatymai atkurti is models/clarity_v2/training_args.bin: lr 2e-5, 5 epochos, paketas 8x2, warmup 97 zingsniai, fp16, seed 80085, geriausias pagal macro F1
# 10 % train dalies - validacijai (3103 mokymui -> 194 zingsniai/epocha -> 970 is viso -> warmup 97 = 10 %)
# naudojimas: python src/12_apmokyti_modeli.py [isvesties_aplankas]   (pagal nutylejima models/clarity_v2)
import sys, pathlib, numpy as np, pandas as pd, torch
from datasets import load_dataset, Dataset
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score, accuracy_score
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TrainingArguments, Trainer, DataCollatorWithPadding, set_seed
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/(sys.argv[1] if len(sys.argv)>1 else "models/clarity_v2"); SEED=80085; set_seed(SEED)
if (OUT/"model.safetensors").exists(): sys.exit(f"{OUT} jau yra modelis. Nurodyk kita aplanka, pvz.: python src/12_apmokyti_modeli.py models/clarity_v2_naujas")
LAB=["Explicit","Implicit","Dodging","General","Deflection","Partial/half-answer","Declining to answer","Claims ignorance","Clarification"]; L2I={l:i for i,l in enumerate(LAB)}
D=load_dataset("ailsntua/QEvasion",split="train").to_pandas()
D=D[D.evasion_label.isin(LAB)&D.question.notna()&D.interview_answer.notna()].reset_index(drop=True); D["label"]=D.evasion_label.map(L2I)
tr,va=train_test_split(D,test_size=0.1,stratify=D.label,random_state=SEED); print("mokymui:",len(tr),"| validacijai:",len(va))
tok=AutoTokenizer.from_pretrained("roberta-base")
def kod(b): return tok(b["question"],b["interview_answer"],truncation="longest_first",max_length=512)
cols=["question","interview_answer","label"]
dtr=Dataset.from_pandas(tr[cols],preserve_index=False).map(kod,batched=True); dva=Dataset.from_pandas(va[cols],preserve_index=False).map(kod,batched=True)
m=AutoModelForSequenceClassification.from_pretrained("roberta-base",num_labels=len(LAB),id2label=dict(enumerate(LAB)),label2id=L2I)
def metr(p): y=p.predictions.argmax(-1); return {"macro_f1":f1_score(p.label_ids,y,average="macro"),"accuracy":accuracy_score(p.label_ids,y)}
args=TrainingArguments(output_dir=str(ROOT/"models/_mokymas"),learning_rate=2e-5,num_train_epochs=5,per_device_train_batch_size=8,per_device_eval_batch_size=16,
    gradient_accumulation_steps=2,weight_decay=0.01,warmup_steps=97,lr_scheduler_type="linear",fp16=torch.cuda.is_available(),seed=SEED,
    eval_strategy="epoch",save_strategy="epoch",save_total_limit=1,load_best_model_at_end=True,metric_for_best_model="macro_f1",report_to="none",logging_steps=50)
tr_=Trainer(model=m,args=args,train_dataset=dtr,eval_dataset=dva,processing_class=tok,data_collator=DataCollatorWithPadding(tok),compute_metrics=metr)
tr_.train(); r=tr_.evaluate(); print("validacija:",{k:round(v,3) for k,v in r.items() if "f1" in k or "acc" in k})
tr_.save_model(str(OUT)); tok.save_pretrained(str(OUT)); print("modelis issaugotas:",OUT)

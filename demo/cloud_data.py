from pathlib import Path
from datetime import date,timedelta
from fractions import Fraction
import hashlib,json,math
import importlib.metadata as meta
import pandas as pd
CUTOFF='2011-11-30'
MODEL_PIN='2d6ebb6dcb4d5c08a2759244767a2e5324248b07de5298449e987c75a660a3b8'
RESULT_PIN='0e4db5839c40efd6be3b6196627f9b2bb2122401291e9ceb1046047709341648'
SHOW=['XGB_R02','MA2','Naive']
class Invalid(ValueError):pass
def require(ok,msg):
    if not ok:raise Invalid(msg)
def load(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def number(v):return None if v is None else float(Fraction(str(v)))
def verify(base):
    base=Path(base).resolve();m=load(base/'manifest.json')
    require(m['source_results_sha256']==RESULT_PIN,'Hasil bukan sumber S14 yang dipin.')
    require(m['source_model_sha256']==MODEL_PIN,'Model bukan snapshot S14 yang dipin.')
    wanted={'replay.parquet','summary.json','XGB_R02.json','golden.json'}
    require(set(m['files_sha256'])==wanted,'Daftar aset berbeda.')
    for rel,h in m['files_sha256'].items():
        p=base/rel;require(p.is_file() and not p.is_symlink(),'Aset hilang/link.')
        require(sha(p)==h,'Hash aset berbeda: '+rel)
    require(sha(base/'XGB_R02.json')==MODEL_PIN,'Model berubah.')
    return base,m

def matrix(units):
    import numpy as np
    require(not isinstance(units,bool),'Jumlah unit harus berupa angka, bukan boolean.')
    try: units=float(units)
    except (TypeError,ValueError,OverflowError): raise ValueError('Jumlah unit harus berupa angka.')
    require(math.isfinite(units) and units>=0,'Jumlah unit harus terdefinisi, finite, dan tidak negatif. Data hilang bukan nol.')
    return np.asarray([(units,float(h)) for h in range(1,8)],dtype=np.float64)

def predict(model,origin,units):
    import numpy as np
    require(isinstance(origin,date),'Tanggal acuan tidak valid.')
    require(origin>=date.fromisoformat(CUTOFF),'Tanggal acuan mendahului batas data model; pilih 30 November 2011 atau setelahnya.')
    require(origin<=date(9999,12,24),'Tanggal terlalu jauh untuk hasil tujuh hari.')
    y=np.asarray(model.predict(matrix(units)),dtype=np.float64)
    require(y.shape==(7,) and np.isfinite(y).all(),'Hasil model tidak valid; hentikan.')
    return [{'Tanggal':str(origin+timedelta(days=h)),'Hari ke':h,'Perkiraan unit':float(v)} for h,v in enumerate(y,1)]

def read_bundle(base,expected_ids=1497,fixture=False):
    require(not fixture,'Mode sintetis tidak tersedia pada rilis publik.')
    base,m=verify(base);s=load(base/'summary.json');df=pd.read_parquet(base/'replay.parquet')
    require(list(df.columns)==['code_id','origin','horizon','day','actual','reason','eligible']+SHOW,'Kolom replay berbeda.')
    require(len(df)==146706 and df.code_id.nunique()==1497 and df.origin.nunique()==14,'Grid replay berbeda.')
    require(not df.duplicated(['code_id','origin','horizon']).any(),'Key duplikat.')
    require(int(df.eligible.sum())==125748,'Eligible berbeda.')
    require((df.actual.isna()==~df.eligible).all(),'NA/eligible berbeda.')
    require(df[SHOW].notna().all().all(),'Prediksi utama hilang.')
    qa=dict(origins=14,identities=1497,scheduled=len(df),eligible=int(df.eligible.sum()),verified_prediction_files=84,fixture=False)
    return s,df,qa

def load_verified(base,fixture=False):
    import numpy as np
    import xgboost as xgb
    require(not fixture,'Mode sintetis tidak tersedia pada rilis publik.')
    require(meta.version('xgboost')=='3.2.0','XGBoost harus 3.2.0.')
    base,m=verify(base);model=xgb.XGBRegressor();model.load_model(base/'XGB_R02.json');g=load(base/'golden.json')
    require(model.n_features_in_==2 and g['cutoff']==CUTOFF,'Fitur/cutoff berbeda.')
    require(g['features']==['m_at_origin','forecast_horizon'],'Urutan fitur berbeda.')
    X=np.asarray([[float('nan') if r[0] is None else r[0],r[1]] for r in g['X']],dtype=np.float64)
    require(X.shape==(7,2) and np.array_equal(X[:,1],np.arange(1,8)),'Golden input berbeda.')
    y=np.asarray(model.predict(X),dtype=np.float64)
    require(np.array_equal(y,np.asarray(g['predictions'],dtype=np.float64)),'Linux/runtime reload tidak identik. STOP tanpa refit/toleransi otomatis.')
    return model,dict(cutoff=CUTOFF,model='XGB_R02',model_sha256=MODEL_PIN,xgboost=meta.version('xgboost'),verified_frozen_rows=7,identity_checked=g['identity'],fixture=False)

"""Model nosel shower. Data yang dihasilkan adalah prediksi, bukan eksperimen.
Python 3, tanpa pustaka tambahan. Jalankan: python simulasi_shower.py --help
"""
import argparse, csv, math
from pathlib import Path

def model(d, n, p, t, cd=.65, rho=998):
    if min(d,n,p,t,cd,rho)<=0 or cd>1: raise ValueError('Parameter positif; Cd <= 1')
    a=n*math.pi*(d/1000)**2/4
    v_ideal=math.sqrt(2*p*1000/rho)
    q=cd*a*v_ideal
    v=q/a
    return a*1e6,q*60000,v_ideal,v,q*60000*t,rho*q*v

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for key,default,typ in [('d',.7,float),('n',40,int),('p',50,float),('t',5,float),('cd',.65,float),('rho',998,float)]:
        ap.add_argument('--'+key,type=typ,default=default)
    a=ap.parse_args(); args=(a.d,a.n,a.p,a.t,a.cd,a.rho)
    print('PREDIKSI TEORITIS (bukan data eksperimen)')
    print(dict(zip(['A_mm2','Q_Lmin','v_ideal_ms','v_nominal_ms','V_L','F_proxy_N'],model(*args))))
    out=Path(__file__).resolve().parent
    for name,values,idx in [('diameter',[i/100 for i in range(30,121,5)],0),('jumlah',list(range(10,101,5)),1),('tekanan',list(range(10,101,5)),2)]:
        with (out/f'{name}.csv').open('w',newline='') as f:
            w=csv.writer(f);w.writerow([name,'area_mm2','Q_Lmin','v_ideal_ms','v_nominal_ms','V_L','F_proxy_N'])
            for x in values:
                b=list(args);b[idx]=x;w.writerow([x,*model(*b)])
    with (out/'parameter.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['d_mm','N','P_kPa','t_min','Cd','rho']); w.writerow(args)
    with (out/'desain.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['N','d_mm','area_mm2','Q_Lmin','v_ideal_ms','v_nominal_ms','V_L','F_proxy_N'])
        for n in (20,40,80):
            d=math.sqrt(20/n)
            w.writerow([n,d,*model(d,n,a.p,a.t,a.cd,a.rho)])
    print('CSV tersimpan di',out)
if __name__=='__main__': main()

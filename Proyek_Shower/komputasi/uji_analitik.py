"""Independent closed-form reference in mm, kPa, L/min; not MATLAB data."""
import csv, math
from pathlib import Path
from simulasi_shower import model
root=Path(__file__).resolve().parent
with (root/'parameter.csv').open() as f: p=next(csv.DictReader(f))
d,n,P,t,cd,rho=(float(p[k]) for k in ('d_mm','N','P_kPa','t_min','Cd','rho'))
base=model(d,n,P,t,cd,rho)
tests=[('diameter x2',model(2*d,n,P,t,cd,rho)[1]/base[1],4),('jumlah x2',model(d,2*n,P,t,cd,rho)[1]/base[1],2),('tekanan x4',model(d,n,4*P,t,cd,rho)[1]/base[1],2),('luas tetap',model(d/math.sqrt(2),2*n,P,t,cd,rho)[1]/base[1],1),('waktu x2',model(d,n,P,2*t,cd,rho)[4]/base[4],2)]
with (root/'uji_rasio.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['uji','rasio_model','rasio_analitik','lulus'])
    for name,a,b in tests:
        ok=math.isclose(a,b,rel_tol=1e-12);w.writerow([name,a,b,ok]);assert ok,name
with (root/'ringkasan_analitik.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['scenario','RMSE_Q_Lmin','RMSE_V_L','RMSE_v_ms','RMSE_F_N'])
    for name in ('diameter','jumlah','tekanan','desain'):
        with (root/f'{name}.csv').open() as g: rows=list(csv.DictReader(g))
        errs=[]
        with (root/f'analitik_{name}.csv').open('w',newline='') as g:
            out=csv.writer(g);out.writerow(['x','Q_Python','Q_Analitik','abs_error','error_pct','V_Python','V_Analitik','v_Python','v_Analitik','F_Python','F_Analitik'])
            for r in rows:
                dd=float(r.get('diameter',r.get('d_mm',d)));nn=float(r.get('jumlah',r.get('N',n)));pp=float(r.get('tekanan',P))
                # Direct closed form in practical units, independent algebraic arrangement.
                A_mm2=math.pi*nn*dd*dd/4; v=cd*math.sqrt(2000/rho)*math.sqrt(pp); Q=.06*A_mm2*v; V=Q*t; F=rho*Q*v/60000
                a,b,c,e=(float(r[k]) for k in ('Q_Lmin','V_L','v_nominal_ms','F_proxy_N'))
                err=Q-a; errs.append((err,V-b,v-c,F-e));x=float(next(iter(r.values())))
                out.writerow([x,a,Q,abs(err),100*abs(err)/a,b,V,c,v,e,F]); assert all(math.isclose(i,j,rel_tol=1e-12) for i,j in zip((a,b,c,e),(Q,V,v,F)))
        w.writerow([name,*[math.sqrt(sum(e[i]**2 for e in errs)/len(errs)) for i in range(4)]])
print('LULUS: 5 uji rasio dan seluruh 60 titik pembanding analitik.')

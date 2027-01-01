# kt.py <base-url dosyasi> <cikti klasoru> <adim sn> [bas] [son]  -> her adimda 1 kare (en dusuk kalite)
import sys,subprocess,os,re,json
from concurrent.futures import ThreadPoolExecutor as T
B,D,A=open(sys.argv[1]).read().strip(),sys.argv[2],float(sys.argv[3]);b0=float(sys.argv[4]) if len(sys.argv)>4 else 0;b1=float(sys.argv[5]) if len(sys.argv)>5 else 9e9
os.makedirs(D,exist_ok=True);c=lambda u,b=False:subprocess.run(['curl','-s','--max-time','25','-A','Mozilla/5.0',u],capture_output=True).stdout
m=c(B+'/master.m3u8').decode();L=[l for l in m.split('\n') if l and l[0]!='#'];q=[l for l in L if '160' in l] or L[-1:];P=B+'/'+q[0].strip();pl=c(P).decode().split('\n');S=[];t=0;d=0
for l in pl:
    if l.startswith('#EXTINF:'): d=float(l[8:].split(',')[0])
    elif l and l[0]!='#': S.append((t,d,l.strip()));t+=d
print(q[0],len(S),round(t),flush=True);R=P.rsplit('/',1)[0];sonr=-9e9;W=[]
for t,d,l in S:
    if b0<=t<=b1 and t-sonr>=A-.5: W.append((t,d,l));sonr=t
def g(x):
    t,d,l=x;o=f'{D}/{int(t):06d}.jpg'
    if os.path.exists(o): return
    z=c(R+'/'+l);subprocess.run(['ffmpeg','-v','quiet','-y','-threads','1','-i','-','-frames:v','1','-vf','scale=240:135',o],input=z)
with T(6) as e: list(e.map(g,W))
print('BITTI',len(W),len(os.listdir(D)))

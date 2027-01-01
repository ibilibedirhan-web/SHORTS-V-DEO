import glob,sys,os,numpy as np
from cl import txt
P=txt(["a cartoon cockroach character","a 3d animated cockroach with antennae wearing clothes","an insect with antennae standing and talking","a pixar style bug character"])
N=txt(["a person streaming with a webcam","a video game screenshot","a website screenshot with text","a man talking","a street with people","a 3d animated human character","an animal","a food photo","a dark screen","a cartoon poster","a woman smiling","a car"])
def puan(e):
    e=e.astype('f4');p=(e@P.T);n=(e@N.T).max(-1);return (p.mean(-1)-n).max(1)
if __name__=='__main__':
    for z in sorted(glob.glob('kk/*/k.npz')+glob.glob('kk/[er]2?/a.npz') if len(sys.argv)<2 else sys.argv[1:]):
        d=np.load(z);s=puan(d['e']);i=np.argsort(-s)[:14];print(z,len(s),' '.join(f"{d['f'][j].lstrip('0')}:{s[j]:.3f}" for j in i))

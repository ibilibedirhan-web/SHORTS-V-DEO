import sys,subprocess,json,glob,numpy as np
s,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
for f in glob.glob('/tmp/claude-0/w/panel/k_*.json'):
    k=json.load(open(f))
    if k.get('sebep')==s: break
B=k['bas']-1798900000
r=subprocess.run(['ffmpeg','-v','error','-ss',str(a-B),'-t',str(b-a),'-i',f"/tmp/claude-0/w/panel/d/{k['id']}_k.mp4",'-vn','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout
x=np.frombuffer(r,np.int16).astype(float);n=1600
print(' '.join(f"{a+i*.2:.1f}:{20*np.log10(np.sqrt((x[i*n:i*n+n]**2).mean())+1):.0f}" for i in range(len(x)//n)))

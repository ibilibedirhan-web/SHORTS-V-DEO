import subprocess,sys,numpy as np
f,ss,d,crop,th=sys.argv[1:6]
r=subprocess.run(['ffmpeg','-v','error','-ss',ss,'-t',d,'-i',f,'-vf',f'crop={crop},scale=38:68,fps=30,format=gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(r,np.uint8).reshape(-1,68*38).astype(int); df=np.abs(a[1:]-a[:-1]).mean(1)
for i in np.where(df>float(th))[0]: print(round(float(ss)+(i+1)/30,2),round(df[i],1))

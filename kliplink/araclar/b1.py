import subprocess,re,sys
s,u,d=sys.argv[1:]
h=subprocess.run(['curl','-s','-L','--max-time','20','-A','Mozilla/5.0',f'https://kick.com/{s}/videos/{u}'],capture_output=True,text=True,errors='ignore').stdout.replace('\\/','/')
m=re.search(r'https:[^"\\ ]*?master\.m3u8',h);print(bool(m));open(d+'/base','w').write(m.group(0).rsplit('/',1)[0])

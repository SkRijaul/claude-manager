"""Laptop health guard for Windows. No installs, no admin rights.
  python laptop_guard.py watch [hours]   sample once a minute in the background (default 12 h, one copy only)
  python laptop_guard.py status          latest reading and advice
  python laptop_guard.py wait            block until the laptop is cool enough, 10 minutes at most
In a long Python job:  import laptop_guard as g; g.start(); ... g.rest() between small batches"""
import csv,ctypes,json,os,pathlib,shutil,subprocess,sys,time
LOWDISK,STOPDISK=5,2       # GB free: warn below the first, end the long job below the second
_P=[p/'_manager' for p in pathlib.Path(__file__).resolve().parents]+[pathlib.Path('<skills-home>/_manager')]   # else the home folder
DIR=pathlib.Path(os.environ.get('LAPTOP_GUARD_DIR') or next((p/'laptop-health' for p in _P if p.is_dir()),pathlib.Path.home()/'.laptop-health')); NOW=DIR/'now.json'
LIMIT=dict(gpu=80,zone=80,cpu5=85,mem=93,battery=25); COOL=dict(gpu=72,zone=72,cpu5=70,mem=90,battery=30)
WORK,BREAK=600,45          # seconds of work before a routine break, seconds of break
NW=0x08000000              # no console window
k=ctypes.windll.kernel32
class MEM(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(f'x{i}',ctypes.c_ulonglong) for i in range(7)]
class POW(ctypes.Structure): _fields_=[('ac',ctypes.c_ubyte),('flag',ctypes.c_ubyte),('pct',ctypes.c_ubyte),('sys',ctypes.c_ubyte),('life',ctypes.c_ulong),('full',ctypes.c_ulong)]
def times():
    a=[ctypes.c_ulonglong() for _ in range(3)]; k.GetSystemTimes(*map(ctypes.byref,a)); return [x.value for x in a]
def cpu(t0):
    t1=times(); idle,kern,user=(b-a for a,b in zip(t0,t1)); tot=kern+user   # kernel time includes idle
    return (round(100*(tot-idle)/tot,1) if tot else 0),t1
def out(cmd):
    try: return subprocess.run(cmd,capture_output=True,text=True,timeout=25,creationflags=NW).stdout.strip()
    except Exception: return ''
def heat():
    ps="Get-CimInstance Win32_PerfFormattedData_Counters_ThermalZoneInformation|%{\"$($_.HighPrecisionTemperature),$($_.ThrottleReasons)\"}"
    z=[l.split(',') for l in out(['powershell','-NoProfile','-NonInteractive','-Command',ps]).splitlines() if ',' in l]
    zone=max((int(a)/10-273.15 for a,_ in z if a.isdigit() and int(a)),default=None); slow=any(b not in('','0') for _,b in z)
    return (round(zone,1) if zone is not None else None),slow
def gpu():
    g=out(['nvidia-smi','--query-gpu=temperature.gpu','--format=csv,noheader']).splitlines(); return int(g[0]) if g and g[0].isdigit() else None
def free():
    """free GB on the fuller of C: and D:"""
    v=[]
    for d in ('C:/','D:/'):
        try: v.append(shutil.disk_usage(d).free/2**30)
        except OSError: pass
    return round(min(v),1) if v else None
def judge(s,lim):
    why=[]
    for key,name in (('gpu','graphics chip %s C'),('zone','system sensor %s C'),('cpu5','processor busy %s%% for 5 minutes'),('mem','memory %s%% full')):
        if s.get(key) is not None and s[key]>=lim[key]: why.append(name%s[key])
    if s.get('slowed'): why.append('Windows is slowing the processor because of heat')
    if not s['plugged'] and s['battery']<=lim['battery']: why.append(f"battery {s['battery']}% and not charging")
    return why
def read(t0,hist,g=None):
    c,t1=cpu(t0); hist.append(c); del hist[:-5]; m=MEM(); m.n=ctypes.sizeof(m); k.GlobalMemoryStatusEx(ctypes.byref(m)); p=POW(); k.GetSystemPowerStatus(ctypes.byref(p)); zone,slow=heat()
    s=dict(time=time.strftime('%Y-%m-%d %H:%M:%S'),t=time.time(),cpu=c,cpu5=round(sum(hist)/len(hist),1) if len(hist)==5 else None,mem=m.load,zone=zone,gpu=g,slowed=slow,battery=p.pct if p.pct<=100 else 100,plugged=p.ac!=0,pid=os.getpid())
    s['why']=judge(s,LIMIT); s['disk']=free()
    if s['disk'] is not None and s['disk']<LOWDISK: s['why'].append(f"only {s['disk']} GB free on the fullest drive")
    return s,t1
def latest(maxage=200):
    try: s=json.loads(NOW.read_text()); return s if time.time()-s['t']<maxage else None
    except Exception: return None
def watch(hours=12):
    DIR.mkdir(parents=True,exist_ok=True)
    s=latest()
    if s and s['pid']!=os.getpid(): print('already watching, process',s['pid']); return
    end=time.time()+hours*3600; t0=times(); hist=[]; n=0; g=None; time.sleep(3)
    while time.time()<end:
        if n%3==0: g=gpu()                      # every third minute, so the graphics chip can sleep
        s,t0=read(t0,hist,g); n+=1; tmp=NOW.with_suffix('.tmp'); tmp.write_text(json.dumps(s)); os.replace(tmp,NOW)
        f=DIR/f"{s['time'][:7]}.csv"; new=not f.exists()
        with open(f,'a',newline='',encoding='utf-8') as h:
            w=csv.writer(h); new and w.writerow(['time','cpu','cpu5','mem','zone','gpu','slowed','battery','plugged','why']); w.writerow([s[x] for x in ('time','cpu','cpu5','mem','zone','gpu','slowed','battery','plugged')]+['; '.join(s['why'])])
        try:
            if s['why']: print(s['time'],'REST:','; '.join(s['why']),flush=True)
        except OSError: pass                    # a full drive must not end the watch
        time.sleep(57)
def start(hours=12):
    """start the watcher in the background unless one is running"""
    if not latest(): subprocess.Popen([sys.executable,__file__,'watch',str(hours)],creationflags=NW|0x00000008,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def wait(longest=600):
    """pause while the laptop is hot, busy or low on battery; returns seconds waited"""
    t=time.time(); s=latest()
    if not s or not s['why']: return 0
    print('resting:','; '.join(s['why']),flush=True)
    while time.time()-t<longest:
        time.sleep(20); s=latest()
        if not s or not judge(s,COOL): break
    return round(time.time()-t)
_t=time.time()
def rest():
    """call between small batches: waits when hot, and takes a short break after every 10 minutes of work"""
    global _t; d=free()
    if d is not None and d<STOPDISK: sys.exit(f'STOPPED: only {d} GB free on a drive. Find what is filling it before going on.')
    w=wait()
    if not w and time.time()-_t>WORK: time.sleep(BREAK); w=BREAK
    if w: _t=time.time()
    return w
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else 'status'
    if a=='watch': watch(float(sys.argv[2]) if len(sys.argv)>2 else 12)
    elif a=='wait': print('waited',wait(),'s')
    else:
        s=latest()
        if not s: s,_=(lambda t:(time.sleep(2),read(t,[],gpu()))[1])(times())
        print(f"{s['time']}  processor {s['cpu']}%  memory {s['mem']}%  system sensor {s['zone']} C  graphics chip {s['gpu']} C  battery {s['battery']}% {'charging or plugged in' if s['plugged'] else 'on battery'}"); print('REST: '+'; '.join(s['why']) if s['why'] else 'OK to work')

# -*- coding: utf-8 -*-
"""Event stream for E14. Monitoring only. Hard-stop events for gate failures."""
import glob, io, json, os, sys, time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
RUN=os.path.dirname(HERE); OUT=os.path.join(RUN,'e14_shap')
CK=os.path.join(OUT,'checkpoints'); LOGS=os.path.join(OUT,'logs')
OUR_W=os.path.normcase(os.path.realpath(os.path.join(HERE,'e14_worker.py')))
OUR_R=os.path.normcase(os.path.realpath(os.path.join(HERE,'e14_run.py')))
N,STEP,POLL=48,8,120

def emit(m):
    print('%s  %s'%(time.strftime('%H:%M:%SZ',time.gmtime()),m)); sys.stdout.flush()

def procs():
    import psutil
    me=os.getpid(); w=r=0
    for p in psutil.process_iter(['pid','name','cmdline']):
        try:
            cl=list(p.info['cmdline'] or [])
            if p.info['pid']==me or p.info['name']!='python.exe' or len(cl)<2: continue
            if any(x in ('-c','-m') for x in cl[1:]): continue
            s=next((x for x in cl[1:] if not x.startswith('-')),None)
            if not s: continue
            base=p.cwd() if not os.path.isabs(s) else ''
            rp=os.path.normcase(os.path.realpath(os.path.join(base,s)))
            if rp==OUR_W: w+=1
            elif rp==OUR_R: r+=1
        except Exception: pass
    return r,w

def state():
    gate=len(glob.glob(os.path.join(LOGS,'GATE_FAILURE_*.log')))
    fail=len(glob.glob(os.path.join(LOGS,'FAILURE_*.log')))
    bad=[]
    for p in glob.glob(os.path.join(CK,'*.json')):
        nm=os.path.basename(p)[:-5]
        if not os.path.exists(os.path.join(CK,nm+'.done')): continue
        try:
            b=json.load(io.open(p,encoding='utf-8'))
            if not (b.get('audit_13A_pass') and b.get('audit_13B_hard_gate_pass')): bad.append(nm)
        except Exception: bad.append(nm)
    return gate,fail,bad

def main():
    n0=len(glob.glob(os.path.join(CK,'*.done')))
    emit('MONITOR ARMED at %d/%d SHAP cells; milestones every %d, plus gate, '
         'failure and capacity events'%(n0,N,STEP))
    nxt=(n0//STEP+1)*STEP; base=state(); low=0
    while True:
        try:
            n=len(glob.glob(os.path.join(CK,'*.done')))
            gate,fail,bad=state()
            if gate>base[0]:
                emit('GATE %d AUDIT 13-A/13-B hard-gate failure log(s) - HARD STOP'%gate); return 1
            if bad:
                emit('AUDIT %d accepted cell(s) without both gates passing: %s - HARD STOP'%(len(bad),bad[:3])); return 1
            if n>=N:
                emit('COMPLETE all %d SHAP cells accepted, AUDIT 13-A and 13-B clean'%N); return 0
            if n>=nxt:
                r,w=procs(); emit('MILESTONE %d/%d cells (%.0f%%)  workers=%d runner=%d'%(n,N,100.0*n/N,w,r)); nxt=(n//STEP+1)*STEP
            if fail>base[1]: emit('FAILURE %d new non-gate failure log(s), total %d'%(fail-base[1],fail))
            base=(gate,fail,bad)
            r,w=procs()
            if r==0: emit('NORUNNER no E14 runner alive')
            if w<1:
                low+=1
                if low>=2: emit('CAPACITY no live workers'); low=0
            else: low=0
        except Exception as e: emit('MONITOR-ERROR %s: %s'%(type(e).__name__,e))
        time.sleep(POLL)

if __name__=='__main__': sys.exit(main())

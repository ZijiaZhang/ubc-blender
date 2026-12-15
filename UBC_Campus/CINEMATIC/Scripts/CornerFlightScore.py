"""CornerFlight. Original procedural score and Foley. No samples. Times in seconds, stereo 48 kHz."""
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io.wavfile import write
P=Path(__file__).resolve().parents[1]/'Audio'/'CornerFlight'
P.mkdir(exist_ok=True)
rate=48000
dur=24
rng=np.random.default_rng(1516)
def axis(d):return np.arange(int(rate*d))/rate
def blank():return np.zeros((dur*rate,2),'f')
def panput(bus,t,x,g=1,p=0):
    a=int(rate*t)
    n=min(len(x),len(bus)-a)
    if n<=0:return
    bus[a:a+n,0]+=x[:n]*g*np.sqrt(.5-.48*p)
    bus[a:a+n,1]+=x[:n]*g*np.sqrt(.5+.48*p)
def fil(x,band):
    return sosfilt(butter(2,band,btype='bandpass',fs=rate,output='sos'),x)
def noise(t,a,b):
    y=fil(rng.normal(size=len(t)),[a,b])
    return y/(y.std()+1.e-7)
def hz(n):return 440.*2**((n-69)/12)
def sine(x):return np.sin(2*np.pi*x)
def soft(t,a,r):
    return np.minimum(1,t/a)**1.45*np.minimum(1,(t[-1]-t)/r)**1.6
def reverb(x,d,amount,early):
    y=x.copy()
    for j in range(2):
        r=axis(d)
        ir=fil(rng.normal(size=len(r)),[155,4300])*np.exp(-7.*r/d)*np.minimum(r/.08,1)
        ir[:int(early*rate)]=0
        ir=ir/np.sqrt(np.sum(ir**2))
        y[:,j]+=fftconvolve(x[:,j]*.72+x[:,1-j]*.28,ir.astype('f'))[:len(x)]*amount
    return y
music=blank()
bells=blank()
air=blank()
detail=blank()
def bell(at,key,g,pan):
    t=axis(11.5)
    # Strike, tierce and doublets of the rim modes.
    x=0.
    for multiple,amp,decay in [(.499,.33,3.2),(1,.83,2.8),(1.003,.25,2.75),(1.191,.31,1.9),(1.498,.17,1.15),(2.003,.40,1.26),(2.011,.23,1.3),(2.56,.16,.8),(3.03,.095,.62),(4.18,.085,.34),(5.42,.045,.22)]:
        x+=amp*sine(t*hz(key)*multiple)*np.exp(-t/decay)
    x+=noise(t,850,3500)*np.exp(-t/.018)*.082
    panput(bells,at,x*soft(t,.006,1),g,pan)
def felt(at,key,g,pan=0.):
    t=axis(5.4)
    f=hz(key)
    x=0.
    for h,a in [(1,1), (2,.32), (3,.116), (4,.081), (5,.034), (7,.02)]:
        w=f*h*np.sqrt(1+h*h*.00012)
        x+=a*(.66*sine(w*t)+.34*sine(w*t*1.0013))*np.exp(-t*(.62+.23*h))
    x+=.046*noise(t,395,1610)*np.exp(-t/.029)
    panput(music,at,x*soft(t,.009,.62),g,pan)
def strings(at,notes,d,g):
    t=axis(d)
    for j,key in enumerate(notes):
        f=hz(key)
        for k in [-1,1]:
            w=f*2**((k*rng.uniform(1,5))/1200)
            phase=rng.random()+w*t+(.007+.008*k)*sine(t*rng.uniform(3.85,5.25))+.035*sine(t*.25+rng.random())
            x=sum(a*sine(h*phase+.13*h) for a,h in [(1.,1),(.31,2),(.15,3),(.09,4),(.05,5),(.022,8)])
            x*=.96+.055*sine(.46*t+rng.random())
            panput(music,at,x*soft(t,min(1.6,d*.34),min(2.0,d*.5)),g*(.54 if j else .69),.53*k+(.14 if j%2 else -.14))
def boom(at,g,key=38):
    t=axis(2.7)
    x=(sine(hz(key)*t-2.9*np.exp(-t*11.))+.18*noise(t,88,173))*np.exp(-2.32*t)
    panput(music,at,x*soft(t,.044,.4),g)

# 160 BPM • Bookstore, Orchard, clock tower to IKB
step=60/160
drums=blank();sub=blank();lead=blank()
def strike(at,f,g,p=0,body=.58,snap=False):
    u=axis(body)
    phase=f*u+2.4*(1-np.exp(-u*52))+.65*(1-np.exp(-u*8.5))
    head=sine(phase)+.43*sine(phase*1.526)*np.exp(-u*14)+.24*sine(phase*2.27)
    hit=noise(u,830,5200)*np.exp(-u*130)*.18
    y=(head*np.exp(-u*6.6/body)+hit)
    if snap:y=y*.55+noise(u,470,7400)*np.exp(-u*16)*.41
    panput(drums,at,np.tanh(1.48*y)*soft(u,.0018,.04),g,p)
def shimmer(at,g,p):
    u=axis(.138)
    panput(drums,at,noise(u,6900,15700)*np.exp(-u*47)*soft(u,.001,.023),g,p)
def low(at,n,d,g):
    u=axis(d)
    phase=hz(n)*u
    y=sine(phase)+.33*sine(2*phase)+.16*sine(3*phase)+.11*sine(4*phase)
    panput(sub,at,np.tanh(1.45*y)*soft(u,.04,.11),g)
def pulse(at,n,d,g,p,body=.5):
    u=axis(d);ph=hz(n)*u
    env=soft(u,.014,min(d*.43,.18))
    y=0
    for h in range(1,10):
        y+=(sine(h*ph*1.0023)+sine(h*ph*.9978))/2*h**(-1.18)*np.exp(-u*(2+body*h))
    panput(lead,at,y*env,g,p)
def brass(at,n,d,g,p):
    u=axis(d);p0=hz(n)*u*(1+.0045*p)+.013*sine(u*4.6)+.1*p
    y=0
    for k in range(1,8):
        y+=sine(k*p0)*np.exp(-k*.063)*(.83+.34*np.cos(k*1.33))*k**(-1.28)
    panput(lead,at,y*soft(u,.078,.54)*np.exp(-u*1.21),g,p)
def rise(at,width,vol,pan):
    u=axis(width*1.5)
    a=(u-width)/width
    env=np.where(a<0,np.exp(a*4),np.exp(-a*9))*soft(u,.08,.1)
    y=(noise(u,115,525)+noise(u,1600,6700)*.46+noise(u,530,2050)*.23)
    for i in range(2):air[int(at*rate)-int(width*rate):int(at*rate)-int(width*rate)+len(u),i]+=vol*y*env*np.sqrt(.5+(.43 if i else -.43)*pan*a)
def swell(at,n,width,g,pan):
    t=axis(width);phase=hz(n)*t+.01*sine(4.3*t)
    tone=0
    for k in range(1,10):
        tone+=(sine(k*phase*1.002+pan)+sine(k*phase*.998-pan))*.5/k**1.14
    panput(lead,at,np.tanh(tone*1.4)*soft(t,.125,.38),g,pan)
def splash(at,g):
    t=axis(1.8)
    for k in [-1,1]:
        panput(drums,at,noise(t,4600,14500)*soft(t,.002,.06)*np.exp(-3.1*t),g,.78*k)
D=[26,45,53,57,64];Bb=[22,41,50,57,62];F=[29,48,53,57,60];C=[24,43,52,55,62];G=[31,46,50,57,62];A=[33,45,52,61,64]
chords=[D,Bb,C,D,F,A,D,Bb,F,C,G,Bb,C,D,A,D]
dyn=[.82,.86,.43,.55,.82,1,1,.96,1,.72,.58,1,1,1,.82,.3]
for bar,(ch,v) in enumerate(zip(chords,dyn)):
    a=bar*4*step
    strings(a,ch[1:]+[ch[2]+12],2.07,.026+v*.047)
    low(a,ch[0]+(12 if ch[0]<24 else 0),1.49,.09+v*.146)
    if bar in (0,3,5,9,12,16,19):
        splash(a,.056)
    if bar not in (2,15):
        for j in (0,1.5,2,3.5):
            pulse(a+j*step,ch[1]-12,.29,.166*v,-.2 if j<2 else .2,.23)
    if bar<15:
        for j,i in enumerate([1,3,2,3,1,3,4,3]):
            if bar==3 and j%2:continue
            pulse(a+j*step*.5,ch[i],.38,.128*v*(1.28 if j%2==0 else 1),.4*np.sin(j*1.6))
        for j in range(16):
            if j%2==0 or v>.85:shimmer(a+j*step*.25,.024*v*(1 if j%4 else 2.2),rng.uniform(-.57,.57))
    if bar in (2,15):hits=[0]
    elif bar in (0,1,4):hits=[0,1.5,3]
    else:hits=[0,1,1.75,2.5,3.5] if bar%2 else [0,.75,1.5,2,3.25]
    for j in hits:
        strike(a+j*step,47 if j==0 else 57,.45 if j==0 else .288*v,0,.79 if j==0 else .49)
    if v>.59:
        for b in [1,3]:
            strike(a+b*step,168,.23*v,-.08,.53,True)
            strike(a+b*step+.014,202,.101*v,.51,.54,True)
        for j in [1.5,2.75,3.5]:
            strike(a+j*step+.01,87+j*6,.128*v,(-.42 if j<2 else .46),.54)
    if bar in [4,5,8,11,13,14]:
        for j in range(4):strike(a+(3+j*.25)*step,125-j*13,.073+.028*j,.4-j*.23,.41,j==3)
    if bar in (5,13,14):
        for j in range(8):
            strike(a+(2+j*.25)*step,84+5*j,.07+j*.016,(-1)**j*.6,.35)
    if bar in [0,1,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19]:
        for k in [-1,1]:
            swell(a,ch[1],1.61,.064,.45*k)
            swell(a,ch[2],1.56,.048,.6*k)
for start,notes in [(0,[62,69,70,69,67,64]),(4.5,[74,69,72,69,70,74,76,72,70,69,64,73]),(13.5,[74,69]),(16.5,[74,77,81,77,79,77,76,74])]:
    for j,n in enumerate(notes):
        at=start+j*step*2
        felt(at,n,.144,(-1)**j*.28)
        for k in range(2):
            brass(at,n-12,1.07,.075,-.42+k*.84)
            if at>=18 or 6<=at<12:swell(at,n-12,1.04,.054,-.63+k*1.26)
for at,g,n in [(0,.24,38),(6,.2,41),(9,.30,38),(12,.23,41),(16.5,.27,38),(19.5,.23,43),(22.5,.24,38)]:boom(at,g,n)
for at,d,v,p in [(1.1,.83,.066,-.5),(2.42,.95,.062,1),(5.9,.82,.058,.9),(7.31,.83,.059,-1),(9,.47,.135,1),(10.72,.7,.074,-1),(12.06,1.02,.091,.35),(15.76,.96,.085,0),(17.28,1.25,.094,.06),(19.35,1.04,.076,-.6),(20.55,.8,.052,.42)]:
    rise(at,d,v,p)
bell(16.61,65,.108,-.1);bell(18,62,.12,-.2);bell(22.5,69,.09,.02)
for n in [50,57,65,74]:felt(22.5,n,.092,-.12)
t=axis(dur)
velocity=np.interp(t,np.arange(576)/24,[x['speed'] for x in __import__('json').loads((P.parents[1]/'Edit/CornerFlight/flight.json').read_bytes())])/59
for i in range(2):
    air[:,i]+=noise(t,65,340)*(.003+.015*velocity)+noise(t,850,4300)*(.001+.005*velocity)
music=reverb(music,2.52,.31,.044)+reverb(lead,2.4,.34,.056)+sub
drums=reverb(drums,1.72,.39,.03)*1.36
bells=reverb(bells,4.3,.42,.054)
# Gentle periodic sidechain, seamless across each beat and independent of the shot edits.
pump=1-.14*np.exp(-((np.sin(np.pi*(t-.018)/step))/.43)**2)
# Pull back percussion and air during the low pass. Let the melody carry the turn.
dip=np.interp(t,[0,1.76,3.12,4.52,6.16,24],[0,0,1,1,0,0])
dip=(.5-.5*np.cos(np.pi*dip))[:,None]
master=music*pump[:,None]*(1-.12*dip)+drums*(1-.68*dip)+air*(1-.46*dip)+bells
fade=soft(t,.012,1.07)[:,None]
y=.94*np.tanh(master*1.73)*fade
for name,audio in [('Orchestra',music),('Drums',drums),('Air',air),('Bells',bells),('Mix',y)]:
    write(str(P/(name+'.wav')),rate,np.int16(np.clip(audio,-1,1)*32766))
    print(name,round(20*np.log10(np.sqrt(np.mean(audio*audio))),2))

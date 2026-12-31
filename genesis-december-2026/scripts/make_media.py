import csv,json,subprocess,shutil,tempfile,datetime,sys
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent.parent; E=R/'data'; M=R/'media'; M.mkdir(exist_ok=True)
BG,INK,MUT,GRID='#fcfcfb','#0b0b0b','#52514e','#e4e3df'
C=['#2a78d6','#eb6834','#1baf7a']
plt.rcParams.update({'font.family':'Segoe UI','font.size':19,'figure.facecolor':BG,'axes.facecolor':BG,'axes.edgecolor':GRID,'axes.labelcolor':MUT,'xtick.color':MUT,'ytick.color':MUT,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':GRID,'axes.axisbelow':True,'legend.frameon':False})
def rows(n): return list(csv.DictReader(open(E/n,encoding='utf-8')))
def fig(title,sub,n=1,h=9):
    f,a=plt.subplots(n,1,figsize=(16,h),dpi=100)
    f.subplots_adjust(left=.09,right=.97,top=.83,bottom=.11,hspace=.45)
    f.text(.03,.945,title,fontsize=30,fontweight='bold'); f.text(.03,.89,sub,fontsize=19,color=MUT)
    return f,a
def save(f,n): f.savefig(M/n); plt.close(f)
def day(d): return f"{int(d[8:])}"
D=rows('daily_deliverables_ET.csv'); T=rows('daily_telemetry_ET.csv')
def daily(upto=None):
    f,a=fig('Recorded output each day','Dec 4 to Dec 31, 2026 (ET), end days partial. Render records, not quality counts or approved/published work.',3,11)
    x=range(len(D))
    for ax,(k,l),c in zip(a,[('images_finished','Images rendered'),('video_clips','MiniMax H3 video catalogue rows'),('film_shots','Wan 2.2 film shots')],C):
        v=[int(r[k]) for r in D]
        ax.bar(x,[y if upto is None or i<upto else 0 for i,y in enumerate(v)],color=c,width=.75)
        ax.set_ylim(0,max(v)*1.08); ax.set_title(l,loc='left',fontsize=20); ax.set_xticks(list(x),[day(r['date_et']) for r in D],fontsize=15); ax.grid(axis='x',visible=False)
    return f
def util(upto=None):
    f,a=fig('GPU activity and daily processor temperature peaks','Minute samples miss short spikes. Utilization: time with any work running. Ends Dec 31, 04:03 ET.',2,10)
    x=list(range(len(T))); n=len(T) if upto is None else upto
    for k,l,c in [('gpu0_util_mean','GPU for language',C[0]),('gpu1_util_mean','GPU for images and video',C[1])]:
        a[0].plot(x[:n],[float(r[k]) for r in T][:n],color=c,lw=3,marker='o',label=l)
    a[0].set_ylim(0,100); a[0].set_title('Average utilization, percent',loc='left',fontsize=20); a[0].legend(loc='upper left',ncol=2)
    a[1].plot(x[:n],[float(r['cpu_temp_max_c']) for r in T][:n],color=C[2],lw=3,marker='o')
    a[1].axhline(85,color=INK,ls='--',lw=1.5); a[1].text(0,86,'85 C heat cutoff',fontsize=17)
    a[1].set_ylim(70,96); a[1].set_title('Processor maximum, C (minute samples)',loc='left',fontsize=20)
    for ax in a: ax.set_xlim(-.6,len(T)-.4); ax.set_xticks(x,[day(r['date_et']) for r in T],fontsize=15)
    return f
save(daily(),'m1.png'); save(util(),'m6.png')
H=rows('heat_stops_ET.csv')
f,a=fig('16 guard stops: processor heat reached the threshold','Dec 21 to Dec 31, 2026 (ET). Guard stopped language services (text or picture-checking).')
x=range(len(H))
for i,r in enumerate(H): a.plot([i,i],[float(r['gpu0_c']),float(r['cpu_c'])],color=GRID,lw=4,zorder=1)
a.scatter(x,[float(r['cpu_c']) for r in H],s=170,color=C[1],label='Main processor',zorder=3)
a.scatter(x,[float(r['gpu0_c']) for r in H],s=170,color=C[0],marker='s',label='GPU for language',zorder=3)
a.axhline(85,color=INK,ls='--',lw=1.5); a.set_ylim(30,100); a.set_ylabel('Degrees C')
a.set_xticks(list(x),[datetime.datetime.strptime(r['time_et'],'%Y-%m-%d %H:%M').strftime('%b %d\n%H:%M') for r in H],fontsize=14); a.legend(loc='lower left',ncol=2); save(f,'m5.png')
def hbar(a,labels,vals,color,fmt,off=0,h=.6,lab=None):
    y=[i+off for i in range(len(labels))]; a.barh(y,vals,height=h,color=color,label=lab)
    for yy,v,t in zip(y,vals,fmt): a.text(v,yy,' '+t,va='center',fontsize=16)
P=rows('prompt_reading_time_by_size.csv'); S=['up to 500','501 to 4,000','4,001 to 16,000','over 16,000']
f,a=fig('Reading long prompts takes time','Median seconds reading fresh prompt tokens, grouped by size. Not time to first token.')
f.subplots_adjust(left=.18,top=.77)
for i,(mn,l) in enumerate([('Qwen4 35B (all jobs)','Qwen4 35B, Dec 21 through 26'),('Muse 1.5 30B (daily text)','Muse 1.5 30B, Dec 26 through 31')]):
    v=[float(next(r for r in P if r['model']==mn and r['fresh_prompt_tokens']==s)['median_s']) for s in S]
    hbar(a,S,v,C[i],[f'{q:.3f} s' for q in v],-.2+.4*i,.38,l)
f.legend(*a.get_legend_handles_labels(),loc='center',bbox_to_anchor=(.57,.845),ncol=2,fontsize=16)
a.set_yticks(range(4),S); a.invert_yaxis(); a.set_xlim(0,19); a.set_xlabel('Median seconds. Days and jobs differ; this is not a model ranking.'); save(f,'m7.png')
W=rows('writing_speed.csv')
f,a=fig('Writing rates across mixed real jobs','Tokens per second per request: median and 10th to 90th percentile. Replies with 100+ tokens.')
f.subplots_adjust(left=.27,bottom=.14)
for i,r in enumerate(W):
    lo,me,hi=(float(r[k]) for k in ('p10_tok_s','median_tok_s','p90_tok_s'))
    a.plot([lo,hi],[i,i],color=C[0],lw=8,alpha=.35); a.scatter(me,i,s=200,color=C[0],zorder=3); a.text(hi+4,i,f'{me} ({lo} to {hi})',va='center',fontsize=17)
a.set_yticks(range(len(W)),[r['model'].replace(' (','\n(') for r in W]); a.invert_yaxis(); a.set_xlim(0,310); a.set_ylim(3.6,-.6)
a.set_xlabel('Days, jobs, reasoning effort and shared load differ. This is not a benchmark.'); save(f,'m8.png')
B=rows('short_speed_tests_Dec18.csv')
f,a=fig('Brief speed trials on Dec 18','Brief bursts, total tokens/s. Production: 4 slots, shared GPU; others: GPU alone. No model ranking.',1,11)
f.subplots_adjust(left=.33)
for i,(k,l) in enumerate([('total_tok_s_1_user','1-user load'),('total_tok_s_4_users','4-user load'),('total_tok_s_16_users','16-user load')]):
    v=[float(r[k]) for r in B]; hbar(a,B,v,C[i],[r[k] for r in B],-.27+.27*i,.26,l)
a.set_yticks(range(len(B)),[r['setup'].replace(', ','\n',1) for r in B],fontsize=15); a.invert_yaxis(); a.set_xlim(0,1800); a.legend(loc='lower right'); save(f,'m9.png')
def video(name,fn,n):
    d=Path(tempfile.mkdtemp(prefix='gw-47245e02-'))
    full=d/'full.png'; f=fn(); f.savefig(full); plt.close(f)
    seq=[full]*4
    for i in range(1,n+1):
        p=d/f's{i}.png'; f=fn(i); f.savefig(p); plt.close(f); seq+= [p]*2
    seq+=[full]*16
    for j,p in enumerate(seq): shutil.copy(p,d/f'f{j:04d}.png')
    subprocess.run([shutil.which('ffmpeg'),'-y','-loglevel','error','-framerate','4','-i',str(d/'f%04d.png'),'-vf','scale=trunc(iw/2)*2:trunc(ih/2)*2,fps=30','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(M/name)],check=True)
    shutil.copy(full,M/(name[:-4]+'-poster.png'))
video('v1.mp4',daily,len(D)); video('v2.mp4',util,len(T))

"""Create deterministic review sheets from a video and optional adjacent captions.srt."""
import argparse,bisect,hashlib,json,math,re,subprocess as sp,tempfile
from pathlib import Path

def seconds(t):
    v=0.
    for part in t.replace(',','.').split(':'):
        v=v*60+float(part)
    if v<0 or not math.isfinite(v): raise ValueError(t)
    return v

def stamp(t):
    m,r=divmod(round(t*1000),60000)
    return f'{m:02d}:{r/1000:06.3f}'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path)
    p.add_argument('--srt',type=Path)
    p.add_argument('--at',nargs='+',type=seconds,default=[])
    p.add_argument('--count',type=int,default=12,help='uniform samples when no SRT is present')
    p.add_argument('--out',type=Path)
    p.add_argument('--boundaries',action='store_true',help='also sample before, at and after each subtitle change')
    p.add_argument('--only-at',action='store_true',help='sample only the requested timestamps')
    p.add_argument('--hide-bottom',type=int,default=0,help='hide this percentage of frame height in all outputs for blind review')
    a=p.parse_args()
    if not 0<=a.hide_bottom<100:p.error('hide-bottom must be 0..99')
    if a.only_at and not a.at:p.error('only-at requires --at')
    if not 1<=a.count<=500:p.error('count must be 1..500')
    v=a.video.resolve(strict=True)
    out=a.out or v.parent/(v.stem+'-qa')
    srt=a.srt or v.with_name('captions.srt')
    if not a.srt and not srt.exists():srt=v.with_suffix('.srt')
    raw=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','csv=p=0',str(v)],text=True)
    pts=[float(t.split(',')[0]) for t in raw.splitlines() if t.strip()]
    if not pts:p.error('no video frames')
    pts=[x-pts[0] for x in pts]
    last=pts[-1]
    picks={}
    def add(t,tag):
        i=max(0,bisect.bisect_right(pts,t+0.0000005)-1)
        picks.setdefault(i,[]).append(tag)
    add(0,'start');add(last,'end')
    if a.only_at:picks.clear()
    elif srt.exists() or a.srt:
        spans=re.findall(r'([0-9:,\.]+)\s*-->\s*([0-9:,\.]+)',srt.read_text(encoding='utf-8-sig'))
        if not spans:p.error('no subtitle timings')
        for j,(l,r) in enumerate(spans,1):
            l,r=seconds(l),seconds(r)
            if l>last or l>=r:p.error(f'invalid subtitle {j}')
            add((l+r)/2,f'mid-{j}')
            if a.boundaries and j>1:
                for offset in (-.25,0,.25):add(l+offset,f'cut-{j}{offset:+}')
    else:
        for j in range(a.count):add(last*(j+.5)/a.count,'uniform')
    for t in a.at:
        if t>last:p.error(f'time outside video: {t}')
        add(t,'focus')
    ids=sorted(picks)
    out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp=Path(tmp)
        expr='+'.join(f'eq(n,{i})' for i in ids)
        mask=f",drawbox=x=0:y=ih*{100-a.hide_bottom}/100:w=iw:h=ih:color=black:t=fill" if a.hide_bottom else ""
        (tmp/'filter').write_text("select='"+expr+"'"+mask)
        sp.run(['ffmpeg','-v','error','-xerror','-i',str(v),'-map','0:v:0','-filter_script:v',str(tmp/'filter'),'-vsync','0','-threads','2',str(tmp/'%06d.png')],check=True)
        rows=[];tiles=[]
        for j,i in enumerate(ids,1):
            f=out/f'f{i:07d}.png'
            (tmp/f'{j:06d}.png').replace(f)
            label=stamp(pts[i])
            rows.append(dict(frame=i,time=label,file=f.name,reason=picks[i]))
            tile=tmp/f'tile{j}.jpg'
            sp.run(['convert',str(f),'-resize','400x225','-background','#16191f','-gravity','center','-extent','400x225','-gravity','south','-splice','0x24','-fill','white','-font','DejaVu-Sans-Mono','-pointsize','15','-annotate','+0+3',f'{label}  #{i}',str(tile)],check=True)
            tiles.append(str(tile))
        sheets=[]
        for k in range(0,len(tiles),12):
            sheet=out/f'sheet-{k//12+1:02d}.jpg'
            sp.run(['montage',*tiles[k:k+12],'-tile','3x','-geometry','+2+2','-background','#30343a','-quality','92',str(sheet)],check=True)
            sheets.append(sheet.name)
    digest=hashlib.sha256()
    with v.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''):digest.update(chunk)
    (out/'index.json').write_text(json.dumps(dict(sha256=digest.hexdigest(),hide_bottom=a.hide_bottom,sheets=sheets,samples=rows),indent=2))
    print(f'{len(ids)} frames, {len(sheets)} sheets in {out}. Use index.json for current files.')
if __name__=='__main__':main()

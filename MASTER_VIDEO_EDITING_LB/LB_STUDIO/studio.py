from pathlib import Path
import json, subprocess as sp, os, sys, re, csv
HOME = Path(__file__).resolve().parent
ROOT = HOME.parent.parent if HOME.parent.name == "MASTER_VIDEO_EDITING_LB" else HOME.parent
LIBS = ["MASTER_INSTA_CONTENT_LB", "MASTER_YT_CONTENT_LB", "MASTER_VIDEO_EDITING_LB"]
IG, YT, ED = [ROOT / r / ".agents" / "skills" / r.lower().replace("_", "-") / "scripts" for r in LIBS]

import argparse, statistics, io, tempfile, math, hashlib, datetime

PRIVATE = HOME/'private'
OUT = HOME/'out'
def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def validate(ok, msg):
    if not ok:
        raise ValueError(msg)

def key(value):
    validate(isinstance(value,str) and re.fullmatch(r'[a-zA-Z0-9_-]{1,64}',value), 'Invalid project or variant ID')
    return value

def project(name):
    path = (PRIVATE / key(name)).resolve()
    validate(path.parent == PRIVATE.resolve(), 'Project outside private directory')
    return path

def library(folder):
    items = [r for name in ['alla','allb','src'] if (folder/(name+'.json')).exists()
             for r in load(folder/(name+'.json'))['items']]
    indexed = [r for r in items if r["status"] == "indexed"]
    return len(items), len(indexed), len({r['sha256'] for r in indexed})

def account(path):
    if not path.is_file():
        return []
    groups={}
    with path.open(encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            label = (row["date"],row['profile'])
            counts=groups.setdefault(label,{})
            validate(row['shortcode'] not in counts and int(row['views'])>=0, 'Duplicate or invalid grid entry')
            counts[row['shortcode']]=int(row['views'])
    return [(d,p,len(v),statistics.median(v.values()),max(v.values())) for (d,p),v in sorted(groups.items())]

def register(name,title,variants):
    p=project(name)
    names={key(k):k for k in variants}
    validate(len(names)==len(variants) and len(names)>0 and title.strip(),'Use unique variants and a title')
    p.mkdir(parents=True,exist_ok=False)
    (p/'media').mkdir()
    (p/'project.json').write_text(json.dumps(dict(id=name,title=title,variants=names,stage="draft",posted=[]),indent=2),encoding='utf8')
    print('Registered',name,'in',p)

def add_event(name,note,change,origin,tag):
    validate(name=='all' or (project(name)/'project.json').is_file(),'Unknown project')
    validate(note.strip() and change.strip() and origin in ('creator','editor','measurement'),'Missing feedback')
    row=dict(date=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5,minutes=30))).date().isoformat(),
             project=name,scope=tag,source=origin,note=note,next=change)
    with (PRIVATE/'decisions.jsonl').open('a',encoding='utf-8') as f:
        f.write(json.dumps(row,ensure_ascii=False)+'\n')

def cli(script,*args):
    raw=sp.run([sys.executable,'-B',str(script),*map(str,args)],capture_output=True,encoding='utf-8')
    if raw.returncode:
        raise ValueError(raw.stderr[-500:] or raw.stdout[-500:])
    return json.loads(raw.stdout)

def review(name):
    d=project(name)
    sys.path.insert(0,str(ED))
    import cut, handoff
    for var in load(d/'project.json')['variants']:
        data=load(d/(key(var)+'.json'))
        plan=cut.plan(data,d,True)
        beatmap=handoff.beats(plan)
        dest=d/('beats-'+var+'.json')
        if dest.is_file() and load(dest)!=beatmap:
            raise ValueError('Timeline changed. Use a new variant ID for revised timings')
        if not dest.exists():
            dest.write_text(json.dumps(beatmap,indent=2),encoding='utf8')
        print(name,var,plan['seconds'],'seconds',plan['warnings'])
    if (d/'posts.json').is_file():
        with tempfile.TemporaryDirectory() as tmp:
            data=Path(tmp)/'audit.json'
            data.write_text(json.dumps(handoff.album(d/'posts.json')),encoding='utf8')
            print('Album review',cli(IG/'insta.py','audit',data)['warnings'])

def validate_evidence(d,obj):
    detail=load(d/'project.json')
    validate(obj['project']==detail['id'],'Check project')
    kind=obj['type']
    validate(kind in ['instagram','youtube','feedback','viewer-study'],'Unknown type')
    if kind=='viewer-study':
        study=obj["study"]
        for v in study["story"]["hooks"]:
            validate(key(v) in detail["variants"],"Unknown cut")
            length=load(d/("beats-"+v+".json"))["duration_s"]
            validate(abs(float(study["story"]["duration_s"])-length)<.001,"Wrong runtime")
        path=(d/key(obj["csv"])).with_suffix(".csv")
        validate(path.resolve().parent==d.resolve(),"Viewer file outside project")
        with tempfile.TemporaryDirectory() as tmp:
            brief=Path(tmp)/"study.json"
            brief.write_text(json.dumps(study),encoding="utf8")
            return dict(kind=kind,review=cli(ED/"creator_review.py",brief,path),
                        viewer_file_hash=hashlib.sha256(path.read_bytes()).hexdigest())
    if kind=='feedback':
        validate(obj['pick'] in [*detail['variants'],'neither','unsure'] and obj['note'].strip(),'Review needs a choice and a note')
        return dict(kind=kind,pick=obj['pick'],note=obj['note'])
    validate(all(isinstance(obj[f],str) and obj[f].strip() for f in ['source','account','audience','date']),'Include source, account, audience and date')
    datetime.date.fromisoformat(obj['date'])
    hours=float(obj['hours'])
    validate(math.isfinite(hours) and hours>0,'Check measurement age')
    data=obj['rows']
    validate(isinstance(data,list) and 1<=len(data)<=2,'Use one or two snapshots')
    ids=set()
    for r in data:
        var=key(r['variant'])
        validate(r['post'].strip() and r['post'].strip() not in ids,'Use distinct published posts')
        ids.add(r['post'].strip())
        validate(var in detail['variants'],'Unknown cut')
        length=load(d/('beats-'+var+'.json'))['duration_s']
        validate(abs(float(r['duration_s'])-length)<.001,'Wrong runtime')
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'data.csv'
        if kind=='instagram':
            sys.path.insert(0,str(IG))
            import insta
            rows=[]
            for r in data:
                validate(all(str(r[k]).isdigit() for k in ['reach','shares']),'Use whole counts')
                clean={k:r[k] for k in ['variant','duration_s','reach','shares','avg_watch_s']}
                clean.update(hours=hours,audience=obj['audience'])
                validate(int(clean['reach'])>0,'Reach must be positive')
                insta.numeric(clean['avg_watch_s'])
                rows.append(clean)
            if len(rows)==1:
                r=rows[0]
                return dict(kind=kind,variant=r['variant'],share_rate=round(int(r['shares'])*1000/int(r['reach']),3),
                    average_seconds=float(r['avg_watch_s']),note="One snapshot only")
            with path.open('w',newline='',encoding='utf8') as f:
                writer=csv.DictWriter(f,fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            return dict(kind=kind,review=cli(IG/'insta.py','compare',path))
        validate(len(data)==1,'One YouTube curve per file')
        with path.open('w',newline='',encoding='utf8') as f:
            writer=csv.writer(f)
            writer.writerow(['second','retained_pct'])
            writer.writerows(data[0]['curve'])
        return dict(kind=kind,variant=var,review=cli(YT/'youtube.py','retention',path,'--beats',d/('beats-'+var+'.json')))

def ingest(name,path):
    d=project(name)
    obj=load(path)
    result=validate_evidence(d,obj)
    folder=d/'evidence'
    folder.mkdir(exist_ok=True)
    record=json.dumps(obj,sort_keys=True,ensure_ascii=False)
    dest=folder/(hashlib.sha256((record+result.get("viewer_file_hash","")).encode()).hexdigest()[:24]+'.json')
    if dest.exists():
        print('Already recorded')
        return
    with dest.open('x',encoding='utf8') as f:
        json.dump(dict(input=obj,result=result),f,indent=2,ensure_ascii=False)
    print(json.dumps(result,ensure_ascii=False,indent=2))

def brief():
    print('LB STUDIO  /  PRIVATE EDITORIAL BRIEF')
    count,seen,unique=library(PRIVATE)
    print(f'Inventory  {count} files  |  {seen} indexed  |  {unique} distinct by content  |  {count-seen} to review')
    for day,profile,n,med,top in account(PRIVATE/'insights'/'instagram-grid.csv')[-3:]:
        print(f'Instagram  @{profile}  {day}  |  {n} visible Reels  |  median {med} views  |  max {top}. Mixed ages.')
    channel=PRIVATE/'insights'/'channel-review.json'
    if channel.exists():
        a=load(channel)
        if a.get('confirmed') is True:
            print('YouTube channel context only',a['channel'],a['observed'],a['views'],'views over',a['observation_days'],'days')
        else:
            print('YouTube channel awaiting confirmation. No channel metrics used.')
    notes=PRIVATE/'decisions.jsonl'
    for s in (notes.read_text(encoding='utf8').splitlines()[-12:] if notes.exists() else []):
        x=json.loads(s)
        print(x['date'],x['project'],x['source'],x['note'],'->',x['next'])
    for file in sorted(PRIVATE.glob('*/project.json')):
        spec=load(file)
        print(spec['title'],spec['stage'],list(spec['variants']),spec.get('control',''))
        folder=file.parent/'evidence'
        evidence=sorted(folder.glob('*.json'),key=lambda p:p.stat().st_mtime)
        if not evidence:
            print('Awaiting project feedback and post measurements')
        for e in evidence[-10:]:
            rec=load(e)
            print('Evidence',*[rec['input'].get(k,'') for k in ['account','date','audience','hours']],json.dumps(rec['result'],ensure_ascii=False))
    print('Keep account context separate from version results. Check the matching scene before revising.')

def main():
    cli=argparse.ArgumentParser(description="Local creator workflow")
    cmd=cli.add_subparsers(dest='action',required=True)
    cmd.add_parser('brief')
    cmd.add_parser('check')
    for task in ['new','review','feedback','import','study']:
        p=cmd.add_parser(task)
        p.add_argument('project')
        if task=='new':
            p.add_argument('title')
            p.add_argument('variants',nargs='+')
        if task=='feedback':
            p.add_argument('note')
            p.add_argument('change')
            p.add_argument('--origin',choices=['creator','editor','measurement'],default='creator')
            p.add_argument('--scope',default='project')
        if task=='import':
            p.add_argument('path',type=Path)
        if task=='study':
            p.add_argument('study',type=Path)
            p.add_argument('csv_stem',help='File stem of anonymous CSV in project directory')
    args=cli.parse_args()
    PRIVATE.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    if args.action=='new': register(args.project,args.title,args.variants)
    if args.action=='review': review(args.project)
    if args.action=='brief': brief()
    if args.action=='import': ingest(args.project,args.path)
    if args.action=='study':
        with tempfile.TemporaryDirectory() as tmp:
            payload=Path(tmp)/'input.json'
            payload.write_text(json.dumps(dict(type='viewer-study',project=args.project,
                study=load(args.study),csv=key(args.csv_stem))),encoding='utf8')
            ingest(args.project,payload)
    if args.action=='feedback': add_event(args.project,args.note,args.change,args.origin,args.scope)
    if args.action=='check':
        for d in [IG,YT,ED]:
            validate((d.parent/'SKILL.md').is_file(),'Missing repository instructions')
            sp.run([sys.executable,'-B','-m','unittest','discover','-s',str(d.parents[3]/'tests')],check=True)
        sp.run([sys.executable,'-B','-m','unittest','discover','-s',str(HOME/'tests')],check=True)

if __name__=='__main__':
    try:
        main()
    except (OSError,KeyError,ValueError,TypeError,OverflowError,sp.CalledProcessError) as e:
        sys.exit(f'Check input or installation. {e}')

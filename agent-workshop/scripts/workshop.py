"""Portable workshop 1.0. No plugin installation, shell commands or network."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent
SUB = '.agent-workshop'
VERSION = 'agent-workshop/1'
FILES = {
    'FORMAT': VERSION + '\n',
    'START.md': None,
    'orders/orders.json': '[]\n',
    'orders/questions.json': '[]\n',
    'tools/cards.json': '[]\n',
    'gate/boundaries.md': '# 操作边界\n沿用用户授权与宿主权限。外发、付费、不可逆改动按实际授权处理。这里记录项目特例，不执行拦截。\n',
    'ledger/evidence.json': '[]\n',
    'library/index.md': '# 经验索引\n优先链接项目原有资料。记录用途、适用条件、局限和出处。\n',
    'playground/.gitignore': '*\n!.gitignore\n',
    'envs/.gitignore': '*\n!.gitignore\n',
    'workshop.py': None,
}
NATIVE = ['work/orders/orders.json','work/orders/questions.json','tools/workshop-resume.js','tools/workshop-check.js']

def safe(root, rel):
    p = Path(rel)
    if p.anchor or '..' in p.parts or not p.parts or ':' in rel or '\\' in rel:
        raise ValueError('需要项目相对路径，使用 / 分隔')
    cur = root
    for name in p.parts:
        cur = cur / name
        if cur.is_symlink() or getattr(cur, 'is_junction', lambda: False)():
            raise ValueError('跳过链接或重解析目录 '+rel)
    cur.resolve().relative_to(root)
    return cur

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(65536), b''):
            h.update(block)
    return h.hexdigest()

def rows(path):
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data,list) or not all(isinstance(x,dict) for x in data):
        raise ValueError(str(path)+' 应为对象数组')
    return data

def strings(obj, fields):
    for key in fields:
        if not isinstance(obj.get(key),str) or not obj[key].strip():
            raise ValueError('缺少文本字段 '+key)

def indexed(items):
    out = {}
    for obj in items:
        strings(obj,['id'])
        if obj['id'] in out:
            raise ValueError('重复 ID '+obj['id'])
        out[obj['id']] = obj
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action',choices=['plan','apply','check','find','resume','digest'])
    ap.add_argument('value',nargs='?')
    ap.add_argument('--root',required=True,type=Path)
    args = ap.parse_args()
    root = args.root.resolve(strict=True)
    if not root.is_dir() or root == root.parent:
        raise ValueError('请指定现有项目目录')
    print('项目',root)
    if args.action in ('find','resume','digest') and not (args.value or '').strip():
        ap.error('需提供检索词、单号或文件相对路径')
    if args.action=='digest':
        p=safe(root,args.value)
        if not p.is_file(): raise ValueError('缺少文件')
        print(sha(p))
        return 0
    dest = safe(root,SUB)
    native = [v for v in NATIVE if safe(root,v).is_file()]
    if native and not dest.exists():
        if len(native)!=len(NATIVE):
            raise ValueError('发现部分原生结构，先核对现有入口，未写入 '+str(native))
        print('原生工坊，复用现有入口，不写入第二套目录。')
        print('node tools/workshop-check.js  |  node tools/workshop-resume.js --help')
        if args.action in ['plan','apply']: return 0
        print('请从项目根用原生工具完成本次操作。尚未运行。')
        return 2
    if dest.exists() and not dest.is_dir():
        raise ValueError('目标不是目录')
    paths={k:safe(root,SUB+'/'+k) for k in FILES}
    marker=paths['FORMAT']
    if dest.exists() and any(dest.iterdir()) and (not marker.is_file() or marker.read_text(encoding='utf8').strip()!=VERSION):
        raise ValueError('同名目录非本版本，原样保留')
    for p in paths.values():
        if p.exists() and not p.is_file(): raise ValueError('目标类型冲突 '+str(p))
        if p.parent.exists() and not p.parent.is_dir(): raise ValueError('父目录冲突 '+str(p.parent))
    missing=[k for k,p in paths.items() if not p.exists()]
    if args.action in ('plan','apply'):
        print('缺项',json.dumps(missing,ensure_ascii=False),'已有文件保留')
        if args.action=='plan': return 0
        if marker.exists() and missing:
            raise ValueError('已布置目录存在缺项，请从备份核对，拒绝重置')
        if not missing: return 0
        src=HOME.parent/'assets/START.md'
        if not src.is_file(): raise ValueError('请从完整的 Skill 包运行首次部署')
        content={k:v.encode() for k,v in FILES.items() if v is not None}
        content['workshop.py']=Path(__file__).read_bytes()
        if 'START.md' in missing: content['START.md']=src.read_bytes()
        for k in missing:
            p=paths[k]
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as f: f.write(content[k])
            print('新增',p.relative_to(root))
        return 0
    if missing: raise ValueError('缺项 '+str(missing))
    orders=indexed(rows(paths['orders/orders.json']))
    questions=indexed(rows(paths['orders/questions.json']))
    cards=rows(paths['tools/cards.json'])
    proof=rows(paths['ledger/evidence.json'])
    if args.action=='find':
        for kind,items in [('订单',orders.values()),('工具',cards)]:
            for item in items:
                hay=json.dumps(item,ensure_ascii=False).casefold()
                if all(k in hay for k in args.value.casefold().split()):
                    print(kind,item.get('id',item.get('name')),item.get('goal',item.get('purpose')),item.get('next',''))
        print('另查',paths['library/index.md'])
        return 0
    for c in cards: strings(c,['name','purpose','usage','limits'])
    for q in questions.values():
        strings(q,['ask','status'])
        if q['status']=='answered': strings(q,['answer'])
        elif q['status']!='open' or q.get('answer'): raise ValueError('问项状态冲突 '+q['id'])
    for p in proof:
        strings(p,['order','path','claim'])
        if p['order'] not in orders: raise ValueError('证据缺少对应订单')
        safe(root,p['path'])
    if args.action=='resume' and args.value not in orders: raise ValueError('未知订单')
    pending=False
    for ident,o in orders.items():
        if args.action=='resume' and ident!=args.value: continue
        strings(o,['goal','status','next','stop','acceptance'])
        if o['status'] not in ['open','parked','delivering','accepted']: raise ValueError('未知状态 '+ident)
        refs=o.get('unknowns',[])
        if not isinstance(refs,list) or not all(isinstance(v,str) and v in questions for v in refs):
            raise ValueError('问项引用错误 '+ident)
        waiting=[questions[k]['ask'] for k in refs if questions[k]['status']=='open']
        if o['status']=='accepted':
            strings(o,['confirmation'])
            if waiting: raise ValueError('已收单仍有未答项 '+ident)
            refs_for_order=[e for e in proof if e['order']==ident]
            if not refs_for_order or any(not e.get('sha256') for e in refs_for_order):
                print('已收单缺少可复核摘要',ident)
                pending=True
        pending |= bool(waiting) or o['status']=='parked'
        print(json.dumps(o,ensure_ascii=False),'待答',waiting)
        for item in (e for e in proof if e['order']==ident):
            p=safe(root,item['path'])
            expected=item.get('sha256')
            if expected is not None and (not isinstance(expected,str) or len(expected)!=64 or any(c not in '0123456789abcdef' for c in expected.lower())):
                raise ValueError('摘要格式错误')
            state='缺失' if not p.is_file() else '仅确认存在' if not expected else '摘要匹配' if sha(p)==expected.lower() else '内容变化'
            print(item['path'],state,item['claim'])
            pending |= state in ['缺失','内容变化']
    print('待复核' if pending else '结构检查通过','仅核对已登记内容，未执行工具或验收作品。')
    return 2 if pending else 0

if __name__=='__main__':
    try:
        sys.exit(main())
    except (OSError,ValueError,RuntimeError) as exc:
        print('停止',exc,file=sys.stderr)
        sys.exit(1)

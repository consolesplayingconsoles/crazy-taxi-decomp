import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '../..')))
import toolpath  # noqa: E402,F401
import layout as _layout  # noqa: E402
_CODE=_layout.region('code') or (0,0)      # the code the cases may not write to (layout.txt)
import sys,re,json,os,subprocess,struct,random,zlib,time
sys.path.insert(0,os.path.dirname(__file__))
import gen_core as G
import unpoke_code
import shcruntime
Skip=G.Skip
def build(name,ret,passthru=False):
    """The generator's C for one function: gen_drv._build, behind the size gate on `frame` (GEN_FRAME=gate builds it with and without
    frame.scalarize, compiles both and keeps the smaller; 0 or 1 build once, see framegate.py)."""
    import framegate
    def size(n,text,c):
        import sizes
        return sizes.c_size(n,text,c.protos)
    return framegate.build_gated(_build,size,name,ret,passthru)
def _build(name,ret,passthru=False):
    c=G.run(name,passthru)
    ip=sorted(c.iuse); fp=sorted(c.fuse)
    params=[]
    stkonly=bool(ip) and not [n for n in ip if n<8]      # only words the caller left on the stack are read: one structure passed by value, not r4-r7 as parameters (every caller would be compared on them)
    # registers read up to one below r7, and words from the stack: the words are one structure by value after those registers, not a8..
    # after phantom registers up to a7 (sprPutAtAlpha, Virtua Tennis: r4 and a point; its callers were compared on r5-r7)
    regs_=[n for n in ip if n<8]
    stkpart=bool(regs_) and max(regs_)<7 and max(ip)>=9      # two words or more: one word stays a8 (a one-word structure goes in a
                                                 # register, and padding it to four compares callers on their own locals)
    if stkonly:
        params.append('Stk%d s'%max(max(ip)-8+1,4))
    elif stkpart:
        for n in range(4,max(regs_)+1): params.append('int a%d'%n)
        params.append('Stk%d s'%(max(ip)-8+1))
    elif ip:
        for n in range(4,max(ip)+1): params.append('int a%d'%n)
    if fp:
        for n in range(4,max(fp)+1): params.append('float f%d'%n)
    text='\n'.join(c.stmts)
    if stkonly or stkpart: text=re.sub(r'\ba(\d+)\b',lambda m:'s.w[%d]'%(int(m.group(1))-8) if int(m.group(1))>=8 else m.group(0),text)
    decls=[]
    def hoist(m):
        decls.append('%s %s;'%(m.group(1),m.group(2))); return '%s = '%m.group(2)
    text=re.sub(r'\b(int|float) ([tu]\d+) = ',hoist,text)
    def hoist2(m):
        decls.append('%s %s;'%(m.group(1),m.group(2))); return ''
    text=re.sub(r'^\s*(int|float) ([tu]\d+(?:\[\d+\])?);$',hoist2,text,flags=re.M)
    text=re.sub(r'\n[ \t]*(?=\n)','',text)
    frame_decl=None
    stkstruct=0
    if c.frame:
        up=0
        AT=r'\(int\)stk \+ @@F:(-?\d+)@@\)((?: [+-] (?:0x[0-9A-Fa-f]+|\d+)\))*)'
        def at(m): return int(m.group(1))+sum(int(x,0)*(-1 if sg=='-' else 1) for sg,x in re.findall(r' ([+-]) (0x[0-9A-Fa-f]+|\d+)\)',m.group(2)))
        for m in re.finditer(AT,text):
            off=at(m)
            if off>=0: up=max(up,off//4+1)      # an address above the function's own frame: words the caller left on the stack (arguments, a structure passed by value)
        for m in re.finditer(r'\((0x[0-9A-Fa-f]+|\d+) \+ \('+AT+r'\)',text):     # the same with the constant first: (0x32C + (stk + n)), a register
            off=int(m.group(1),0)+int(m.group(2))     # added to r15 (bodyInit, Virtua Tennis: its hidden return pointer)
            if off>=0: up=max(up,off//4+1)
        for e,n in getattr(c,'spans',[]):       # a block copy covers n bytes from its address
            m=re.search(AT,e)
            if m and at(m)>=0: up=max(up,(at(m)+n-1)//4+1)
        if up:
            up=min(up,64)        # up to 64 words: a structure passed by value can be large; only the words the code reads (padded to four, a callee that
                                 # read three declared a phantom fourth parameter and its callers were compared on the caller's own local there: sprPutAtAlpha)
            if not [n for n in c.iuse if n<8]:      # only the stack is read: no register argument at all, so the words are one structure passed by value (r4-r7 as parameters would be compared at every caller)
                stkstruct=up
                params=['Stk%d s'%up]
            elif max(n for n in c.iuse if n<8)<7 and 2<=up<=16:      # r4.. read up to below r7, two words or more: a structure after them (sprPutAtAlpha)
                stkstruct=up
                params=['int a%d'%n for n in range(4,max(n for n in c.iuse if n<8)+1)]+['Stk%d s'%up]
            else:
                for n in range(8,8+up): c.iuse.add(n)       # they come in as the stack parameters a8..: copied to the top of the frame array
                ip=sorted(c.iuse); params=['int a%d'%n for n in range(4,max(ip)+1)]
                if up>16: params=['int a%d'%n for n in range(4,9)]      # more than the compiler takes as parameters (a structure by value): the first one's address reaches the rest
            if fp: params+=['float f%d'%n for n in range(4,max(fp)+1)]
        ps0=getattr(c,'psaves',0) if os.environ.get('GEN_SAVES','0')!='1' and not up else 0      # (a function with stack arguments keeps the saved registers' slots in the array: without them it read its stack argument from the wrong slot. Zombie Revenge FUN_0c0f2b70, the number formatting of the memory-card messages, proven on the console 2026-11-14; GEN_SAVES=1 asks for that form anywhere)      # the registers the prologue saves are not in the array: the compiler pushes its own below it, and the C's locals then sit where the original's did
        raw=text
        for ps in ((ps0,0) if ps0 else (0,)):
            W=(c.maxD-ps+3)//4+1
            text=re.sub(r'@@F:(-?\d+)@@',lambda m:str(4*W+int(m.group(1))+(ps if int(m.group(1))<0 else 0)),raw)
            reach=0
            for m_ in re.finditer(r'\(int\)stk \+ (\d+)((?: \+ (?:0x[0-9A-Fa-f]+|\d+))*)',text):      # the highest byte of the array the C reaches (an address with its constant offsets added)
                reach=max(reach,int(m_.group(1))+sum(int(x,0) for x in re.findall(r'\+ (0x[0-9A-Fa-f]+|\d+)',m_.group(2)))+4)
            if reach<=4*(W+up+(8 if up else 0)): break      # inside the array: this size; else the old one, whose array also held the saved registers' slots
        frame_decl=('int stk[%d] = {0};' if os.environ.get('GEN_ZERO_STK')=='1' else 'int stk[%d];')%(W+up+(8 if up else 0))         # the simulator's stack starts zeroed, so the proof does not need an initialiser (which costs a copy from a constant)
    rt='void'
    if '@@TAIL:' in text:
        if ret=='void': text=re.sub(r'@@TAIL:(.*?)@@',lambda m:m.group(1)+';\nreturn;',text)
        else:
            text=re.sub(r'@@TAIL:(.*?)@@',lambda m:'return %s;'%m.group(1),text); rt='int'
            if ret=='fr0':
                # written as returning a float, the value is the one the tail call's target returns: the target is declared float
                # too. Declared int, `return target(...)` converted the integer in r0 to a float
                tm=re.match(r'(\w+)\(',c.tail if isinstance(c.tail,str) else '')
                if tm and tm.group(1) in c.protos and c.protos[tm.group(1)][-1:]!=('->float',) and not str(c.protos[tm.group(1)][-1:]).startswith("('->Stk"):
                    c.protos[tm.group(1)]=tuple(c.protos[tm.group(1)])+('->float',)
    if not c.terminated:
        if ret=='r0':
            v=c.R.get('r0')
            if v is None or v==G.DIRTY or (isinstance(v,tuple) and v[0]=='addr'): raise Skip('no r0')
            rt='int'; text+='\nreturn %s;'%G.ex(v)
        elif ret=='fr0':
            v=c.FR.get('fr0')
            if v is None or v==G.DIRTY: raise Skip('no fr0')
            rt='float'; text+='\nreturn %s;'%G.fx(v)
    elif ret=='r0': rt='int'
    elif ret=='fr0': rt='float'
    def retfix(m):
        e,f=m.group(1),m.group(2)
        if ret=='void': return 'return;'
        if ret=='fr0':
            if f=='None': raise Skip('no fr0')
            return 'return %s;'%f
        return 'return 0;' if e=='None' else 'return %s;'%e
    text=re.sub(r'@@RET:(.*?)@\|@(.*?)@@',retfix,text)
    if c.frame and '@@F:' in text:      # the return line is added after the frame offsets were settled: a function returning r15 kept '@@F:0@@' in its C
        text=re.sub(r'@@F:(-?\d+)@@',lambda m:str(4*W+int(m.group(1))+(ps if int(m.group(1))<0 else 0)),text)
    # the caller's stack words by the names the parameters give them, once the body is whole (the return line included): a8.. become
    # s.w[] where the words came in as one structure, s.w[] go back to a8.. where they are plain parameters (Virtua Tennis FUN_8c07fd10
    # declared a4..a10 and read s.w[0]; a function returning *(float *)&a8 declared Stk3 s): either way it did not compile
    if any(p_.startswith('Stk') for p_ in params):
        text=re.sub(r'\ba(\d+)\b',lambda m:'s.w[%d]'%(int(m.group(1))-8) if int(m.group(1))>=8 else m.group(0),text)
    else:
        text=re.sub(r'\bs\.w\[(\d+)\]',lambda m:('(&a8)[%d]'%int(m.group(1))) if 'int a9' not in params and int(m.group(1)) else 'a%d'%(8+int(m.group(1))),text)
    if ret=='void': text=re.sub(r'\n?return;\Z','',text)
    # prune dead assignments of pure values (phi leftovers)
    def prune(text,decls):
        import collections
        changed=True
        while changed:
            changed=False
            occ=collections.Counter(re.findall(r'\b[A-Za-z_]\w*\b',text))     # every name's uses and assignments, in one scan per round
            lhs=collections.defaultdict(list)
            for m_ in re.finditer(r'(?:^[ \t]*|(?<=; ))([A-Za-z_]\w*) = ([^;\n]*);',text,flags=re.M):      # one statement: a line can hold `t6 = t5; break;`
                lhs[m_.group(1)].append(m_.group(2))
            dead=set()
            for dcl in list(decls):
                nm=re.sub(r'\[.*','',dcl.split()[1].rstrip(';'))      # an array's name without its size
                rs=lhs.get(nm,[])
                if occ[nm]==len(rs) and all(('*(' not in r and not re.search(r'[A-Za-z_]\w*\s*\(',r)) for r in rs):
                    dead.add(nm); decls.remove(dcl)
            if dead:
                text=re.sub(r'(?:^[ \t]*|(?<=; ))(%s) = [^;\n]*; ?'%'|'.join(map(re.escape,sorted(dead))),lambda m_:re.match(r'[ \t]*',m_.group(0)).group(0),text,flags=re.M)
                text=re.sub(r'^[ \t]*\n','',text,flags=re.M); changed=True
            t2=re.sub(r'if \([^\n]*\) \{\s*\}(?!\s*else)','',text)      # an empty if that has an else stays: dropping it would leave the else standing alone
            t2=re.sub(r' else \{\s*\}','',t2)
            if t2!=text: text=t2; changed=True
        return text
    text=prune(text,decls)
    # the flat form: a goto to the label right after it falls through, and a label nothing jumps to is not written. SHC takes about 512
    # labels in a function ("3018 overflow" past ~500: cpuSglHitCheck, cpuChasePlan, cpuDblHitCheck, Virtua Tennis), and half of them
    # were only reached by the goto just above them
    text=re.sub(r'goto (L_[0-9A-Fa-f]+);(\s*)\1:;',r'\1:;',text)
    used_=set(re.findall(r'\bgoto (L_[0-9A-Fa-f]+);',text))
    text=re.sub(r'^[ \t]*(L_[0-9A-Fa-f]+):;[ \t]*\n',lambda m:m.group(0) if m.group(1) in used_ else '',text,flags=re.M)
    # unused call results: drop the temp
    import collections
    occ=collections.Counter(re.findall(r'\b[A-Za-z_]\w*\b',text))
    calls_=set(re.findall(r'\b([A-Za-z_]\w*) = [A-Za-z_]\w*\(',text))
    drop_=set()
    for d in list(decls):
        nm=re.sub(r'\[.*','',d.split()[1].rstrip(';'))
        if occ[nm]==1 and nm in calls_:
            drop_.add(nm); decls.remove(d)
    if drop_: text=re.sub(r'\b(%s) = '%'|'.join(map(re.escape,sorted(drop_))),'',text)
    body=text.strip('\n').split('\n')
    occ=collections.Counter(re.findall(r'\b[A-Za-z_]\w*\b','\n'.join(body)))
    # a load whose value nothing uses: the original made the read anyway (the compiler keeps a read only when it is volatile, a device
    # register or a dummy read), so it is written as a volatile read the compiler cannot drop
    for i_,l_ in enumerate(body):
        m_=re.match(r'^(\s*)([tu]\d+) = \*\(((?:unsigned |signed )?(?:char|short|int)|float) \*\)(.*);$',l_)
        if m_ and occ[m_.group(2)]==1:
            body[i_]='%s*(volatile %s *)%s;'%(m_.group(1),m_.group(3),m_.group(4))
            decls[:]=[d for d in decls if not re.match(r'^(int|float) %s;$'%m_.group(2),d)]
    if os.environ.get('GEN_EXT','1')!='0': body=merge_ext(body,decls)
    if os.environ.get('GEN_SIGN','1')!='0': body=sign_idiom(body,decls)
    if os.environ.get('GEN_INLINE','1')!='0': body=inline_single(body,decls)
    # the caller-frame copies are statements: after the body's own leading declarations (the flat form declares its register
    # variables there), or a C89 compiler rejects every declaration that follows them
    k_=0
    while k_<len(body) and (not body[k_].strip() or re.match(r'^\s*(?:int|float|double|unsigned int|struct \w+)\s+[\w\[\]\s,*]+;$',body[k_])): k_+=1
    if frame_decl and stkstruct: body=body[:k_]+['stk[%d] = s.w[%d];'%(W+i,i) for i in range(up)]+body[k_:]
    elif frame_decl and up>16: body=body[:k_]+['{ int *ap = &a8; int k; for (k = 0; k < %d; k++) stk[%d + k] = ap[k]; }'%(up,W)]+body[k_:]
    elif frame_decl and up: body=body[:k_]+['stk[%d] = a%d;'%(W+i,8+i) for i in range(up)]+body[k_:]
    # a structure returned by value (vecMake, Virtua Tennis): the only stack word read is SHC's hidden return pointer, the destination of
    # the block copy that ends the function. Written as the source had it, a function returning the structure, not a structure argument
    # whose first word is the destination (its callers pushed one word and were compared on four, and on phantom r4-r7)
    if params and re.match(r'Stk\d+ s$',params[0]) and ret=='void' and sorted(c.iuse)==[8]:
        j=max([i for i,l in enumerate(body) if l.strip()] or [0])
        m=re.match(r'^(\s*)\{ struct (mv|mvb)(\d+) \{ (?:int w|char b)\[\3\]; \}; \*\(struct \2\3 \*\)\(s\.w\[0\]\) = \*\(struct \2\3 \*\)\((.*)\); \}$',body[j] if body else '')
        if m and 's.w[' not in '\n'.join(body[:j]) and (m.group(2)=='mv' or int(m.group(3))%4==0):
            k=int(m.group(3))//(1 if m.group(2)=='mv' else 4)
            body[j]='%sreturn *(Stk%d *)(%s);'%(m.group(1),k,m.group(4)); params=params[1:]; rt='Stk%d'%k
    nlines=len(body)+len(decls)
    if nlines>max(400,25*(G.SPANS.get(name,(0,0))[1]//2)): raise Skip('C too large: %d lines for %d bytes'%(nlines,G.SPANS.get(name,(0,0))[1]))      # duplicated arms made a 298-byte function 30,000 lines; the compiler then runs for an hour
    src='%s %s(%s)\n{\n%s\n}\n'%(rt,name,', '.join(params) if params else 'void','\n'.join(['    '+d for d in ([frame_decl] if frame_decl else [])+decls]+(['']if decls or frame_decl else [])+['    '+s for s in body]))
    c.draw_src=src                                # the names c.mem_addrs uses, before any pass below renames a local (tests reads it)
    import frame
    if os.environ.get('GEN_FRAME','0')=='1': src=frame.scalarize(src.rstrip('\n'))+'\n'      # scalar frame slots become locals (SHC keeps those in registers)
    import coalesce
    if os.environ.get('GEN_COALESCE','1')!='0': src=coalesce.coalesce(src.rstrip('\n'))+'\n'      # temporaries with disjoint live ranges share a name (fewer frame slots)
    if os.environ.get('GEN_TAILS','1')!='0': src='\n'.join(factor_tails(src.rstrip('\n').split('\n')))+'\n'      # after the names are shared: the copies read the same
    import place, splitflat                       # fewer labels first (a block goes where its only jump is), then, if still over the limit,
    if os.environ.get('GEN_PLACE','1')!='0': src=place.place(src.rstrip('\n'))+'\n'   # more labels than the compiler takes (~512, "3018 overflow"): a main function and parts
    src=splitflat.split(src.rstrip('\n'),int(os.environ.get('GEN_MAX_LABELS','500')))+'\n'
    if os.environ.get('GEN_REGISTER','1')!='0': src=register_locals(src.rstrip('\n'))+'\n'
    import rewrites
    src=rewrites.last_passes(src)      # the size rewrites of rewrites.LAST_PASSES (each behind its GEN_<NAME> switch; head_protos declares the structures struct_access needs)
    # the structure of stack words covers every word the body reads: a word read on one path only (Zombie Revenge FUN_0c0a6928 reads
    # s.w[4] under an if) was left out of the count, the function was declared Stk4, and its callers, generated against that, never
    # passed the fifth word the original's caller stores (consistency.py: args outside)
    m_=re.search(r'\bStk(\d+) s\b',src.split('{',1)[0])
    if m_:
        top_=max([int(x) for x in re.findall(r'(?<![\w.])s\.w\[(\d+)\]',src)]+[-1])
        if top_>=int(m_.group(1)): src=src.replace('Stk%s s'%m_.group(1),'Stk%d s'%(top_+1),1)
    return src,c
_LOCAL=re.compile(r'^(\s+)((?:unsigned )?(?:int|short|char)|float) (\w+);$',re.M)
def register_locals(text):
    """Every scalar local of a function declared `register`: SHC then keeps it in a register where it can (menuTextMsgPutB, Virtua Tennis:
    11,220 bytes as written, 5,972 with it; entryGridDrawCursors 7,180 to 5,636). The notes had `register` as no help for matching the
    original's bytes, which it is not; for size it is. A name whose address is taken, an array and a pointer are left as they are
    (an array's brackets and a pointer's star do not match)."""
    taken=set(re.findall(r'&\s*\(?\s*(\w+)',text))       # &t6 and &(t6) (Virtua Tennis FUN_8c0e6620: *(float *)&(t45))
    return _LOCAL.sub(lambda m: m.group(0) if m.group(3) in taken or m.group(3) in ('NEXT_',) else '%sregister %s %s;'%(m.group(1),m.group(2),m.group(3)),text)
_ASSIGN=re.compile(r'^\s*([tu]\d+) = (.+);$')
_IDENT=re.compile(r'\b[A-Za-z_]\w*\b')
_CAST=re.compile(r'\((?:unsigned |signed )?(?:int|float|char|short)\s*\**\)')
_CALL=re.compile(r'\b(?!_builtin_)[A-Za-z_]\w*\s*\((?!\s*(?:int|float|unsigned|signed|char|short)\b)')      # a call (not a compiler intrinsic)
_SIGN=re.compile(r'^([ \t]*)([tu]\d+) = 0x1;\n[ \t]*if \((.+?) > 0\.0f\) \{\n[ \t]*\} else \{\n[ \t]*(t\d+) = 0x0;\n[ \t]*if \(0\.0f > \3\) \{\n[ \t]*\4 = 0xFFFFFFFF;\n[ \t]*\}\n[ \t]*\2 = \4;\n[ \t]*\}$',re.M)
def merge_ext(body,decls):
    """Writes into the matrix bank (XD registers) one load of the matrix, not one per register pair. Each pair move into the back bank
    is written as a round trip (`_builtin_st_ext(m); m[i] = ...; m[i+1] = ...; _builtin_ld_ext(m);`): eight of them for a matrix loaded
    from memory (Zombie Revenge nlLoadMatrix8: 40 bytes, 820 in C; 21 matrix and vertex functions, 18 KB). Round trips with only
    assignments to temporaries between them (no call, no other matrix use, no control flow) become one: the first one's st_ext, every
    element in order, the last one's ld_ext; with all 16 elements written, the st_ext goes too."""
    S=re.compile(r'^(\s*)_builtin_st_ext\(\(float \(\*\)\[4\]\)(u\d+)\);$')
    A=re.compile(r'^\s*(u\d+)\[(\d+)\] = (.*);$')
    L=re.compile(r'^\s*_builtin_ld_ext\(\(float \(\*\)\[4\]\)(u\d+)\);$')
    SAFE=re.compile(r'^\s*[tu]\d+ = [^;]*;$')
    def group(i):          # a round trip starting at i: (end index after it, array, [(index, value)])
        m=S.match(body[i]) if i<len(body) else None
        if not m: return None
        arr=m.group(2); el=[]; j=i+1
        while j<len(body):
            a=A.match(body[j])
            if a and a.group(1)==arr: el.append((int(a.group(2)),a.group(3))); j+=1; continue
            break
        l=L.match(body[j]) if j<len(body) else None
        if not el or not l or l.group(1)!=arr: return None
        return j+1,arr,el
    calls=re.compile(r'\b(?!float\b|int\b|unsigned\b|signed\b|short\b|char\b|volatile\b)[A-Za-z_]\w*\s*\(')
    out=[]; i=0; dropped=set()
    while i<len(body):
        g=group(i)
        if not g:
            out.append(body[i]); i+=1; continue
        end,arr,el=g; ind=S.match(body[i]).group(1); between=[]; k=end
        while True:
            j=k; mid=[]
            while j<len(body) and SAFE.match(body[j]) and not calls.search(body[j].split('=',1)[1]) and 'ext' not in body[j]: mid.append(body[j]); j+=1
            g2=group(j)
            if not g2 or S.match(body[j]).group(1)!=ind: break
            between+=mid; e2,arr2,el2=g2
            el+=[(x,v.replace(arr2+'[',arr+'[')) for x,v in el2]; dropped.add(arr2); k=e2
        if k==end:
            out.extend(body[i:end]); i=end; continue
        out.extend(between)
        if len({x for x,v in el})<16: out.append('%s_builtin_st_ext((float (*)[4])%s);'%(ind,arr))
        out.extend('%s%s[%d] = %s;'%(ind,arr,x,v) for x,v in el)
        out.append('%s_builtin_ld_ext((float (*)[4])%s);'%(ind,arr))
        i=k
    if dropped:
        txt='\n'.join(out)
        decls[:]=[d for d in decls if not (re.match(r'^float (u\d+)\[16\];$',d) and re.match(r'^float (u\d+)',d).group(1) in dropped and not re.search(r'\b%s\b'%re.match(r'^float (u\d+)',d).group(1),txt))]
    return out


def factor_tails(body):
    """A tail written in two places once: `if (c) { P; T } Q; T` with T ending in a return is `if (c) { P } else { Q } T`. The structured
    form copies the code after a join into each arm that reaches it (Zombie Revenge FUN_0c02ce56: the same ten-line ending three times,
    244 bytes in the original, 1,376 in C; 229 functions hold such copies). T is whole statements and whole if/loop blocks, compared as
    text at their own indent (no labels: a copy of a label could not compile anyway). Applied until nothing changes."""
    def ind(l): return len(l)-len(l.lstrip(' '))
    def items(lines, I):   # the top-level items of a run of lines at indent I: [(start, end)], or None when something else is there
        out=[]; i=0
        while i<len(lines):
            l=lines[i]
            if not l.strip(): i+=1; continue
            if ind(l)!=I or re.match(r'^\s*\w+:', l) or l.strip().startswith('}'): return None
            if l.rstrip().endswith('{'):
                d=0; j=i
                while j<len(lines):
                    d+=lines[j].count('{')-lines[j].count('}')
                    if d==0: break
                    j+=1
                if j>=len(lines): return None
                while j+1<len(lines) and lines[j+1].strip().startswith('} else') :      # an if/else chain is one item
                    d=0; j+=1
                    while j<len(lines):
                        d+=lines[j].count('{')-lines[j].count('}')
                        if d==0 and lines[j].strip()=='}': break
                        j+=1
                    if j>=len(lines): return None
                out.append((i,j+1)); i=j+1
            else:
                if '{' in l or '}' in l: return None
                out.append((i,i+1)); i+=1
        return out
    def text(lines, I): return [x[I:] if x.strip() else '' for x in lines]
    def close(i):
        d=0
        for j in range(i,len(body)):
            d+=body[j].count('{')-body[j].count('}')
            if d==0: return j
        return None
    changed=True
    while changed:
        changed=False
        for i in range(len(body)-1,-1,-1):
            l=body[i]
            if not re.match(r'^\s*if \(.*\) \{$',l): continue
            j=close(i)
            if j is None or body[j].strip()!='}' or (j+1<len(body) and body[j+1].strip().startswith('} else')): continue
            I=ind(l)
            k=j+1; d=0                                             # the rest of the enclosing block: up to the brace that closes it
            while k<len(body):
                d+=body[k].count('{')-body[k].count('}')
                if d<0: break
                k+=1
            arm=body[i+1:j]; rest=body[j+1:k]
            ia=items(arm,I+4); ir=items(rest,I)
            if not ia or not ir: continue
            n=0
            while n<len(ia) and n<len(ir):
                sa,ea=ia[-1-n]; sr,er=ir[-1-n]
                if text(arm[sa:ea],I+4)!=text(rest[sr:er],I): break
                n+=1
            if n<1 or not arm[ia[-1][0]].strip().startswith('return'): continue
            if sum(ia[-1-x][1]-ia[-1-x][0] for x in range(n))<2: continue
            cut_a=ia[-n][0]; cut_r=ir[-n][0]
            head=arm[:cut_a]; other=rest[:cut_r]; T=rest[cut_r:]
            if any(x.strip() for x in other):
                new=[l]+head+[' '*I+'} else {']+['    '+x if x.strip() else x for x in other]+[' '*I+'}']+T
            else:
                new=[l]+head+[' '*I+'}']+T
            if not any(x.strip() for x in head):       # nothing left in the arm: the condition's negation holds the other code
                new=([' '*I+'if (!%s) {'%re.match(r'^\s*if (\(.*\)) \{$',l).group(1)]+['    '+x if x.strip() else x for x in other]+[' '*I+'}']
                     if any(x.strip() for x in other) else [])+T
            body[i:k]=new; changed=True
            break
    return body


def sign_idiom(body,decls):
    """The three-way sign of a float, which the reader writes as an if tree (`t = 1; if (u > 0.0f) {} else { t8 = 0; if (0.0f > u) t8 = -1; t = t8; }`),
    as one expression: `t = (u > 0.0f) - (0.0f > u);`. SHC allocates registers inside one basic block: with the branches every value of the
    block went to the stack frame (cpuSglAimAddLv21, Virtua Tennis: 80 such blocks, 8,472 bytes for a 2,074-byte original), and the one
    expression is also what the original's fcmp/gt, movt, sub does. A NaN gives 0 in both."""
    text='\n'.join(body)
    gone=set()
    def sub(m):
        gone.add(m.group(4))
        return '%s%s = (%s > 0.0f) - (0.0f > %s);'%(m.group(1),m.group(2),m.group(3),m.group(3))
    new=_SIGN.sub(sub,text)
    if not gone: return body
    out=new.split('\n')
    for v in gone:
        if not any(re.search(r'\b%s\b'%v,l) for l in out): decls[:]=[d for d in decls if not re.match(r'^(int|float) %s;$'%v,d)]
    return out
def device_read(e):
    """True when the expression reads a constant address outside main RAM: a device register (the PVR, the G1/G2 buses, the on-chip
    ones). Two of them in one expression are read in an order C leaves open: SHC reads the right one first."""
    for m in re.finditer(r'\*\([^()]*\*\)\s*0x([0-9A-Fa-f]+)\b',e):
        phys=int(m.group(1),16)&0x1FFFFFFF
        if not 0x0C000000<=phys<0x0D000000: return True
    return False
def inline_single(body,decls):
    """A temporary set once and read once, further down the same straight run of statements, with nothing in between that
    changes what it reads, is written into its one use: `t9 = R4 != 0; ... if (t9) goto L;` becomes `if (R4 != 0) goto L;`.
    The flat form's write-back copies and held conditions cost the compiler registers, copies and spills; the original's
    source had the expression where it is used. Nothing crosses a label, a brace or a goto; a value that reads memory or
    calls does not cross a store or a call."""
    import collections
    for _round in range(6):
        occ=collections.Counter(_IDENT.findall('\n'.join(body)))
        changed=False
        i=0
        while i<len(body):
            m=_ASSIGN.match(body[i])
            if not m or occ[m.group(1)]!=2:
                i+=1; continue
            v,e=m.group(1),m.group(2)
            if re.search(r'\b%s\b'%v,e) or 'volatile' in e:
                i+=1; continue
            if device_read(e):      # a device register read stays a statement of its own: folded into a use that holds another one, the two are read
                i+=1; continue      # in the compiler's order, not the original's (Power Stone FUN_0c100260: PVR 810C was read after 80DC)
            reads_mem='*(' in e or re.search(r'\b[A-Za-z_]\w*\s*\(',e.replace('(int)','').replace('(float)','')) or 'stk' in e
            names=set(_IDENT.findall(e))
            calls_=bool(_CALL.findall(_CAST.sub('',e)))
            j=i+1; ok=False
            while j<len(body):
                l=body[j]
                if re.search(r'\b%s\b'%v,l):
                    ok=len(re.findall(r'\b%s\b'%v,l))==1 and not re.match(r'^\s*(?:L_\w+:|\}|case |default:)',l)
                    # two calls in one statement run in an order C leaves open (SHC: right to left): a value that calls or reads memory
                    # stays a statement of its own when its use would then hold two calls
                    if ok and reads_mem and len(_CALL.findall(_CAST.sub('',l)))+len(_CALL.findall(_CAST.sub('',e)))>=2: ok=False
                    # a float product that feeds another product stays a statement of its own: written in one expression SHC reassociates
                    # the chain, which rounds differently past 2^24 (circuitStatsCalc, Virtua Tennis)
                    if ok and ('float %s;'%v) in decls and ' * ' in e and ' * ' in l: ok=False
                    # nor does one that is added or subtracted: `f6 + (f4 * f5)` in one expression is compiled as one fused
                    # multiply-add, rounded once, where the original rounds the product and then the sum (tests/test_faddsep keeps
                    # the product apart in the reader for that; folded back here, the C was a bit off again)
                    if ok and ('float %s;'%v) in decls and ' * ' in e and re.search(r' [-+] ',l): ok=False
                    # nor a sum or a difference that is added to or subtracted from: `(a + b) - c` in one expression is regrouped by the
                    # compiler (seen compiled: the add and the subtract as two statements agree with the original, as one they are a bit off)
                    if ok and ('float %s;'%v) in decls and G.top_additive(e) and re.search(r' [-+] ',l): ok=False
                    break
                if re.search(r'[{}]|^\s*L_\w+:|\bgoto\b|\breturn\b|\bbreak\b|\bcontinue\b',l): break
                a=re.match(r'^\s*([A-Za-z_]\w*)\s*(?:\[[^\]]*\])?\s*[-+*/&|^]?=',l)
                if a and a.group(1) in names: break
                # a call moves past no line that reads memory: it may write anything it reaches. Folded into a store below a read of the
                # buffer the call fills (`jsr sdMidiGetStat / mov r15,r5`, then `mov.l @(24,r15)`), the C read the status before the call
                # and a sound slot was taken twice on the console (Jet Set Radio FUN_8c0e8404)
                if calls_ and ('*(' in l or '->' in l or 'stk' in l): break
                if reads_mem and (re.match(r'^\s*\*\(',l) or re.search(r'\b[A-Za-z_]\w*\s*\((?!\s*(?:int|float|unsigned|signed|char|short)\b)',re.sub(r'\((?:unsigned |signed )?(?:int|float|char|short)\s*\**\)','',l))): break
                j+=1
            if not ok:
                i+=1; continue
            body[j]=re.sub(r'\b%s\b'%v,lambda _:'(%s)'%e,body[j],count=1)
            del body[i]
            decls[:]=[d for d in decls if not re.match(r'^(int|float) %s;$'%v,d)]
            changed=True
        if not changed: break
    return body
_CPOOL={}
def const_pool(name):
    """The 4-byte words of the function's literal pool that it loads as constants (mov.l / mov.w @(pc)): the pool may lie past the next function."""
    if name not in _CPOOL:
        import shdis
        st,sz=G.SPANS.get(name,(0,0)); words=set()
        for pc in sorted(shdis.reachable(G.BIN,G.BASE,st,st+sz)):      # the loads of its code: a constant that decodes as a load names no pool word
            t,pool,psize,_=shdis.decode(struct.unpack_from('<H',G.BIN,pc-G.BASE)[0],pc)
            if pool is not None and t.startswith(('mov.l','mov.w')):
                words.add(pool&~3)
                if psize>2: words.add((pool&~3)+4)
        _CPOOL[name]=words
    return _CPOOL[name]
def _c_ternary(ex):
    """`(cond) ? x : y` with a parenthesised condition and plain x and y, written as Python `(x if (cond) else y)`; None when one does not
    fit that shape."""
    while '?' in ex:
        q=ex.index('?'); j=q-1
        while j>=0 and ex[j]==' ': j-=1
        if j<0 or ex[j]!=')': return None
        d=0; i=j
        while i>=0:
            if ex[i]==')': d+=1
            elif ex[i]=='(': d-=1
            if d==0: break
            i-=1
        m=re.match(r'\?\s*(\w+)\s*:\s*(\w+)',ex[q:])
        if i<0 or not m: return None
        ex=ex[:i]+'(%s if %s else %s)'%(m.group(1),ex[i:j+1],m.group(2))+ex[q+m.end():]
    return ex
def addr_vals(c,basemap):
    """The addresses the code touches that follow from the argument values alone (None for one that depends on a loaded
    value or a loop variable)."""
    res=[]
    for kind,e in c.mem_addrs:
        if kind=='c': res.append(e); continue
        if re.search(r'\b[tu]\d+\b|\bstk\b|\b[RF]\d+\b|\bT_\b|_builtin_get_gbr',e): res.append(None); continue      # a temp, the frame, or a register variable of the flat form
        ex=e
        for k,v in basemap.items(): ex=re.sub(r'\b%s\b'%k,str(v),ex)
        ex=re.sub(r'\(\s*(?:unsigned\s+|signed\s+)?(?:short|char|int|long)\s*\)','',ex)           # a cast only narrows the seed address
        ex=_c_ternary(ex) or ex                             # (cond) ? x : y, a table index from a comparison (cpuDblSignalPut), as Python
        if not re.match(r'^[\(\)\s\w\+\-\*<>|&~=!]*$',ex): raise Skip('addr expr '+e)
        try: res.append(eval(ex)&0xffffffff)
        except Exception: raise Skip('eval')
    return res
def stack_top():
    """Where the simulator's stack pointer starts: the first stack argument of a function is there."""
    try:
        sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
        import sh4sim
        return sh4sim.STACK_TOP-0x100
    except Exception: raise Skip('no simulator for stack arguments')
LAST_READS=[]
RUNTIME={a for a,n in G.FUNCS.items() if shcruntime.is_runtime(n) or n in G.HELPER_OF}       # the compiler's runtime helpers run for real, as equiv.py runs them
ERRS={}             # why the original did not finish on the cases drawn, counted (for the failure report)
HW=[True]           # whether the function names a hardware address: only then are its device accesses part of a case
HWNAMED=[set()]     # the addresses outside RAM the function's code names (masked to 29 bits): its hardware
def _names_hardware(src):
    HWNAMED[0]=set()
    for m in re.findall(r'0x([0-9A-Fa-f]{5,8})',src):
        v=int(m,16)
        ram=0x0C000000<=v<0x0D000000 or 0x8C000000<=v<0x8D000000 or 0xAC000000<=v<0xAD000000
        if v>=0x00200000 and not ram: HWNAMED[0].add(v&0x1FFFFFFF)
    return bool(HWNAMED[0])
def unnamed_region(devs,named):
    """An access outside RAM in a 16 MB region the function's code names no address in: a stray pointer from a drawn input (a random
    word read as a pointer), not the function's hardware, which it reaches through the addresses it names (selCursorInput: 103C3B4C in
    the original, 1E29B898 in the C, the same random pointer read at another place)."""
    regions={a>>24 for a in named}
    return any(((int(a[1],16)&0x1FFFFFFF)>>24) not in regions for a in devs)
_SAVED={}
NOSTACK=[True]     # the function being drawn takes no stack arguments
def _saved_words(name):
    """The prologue's pushes before the frame is made: (words pushed, the slots holding an argument register, which the body may read
    back). Slot i is the i-th push, at 4*(i+1) below the entry stack pointer."""
    if name not in _SAVED:
        import shdis
        st,sz=G.SPANS.get(name,(0,0)); k=0; spill=set()
        for pc in range(st,min(st+sz,st+48),2):
            t=shdis.decode(struct.unpack_from('<H',G.BIN,pc-G.BASE)[0],pc)[0]
            m=re.match(r'(mov\.l r(\d+)|sts\.l (pr|macl|mach)|fmov\.s fr(\d+)),@-r15$',t)
            if m:
                if m.group(2) and int(m.group(2))<4: break                 # r0-r3 pushed: an argument for a call, the prologue is over
                if (m.group(2) and 4<=int(m.group(2))<=7) or m.group(4): spill.add(k)      # an argument register, or a float register (its pops may be paired): not checked
                k+=1
            elif re.search(r',r15$',t) or t.startswith(('rts','bra','jmp','jsr','bsr','b')): break      # the frame is made (any change to r15), or the code branches
        _SAVED[name]=(k,spill)
    return _SAVED[name]
def _argc(t):
    n=G.FUNCS.get(G.canon(t)) if hasattr(G,'canon') else G.FUNCS.get(t)
    a=G.callee_arity(n) if n else None
    return a[0] if a else None
def _fargc(t):
    """The callee's float argument count (None when not known), beside _argc's integer one."""
    n=G.FUNCS.get(G.canon(t)) if hasattr(G,'canon') else G.FUNCS.get(t)
    a=G.callee_arity(n) if n else None
    return a[1] if a else None
def stack_moved(devs,devs2,shift,reads2=()):
    """An access outside RAM made from the stack, not a hardware register: run again with the stack `shift` lower, the same access is at
    its address minus `shift`, as an access outside RAM again (a local table read at a huge index, rankDrawCharaIcon) or as an ordinary
    read inside the stack (a table read just past its end, above the stack's top: kmProcessVertexRenderState). A register does not move."""
    at2={int(b[1],16)&0x1FFFFFFF for b in devs2}|{a&0x1FFFFFFF for a in reads2}
    return any(((int(a[1],16)-shift)&0x1FFFFFFF) in at2 and (int(a[1],16)&0x1FFFFFFF) not in at2 for a in devs)
def ram_mirror(devs,stack_top):
    """An access in a mirror of main RAM (0D000000-0FFFFFFF on the Dreamcast repeat the 16 MB at 0C000000), outside the simulator's
    stack (the 1 MB below stack_top): a stray pointer the game never makes, its pointers are 8C.... The simulator takes it for a device,
    and devices are compared in order: the C's loads reordered by the compiler differ (cpuSglAimTable: 0E6E76C4 and 0E6E7610)."""
    for a in devs:
        x=int(a[1],16)&0x1FFFFFFF
        if 0x0D000000<=x<0x10000000 and not (stack_top-0x100000<=x<stack_top+0x1000): return True
    return False
def declared_endless(name):
    """Whether endless.txt (one name per line, # comments, in the decomp's root) lists the function: a project's own judgment that it
    never ends by design and only a counter changes from pass to pass (a game loop: Virtua Tennis main; Crazy Taxi MainLoop, bootMain).
    Its capped cases are then endless cases without the steady-state test, which a counter fails. Say why in the comment."""
    try:
        return name in {l.split('#')[0].split()[0] for l in open('endless.txt') if l.split('#')[0].strip()}
    except OSError:
        return False
MENDT={}            # per function: seconds spent in repair, which stops after GEN_MEND_SECONDS (12)
ENDLESS={}          # per function: drawn cases whose original ran to the step limit and stopped changing (directed.steady_state), at most 12
REPAIRS={}          # cases sent to directed.repair per function: a few are enough to give a table walk cases that end
LEARNED={}          # the words a repair set, per function: given to the next cases before their first run (a drawn case runs to the step
                    # cap in about 0.35 s, and drawing makes hundreds: FUN_0c05265c still timed out with 16 repairs and nothing reused)
REPAIR_BLOCKS=(0x0CF00000,0x0CF00000+16*0x400)      # where directed.repair puts the fresh blocks it points a bad pointer at, 0x400 apart
def block_fill(case,poke):
    """{address: hex} filling each repair block that a learned word of poke points into, with words drawn from the case's own memory.
    A block is unwritten memory, read as zeros: given to every later case with the pointer, it made all of them read the same 0 there, and a
    selector compared with 0 and 1 took one branch in all 160 (Jet Set Radio FUN_8c0e8404: the MIDI branch never ran and its wrong C passed)."""
    import random
    words=[w for v in case.get('poke',{}).values() if len(v)%8==0 for w in struct.unpack('<%dI'%(len(v)//8),bytes.fromhex(v))]
    out={}
    for v in poke.values():
        if len(v)!=8: continue
        p=struct.unpack('<I',bytes.fromhex(v))[0]&0x1FFFFFFF|0x0C000000
        if not (REPAIR_BLOCKS[0]<=p<REPAIR_BLOCKS[1]) or not words: continue
        b=REPAIR_BLOCKS[0]+(p-REPAIR_BLOCKS[0])//0x400*0x400
        rnd=random.Random('%s:%08X'%(case.get('about',''),b))
        out['%08X'%b]=struct.pack('<256I',*[rnd.choice(words) for _ in range(256)]).hex()
    return out
def mend(name,case,run):
    """A case the original does not finish on, or finishes reaching memory a non-hardware function never names, mended at the source
    of the value that went wrong (directed.repair: a dt count wrapped from 0, a null or garbage pointer read from the drawn memory),
    in place. True when the case changed. At most GEN_REPAIRS (16) cases per function."""
    if REPAIRS.get(name,0)>=int(os.environ.get('GEN_REPAIRS','16')): return False
    if MENDT.get(name,0)>float(os.environ.get('GEN_MEND_SECONDS','12')): return False      # repair has had its time on this function (emotFaceMorph: 17 s a case)
    if declared_endless(name): return False                # declared endless by design: nothing to repair, and one repair of main took 31 s
    if len(ENDLESS.get(name,()))>=2: return False          # two cases steady and past repair: the rest are not worth 5-10 s of repair each (main, vmsfs_c_dispatch)
    REPAIRS[name]=REPAIRS.get(name,0)+1
    t_mend=time.time()
    try:
        import directed
        st,sz=G.SPANS[name]
        directed.CTX['deep']=lambda t:t in RUNTIME          # calls run inline are not answered by the case: call_index skips them
        fixed=directed.repair(case,run,(0x0C000000|(st&0x1FFFFFFF),0x0C000000|((st+sz)&0x1FFFFFFF)),hw=HW[0])
    except Exception: return False
    finally: MENDT[name]=MENDT.get(name,0)+time.time()-t_mend
    if not fixed or fixed==case: return False
    before=case.get('poke',{}); rb=case.get('regs',{}); cb=case.get('calls',[])
    LEARNED[name]={'poke':{k:v for k,v in fixed.get('poke',{}).items() if before.get(k)!=v},           # memory words, registers and call
                   'regs':{k:v for k,v in fixed.get('regs',{}).items() if rb.get(k)!=v},             # answers it set (emotFaceReset: an
                   'calls':{i:{k:v for k,v in e.items() if (cb[i] if i<len(cb) else {}).get(k)!=v}      # index argument, a call's answer)
                            for i,e in enumerate(fixed.get('calls',[]))}}
    case.clear(); case.update(fixed)
    ERRS['repaired at the source']=ERRS.get('repaired at the source',0)+1
    return True
def original_runs(name,case,_mended=False):
    """What the original does on a case: (instructions it takes, the instruction addresses it ran), or (None, set()) when it does not
    finish. Lets the generator keep only the cases a loop actually ends on, and pick the cases that reach the most code. Needs
    tools/sim/sh4sim.py next to this directory; without it every case is kept."""
    try:
        sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
        import sh4sim
    except Exception: return 0,None
    start,size=G.SPANS[name]
    base=int(open('BASE').read().strip(),16)
    if STEPS[0] is None and not _mended and len(ENDLESS.get(name,()))>=2:
        # the function has been steady on two cases: probe this one for 20,000 steps, traced, instead of running it to the cap
        import copy,directed
        pr=sh4sim.run(dict(case,exe='1ST_READ.BIN',base='%08X'%base,entry='%08X'%start,end='%08X'%(start+size),steps=20000,trace=True),'.',deep=lambda t:t in RUNTIME,argc=_argc)
        if str(pr['error']).startswith('more than') and (HW[0] or not pr.get('devices')) and (declared_endless(name) or directed.steady_state(pr.get('trace') or [])):
            if len(ENDLESS[name])<12: ENDLESS[name].append(copy.deepcopy(case))
            ERRS['steady at the step limit']=ERRS.get('steady at the step limit',0)+1
            return None,set()
    run=lambda c,trace=False: sh4sim.run(dict(c,exe='1ST_READ.BIN',base='%08X'%base,entry='%08X'%start,end='%08X'%(start+size),steps=STEPS[0] or max(100000,size*60,int(c.get('steps',0))),trace=trace),'.',deep=lambda t:t in RUNTIME,argc=_argc)
    if LEARNED.get(name) and not _mended:          # what an earlier repair set, tried first: kept when the original then ends cleanly
        L=LEARNED[name]; calls=[dict(e) for e in case.get('calls',[])]
        for i,e in L['calls'].items():
            if not e: continue
            while len(calls)<=i: calls.append({})
            calls[i].update(e)
        c2=dict(case,poke=dict(case.get('poke',{}),**L['poke']),regs=dict(case.get('regs',{}),**L['regs']))
        if calls: c2['calls']=calls
        # the blocks the learned pointers name, filled from this case's own words (block_fill), the learned words written over them; a case
        # that then fails gets the empty blocks the repair ran on
        fill=block_fill(case,L['poke'])
        for c3 in ([dict(c2,poke=dict(fill,**c2['poke']))] if fill else [])+[c2]:
            r=run(c3)
            if not r['error'] and not (r.get('devices') and not HW[0]):
                case.clear(); case.update(c3)
                return original_runs(name,case,True)
    r=run(case)
    import directed as _directed
    if not _mended and (r['error'] or (r.get('devices') and (not HW[0] or _directed.rom_write(r['devices'])))) and mend(name,case,lambda c: run(c,True)):
        return original_runs(name,case,True)
    LAST_READS[:]=r.get('reads',[])
    k,spill=_saved_words(name)
    if k and not r['error']:
        top=int(case.get('regs',{}).get('r15','%X'%(sh4sim.STACK_TOP-0x100)),16)
        hi=top+(0x40 if NOSTACK[0] else 0)        # above the saved words is the caller's frame: only a function that takes stack arguments reads there
        spilled={top-4*(i+1) for i in spill}            # an argument register the prologue pushed: the body may read it back
        seen=[a&~3 for a in r.get('reads',[]) if top-4*k<=a<hi and (a&~3) not in spilled]
        above=NOSTACK[0] and any(hi<=a<sh4sim.STACK_TOP for a in r.get('reads',[]))      # past the caller's frame: an index far beyond a local table
        if above or (seen and seen!=sorted(top-4*(i+1) for i in range(k) if i not in spill)):      # the only other reads there are the epilogue's pops, in order     # it read its own saved registers or return address beyond the epilogue's pops: an index past the end of a local table, which the game never makes
            ERRS['reads its own saved registers']=ERRS.get('reads its own saved registers',0)+1
            return None,set()
    if r['error']:
        ERRS[str(r['error'])[:70]]=ERRS.get(str(r['error'])[:70],0)+1
        if str(r['error']).startswith('more than') and len(ENDLESS.setdefault(name,[]))<12 and (HW[0] or not r.get('devices')):
            import copy,directed
            if declared_endless(name) or directed.steady_state(run(case,True).get('trace') or []): ENDLESS[name].append(copy.deepcopy(case))
        return None,set()
    if r.get('devices') and not HW[0]: return None,set()      # a wild pointer reached memory the function never names (a null pointer, a random word): not a case
    if r.get('devices') and HW[0] and unnamed_region(r['devices'],HWNAMED[0]):          # a stray pointer outside the hardware it names
        ERRS['reaches memory the function never names']=ERRS.get('reaches memory the function never names',0)+1
        return None,set()
    if r.get('devices') and HW[0]:              # a store through a null pointer (directed.rom_write): not a game input
        import directed
        if directed.rom_write(r['devices']):
            ERRS['writes into the boot ROM range']=ERRS.get('writes into the boot ROM range',0)+1
            return None,set()
    if r.get('devices') and HW[0] and ram_mirror(r['devices'],sh4sim.STACK_TOP):       # a stray pointer into a mirror of RAM: not a game input
        ERRS['reaches a mirror of RAM']=ERRS.get('reaches a mirror of RAM',0)+1
        return None,set()
    if r.get('devices') and HW[0]:              # a function that touches hardware: an access outside RAM that moves with the stack is a local
        top=int(case.get('regs',{}).get('r15','%X'%(sh4sim.STACK_TOP-0x100)),16)       # table read out of range, no game input (rankDrawCharaIcon)
        c2=dict(case,regs=dict(case.get('regs',{}),r15='%08X'%(top-0x300)))
        r2=sh4sim.run(dict(c2,exe='1ST_READ.BIN',base='%08X'%base,entry='%08X'%start,end='%08X'%(start+size),steps=STEPS[0] or max(100000,size*60,int(c2.get('steps',0)))),'.',deep=lambda t:t in RUNTIME,argc=_argc)
        if not r2['error'] and stack_moved(r['devices'],r2.get('devices',[]),0x300,r2.get('reads',[])):
            ERRS['reaches outside RAM through the stack']=ERRS.get('reaches outside RAM through the stack',0)+1
            return None,set()
    return r['steps'],set(r.get('covered',[]))
def unset_free(name,cases,enough=None):
    """The cases on which what the original does does not depend on r8-r14 it never set (directed.unset_dependent): shopDrawCatPanel,
    Virtua Tennis, indexes with the caller's r10 for an a4 outside its compare chain, the C with an uninitialised variable."""
    try:
        sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
        import sh4sim, directed
    except Exception: return cases
    start,size=G.SPANS[name]
    base=int(open('BASE').read().strip(),16)
    run=lambda c: sh4sim.run(dict(c,exe='1ST_READ.BIN',base='%08X'%base,entry='%08X'%start,end='%08X'%(start+size),steps=STEPS[0] or max(100000,size*60,int(c.get('steps',0)))),'.',deep=lambda t:t in RUNTIME,argc=_argc)
    out=[]
    for d in cases:
        if enough is not None and len(out)>=enough: break
        if directed.unset_dependent(d,run,argc=_argc,fargc=_fargc):
            ERRS['depends on registers it never set']=ERRS.get('depends on registers it never set',0)+1
            continue
        out.append(d)
    return out
def grow(name,runs,V,rng,HOT,budget=int(os.environ.get('GEN_BUDGET','1200'))):
    """Coverage-guided growth: take one of the cases that reach the most code, change one input (a word in memory, a register, the
    result of a call) to a value from V, and keep the new case when it runs an instruction no case has run yet. A chain of guards
    (a flag that must be 1, then the next one) is reached one step at a time this way, where random inputs never get through."""
    seen=set()
    t0=time.time()
    for d,n,c in runs:
        if c: seen|=c
    pool=[(d,c) for d,n,c in runs if n is not None and c]
    stale=0                                     # tries in a row that reached nothing new: past ~250 the function is done
    for _ in range(budget):
        if not pool or stale>=int(os.environ.get('GEN_STALE','250')): break
        if time.time()>(DEADLINE[0] or t0+draw_seconds(name)): break         # a function whose runs mostly hit the step cap: keep what was found (the coverage is reported), not nothing
        top=sorted(pool,key=lambda dc:-len(dc[1]))[:6]
        d,c=top[0] if rng.random()<0.7 else rng.choice(top)
        e=json.loads(json.dumps(d))
        n0,c0=original_runs(name,e)
        start,size=G.SPANS[name]
        ph=lambda x:x&0x1FFFFFFF      # the simulator reports reads at 0C..., functions.txt may say 8C...: the same bytes, compared as physical addresses
        late=[a&~3 for a in LAST_READS if 0x0C000000<=(a&0x1FFFFFFF)<0x0D000000 and not ph(start)-0x1000<=ph(a)<ph(start)+size+0x1000][-10:]
        v=rng.choice(HOT) if rng.random()<0.7 else rng.choice(V)
        if late and rng.random()<0.8:
            # the words the original read last are the ones its final guard looked at: set one of them
            a=late[-1] if rng.random()<0.6 else rng.choice(late); k='%08X'%a
            h=e['poke'].get(k,'00000000'*2)
            e['poke'][k]=struct.pack('<I',v).hex()+h[8:]
            prev='%08X'%((a-4)&0xffffffff)          # the neighbour's second word lies on this word: set it to the same value
            if prev in e['poke']: e['poke'][prev]=e['poke'][prev][:8]+struct.pack('<I',v).hex()+e['poke'][prev][16:]
        else:
            slots=[('regs',k) for k in e.get('regs',{}) if not k.startswith('fr') and k!='vbr']+[('call',i) for i in range(len(e.get('calls',[])))]
            if not slots: continue
            kind,k=rng.choice(slots)
            if kind=='regs': e['regs'][k]='%08X'%v
            else: e['calls'][k]['r0']='%08X'%v
        n,cov=original_runs(name,e)
        if n is None or cov is None: continue
        if cov-seen:
            seen|=cov; runs.append((e,n,cov)); pool.append((e,cov)); stale=0
        else:
            stale+=1
    return runs
def draw_seconds(name):
    """How long a function's whole drawing (every attempt, its candidates and its growth) may take: two thirds of the time the run gives
    the function (gen_equiv/__main__.py: max(60, size/8) seconds times GEN_TIME_FACTOR), the last third left to directed.rescue and the
    rest. GEN_DRAW_SECONDS sets it outright."""
    if os.environ.get('GEN_DRAW_SECONDS'): return float(os.environ['GEN_DRAW_SECONDS'])
    return max(60,G.SPANS.get(name,(0,0))[1]//8)*float(os.environ.get('GEN_TIME_FACTOR','1'))*2/3
def never_returns(name):
    """True when no instruction control flow reaches in the function leaves it: no rts or rte, no computed jump (jmp, braf, a
    tail call), no branch to outside its bytes. Calls (jsr, bsr) come back and do not count."""
    import struct as _s
    try:
        sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
        import classify,shdis
        exe=open('1ST_READ.BIN','rb').read(); base=int(open('BASE').read().strip(),16)
        a,sz=G.SPANS[name]
        for pc in classify.reachable(exe,base,a,sz):
            w=_s.unpack_from('<H',exe,pc-base)[0]
            op=(shdis.decode(w,pc)[0] or '').split(' ')[0]
            if op in ('rts','rte','jmp','braf','bsrf'): return False
            if (w&0xF000)==0xA000:                                   # bra: its target from the opcode (the listing prints none)
                d=w&0xFFF; d-=0x1000 if d&0x800 else 0; tg=pc+4+2*d
            elif (w&0xF900)==0x8900:                                 # bt, bf, bt/s, bf/s
                d=w&0xFF; d-=0x100 if d&0x80 else 0; tg=pc+4+2*d
            else: continue
            if not (a<=tg<a+sz): return False
        R=classify.reachable(exe,base,a,sz); last=a+sz-2
        if last in R:                          # control runs past the last byte into the next function (a cut-off shared tail): it leaves
            lw=_s.unpack_from('<H',exe,last-base)[0]; pw=_s.unpack_from('<H',exe,last-2-base)[0] if sz>=4 else 0
            ends=lambda w_:(w_&0xF000)==0xA000 or w_ in (0x000B,0x002B) or (w_&0xF0FF) in (0x402B,0x0023)      # bra, rts, rte, jmp, braf
            if not ends(lw) and not ends(pw): return False
        return True
    except Exception: return False
DEADLINE=[None]      # set when a function's drawing starts (tests); pick and grow stop at it
GBR_AREA=0x0C9C0000  # the global base register's area in a drawn case: 1 KB of RAM, the reach of @(disp,gbr)
VBR_AREA=0x0C9D0000  # the vector base register in a drawn case of a function that reads it: RAM, so a handler stored at an offset from it is a write the case keeps
STEPS=[None]         # the step cap of the original's runs while drawing: max(100000, size*60), or CHECK_STEPS on the retry
CHECK_STEPS=2000000  # what the check itself allows a run by default (tools/sim/sh4sim.py)
LONG_STEPS=20000000  # the retry's cap: a fixed loop past the check's default gets cases that carry their own limit
LAST={}              # the last pick's numbers: cases drawn, cases the original survived (the rest crashed it or never ended)
def progress(name,what):
    """A line in the run's log while a function is drawn, as it happens (its drawing printed nothing until it ended)."""
    print('    %s: %s'%(name,what),flush=True)
def pick(name,cases,want,V=None,rng=None,HOT=None):
    """Of many candidate cases, the ones the original finishes on, chosen greedily by the new instructions each reaches (the
    instruction coverage the equivalence check then rests on), padded with the rest up to want."""
    runs=[]; t0=time.time(); every=float(os.environ.get('GEN_PROGRESS_SECONDS','30')); shown=t0
    for d in cases:
        runs.append((d,)+original_runs(name,d))
        if time.time()-shown>=every:
            shown=time.time(); progress(name,'%d candidates run, %d finished, %.0f s'%(len(runs),sum(r_[1] is not None for r_ in runs),shown-t0))
        if STEPS[0] is None and len(ENDLESS.get(name,()))>=12 and all(r_[1] is None for r_ in runs): break      # twelve steady runs and none ended: enough
        if time.time()>(DEADLINE[0] or t0+draw_seconds(name)): break      # at the deadline, however few ended: a loop that random cases rarely end (a wait on a word a callee sets) would run every candidate to the step cap and time out with nothing
        give_up=int(os.environ.get('GEN_GIVE_UP','24'))
        if give_up and len(runs)>=give_up and all(r_[1] is None for r_ in runs):
            progress(name,'gave up: none of the first %d candidates finished'%give_up); break      # none of the first 24 finished: the rest would not either, and ran to the deadline (9 to 29 minutes a function at GEN_TIME_FACTOR 8)
    if V and rng and all(c is not None for d,n,c in runs): runs=grow(name,runs,V,rng,HOT or V)
    ok=[(d,c) for d,n,c in runs if n is not None]
    if STEPS[0]:                          # the long-cap retry: each case carries its own step limit, past the check's default (crowdSetup: 2,533,314)
        for d,n,c in runs:
            if n is not None: d['steps']=max(CHECK_STEPS,2*n)
    LAST['drawn']=len(runs); LAST['survived']=len(ok); LAST['pool']=[d for d,c in ok]      # how many cases the original survived, and which
    if any(c is None for d,c in ok): return [d for d,c in ok][:want]
    chosen=[];seen=set();left=list(ok)
    while left and len(chosen)<want:
        best=max(left,key=lambda dc:len(dc[1]-seen))
        if not best[1]-seen: break
        chosen.append(best[0]);seen|=best[1];left.remove(best)
    for d,c in left:
        if len(chosen)>=want: break
        chosen.append(d)
    return chosen
def has_back_goto(src):
    """Whether generated text jumps back to a label it has already passed: a loop of the flat form (a label per block), which the reader's
    has_loop does not count (Virtua Tennis _div64: a 66-pass division drawn with huge values, no case ended)."""
    seen=set()
    for l in src.split('\n'):
        m=re.match(r'^\s*(L_\w+):;',l)
        if m: seen.add(m.group(1))
        for g in re.findall(r'\bgoto (L_\w+);',l):
            if g in seen: return True
    return False
def hand_cases(name):
    """Cases supplied by hand for the function: cases-hand/<name>.json in the decomp's root, a list of cases or {dev, holdout}. They are the
    candidate pool, run on the original and picked by coverage like drawn ones (Virtua Tennis _div64, emotFaceMorph: drawing found
    none that end, a search over small values found hundreds; Crazy Taxi supplied such cases by hand). [] when there is no file."""
    try:
        d=json.load(open(os.path.join('cases-hand','%s.json'%name)))
    except (OSError,ValueError):
        return []
    if isinstance(d,dict): d=list(d.get('dev',[]))+list(d.get('holdout',[]))
    return [x for x in d if isinstance(x,dict)]
def compared_values(src):
    """The values cases are drawn from that the function's text names: each constant it compares with or adds, one past each side and
    its double; and each `case` label of a switch with one past each side (a label past the small values was never drawn: its arm,
    and every arm, ran in no case)."""
    out=set()
    for m in re.findall(r'(?:==|!=|&|>=|>|<=|<|\+|-)\s*\(?(0x[0-9A-Fa-f]+|\d+)',src):
        try:
            v=int(m,0); out|={v&0xffffffff,(v+1)&0xffffffff,(v-1)&0xffffffff,(v<<1)&0xffffffff}
        except Exception: pass
    for m in re.findall(r'\bcase\s+\(?(-?(?:0x[0-9A-Fa-f]+|\d+))\s*\)?\s*:',src):
        try:
            v=int(m,0); out|={v&0xffffffff,(v+1)&0xffffffff,(v-1)&0xffffffff}
        except Exception: pass
    return out
def float_answers(src):
    """The bit patterns a mocked call's fr0 is drawn from: six ordinary values, then each float the function's text writes and the
    float directly on either side of it (a threshold is only crossed by an answer past it). Neighbours are taken on the bits, with no
    arithmetic; around zero they are the smallest normal numbers (a denormal reads as zero, FPSCR.DN = 1)."""
    bits=lambda f:struct.unpack('<I',struct.pack('<f',f))[0]
    out=[bits(f) for f in (0.5,1.0,2.5,-3.0,100.0,0.1)]
    for m in re.findall(r'(?<![\w.])(-?(?:\d+\.\d*(?:e[+-]?\d+)?|\.\d+(?:e[+-]?\d+)?|\d+e[+-]?\d+))f?(?![\w.])',src):
        try: v=bits(float(m))
        except (ValueError,OverflowError): continue
        mag=v&0x7FFFFFFF; sign=v&0x80000000
        if not mag: near=(v,0x00800000,0x80800000)
        else: near=(v,sign|(mag-1),sign|(mag+1))
        out+=[x for x in near if x not in out and x&0x7F800000!=0x7F800000]
    return out
def equal_values(src):
    """The constants the text tests for equality (`==`, `!=`, `case`), casts before them allowed, each with one past each side."""
    num=r'-?(?:0x[0-9A-Fa-f]+|\d+)(?![\w.])'
    cast=r'(?:\(\s*(?:unsigned\s+|signed\s+)?\w+\s*\**\s*\)\s*)*\(?\s*'
    out=set()
    for pat in (r'(?:==|!=)\s*'+cast+'('+num+')', r'(?<![\w.])('+num+r')\s*\)?\s*(?:==|!=)', r'\bcase\s+'+cast+'('+num+r')\s*\)?\s*:'):
        for m in re.findall(pat,src):
            try:
                v=int(m,0); out|={v&0xffffffff,(v+1)&0xffffffff,(v-1)&0xffffffff}
            except ValueError: pass
    return out
def loop_values(consts,src):
    """The constants a function with a loop draws from: the small ones and those just below zero, so that the loop ends, and the
    ones tested for equality, which bound no loop in the common forms and whose branches no other value takes."""
    return {x for x in consts if x<=0x100 or x>=0xFFFFFF00}|equal_values(src)
def selector_values(name):
    """The values the jump tables of the original name are taken with, and one past each side: the count of the bounds check before
    each table (shdis.switch_at) and what is added to the value before it (`switch (mode - 100)`). Read from the original: the
    generated switch is on the scaled position in the table, not on the value."""
    import shdis
    st,sz=G.SPANS.get(name,(0,0)); out=set()
    if not sz: return out
    text=lambda a: shdis.decode(struct.unpack_from('<H',G.BIN,a-G.BASE)[0],a)[0]
    for pc in sorted(shdis.reachable(G.BIN,G.BASE,st,st+sz)):
        if not text(pc).startswith(('braf ','jmp @')): continue
        sw=shdis.switch_at(G.BIN,G.BASE,pc,st,st+sz)
        if not sw or not sw['count'] or not 0<sw['count']<=256: continue
        reg=None; added=0
        for a in range(sw['mova']-2,st-2,-2):
            t=text(a)
            if reg is None:
                m=re.match(r'cmp/(?:hs|hi) r\d+,(r\d+)$',t)
                if m: reg=m.group(1)
                continue
            m=re.match(r'add #(-?\d+),%s$'%reg,t)
            if m: added+=int(m.group(1)); continue
            m=re.match(r'mov (r\d+),%s$'%reg,t)
            if m: reg=m.group(1); continue
            if re.search(r',%s$'%reg,t) or t.startswith(('jsr','bsr','rts','bra','jmp')): break      # the value comes from there
        out|={(k-added)&0xffffffff for k in range(-1,sw['count']+1)}
    return out
def list_pokes(tables,pointers,ends,values,rng):
    """{address: hex} for a walk over a table of lists: every one of 16 slots of each table points to one of the lists, and each list
    holds one to four values and then a stop value from there on (ends), so that the walk ends. values: what a list holds before."""
    out={}
    for t in tables:
        out['%08X'%t]=struct.pack('<16I',*[rng.choice(pointers) for _ in range(16)]).hex()
    for p in pointers:
        end=rng.choice(ends); k=rng.randint(1,4)
        body=[rng.choice([v for v in values if v!=end] or values) for _ in range(k)]
        out['%08X'%(p&~3)]=struct.pack('<64I',*(body+[end]*(64-k))).hex()
    return out
def address_params(mem_addrs,text):
    """The parameter numbers (4 for a4) that are addresses: drawn as RAM pointers with memory filled behind them. text is the function's C
    with the names mem_addrs uses: build keeps it as c.draw_src, before the flat form's locals are renamed into shared slots (R9 is v0_3
    in the C that is compiled, so nothing named in an address was found there)."""
    out=set()
    for kind,e in mem_addrs:
        if kind=='e':
            for m in re.findall(r'\ba(\d)\b',e):
                # a parameter that is only ever scaled in the address (a4 << 3, a4 * 12) is an index into a table, not the address: drawn
                # as a pointer (0x0C800000), the table entry lay far past any filled memory and a list walked from it never ended
                if all(re.match(r'\s*(?:<<|\*)',e[o.end():]) or re.search(r'\*\s*\(*$',e[:o.start()]) for o in re.finditer(r'\ba%s\b'%m,e)): continue
                out.add(int(m))
    # through any number of assignments: a variable named in an address is an address, and so is every variable or parameter its
    # assignments take in unscaled (`R9 = (R9 + R5)`, `R5 = a5`: a5 is the base; `t1 = (t0 << 5) + a5`: t0 is an index). Drawn as a plain
    # number, the base sent the loads outside RAM, where every access is compared in order, and the C was failed on the compiler's order
    # of two loads of a pair. A loop's pointer started from a parameter (t0 = a4, vmsfs_memcpyl) is the one-step case
    scaled=lambda s,o: (re.match(r'\s*(?:<<|>>|\*|&|/|%)',s[o.end():])      # a shift, a product, a mask: an index or a number; a shift amount
                        or re.search(r'(?:<<|>>|[*&/%])\s*(?:\(\s*(?:unsigned\s+|signed\s+)?(?:int|short|char)\s*\)|[(\s-])*$',s[:o.start()]))      # behind a cast or a minus too: `t19 << (int)(-t18)`
    # a word of the stack frame written and read back is one more variable (stk_4): a pointer spilled there and loaded into each address
    # (a strip walked two bytes at a time) was drawn as a number, its strip lengths read 0 and the original never finished
    text=re.sub(r'\*\((?:unsigned )?int \*\)\(\(\(int\)stk \+ (\d+)\)\)',r'stk_\1',text)
    seen=set(); todo=[o.group(1) for k,e in mem_addrs if k=='e' for o in re.finditer(r'\b([tu]\d+|R\d+|v\d+_\d+|stk_\d+)\b',e) if not scaled(e,o)]
    direct=set(out); found=set()
    while todo:
        v=todo.pop()
        if v in seen: continue
        seen.add(v)
        for m in re.finditer(r'(?<![\w.>])%s = ([^;]*);'%re.escape(v),text):
            rhs=m.group(1)
            if re.search(r'[<>!=]=|[^<>]<[^<]|[^<>-]>[^>]|\?',rhs): continue      # a comparison or a choice: a flag, not an address
            for o in re.finditer(r'\b(a\d|[tu]\d+|R\d+|v\d+_\d+|stk_\d+)\b',rhs):
                if scaled(rhs,o): continue
                if o.group(1)[0]=='a': found.add(int(o.group(1)[1:]))
                else: todo.append(o.group(1))
    # a register of the flat form holds one value after another (R6 is a6, a masked count, then a pointer added into an address): a
    # parameter found only through variables is an address when it, and the register it is copied into, are never masked, shifted,
    # multiplied or compared. Drawn as a pointer, a count masked from it was 0 and its loop wrapped
    for p in found-direct:
        carriers={'a%d'%p}|set(re.findall(r'(?<![\w.>])(\w+) = \(*a%d\)*;'%p,text))
        number=False
        for v in carriers:
            for o in re.finditer(r'\b%s\b'%re.escape(v),text):
                after=text[o.end():o.end()+4]
                if scaled(text,o) or re.match(r'\s*(?:[<>!=]=|<(?!<)|>(?!>))',after) or re.search(r'(?:[<>!=]=|[^<]<|[^>-]>)\s*\(*$',text[max(0,o.start()-6):o.start()]):
                    number=True; break
            if number: break
        if not number: out.add(p)
    return out
def tests(name,c,src):
    if STEPS[0] is None: ENDLESS[name]=[]
    if STEPS[0] is None: DEADLINE[0]=time.time()+draw_seconds(name)      # the long-cap retry (this function calling itself) keeps it: it reset it, entryCharaSelExec drew 1,214 s against an alarm of 1,029
    NOSTACK[0]=not any(n>=8 for n in c.iuse)
    HW[0]=_names_hardware(src)
    hc=hand_cases(name)
    if hc and STEPS[0] is None:                                  # supplied by hand: the candidates, filtered and picked as drawn ones are
        ch=pick(name,hc,36)
        if len(ch)>=6:
            LAST['holdout_independent']=False
            return {'dev':ch[0::2][:18],'holdout':ch[1::2][:18]}
    ip=sorted(c.iuse); fp=sorted(c.fuse)
    uses_gbr='_builtin_get_gbr' in src
    uses_vbr='_builtin_get_vbr' in src
    loopy=c.has_loop or has_back_goto(src)
    addr_params=address_params(c.mem_addrs,getattr(c,'draw_src',None) or src)
    basemap={}
    for n in ip:
        if n in addr_params: basemap['a%d'%n]=0x0C800000+(n-4)*0x10000
    consts=compared_values(src)
    base=[0,1,2,3,4,5,8,16,0x100,0xFFFFFFFF,0x7FFFFFFF,0x80000000,0xFFFFFFFE,0x40000000]
    floats=(0.0,1.0,2.5,-3.0,100.0,1e9)
    answers=float_answers(src)
    if loopy:
        # a loop runs as often as its bound says: keep the values small so that the original ends
        base=[0,1,2,3,4,5,8,16,0x40,0xFFFFFFFF,0xFFFFFFFE]
        consts=loop_values(consts,src)
        floats=(0.0,1.0,2.5,-3.0,0.1)
    selectors=selector_values(name)
    consts|=selectors
    for f in floats: base.append(struct.unpack('<I',struct.pack('<f',f))[0])
    V=sorted(set(base)|consts)
    equal=(equal_values(src)|selectors) if loopy else set()
    small=[v for v in V if v<=0x100 or v>=0xFFFFFF00 or v in equal]
    ncalls=len(re.findall(r'\b(?:t\d+ = |return )?[A-Za-z_]\w*\([^()]*\);',src))+4
    if loopy: ncalls=max(ncalls,48)
    retry=STEPS[0] is not None            # the retry at the long cap: a few candidates, one attempt (each run can take seconds)
    for attempt in ((0,) if retry else (0,1,2)):               # more candidates and mostly pointers when few survive: the original must finish on them
        if attempt and time.time()>DEADLINE[0]: break      # past the deadline: what is left goes to directed.rescue (a wait loop), not to more random candidates
        progress(name,'drawing at the long step cap' if retry else 'drawing, attempt %d of 3'%(attempt+1))
        mult=(1,3,8)[attempt]; ncand=(1,1.6,2.6)[attempt]
        pw=(8,4,1)[attempt]                  # words a callee writes through a pointer to the frame: fewer when it would overwrite the saved registers
        cases=[]
        rng=random.Random((zlib.crc32(name.encode())&0xffff)+attempt)
        chained=any(k=='e' and re.search(r'\b[tu]\d+\b|\bstk\b|\b[RF]\d+\b',e) for k,e in c.mem_addrs)
        for i in range(6 if retry else int((160 if (loopy or chained) else 120)*ncand)):
            bm=dict(basemap)
            for n in ip:
                if n not in addr_params: bm['a%d'%n]=rng.choice(V)
            addrs=addr_vals(c,bm)
            poke={}
            forced=V[i] if i<12 and i<len(V) else None
            POINTERS=[0x0C900000,0x0C910000,0x0C920040,0x0C930100]
            pool=(small if loopy else V)+(POINTERS*max(1,len(V)//4)*mult if chained else [])      # about half of the loaded words are pointers
            if loopy or chained:
                # addresses that follow loop variables or loaded values cannot be worked out: fill the memory the pointers point at
                for n in sorted(addr_params):
                    b=bm['a%d'%n]&~3
                    words=[forced if forced is not None and rng.random()<0.85 else rng.choice(pool) for _ in range(64)]
                    poke['%08X'%((b-0x20)&0xffffffff)]=struct.pack('<16I',*[rng.choice(pool) for _ in range(16)]).hex()
                    poke['%08X'%b]=struct.pack('<64I',*words).hex()
            if chained:
                tables=[]
                for pb in POINTERS: poke['%08X'%(pb&~3)]=struct.pack('<64I',*[rng.choice(pool) for _ in range(64)]).hex()   # memory behind those pointers
                own_=G.SPANS.get(name,(0,0)); oend_=G.ENDS.get(name,own_[0]+own_[1])
                for k_,e_ in c.mem_addrs:       # a table indexed by a loaded value: its entries (pointers) lie in a window after the constant base
                    if k_!='e': continue
                    for hx in re.findall(r'0x([0-9A-Fa-f]{7,8})\b',e_):
                        tb=int(hx,16)&~3
                        if 0x0C000000<=tb<0x0D000000 and not own_[0]-0x1000<=tb<oend_+0x1000 and '%08X'%tb not in poke:
                            poke['%08X'%tb]=struct.pack('<16I',*[rng.choice(pool) for _ in range(16)]).hex()
                            tables.append(tb)
                if i%4==3 and tables:      # every fourth candidate: a table of lists that end (its own generator, the other draws as they were)
                    lr=random.Random(i*65599+(zlib.crc32(name.encode())&0xffff))
                    poke.update(list_pokes(tables,POINTERS,sorted({0,0xFFFFFFFF}|equal_values(src)),small,lr))
            own=G.SPANS.get(name,(0,0)); own_end=G.ENDS.get(name,own[0]+own[1])      # the code and its pool up to the next function
            cpool=const_pool(name)
            for a in addrs:
                if a is None or own[0]<=a<own_end or own[0]<=a+7<own_end: continue      # the function's own bytes (its pool, its tables) are not state to poke
                w=forced if forced is not None else rng.choice(pool)
                for k_,wd_ in enumerate((w,rng.choice(pool))):
                    a4_=((a&~3)+4*k_)&0xffffffff
                    if a4_ in cpool: continue                  # a pool word the function loads as a constant (the C has it baked in): not state, wherever the pool lies
                    poke['%08X'%a4_]=struct.pack('<I',wd_).hex()
            regs={}
            for n in ip:
                if n<8: regs['r%d'%n]='%08X'%(bm['a%d'%n]&0xffffffff)
                else: poke['%08X'%(stack_top()+4*(n-8))]=struct.pack('<I',bm['a%d'%n]&0xffffffff).hex()
            for n in fp: regs['fr%d'%n]=rng.choice(floats)
            if getattr(c,'xf_entry',False):
                for i in range(16): regs['xf%d'%i]=rng.choice(floats)
            for k_ in [k_ for k_ in poke if _CODE[0]<=(0x0C000000|(int(k_,16)&0x1FFFFFFF))<_CODE[1]]: del poke[k_]       # the code is read-only on the console: a case may not change a literal pool
            poke=unpoke_code.code_pointers(poke,G.BIN,G.BASE,list(G.SPANS.values()))      # a jump table's entries keep the image's values: drawn ones sent the original to garbage
            d={'about':'case %d'%i,'poke':poke}
            if uses_gbr:            # GBR on RAM, filled like other memory: left 0, @(0,gbr) wrote device memory and the case was thrown out (nlSetPaletteData)
                d['gbr']='%08X'%GBR_AREA
                poke['%08X'%GBR_AREA]=struct.pack('<256I',*[rng.choice(pool) for _ in range(256)]).hex()
            if uses_vbr: regs['vbr']='%08X'%VBR_AREA      # VBR on RAM: left 0, a store at an offset from it lands in the boot ROM range and the case is dropped
            if regs: d['regs']=regs
            if c.ncalls or c.tail:
                d['calls']=[dict({'r0':'%08X'%rng.choice(pool),'fr0':'%08X'%rng.choice(answers)},      # fr0 too: a callee that returns a float answers there
                                 **({'poke_arg':{r:struct.pack('<%dI'%pw,*[rng.choice(pool) for _ in range(pw)]).hex() for r in sorted(c.frame_regs)}} if c.frame_regs else {})) for _ in range(ncalls)]
                if getattr(c,'frame_stack_call',False):          # a call that returns a structure: the callee fills the buffer its stack argument names
                    for e_ in d['calls']: e_['poke_stack']=struct.pack('<4I',*[rng.choice(pool) for _ in range(4)]).hex()
            cases.append(d)
        cases=unset_free(name,pick(name,cases,36,V,rng,sorted(consts|{0,1,2,0xFFFFFFFF})))
        if len(cases)>=(1 if retry and not ip and not fp else 12 if (loopy or chained) else 6):      # no register input: every case runs the same code
            # the development cases are the ones the coverage pick chose; the holdout cases are other survivors it did not choose
            rest=[d for d in LAST.get('pool',[]) if d not in cases]
            rng.shuffle(rest)
            rest=unset_free(name,rest,18)      # only as many as the holdout takes: the pool of a big function is hundreds (entryCharaSelExec ran past its alarm)
            indep=len(rest)>=6
            hold=rest[:18] if indep else cases[1::2][:18]
            dev=cases[:18] if indep else cases[0::2][:18]
            LAST['holdout_independent']=indep
            return {'dev':dev,'holdout':hold}
    # no path leaves the function (no return, no computed jump, no branch out): it never returns by design, an error trap such as
    # bra . (Virtua Tennis SJMEM_Error). Its cases are marked endless: the check passes them when both sides run to the step cap
    if never_returns(name):
        vals=[0,1,2,4,8,0x0C900000,0x0C910000,0xFFFFFFFF,0x10,0x40,0x0C920040,3]
        mk=lambda i:dict({'about':'endless case %d'%i,'poke':{},'endless':True,'steps':20000},
                         **({'regs':{'r%d'%n:'%08X'%vals[(i+k)%len(vals)] for k,n in enumerate(n_ for n_ in ip if n_<8)}} if [n_ for n_ in ip if n_<8] else {}))
        LAST['holdout_independent']=False
        return {'dev':[mk(i) for i in range(6)],'holdout':[mk(i) for i in range(6,12)]}
    # every case ran to the step limit and stopped changing (an event loop, a state machine, a game loop: Virtua Tennis main,
    # vmsfs_c_dispatch; Crazy Taxi proved the same by hand): cases marked endless, which the check passes when both sides run to the
    # step limit, comparing the calls and writes made so far. Before the long retry, whose runs take minutes each
    if STEPS[0] is None and len(ENDLESS.get(name,()))>=12 and not LAST.get('survived'):
        import copy
        es=[dict(copy.deepcopy(e),endless=True,steps=20000,about='endless (steady) '+str(e.get('about','')).replace('case ','')) for e in ENDLESS[name][:12]]
        LAST['holdout_independent']=False
        return {'dev':es[0::2],'holdout':es[1::2]}
    # no case ends under the fast cap: drawn once more with the check's own limit, for a loop that runs a fixed, long count (Zombie
    # Revenge adxf_wait_1ms, 100,003 instructions against a cap of 100,000)
    if STEPS[0] is None:
        progress(name,'no case finished: retry at the long step cap (%d steps)'%LONG_STEPS)
        STEPS[0]=LONG_STEPS
        try: return tests(name,c,src)
        except G.Skip: pass
        finally: STEPS[0]=None
    # no case ends: a wait loop on a word nothing changes. Search for cases that end (directed.py): a changed poke, or a word that
    # changes between two reads
    progress(name,'no case finished: directed.rescue')
    try:
        import directed
        st,sz=G.SPANS[name]
        found=directed.rescue(name,st,sz,int(open('BASE').read().strip(),16),lambda t:t in RUNTIME)
    except Exception: found=[]
    if found:
        LAST['holdout_independent']=False
        return rescue_split(found)
    raise Skip('the original does not finish on the cases')
def rescue_split(found):
    """The rescued cases as {dev, holdout}: each distinct case once, alternately development and held out. One case is a development
    case and nothing is held out: a copy of it in the holdout would be a held-out set that checks nothing new."""
    seen=[]
    for d in found:
        if d not in seen: seen.append(d)
    return {'dev':seen[0::2],'holdout':seen[1::2]}
ASMW={      # instructions with no intrinsic, as SHC inline assembly functions (#pragma inline_asm): name -> (return type, parameters, assembly lines)
 'iaFscaS':('float','int a',["LDS R4,FPUL",".DATA.W H'F0FD"]),                       # fsca fpul,dr0: the sine, in fr0
 'iaFscaC':('float','int a',["LDS R4,FPUL",".DATA.W H'F0FD","FMOV FR1,FR0"]),         # and the cosine, from fr1
 'iaFsrra':('float','float x',["FMOV FR4,FR0",".DATA.W H'F07D"]),                      # fsrra fr0
 'iaOcbi':('void','void *p',[".DATA.W H'0493"]),                                       # ocbi @r4
 'iaOcbp':('void','void *p',[".DATA.W H'04A3"]),                                       # ocbp @r4
 'iaOcbwb':('void','void *p',[".DATA.W H'04B3"]),                                      # ocbwb @r4
 'iaMovca':('void','int v, void *p',["MOV R4,R0",".DATA.W H'05C3"]),                   # movca.l r0,@r5
}
INTRIN={    # the compiler's own intrinsics (private.h: fsca, fsrra), as plain C: no assembly text
 'iaFscaS':'static float iaFscaS(int a)\n{\n    float s;\n    float c;\n\n    _builtin_fsca(a, &s, &c);\n    return s;\n}',
 'iaFscaC':'static float iaFscaC(int a)\n{\n    float s;\n    float c;\n\n    _builtin_fsca(a, &s, &c);\n    return c;\n}',
 'iaFsrra':'static float iaFsrra(float x)\n{\n    return _builtin_fsrra(x);\n}',
}
def asm_text(n):
    if n in INTRIN: return INTRIN[n]
    ret,params,lines=ASMW[n]
    return '#pragma inline_asm(%s)\nstatic %s %s(%s)\n{\n%s\n}'%(n,ret,n,params,'\n'.join('    '+l for l in lines))
def protos_text(protos):
    out=[]
    for n,sig in sorted(protos.items()):
        if n in ASMW: out.append(asm_text(n)); continue
        ret='int'
        if sig and sig[-1]=='->float': ret='float'; sig=sig[:-1]
        elif sig and sig[-1].startswith('->Stk'): ret=sig[-1][2:]; sig=sig[:-1]      # a structure returned by value
        if n=='_builtin_set_imask': out.append('extern void _builtin_set_imask(int);'); continue
        if n in ('_builtin_trapa','_builtin_get_vbr','_builtin_set_vbr','_builtin_get_gbr','_builtin_set_gbr','_builtin_get_cr','_builtin_set_cr',
                 '_builtin_get_fpscr','_builtin_set_fpscr'): continue          # SHC knows these; a declaration of its own does not compile
        if n=='_builtin_prefetch': out.append('extern void _builtin_prefetch(void *);'); continue
        if n=='_builtin_ld_ext': out.append('extern void _builtin_ld_ext(float (*)[4]);'); continue
        if n=='_builtin_st_ext': out.append('extern void _builtin_st_ext(float (*)[4]);'); continue
        if n=='_builtin_ftrv': out.append('extern void _builtin_ftrv(float *, float *);'); continue      # the compiler's own, its prototype is fixed
        out.append('%s%s %s(%s);'%('extern ' if n.startswith('_builtin_') or sig==('()',) else '',ret,n,'' if sig==('()',) else ', '.join(sig) if sig else 'void'))
    return '\n'.join(out)

def head_protos(items):
    """The prototypes for a file that defines the items: the callees it declares, except the ones it defines itself (a definition
    that differs from the type the caller assumed would be a second, conflicting declaration), then the definitions' own."""
    protos={}
    for it in items:
        for k,v in it[3].items(): protos[k]=v
    mine=[it[1].split('\n')[0].strip() for it in items]
    names={it[0] for it in items}
    out=protos_text({k:v for k,v in protos.items() if k not in names})
    # a structure passed by value is typed StkN (N words): the typedef goes first, for the prototypes and the definitions below it
    words=sorted({int(w) for w in re.findall(r'\bStk(\d+)\b',out+' '.join(it[1] for it in items))})
    tds=''.join('typedef struct { int w[%d]; } Stk%d;\n'%(w,w) for w in words)
    from rewrites import struct_decls
    tds+=''.join(d+'\n' for d in struct_decls(' '.join(it[1] for it in items)))      # the one-field structures of struct_access
    for b in sorted(set(re.findall(r'\bfbits_([0-9A-F]+)\b',' '.join(it[1] for it in items)))):      # a NaN or infinity float constant (ffmt): its bits as a constant
        tds+='static const unsigned int fbits_%s = 0x%s;\n'%(b,b)
    return tds+(out+'\n' if out else '')+'\n'.join(l+';' for l in mine if l.endswith(')'))

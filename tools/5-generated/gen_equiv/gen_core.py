import os as _tp_os, sys as _tp_sys  # noqa: E401  every tools folder on the import path (tools/toolpath.py)
_tp_sys.path.insert(0, _tp_os.path.normpath(_tp_os.path.join(_tp_os.path.dirname(_tp_os.path.abspath(__file__)), '../..')))
import toolpath  # noqa: E402,F401
import layout  # noqa: E402
import glob,json,os,re,struct,subprocess,copy
import gen_cfg
import sh4sim
import shdis
import shcruntime
BIN=open('1ST_READ.BIN','rb').read(); BASE=int(open('BASE').read().strip(),16)
PRINTF_LIKE=('nlPrintf','printf','sprintf','nlSprintf')
def printf_like(fname):
    # a callee that takes a format and a variable list. The game's own copy of a C library function may be named game_<name>
    # (a native port's setup names it so, apart from the host's): game_sprintf is sprintf
    return fname in PRINTF_LIKE or (fname.startswith('game_') and fname[5:] in PRINTF_LIKE)


def is_device_addr(a):
    """A constant address outside main RAM (in any mirror): a device register, the BIOS or the on-chip ones. Reads and writes there are
    effects and have an order; the C writes them as volatile accesses (a plain load is scheduled by the compiler)."""
    return isinstance(a,int) and not (0x0C000000<=(a&0x1FFFFFFF)<0x0D000000)
def in_ram(a):
    """An address in main RAM, in any of its mirrors (0x0C, 0x8C, 0xAC...)."""
    return isinstance(a,int) and 0x0C000000<=(a&0x1FFFFFFF)<0x0D000000
def canon(a):
    """The address as functions.txt writes it: the same function seen through another mirror maps to the listed one."""
    if a in FUNCS or not isinstance(a,int): return a
    b=(a&0x1FFFFFFF)|(BASE&0xE0000000)
    return b if b in FUNCS else a
def rd32(a): return struct.unpack_from('<I',BIN,a-BASE)[0]
_INSIDE=[]
def inside_of(a):
    """The name of the listed function whose bytes hold address a past its first instruction, else None."""
    import bisect
    if not _INSIDE:
        _INSIDE.append(sorted((v[0],v[1],n) for n,v in SPANS.items() if isinstance(v,tuple) and len(v)==2 and isinstance(v[0],int) and isinstance(v[1],int)))
        _INSIDE.append([e[0] for e in _INSIDE[0]])
    b=(a&0x1FFFFFFF)|(BASE&0xE0000000)
    i=bisect.bisect_right(_INSIDE[1],b)-1
    if i>=0:
        s,z,n=_INSIDE[0][i]
        if s<b<s+z: return n
    return None
def frame_piece(a):
    """True when the code at a stores into or closes a stack frame before it opens one: the rest of another function, entered by a
    branch, never a function of its own. The same test as tools/1-2-baseline/checksizes.py frame_piece (which merges such entries)."""
    w=lambda x:struct.unpack_from('<H',BIN,x-BASE)[0] if 0<=x-BASE<len(BIN)-1 else 0x0009
    pc=a
    for _ in range(16):
        op=w(pc)
        if (op&0xFF0F)==0x2F06 or op in (0x4F22,0x4F12,0x4F02) or (op&0xFF0F)==0xFF0B or ((op&0xFF00)==0x7F00 and op&0x80): return False
        if (op&0xFF00)==0x1F00 or (op&0xF0FF)==0x60F6 or op in (0x4F26,0x4F16,0x4F06) or (op&0xF0FF)==0xF0F9 or ((op&0xFF00)==0x7F00 and 0<op&0xFF<0x80): return True
        if op in (0x000B,0x002B) or (op&0xF0FF) in (0x400B,0x402B,0x0003,0x0023) or (op&0xF000)==0xB000: return False
        if (op&0xF000)==0xA000:
            d=op&0xFFF; s=w(pc+2)
            if (s&0xFF00)==0x1F00 or (s&0xF0FF)==0x60F6 or s==0x4F26 or ((s&0xFF00)==0x7F00 and 0<s&0xFF<0x80): return True
            pc=pc+4+2*(d-0x1000 if d&0x800 else d); continue
        pc+=2
    return False
M=0xffffffff
class Skip(Exception): pass
class Restart(Exception): pass     # something learned mid-reading (a callee returns a float) that earlier call sites need: read again
_FLOATRET=set()
class Conflict(Exception):         # two call sites give one callee different argument types: it is called through a cast at every site
    def __init__(self,fname): Exception.__init__(self,fname); self.fname=fname
_CONFLICTS=set()
_SHARE=[os.environ.get('GEN_SHARE','1')!='0',0,0,0]     # [a node several paths reach before their join is written once (share_join), failed tries in this reading, nodes written once in it, statements written in it (kept or thrown away)]
def share_spent(written,limit):
    """No more tries at writing a node once in this reading: it has already written, kept or thrown away, as many statements as the
    function may hold (its emit limit, or GEN_SHARE_WORK). Without sharing a function whose paths multiply reaches that limit and
    is written flat; with it the nodes written once keep the text under the limit while the paths still multiply, each try
    snapshots the whole reading, and the reading does not end: Power Stone 2 FUN_0c0bc420 stopped after 154 s without sharing
    (13,009 statements, then flat) and ran over 11 minutes with it (tests/test_gen_sharebudget.py). Past the limit the branches
    are written the old way, and the reading ends as it did."""
    w=os.environ.get('GEN_SHARE_WORK')
    return written>(int(w) if w else limit)
_IJOIN=[False]       # the nearest common node as the join when no node is on every path: tried when the plain post-dominator join takes too many steps
DIRTY=('x',)          # a register the two arms of an if left different and unreadable
FUNCS={}; SPANS={}
_CUSTOM={}
def _custom_convention(name):
    """True for a function that takes registers C does not pass (tools/5-generated/classify.py no_c_form), that is not in functions.txt,
    or that is named like one of the compiler's runtime routines (shcruntime): SHC refuses a definition under such a name (error 2020)."""
    if name not in _CUSTOM:
        sp=SPANS.get(name)
        if not sp or shcruntime.is_runtime(name): _CUSTOM[name]=True
        else:
            import classify
            _CUSTOM[name]=bool(classify.no_c_form(BIN,BASE,sp[0],sp[1]))
    return _CUSTOM[name]
for _l in open('functions.txt'):
    _p=_l.split()
    if len(_p)>=4 and _p[0]=='F': FUNCS[int(_p[1],16)]=_p[3]; SPANS[_p[3]]=(int(_p[1],16),int(_p[2]))
BODY={}         # name: (start, end) of the code a function has before its entry (functions.txt `B` lines; sh4sim.body_before)
for _l in open('functions.txt'):
    _p=_l.split()
    if len(_p)>=4 and _p[0]=='B': BODY[_p[3]]=(int(_p[1],16),int(_p[1],16)+int(_p[2]))
HELPERS=shcruntime.OPERAND_HELPERS      # the runtime helpers read as an operator or a copy, from their operands in r0-r2
HELPER_OF={}     # a compiler runtime helper listed under FUN_<address> with its real name only in symbols.txt: read as the helper, or its operands in r0-r2 are lost
if os.path.exists('symbols.txt'):
    for _l in open('symbols.txt'):
        _p=_l.split('#',1)[0].split()
        if len(_p)>=2 and _p[1] in HELPERS and not FUNCS.get(canon(int(_p[0],16)),'_').startswith('_'):
            HELPER_OF[FUNCS[canon(int(_p[0],16))]]=_p[1]
_STARTS=sorted(FUNCS)
ENDS={}          # where the code and literal pool of a function end: the next function's start (the pool after its last rts is in the gap, outside its listed size)
for _i,_a in enumerate(_STARTS):
    ENDS[FUNCS[_a]]=max(_STARTS[_i+1] if _i+1<len(_STARTS) else _a+SPANS[FUNCS[_a]][1],_a+SPANS[FUNCS[_a]][1])

def fbits(f): return struct.unpack('<I',struct.pack('<f',f))[0]
def top_additive(s):
    """True when the expression text s is a sum or a difference at its top level (`(a + b)`, `a - b`), outer brackets aside: one made
    by an fadd or fsub. An address inside it (`*(float *)(p + 0xC)`) is not at the top level."""
    s=s.strip()
    while s.startswith('('):
        d=0
        for i,ch in enumerate(s):
            d+=(ch=='(')-(ch==')')
            if d==0: break
        if i!=len(s)-1: break
        s=s[1:-1].strip()
    d=0
    for i,ch in enumerate(s):
        d+=(ch in '([')-(ch in ')]')
        if d==0 and ch in '+-' and i>0 and s[i-1]==' ' and s[i+1:i+2]==' ': return True
    return False
def ffmt(bits):
    f=struct.unpack('<f',struct.pack('<I',bits))[0]
    if f!=f or abs(f)==float('inf'): return '(*(float*)&fbits_%X)'%bits      # the bits are a constant the file declares (head_protos): the address of a compound literal does not compile
    s='%.9g'%f
    if '.' not in s and 'e' not in s and 'n' not in s: s+='.0'
    return s+'f'
class Ctx:
    def __init__(s,name):
        s.name=name; s.R={}; s.FR={}; s.stmts=[]; s.ntemp=0; s.iuse=set(); s.fuse=set(); s.addrs=[]; s.fpul=None
        s.mem_addrs=[]; s.dirty=set(); s.dwhy={}
    def gi(s,r):
        if s.R.get(r)==DIRTY: raise Skip('dirty '+r+' ['+s.dwhy.get(r,'')+']')
        if r=='r15':                         # the stack pointer as a value: the address of the current frame position
            if not s.frame: raise Skip('addr of local')
            return ('e','((int)stk + @@F:%d@@)'%(-s.D))
        if r not in s.R:
            n=int(r[1:])
            if r in getattr(s,'kept',{}): s.R[r]=s.kept.pop(r)      # set before a call whose code never names it (kept_by): still that value, for the function's own reads
            elif 4<=n<=7 and getattr(s,'pcalls',0) and getattr(s,'uninit',None):
                s.uninit(r)                  # a call on this path (pcalls: the calls of the arm being read, not all generated so far) already clobbered it: what is read is the callee's leftover, not the incoming argument (an uninitialised local, as in the original C)
            elif 4<=n<=7: s.R[r]=('s','a%d'%n); s.iuse.add(n)
            elif 8<=n<=14 and getattr(s,'uninit',None) and getattr(s,'wrote_somewhere',set()) & {r}:
                s.uninit(r)                  # a callee-saved register this path never wrote, written on another: an uninitialised local in the original C
            else: raise Skip('read '+r)
        return s.R[r]
    def gf(s,r):
        if s.FR.get(r)==DIRTY: raise Skip('dirty '+r+' ['+s.dwhy.get(r,'')+']')
        if r not in s.FR and r=='fr0' and getattr(s,'lastcall',None):
            # fr0 right after a call is the callee's float result: that call returns a float (its line and prototype say so)
            lst,idx,t,fname=s.lastcall; s.lastcall=None
            if not lst[idx].startswith('int %s = '%t): raise Skip('read fr0')
            lst[idx]='float '+lst[idx][4:]
            s.protos[fname]=tuple(x for x in s.protos[fname] if x!='->float')+('->float',)
            if fname not in _FLOATRET and s.ncalls_to.get(fname,0)>1:
                _FLOATRET.add(fname); raise Restart()         # it was called before as returning an int: every site must take the float
            _FLOATRET.add(fname)
            if s.R.get('r0')==('e',t): del s.R['r0']
            s.FR['fr0']=('e',t); return s.FR['fr0']
        if r not in s.FR and s.swapped:
            if not getattr(s,'xf_snapshot',None): raise Skip('xf bank unset')
            s.xf_snapshot(s.FR)          # the back bank as the caller left it: read it with st_ext
        if r not in s.FR:
            n=int(r[2:])
            if 4<=n<=11: s.FR[r]=('s','f%d'%n); s.fuse.add(n)
            elif getattr(s,'uninit',None) and getattr(s,'wrote_somewhere',set()) & {r}:
                s.uninit(r)                  # the same for a float register: set on another path (uiPanelPut's fr15, kept from one round for the next)
            else: raise Skip('read '+r)
        return s.FR[r]
def ex(v):
    # int-valued expression string
    if v is None: raise Skip('undefined')
    if isinstance(v,int): return '0x%X'%v if v>=0 else str(v)
    if v[0]=='s': return v[1]
    if v[0]=='e': return v[1]
    raise Skip('ex '+str(v))
def fx(v):
    if isinstance(v,int): return ffmt(v)
    return v[1]
def isint(v): return isinstance(v,int)
def iop(op,a,b=None):
    if (isinstance(a,tuple) and a[0]=='srx') or (isinstance(b,tuple) and b[0]=='srx'): return srop(op,a,b)
    if isint(a) and (b is None or isint(b)):
        if op=='add': return (a+b)&M
        if op=='sub': return (a-b)&M
        if op=='and': return a&b
        if op=='or': return a|b
        if op=='xor': return a^b
        if op=='not': return (~a)&M
        if op=='neg': return (-a)&M
    if op=='add' and isint(b) and b>=0xFFFF0000: return ('e','(%s - %d)'%(ex(a),(-b)&M))
    if op=='add': return ('e','(%s + %s)'%(ex(a),ex(b)))
    if op=='sub': return ('e','(%s - %s)'%(ex(a),ex(b)))
    if op=='and': return ('e','(%s & %s)'%(ex(a),ex(b)))
    if op=='or': return ('e','(%s | %s)'%(ex(a),ex(b)))
    if op=='xor': return ('e','(%s ^ %s)'%(ex(a),ex(b)))
    if op=='not': return ('e','(~%s)'%ex(a))
    if op=='neg': return ('e','(-%s)'%ex(a))
    raise Skip(op)
def srop(op,a,b):
    """SR as a value: ('srx', s, m, V) = ((SR >> s) & m) | V. Only what get_imask / set_imask are made of: stc sr, shifts right,
    and with a constant, or with a value."""
    if isinstance(b,tuple) and b[0]=='srx': a,b=b,a
    if not isinstance(b,tuple) or b[0]!='srx':
        _,sh,m,V=a[:4]; tail=a[4:]                 # tail: where stc read it (sr_mark), so a restore can use the word read then
        if op=='and' and isint(b) and V is None: return ('srx',sh,m&b,None)+tail
        if op=='or' and sh==0: return ('srx',sh,m,b if V is None else iop('or',V,b))+tail
    raise Skip('sr op '+op)
def sr_mark(c):
    """Where an stc sr reads SR: the block and position (a read of SR can be put there later) and how many SR writes came before."""
    marks=c.__dict__.setdefault('sr_marks',[])
    marks.append([c.blocks[-1],len(c.blocks[-1]),getattr(c,'sr_epoch',0),None])
    return len(marks)-1
def sr_read(c,v):
    """The SR word v was read from: _builtin_get_cr() where nothing wrote SR since its stc, else a variable read at the stc (Virtua
    Tennis FUN_8c0f8100 saves SR, sets the block bit and puts the saved word back: get_cr() at the restore kept the bit set)."""
    if len(v)<5: return '_builtin_get_cr()'
    mk=c.sr_marks[v[4]]
    if mk[2]==getattr(c,'sr_epoch',0): return '_builtin_get_cr()'
    if mk[3] is None:
        t='t%d'%c.ntemp; c.ntemp+=1; mk[3]=t
        blk,pos=mk[0],mk[1]
        blk.insert(pos,'int %s = _builtin_get_cr();'%t)
        for o in c.sr_marks:                       # a later mark in the same block moved down one line
            if o is not mk and o[0] is blk and o[1]>=pos: o[1]+=1
    return mk[3]
def sr_get_fin(c,reg):
    """(SR >> 4) & 15 is get_imask(): read now, while SR still holds what stc read."""
    v=c.R.get(reg)
    if isinstance(v,tuple) and v[0]=='srx' and v[1]==4 and v[2]==15 and v[3] is None:
        t='t%d'%c.ntemp; c.ntemp+=1
        c.protos['_builtin_get_imask']=()
        c.blocks[-1].append('int %s = _builtin_get_imask();'%t); c.R[reg]=('e',t)
def tail_bra(mn,ops):
    """The function a `bra` jumps on to, a tail call, or None: the disassembler names a branch target that is the entry of a listed
    function. A branch inside the function, or into the body of another one (a shared epilogue), has no such name."""
    m=re.match(r'0x[0-9a-f]+\s*;\s*([A-Za-z_]\w*)\s*$',ops or '') if mn=='bra' else None
    return m.group(1) if m and m.group(1) in SPANS else None
_NOWRITE=('cmp','tst','mul','dmul','mac','jsr','jmp','bsrf','braf','lds','ldc','ocb','pref','movca','bra','bsr','bt','bf','rts','rte','nop','clrt','sett','clrmac','div0u','fcmp','ftst')
def call_constants(ins,addr2idx):
    """{index of a jsr: the address its register holds on every path to it}, from a forward scan of the code (reaching definitions of
    integer registers: a pool constant, a small constant or a copy of one; anything else is unknown; a call leaves r0-r7 unknown).
    The flat form keeps registers in variables, so a callee loaded in another block would otherwise be called as a pointer."""
    n=len(ins); TOP='?'
    def succ(i):
        mn,ops,pc=ins[i]; t=gen_cfg.target_of(ops) if ops else None; ti=addr2idx.get(t) if t is not None else None
        if mn in ('bra','jmp','braf','rts','rte'): return [i+1]
        if mn in ('bt/s','bf/s'): return [i+1]
        if mn in ('bt','bf'): return [i+1]+([ti] if ti is not None else [])
        return [i+1]
    slot_next={}                                                      # the instruction after a delay slot
    for i,(mn,ops,pc) in enumerate(ins):
        t=gen_cfg.target_of(ops) if ops else None; ti=addr2idx.get(t) if t is not None else None
        if mn=='bra': slot_next[i+1]=[ti] if ti is not None else []
        elif mn in ('jmp','braf','rts','rte'): slot_next[i+1]=[]
        elif mn in ('bt/s','bf/s'): slot_next[i+1]=[i+2]+([ti] if ti is not None else [])
        elif mn in ('jsr','bsr','bsrf'): slot_next[i+1]=[('call',i+2)]
    def transfer(i,st):
        mn,ops,pc=ins[i]; st=dict(st)
        raw=(ops or '').split(';')[0].strip(); a=[x.strip() for x in re.split(r',(?![^(]*\))',raw)] if raw else []
        for x in a:
            m=re.fullmatch(r'@(?:-)?(r\d+)\+?',x)
            if m and (x.endswith('+') or x.startswith('@-')): st[m.group(1)]=TOP
        if not a or mn.split('/')[0].startswith(_NOWRITE): return st
        d=a[-1]
        if not re.fullmatch(r'r\d+',d): return st
        if mn=='mov.l' and a[0].endswith(',pc)') and ';' in (ops or ''):
            m=re.search(r'=\s*([0-9a-fA-F]{8})',ops); st[d]=int(m.group(1),16) if m else TOP
        elif mn=='mov' and a[0].startswith('#'): st[d]=int(a[0][1:],0)&M
        elif mn=='mov' and re.fullmatch(r'r\d+',a[0]): st[d]=st.get(a[0],TOP)
        else: st[d]=TOP
        return st
    IN={0:{}}; work=[0]; seen=0
    def meet(old,new):
        if old is None: return dict(new),True
        out={k:v for k,v in old.items() if new.get(k,TOP)==v}
        return out,out!=old
    while work and seen<200000:
        i=work.pop(); seen+=1
        if i>=n: continue
        out=transfer(i,IN[i])
        nxt=slot_next[i] if i in slot_next else succ(i)
        for s in nxt:
            st=out
            if isinstance(s,tuple): s=s[1]; st={k:v for k,v in out.items() if not re.fullmatch(r'r[0-7]',k)}
            if s is None or s>=n: continue
            new,ch=meet(IN.get(s),st)
            if ch or s not in IN: IN[s]=new; work.append(s)
    res={}
    for i,(mn,ops,pc) in enumerate(ins):
        if mn=='jsr' and i in IN:
            r=(ops or '').split(';')[0].strip().strip('@'); v=IN[i].get(r)
            if isinstance(v,int): res[i]=v
    return res

_ALLREGS=frozenset(['r%d'%i for i in range(15)]+['fr%d'%i for i in range(16)])
_RW_ALU=('add','addc','addv','sub','subc','subv','and','or','xor','shad','shld','div1','fadd','fsub','fmul','fdiv','xtrct','rotcl','rotcr',
         'shll','shlr','shal','shar','shll2','shll8','shll16','shlr2','shlr8','shlr16','rotl','rotr','dt','fneg','fabs','fsqrt','fmac')
_READ_ONLY=('cmp','tst','fcmp','mul','mulu','muls','dmuls','dmulu','mac','lds','ldc','jmp','jsr','braf','bsrf','pref','ocbi','ocbp','ocbwb','ftrc','flds','div0s','fipr','ftrv')
def reg_liveness(ins,addr2idx,jumps=None,call_reads=None,ud=None):
    """{instruction index: registers live on entry} over the function's own code: a register a later instruction reads before
    anything writes it. A call reads the argument registers and writes r0-r7 / fr0-fr11; a return reads r0, fr0 and r8-r14.
    Anything not understood reads every register (conservative). jumps: {jmp index: [target index]}, the jmps to a constant inside the
    function (the flat form's GOTO): their delay slot leads there (cpuChasePlan, Virtua Tennis: r0 tested again after the jmp was
    taken for dead, its load folded into the first test and never written). call_reads(name): the argument registers a named callee
    reads (a set, see entry_reads), used in place of its arity; None when not known. ud, a list, takes each instruction's (registers
    read, registers written)."""
    n=len(ins)
    def expand(t):
        out=set()
        for r_ in re.findall(r'\b(f?r\d+|dr\d+|fv\d+)\b',t):
            if r_.startswith('dr'): k=int(r_[2:]); out|={'fr%d'%k,'fr%d'%(k+1)}
            elif r_.startswith('fv'): k=int(r_[2:]); out|={'fr%d'%(k+j) for j in range(4)}      # a vector of fipr / ftrv: four floats (FUN_0c9df220,
                                                 # Zombie Revenge: fr2 and fr4-fr6 loaded for an ftrv and a fipr were taken for dead in the flat form)
            else: out.add(r_)
        return out
    UD=[]; CA={}; NAMED={}              # a call's node -> the registers it reads, and the callee it names
    def call_args(i):
        # the argument registers a call really reads: the block copy and division helpers their own registers, a named callee its
        # known arity (callee_arity: its code or its proven definition), anything else all of r4-r7 and fr4-fr11
        mn,ops,pc=ins[i]
        nm=None
        m_=re.search(r';\s*(?:=\s*[0-9a-fA-F]+\s+)?([A-Za-z_]\w*)\s*$',ops or '')
        if m_ and mn in ('bsr',): nm=m_.group(1)
        if mn=='bra': nm=tail_bra(mn,ops)
        if mn in ('jsr','jmp'):
            rr=re.search(r'@(r\d+)',ops or '')
            for j in range(i-1,max(-1,i-(64 if call_reads else 24 if mn=='jmp' else 8)),-1):     # entry_reads looks further back (cpuShotRange loads nlRand 9 before); a tail call's target is loaded ahead of the epilogue's pops (FUN_0c151cae, Power Stone 2: 8 before)
                mj,oj,_=ins[j]
                if rr and re.search(r',\s*%s\s*(?:;|$)'%rr.group(1),(oj or '')):
                    m2=re.search(r';\s*=\s*[0-9a-fA-F]+\s+([A-Za-z_]\w*)',oj or '')
                    nm=m2.group(1) if (m2 and mj.startswith('mov')) else None
                    break
        nm=HELPER_OF.get(nm,nm)
        NAMED[i]=nm
        if nm in ('_quick_mvn','_quick_odd_mvn','_quick_evn_mvn','_slow_mvn'): return {'r0','r1','r2'}
        if nm in ('_divls','_divlu','_modls','_modlu','_divws'): return {'r0','r1'}
        if call_reads and nm and not shcruntime.is_runtime(nm):
            rs=call_reads(nm)
            if rs is not None: return set(rs)
        ar=None
        if nm and not shcruntime.is_runtime(nm):
            try: ar=callee_arity(nm)
            except Exception: ar=None
        if ar: return {'r%d'%k for k in range(4,4+min(ar[0],4))}|{'fr%d'%k for k in range(4,4+min(ar[1],8))}
        if _SURE or mn=='jmp': return set()  # entry_reads_sure: a call whose target is not known reads nothing for certain (a jmp: only a named callee of known arity)
        return {'r4','r5','r6','r7'}|{'fr%d'%k for k in range(4,12)}
    for i_ud,(mn,ops,pc) in enumerate(ins):
        raw=(ops or '').split(';')[0].strip(); a=[x.strip() for x in re.split(r',(?![^(]*\))',raw)] if raw else []
        base=mn.split('/')[0].split('.')[0]
        use=set(); dfn=set()
        for x in a:
            if '@' in x:
                use|=expand(x)
                if x.endswith('+') or x.startswith('@-'): dfn|=expand(x)
        if mn in ('jsr','bsr','bsrf'):
            ca=call_args(i_ud); use|=expand(raw); CA[i_ud]=ca      # the callee's reads are added below, once the delay slot's writes are known
            if ca in ({'r0','r1','r2'},{'r0','r1'}): dfn|={'r0','r1','r2','r3'}       # a block mover or division helper: r0-r3 only (stageSelNameDraw:
            else: dfn|={'r%d'%k for k in range(8)}|{'fr%d'%k for k in range(12)}     # r6 set before a structure copy, passed after it)
            nm_=NAMED.get(i_ud)
            if nm_ in SPANS and not shcruntime.is_runtime(nm_) and keeps_args(nm_):      # a leaf that writes none of r4-r7: they are still there after it (callee_arity)
                dfn-={'r4','r5','r6','r7'}
        elif mn in ('rts','rte'):
            use|={'r0','fr0','fr1'}|{'r%d'%k for k in range(8,15)}
        elif mn in ('nop','bra','bt','bf','bt/s','bf/s','clrt','sett','clrmac','fschg','frchg','div0u'):      # no operand: reads no register
            pass
        elif base in _READ_ONLY or mn.startswith(_READ_ONLY):
            for x in a: use|=expand(x)
        elif a and re.fullmatch(r'f?r\d+|dr\d+',a[-1]):
            d=expand(a[-1]); dfn|=d
            for x in a[:-1]: use|=expand(x)
            if base in _RW_ALU or mn in _RW_ALU: use|=d
            if mn=='fmac': use.add('fr0')
        elif a and '@' in a[-1]:
            for x in a: use|=expand(x)
        elif mn in ('fldi0','fldi1') or (mn in ('movt','sts','stc','mova','float') and a):
            if a: dfn|=expand(a[-1])
            for x in a[:-1]: use|=expand(x)
        else:
            use=set(_ALLREGS)
        # the T flag as one more register
        if mn in ('bt','bf','bt/s','bf/s','movt') or base in ('addc','subc','negc','rotcl','rotcr','div1'): use.add('T')
        if (base in ('cmp','tst','fcmp','dt','shll','shlr','shal','shar','rotl','rotr','rotcl','rotcr','addc','subc','negc',
                     'addv','subv','div0s','div0u','div1','sett','clrt','tas') or mn.startswith(('cmp/','fcmp/'))
                or mn in ('jsr','bsr','bsrf')): dfn.add('T')
        if mn in ('rts','rte'): use.discard('T')
        if use is _ALLREGS or use==set(_ALLREGS): use=set(_ALLREGS)|{'T'}
        UD.append((use,dfn))
    # a call's delay slot runs before the call transfers: what the slot reads (an argument moved into r4 there) is read by the
    # call, ahead of the clobbering of r0-r7 that the call node stands for
    # The callee reads its arguments after the slot: one the slot writes is the slot's value, not what the register held before the
    # call (`jsr @r3 / mov #7,r4` does not read the incoming r4: Power Stone 2 FUN_0c101b30 was taken to read r4 and its caller
    # FUN_0c101000 compared on it; tests/test_gen_slotargs.py). A slot that reads the register to make the value (`add #1,r4`) has
    # it in its own reads
    for i_,(mn_,_o,_p) in enumerate(ins):
        if mn_ in ('jsr','bsr','bsrf'):
            slot_=UD[i_+1] if i_+1<n else (set(),set())
            UD[i_]=(UD[i_][0]|slot_[0]|(CA.get(i_,set())-slot_[1]),UD[i_][1])
    # a tail call (`jmp @rN` out of the function, rN a named callee of known arity) reads the callee's argument registers, less what its
    # delay slot sets: one the function has not written on that path is its own incoming argument, live at the entry. The flat form
    # copies only those into its register variables, and passed a variable never set (Power Stone 2 FUN_0c0ed33c -> FUN_0c03f346,
    # `FUN_0c03f346(v0_0, R5, a6, a7)`: r5 named on another path only; tests/test_gen_tailpass.py). A call before it on the path
    # writes r4-r7 (the jsr node), so nothing is carried across a call
    for i_,(mn_,_o,_p) in enumerate(ins):
        if (mn_=='jmp' and i_ not in (jumps or {}) or tail_bra(mn_,_o) and gen_cfg.target_of(_o) not in addr2idx) and i_+1<n:
            UD[i_]=(UD[i_][0]|(call_args(i_)-UD[i_+1][1]),UD[i_][1])
    succ={}
    for i,(mn,ops,pc) in enumerate(ins):
        t=gen_cfg.target_of(ops) if ops else None; ti=addr2idx.get(t) if t is not None else None
        if mn in ('bra',): succ[i]=[i+1]; succ[i+1]=[ti] if ti is not None else []
        elif mn in ('jmp','braf','rts','rte'): succ[i]=[i+1]; succ[i+1]=list((jumps or {}).get(i,[])) if mn=='jmp' else ([] if mn!='braf' else list((jumps or {}).get(i) or range(n)))
        elif mn in ('bt/s','bf/s'): succ[i]=[i+1]; succ[i+1]=[i+2]+([ti] if ti is not None else [])
        elif mn in ('bt','bf'): succ.setdefault(i,[i+1]+([ti] if ti is not None else []))
        else: succ.setdefault(i,[i+1])
    # FPSCR.SZ (fschg): with it set an fmov moves a register pair, though the disassembly names one register. The modes each
    # instruction can run in, from 0 at entry as the generator assumes: an fmov that can run with SZ set reads the partner of each float
    # register it reads, and one that only runs with it set writes its destination's partner too (FUN_8c255250, Jet Set Radio: fr7,
    # loaded by a pair load and stored by a pair store, was taken for dead and the store wrote the value it held before)
    if any(x_[0]=='fschg' for x_ in ins):
        modes=[set() for _ in range(n)]; modes[0]={0}; work=[0]
        while work:
            i=work.pop(); out={m^1 for m in modes[i]} if ins[i][0]=='fschg' else modes[i]
            for s_ in succ.get(i,[i+1]):
                if s_ is not None and s_<n and not out<=modes[s_]: modes[s_]|=out; work.append(s_)
        partner=lambda rs: {'fr%d'%(int(r_[2:])^1) for r_ in rs if r_.startswith('fr')}
        for i,(mn,ops,pc) in enumerate(ins):
            if mn not in ('fmov','fmov.s') or 1 not in modes[i]: continue
            a=[x.strip() for x in re.split(r',(?![^(]*\))',(ops or '').split(';')[0].strip())]
            use,dfn=UD[i]
            if re.fullmatch(r'fr\d+',a[-1]):
                src=set().union(*[expand(x) for x in a[:-1]]) if len(a)>1 else set()
                UD[i]=(use|partner(src),dfn|(partner(expand(a[-1])) if modes[i]=={1} else set()))
            else:
                UD[i]=(use|partner(set().union(*[expand(x) for x in a])),dfn)
    if ud is not None: ud.extend(UD)
    LIN=[set() for _ in range(n+1)]
    changed=True
    while changed:
        changed=False
        for i in range(n-1,-1,-1):
            out=set()
            for s_ in succ.get(i,[i+1]):
                if s_ is not None and s_<=n: out|=LIN[s_] if s_<n else set()
            use,dfn=UD[i]; new=use|(out-dfn)
            if new!=LIN[i]: LIN[i]=new; changed=True
    return {i:LIN[i] for i in range(n)}
_ARGREGS=frozenset(['r4','r5','r6','r7']+['fr%d'%k for k in range(4,12)])
def table_jump(ins,i,addr2idx):
    """The jump table the braf or jmp at node i goes through (shdis.switch_at, the one reader of tables: 16-bit offsets or 32-bit
    addresses, the entry loaded into any register), with its targets as instruction indexes ('nodes') and the mova's node ('node');
    None when it is no table jump or the mova is not the instruction before the load. The targets end at the first that is no
    instruction of the function."""
    if ins[i][0] not in ('braf','jmp') or i<2 or ins[i-2][0]!='mova': return None
    pcs=[x[2] for x in ins]
    sw=shdis.switch_at(BIN,BASE,ins[i][2],min(pcs),max(pcs)+2)
    if not sw or sw['mova']!=ins[i-2][2]: return None
    nodes=[]
    for t in sw['targets']:
        if t not in addr2idx: break
        nodes.append(addr2idx[t])
    if not nodes: return None
    return dict(sw,nodes=nodes,node=i-2)
def own_address(v,addr2idx):
    """v as the function's own instruction address when it names one by any mirror of the RAM (a label ORed with A0000000, the
    uncached address the rest of a cache routine runs at); else v."""
    for pc in addr2idx:
        if pc&0x1FFFFFFF==v&0x1FFFFFFF: return pc
    return v
def own_jump(ins,i,addr2idx):
    """The node a `jmp @rN` at i goes to inside the function, as far as the straight code before it says (shdis.track: a pool
    constant, a mova, a copy, two of them ORed); None when it does not."""
    m=re.match(r'@r(\d+)$',(ins[i][1] or '').strip())
    if ins[i][0]!='jmp' or not m: return None
    regval={}
    for x in ins[max(0,i-6):i]:
        pc=x[2]; off=(pc&0x1FFFFFFF)-(BASE&0x1FFFFFFF)
        if not 0<=off<=len(BIN)-2: return None
        text,pool,size,target=shdis.decode(struct.unpack_from('<H',BIN,off)[0],pc)
        if pool is not None: pool=BASE+((pool&0x1FFFFFFF)-(BASE&0x1FFFFFFF))
        shdis.track(regval,text or '',pool,target,BIN,BASE)
    v=regval.get(int(m.group(1)))
    return None if v is None else addr2idx.get(own_address(v,addr2idx))
def braf_targets(ins,i,addr2idx):
    """The instruction indexes a jump table's braf at node i reaches (table_jump), when the bounds check before it gives the count and
    every entry is an instruction of the function; else None."""
    sw=table_jump(ins,i,addr2idx) if ins[i][0]=='braf' else None
    if not sw or sw['count'] is None or len(sw['nodes'])!=sw['count']: return None
    return sw['nodes']
def tail_jmp_known(ins,i,reg,call_reads):
    """The `jmp @reg` at node i is a tail call whose reads are known: reg was last set by a pool word that names a listed function,
    and call_reads answers for it (reg_liveness then reads those registers at the jump). A register set again from anything else, an
    unlisted address or a target of unknown reads leaves it unknown."""
    if not call_reads: return False
    for j in range(i-1,max(i-24,-1),-1):
        mn,ops=ins[j][0],(ins[j][1] or '').strip()
        if re.search(r',\s*%s\s*(?:;|$)'%reg,ops):
            m=re.match(r'@\(0x[0-9a-f]+,pc\),%s\s*;\s*=[0-9a-f]{8}\s+([A-Za-z_]\w*)\s*$'%reg,ops) if mn=='mov.l' else None
            return bool(m) and m.group(1) in SPANS and call_reads(m.group(1)) is not None
    return False
def entry_reads_of(ins,call_reads=None):
    """The argument registers (r4-r7, fr4-fr11) that the code ins (a function's own instructions, as _run reads them) reads before
    it writes them on some path: its register liveness at the entry. None when that cannot be told from the code alone: a jmp out
    of the function (a tail call: what it reads is the target's), or frchg/fschg (the float registers named are not the ones read)."""
    if not ins: return None
    addr2idx={x[2]:i for i,x in enumerate(ins)}
    goto={}
    for i_,x_ in enumerate(ins):
        if x_[0] in ('frchg','fschg'): return None
        if x_[0]=='braf':
            tg_=braf_targets(ins,i_,addr2idx)
            if tg_: goto[i_]=tg_       # without them the braf is taken to reach any instruction, the table's own words among them
        if x_[0]=='jmp':
            reg_=(x_[1] or '').strip().lstrip('@')
            for j_ in range(i_-1,max(i_-5,-1),-1):
                m_=re.match(r'@\(0x[0-9a-f]+,pc\),%s\s*;\s*=([0-9a-f]{8})'%reg_,(ins[j_][1] or '').strip()) if ins[j_][0]=='mov.l' else None
                if m_:
                    if int(m_.group(1),16) in addr2idx: goto[i_]=[addr2idx[int(m_.group(1),16)]]
                    break
            if i_ not in goto and not tail_jmp_known(ins,i_,reg_,call_reads): return None
    live=reg_liveness(ins,addr2idx,goto,call_reads)
    return frozenset(live.get(0,set())&_ARGREGS)
_SURE=False
_ENTRY_SURE={}
def entry_reads_sure(fname):
    """entry_reads counting only what is certain: a call through a pointer or to an unnamed place reads no argument register (entry_reads
    takes it to read them all, the safe side for a generator). For a check that reports a lost argument: Crazy Taxi set_file_info never
    touches r6 or r7 and calls through a pointer, and its caller was reported for the scratch values it left there."""
    global _SURE,_ENTRY
    if fname in _ENTRY_SURE: return _ENTRY_SURE[fname]
    old=_ENTRY; _ENTRY={}; _SURE=True
    try: res=entry_reads(fname)
    finally: _SURE=False; _ENTRY=old
    _ENTRY_SURE[fname]=res
    return res

_ENTRY={}
_LISTINGS={}
def _listing(*args):
    """The lines `tools/sim/shdis.py args` prints, made in this process and kept: a Python started for every function a check reads
    was most of its time. Kept per repo and per state of functions.txt (a size corrected during a run is read again)."""
    import contextlib,io,shdis
    key=(os.getcwd(),os.path.getmtime('functions.txt'),args)
    if key not in _LISTINGS:
        buf=io.StringIO()
        try:
            with contextlib.redirect_stdout(buf): shdis.main(list(args))
        except SystemExit: pass
        _LISTINGS[key]=buf.getvalue()
    return _LISTINGS[key].splitlines()
def entry_reads(fname,_open=()):
    """The argument registers the original code of fname reads before writing them (entry_reads_of), a call in it reading only what
    its callee reads, the same way. A set, not a count: callee_arity counts up to the highest register read, so cpuShotRange, which
    reads fr6-fr10, counts 7 floats and takes in fr4 and fr5; cpuSglAimScore passes its fr4 and fr5 on to it untouched and its
    generated C names them, and every caller of it was compared on two registers nothing reads (Virtua Tennis cpuSglPickLv07, a
    leftover 1.0 in fr5 against 5). None when not known (unreadable code, a cycle of calls, a tail call)."""
    if fname in _ENTRY: return _ENTRY[fname]
    if fname in _open: return None
    res=None
    try:
        out=_listing('--func',fname)[2:]
        ins=[]
        for l in out:
            m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
            if m: ins.append((m.group(3),m.group(4),int(m.group(1),16)))
        if ins and ins[-1][0] in ('bra','bsr','jsr','jmp','rts','braf','bsrf','bt/s','bf/s'):     # the delay slot past the size
            nxt=ins[-1][2]+2
            for l in _listing('%x'%nxt,'%x'%(nxt+2)):
                m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
                if m and int(m.group(1),16)==nxt: ins.append((m.group(3),m.group(4),nxt)); break
        res=entry_reads_of(ins,lambda n: entry_reads(n,_open+(fname,)))
    except Exception:
        res=None
    _ENTRY[fname]=res
    return res
def unresolved_thunk(fname):
    """True when fname only passes its arguments on to a target its code does not name (a jump through a table): the scan of its
    code says 'pass-through' (callee_arity) and it never calls: it jumps away, and returns at most on another path (a test of the
    pointer first, 0 when it is null). What such a routine takes is what its target takes, which is not known here. A routine with a
    body of its own that calls through a pointer is none (Zombie Revenge's task runner: its callers were failed for the scratch
    values they had in r5-r7)."""
    try:
        callee_arity(fname)
        if _SCAN.get(fname)!=UNRESOLVED_PT: return False
        mns=[m.group(1) for m in (re.match(r'[0-9a-f]{8} [0-9a-f]{4}\s+(\S+)',l) for l in _listing('--func',fname)[2:]) if m]
        if not mns or any(x in ('jsr','bsr','bsrf','rte') for x in mns): return False
        return 'rts' not in mns or 'jmp' in mns
    except Exception: return False
_KEPT={}
def kept_by(fname):
    """The registers of r4-r7 that a call to fname leaves as they were: its code never names them, and it neither calls nor leaves
    by a jump, so nothing else runs before it returns. A value the caller set there is still there after the call. The empty set when
    the code cannot be read or does anything else (Jet Set Radio FUN_8c0dadf0, native port: the loop counter in r7 across the call
    to FUN_8c0dad04; read as the callee's leftover, the C counted from a local never set)."""
    if fname in _KEPT: return _KEPT[fname]
    res=frozenset()
    try:
        ins=[m.group(1,2) for m in (re.match(r'[0-9a-f]{8} [0-9a-f]{4}\s+(\S+)\s*(.*)',l) for l in _listing('--func',fname)[2:]) if m]
        if ins and 'rts' in [x[0] for x in ins] and not any(x[0] in ('jsr','bsr','bsrf','jmp','braf','rte','trapa','ldc','ldc.l') or x[0].startswith('.') for x in ins):
            named=set(re.findall(r'\br(\d+)\b',' '.join(x[1].split(';')[0] for x in ins)))
            res=frozenset('r%d'%n for n in range(4,8) if str(n) not in named)
    except Exception:
        res=frozenset()
    _KEPT[fname]=res
    return res
_UNREAD={}
def passed_unread(fname,at,callee):
    """The argument registers (r4-r7, fr4-fr11, a set of names) that the original code of fname writes for the call at address at
    and does not read back before it: the last write before the call, the delay slot included, with nothing of fname reading the
    value afterwards. Such a value can only be for the callee; one fname read itself may be a scratch value and is not in the set.
    callee: the routine called, taken to read nothing (what it reads is the question). The write is looked for in a straight line
    back from the call; a path joining in between, or another call or jump, ends the search for the registers not yet found."""
    global _SURE
    key=(fname,at&0x1FFFFFFF,callee)
    if key in _UNREAD: return _UNREAD[key]
    res=frozenset()
    try:
        ins=[]
        for l in _listing('--func',fname)[2:]:
            m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
            if m: ins.append((m.group(3),m.group(4),int(m.group(1),16)))
        idx={x[2]&0x1FFFFFFF:i for i,x in enumerate(ins)}
        c=idx.get(at&0x1FFFFFFF)
        if c is not None and c+1<len(ins):
            addr2idx={x[2]:i for i,x in enumerate(ins)}
            ud=[]; old=_SURE; _SURE=True      # a call whose target is not known reads nothing for certain
            try: live=reg_liveness(ins,addr2idx,None,lambda n: frozenset() if n==callee else entry_reads(n),ud)
            finally: _SURE=old
            joins={addr2idx.get(gen_cfg.target_of(x[1])) for x in ins if x[1] and x[0] in ('bra','bt','bf','bt/s','bf/s')}
            got=set(ud[c+1][1])&_ARGREGS                       # the delay slot runs last: what it writes, nothing reads back
            left=set(_ARGREGS)-got
            slot_reads=ud[c+1][0]
            i=c-1
            while i>=0 and left:
                if i+1 in joins or ins[i][0] in ('bra','jmp','braf','rts','rte','jsr','bsr','bsrf','bt/s','bf/s'): break
                if i>0 and ins[i-1][0] in ('bra','jmp','braf','rts','rte','jsr','bsr','bsrf','bt/s','bf/s'): break      # a delay slot
                for r in sorted(ud[i][1]&left):
                    left.discard(r)
                    if r not in live.get(i+1,set()) and r not in slot_reads: got.add(r)
                i-=1
            res=frozenset(got)
    except Exception:
        res=frozenset()
    _UNREAD[key]=res
    return res
_ARITY={}
_WRITE_ONLY=('mov','mov.b','mov.w','mov.l','extu.b','extu.w','exts.b','exts.w','neg','negc','not','swap.b','swap.w','sts','sts.l','float','mova',
             'fmov','fmov.s','fldi0','fldi1','fabs','fneg')
_COMPARE=('cmp','tst','fcmp')
class _PassThrough(Exception): pass
_SCAN_FILE=os.path.join('state','arity_scan.json')
_SCAN_SAVE=True
_SCAN_VER=6          # 6: xor/sub/subc rN,rN clear the register, they do not read it (a division routine counted no arguments); 2: a call to a runtime helper no longer hides the arguments read after it; 3: a register-saving routine counts only its buffer register. An older file is scanned again
def _scan_key():
    """A hash of the scanner's own source (callee_arity and the helpers it reads with): the cache is read again whenever it changes. A
    version number changed by hand was forgotten, and entries an older scanner wrote stayed (four arguments for a function that reads none)."""
    import hashlib
    try:
        txt=open(os.path.abspath(__file__),errors='replace').read()
    except Exception:
        return None
    parts=[]
    for fn in ('callee_arity','tail_bra','tail_jmp_known','entry_reads','keeps_args','_combine_def','def_arity','def_used_arity','sdk_arity'):
        m=re.search(r'^def %s\(.*?(?=^\S)'%fn,txt,re.M|re.S)
        parts.append(m.group(0) if m else '')
    return hashlib.sha1('\n'.join(parts).encode()).hexdigest()[:12]
_SCAN_KEY=_scan_key()
try:
    _raw=json.load(open(_SCAN_FILE))
    _SCAN={k:v for k,v in _raw.items() if v is not None} if _raw.get('__scan')==_SCAN_VER and _raw.get('__code')==_SCAN_KEY else {}      # a null is rescanned: it did not say why it was unknown
except Exception: _SCAN={}
_SCAN['__scan']=_SCAN_VER
_SCAN['__code']=_SCAN_KEY
UNRESOLVED_PT='pass-through'     # arity_scan.json value of a pass-through trampoline whose target arity is not known (a table jump)
_STACKW={}
def callee_stack_words(fname):
    """Words a function reads from the stack above its own frame, its stack arguments: loads at @r15 / @(k,r15) that, once the pushes and
    the frame it has made so far are counted, lie at or above the stack pointer it was called with. From a straight scan of its code
    up to its first return; 0 when it reads none or the code cannot be read. The compiler defers the stack adjustment of a call to a
    later one, so which of the words still on the stack are a call's own is told by what its callee reads."""
    if fname in _STACKW: return _STACKW[fname]
    n=0
    try:
        out=_listing('--func',fname)[2:]
        delta=0; seen=set(); const={}      # registers holding a known index: `mov #k,r0` then `@(r0,r15)`
        for l in out:
            m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
            if not m: continue
            mn=m.group(3); ops=m.group(4).split(';')[0].strip()
            if mn in ('rts','rte'): break
            a=[x.strip() for x in re.split(r',(?![^(]*\))',ops)] if ops else []
            if mn=='mov' and len(a)==2 and a[0].startswith('#'): const[a[1]]=int(a[0][1:],0); continue
            if mn=='add' and len(a)==2 and a[0].startswith('#') and a[1] in const: const[a[1]]+=int(a[0][1:],0); continue
            if len(a)==2 and mn in ('mov.l','fmov.s') and a[0]=='@(r0,r15)':
                k=const.get('r0')
                if k is not None and k-delta>=0 and (k-delta)%4==0: seen.add((k-delta)//4)
                const.pop(a[1],None); continue
            if a and not mn.startswith(('cmp','tst','bt','bf')): const.pop(a[-1],None)
            if len(a)==2 and a[1]=='@-r15' and mn in ('mov.l','sts.l','fmov.s','stc.l'): delta+=4; continue
            if mn=='add' and len(a)==2 and a[1]=='r15' and a[0].startswith('#'): delta-=int(a[0][1:],0); continue
            if len(a)==2 and a[0]=='@r15+' and mn in ('mov.l','lds.l','ldc.l','fmov.s'):
                if -delta>=0 and mn in ('mov.l','fmov.s'): seen.add(-delta//4)
                delta-=4; continue
            if len(a)==2 and mn in ('mov.l','fmov.s'):
                mm=re.fullmatch(r'@\((\d+),r15\)',a[0]); k=int(mm.group(1)) if mm else (0 if a[0]=='@r15' else None)
                if k is not None and k-delta>=0 and (k-delta)%4==0: seen.add((k-delta)//4)
        n=min(8,max(seen)+1) if seen else 0
    except Exception:
        n=0
    _STACKW[fname]=n
    return n

_STACKADDR={}
def callee_takes_stack_address(fname):
    """True when a function makes a pointer into the stack words its caller pushed (`mov r15,r0` / `add #8,r0`, past its own frame): a
    variadic print walks its arguments through it, so it reads more words than its code loads (Power Stone 2 FUN_0c187cac reads one,
    its callers push two or three). Every word pushed for a call to it is an argument."""
    if fname in _STACKADDR: return _STACKADDR[fname]
    r=False
    try:
        import classify                  # the one reading of it (classify.takes_stack_address), also used to tell a trampoline to such a routine
        sp=SPANS[fname]
        r=classify.takes_stack_address(BIN,BASE,sp[0],sp[0]+sp[1])
    except Exception:
        r=False
    _STACKADDR[fname]=r
    return r

_POPS={}
def callee_pops(fname):
    """Bytes a function takes off the stack beyond what it put there, when every path to a return agrees: the stack adjustment along the
    path, the delay slot of the `rts` included, is below zero when the callee pops the words its caller pushed (`rts` / `add #16,r15`:
    Zombie Revenge FUN_0c0f3bf4, a routine that returns through a shared epilogue). Branches are followed (a loop is cut at a stack
    depth it has seen). 0 for the usual callee, which leaves the stack as it found it, when two returns differ, and when the code
    cannot be read."""
    if fname in _POPS: return _POPS[fname]
    n=0
    try:
        out=_listing('--func',fname)[2:]
        ins=[]
        for l in out:
            m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
            if not m: continue
            ops=m.group(4).split(';')[0].strip()
            ins.append((int(m.group(1),16),m.group(3),[x.strip() for x in re.split(r',(?![^(]*\))',ops)] if ops else []))
        at={x[0]:k for k,x in enumerate(ins)}
        def eff(mn,a):
            if len(a)==2 and a[1]=='@-r15' and mn in ('mov.l','sts.l','fmov.s','stc.l'): return 4
            if mn=='add' and len(a)==2 and a[1]=='r15' and a[0].startswith('#'): return -int(a[0][1:],0)
            if len(a)==2 and a[0]=='@r15+' and mn in ('mov.l','lds.l','ldc.l','fmov.s'): return -4
            return 0
        ends=set(); seen=set(); work=[(0,0)]; steps=0
        while work and steps<5000:
            k,d=work.pop(); steps+=1
            while True:
                if k>=len(ins) or (k,d) in seen: break
                seen.add((k,d)); _,mn,a=ins[k]
                if mn=='rts':
                    ends.add(d+(eff(*ins[k+1][1:]) if k+1<len(ins) else 0)); break
                if mn in ('bra','bt','bf','bt/s','bf/s'):
                    tgt=at.get(int(a[0],16)) if a and a[0].startswith('0x') else None
                    dl=eff(*ins[k+1][1:]) if k+1<len(ins) and mn in ('bra','bt/s','bf/s') else 0
                    if tgt is None: ends.add(None); break
                    if mn=='bra': k,d=tgt,d+dl; continue
                    work.append((tgt,d+dl)); k+=1; d+=dl if mn.endswith('/s') else 0
                    if mn.endswith('/s'): k+=1
                    continue
                if mn in ('jmp','braf'): ends.add(None); break
                d+=eff(mn,a); k+=1
        if len(ends)==1 and None not in ends:
            e=next(iter(ends))
            if e<0 and -e%4==0: n=-e
    except Exception:
        n=0
    _POPS[fname]=n
    return n

_KEEPS={}
def keeps_args(fname):
    """True when the code of fname leaves r4-r7 as they came in: it writes none of them and calls nothing (a leaf that masks interrupts or
    reads a status). A caller may read its own arguments after calling it; anything else is taken to use them up."""
    if fname in _KEEPS: return _KEEPS[fname]
    res=False
    try:
        out=_listing('--func',fname)[2:]
        n=0; res=True
        for l in out:
            m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
            if not m: continue
            n+=1; mn=m.group(3); ops=m.group(4).split(';')[0].strip()
            if mn in ('jsr','bsr','bsrf','jmp','braf','trapa') or mn.startswith('.'): res=False; break
            last=ops.split(',')[-1].strip() if ops else ''
            if re.fullmatch(r'r[4-7]',last) and mn.split('/')[0] not in _COMPARE and not mn.startswith(('tst','cmp')): res=False; break
            if re.search(r'@-?r[4-7]\+?',ops) and ('+' in ops or '@-' in ops): res=False; break      # a post-increment or pre-decrement moves the register
        if not n: res=False
    except Exception:
        res=False
    _KEEPS[fname]=res
    return res

def callee_arity(fname):
    """(integer arguments, float arguments) a function reads before it writes them, from a straight scan of its code up to its
    first return: r4-r7 and fr4-fr11. None when the code cannot be read. A guess for the prototype, not a proof: the call is
    compared on these arguments only."""
    if fname in _ARITY: return _ARITY[fname]
    res=None
    unresolved=False
    if fname in _SCAN:                   # the scan of the code (the original never changes), cached across runs
        if _SCAN[fname]==UNRESOLVED_PT: return _combine_def(fname,None,True)
        res=tuple(_SCAN[fname]) if _SCAN[fname] is not None else None
        return _combine_def(fname,res)
    try:
        out=_listing('--func',fname)[2:]
        seen_r=set(); wrote=set(); maxi=-1; maxf=-1; after_ret=0; banked=False; clobber=0
        early=False                          # a call met before any argument was read: this straight scan cannot tell a call on a side branch
        scratch=False; basei=-1              # a routine that reads r1-r3 as they came in saves the caller's registers (setjmp, a context save):
                                             # what it stores are not its arguments, only the registers it addresses through are
        targets=set(); skipping=False        # branch targets seen: code after a return that a branch reaches is read too (an early return)
        for l in out:
            m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
            if not m: continue
            mn=m.group(3); ops=m.group(4).split(';')[0].strip()
            pc_=int(m.group(1),16)
            if skipping:
                if pc_ not in targets:
                    if pc_>max(targets): break
                    continue
                skipping=False
            if after_ret:
                after_ret-=1
                if after_ret==0:
                    if targets and max(targets)>pc_-2:
                        if pc_ not in targets: skipping=True; continue
                    else: break
            if mn in ('bra','bt','bf','bt/s','bf/s'):
                tg=re.match(r'0x([0-9a-f]+)',ops)
                if tg: targets.add(int(tg.group(1),16))
            a=[x.strip() for x in re.split(r',(?![^(]*\))',ops)] if ops else []
            regs=lambda t: re.findall(r'\b(f?r\d+)\b',t)
            base=mn.split('/')[0]
            dest=None; reads=[]
            if mn in ('fldi0','fldi1') and len(a)==1: dest=a[0]      # a constant load writes its register, reads nothing
            elif mn in ('jsr','bsr','jmp','bra','rts','nop','rte') or mn.startswith('b'):
                for t in a: reads+=regs(t)
                if mn in ('jsr','bsr'):
                    pass
            elif base in _COMPARE:
                for t in a: reads+=regs(t)
            elif mn in _WRITE_ONLY and len(a)>=2:
                last=a[-1]
                if re.fullmatch(r'f?r\d+',last): dest=last
                else: reads+=regs(last)
                for t in a[:-1]: reads+=regs(t)
                if len(a)>=2 and dest and ('@' in a[0]): pass
            elif len(a)>=2 and re.fullmatch(r'f?r\d+',a[-1]):
                dest=a[-1]; reads+=regs(a[-1])
                for t in a[:-1]: reads+=regs(t)
            else:
                for t in a: reads+=regs(t)
            if mn in ('xor','sub','subc') and len(a)==2 and a[0]==a[1] and re.fullmatch(r'r\d+',a[0]):
                dest=a[1]; reads=[]                  # xor rN,rN / sub rN,rN / subc rN,rN: the result does not depend on rN (a division routine clears r2/r3 this way)
            if mn=='fmac': reads.append('fr0')
            if mn=='frchg': banked=not banked      # the other float bank: its registers are the saved matrix, not arguments
            for r in reads:
                if r in wrote or (banked and r.startswith('fr')): continue
                if r in ('r1','r2','r3'): scratch=True
                if re.fullmatch(r'r[4-7]',r): maxi=max(maxi,int(r[1:])-4)
                if re.fullmatch(r'r[4-7]',r) and any('@' in x_ and re.search(r'\b%s\b'%r,x_) for x_ in a): basei=max(basei,int(r[1:])-4)
                elif re.fullmatch(r'fr(4|5|6|7|8|9|10|11)',r): maxf=max(maxf,int(r[2:])-4)
            if dest: wrote.add(dest)
            slot=next((re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',x) for x in out[out.index(l)+1:] if re.match(r'[0-9a-f]{8} ',x)),None)
            slot_w=set(re.findall(r',\s*(r[4-7]|fr(?:[4-9]|1[01]))\s*$',slot.group(4).split(';')[0])) if slot else set()      # the delay slot runs before the call: an argument it sets is the wrapper's own
            if slot and slot.group(3) in ('fldi0','fldi1'): slot_w.add(slot.group(4).split(';')[0].strip())      # (a constant load has one operand)
            tail=tail_bra(mn,m.group(4).strip())
            tail=tail if tail!=fname else None
            if (mn in ('jsr','bsr','bsrf','jmp','braf') or tail) and maxi<0 and maxf<0 and not ({'r4','r5','r6','r7'}&(wrote|slot_w)) and SPANS.get(fname,(0,99))[1]<=32:
                tgt_=None                # a call before it has read or written any argument register: a wrapper passing its arguments on
                cm=l.split(';',1)[1].strip() if ';' in l else ''
                if mn in ('bsr','bra') and re.fullmatch(r'\w+',cm): tgt_=cm
                elif mn in ('jsr','jmp') and a:
                    rg=a[0].strip('@')
                    for x in reversed(out[:out.index(l)]):
                        mm=re.match(r'[0-9a-f]{8} [0-9a-f]{4}\s+mov\.l\s+@\([^)]*,pc\),%s\s*;\s*=[0-9a-f]{8}\s+(\w+)'%rg,x)
                        if mm: tgt_=mm.group(1); break
                        if re.search(r',\s*%s\s*(;|$)'%rg,x.split(';')[0]+';'): break
                if not (mn in ('jsr','bsr') and tgt_ and tgt_!=fname and keeps_args(tgt_)):      # (a call to a leaf that keeps r4-r7 passes nothing on: the code after it does)
                    raise _PassThrough(tgt_)  # its arity is the arity of what it calls (unknown when that is unknown)
            tgt_=None
            if mn in ('jsr','bsr','jmp') or tail:
                # an argument register this function has not written goes on to the callee as it came in: an argument here
                # too when the callee reads it (when the callee is unknown, a register this function never touches at all)
                tgt_=None
                cm=l.split(';',1)[1].strip() if ';' in l else ''
                if (mn=='bsr' or tail) and re.fullmatch(r'\w+',cm): tgt_=cm
                elif a:
                    rg=a[0].strip('@')
                    for x in reversed(out[:out.index(l)]):
                        mm=re.match(r'[0-9a-f]{8} [0-9a-f]{4}\s+mov\.l\s+@\([^)]*,pc\),%s\s*;\s*=[0-9a-f]{8}\s+(\w+)'%rg,x)
                        if mm: tgt_=mm.group(1); break
                        if re.search(r',\s*%s\s*(;|$)'%rg,x.split(';')[0]+';'): break
                sub=callee_arity(tgt_) if tgt_ and tgt_!=fname else None
                if HELPER_OF.get(tgt_,tgt_) in HELPERS: sub=None      # a runtime helper takes r0-r2: the registers it saves and restores are not arguments passed on to it
                if tgt_ and sub:
                    for i in range(min(sub[0],4)):        # r4-r7 only: further arguments are on the stack
                        if 'r%d'%(4+i) not in wrote|slot_w: maxi=max(maxi,i)
                    for i in range(min(sub[1],8)):
                        if 'fr%d'%(4+i) not in wrote|slot_w: maxf=max(maxf,i)
                elif not tgt_:
                    touched=set(re.findall(r'\b(r[4-7])\b',' '.join(x.split(';')[0] for x in out)))
                    for i in range(4):
                        if 'r%d'%(4+i) not in wrote|slot_w and 'r%d'%(4+i) not in touched: maxi=max(maxi,i)
            if clobber:                      # the instruction after a call's delay slot: the call has now happened
                clobber-=1
                if not clobber: wrote.update(['r4','r5','r6','r7']+['fr%d'%i for i in range(4,12)])
            if mn in ('jsr','bsr') and HELPER_OF.get(tgt_,tgt_) not in HELPERS and not (tgt_ and tgt_!=fname and keeps_args(tgt_)):
                clobber=1; early=early or (maxi<0 and maxf<0)      # (nor does a leaf that writes none of r4-r7: Crazy Taxi kdSetSetCondition masks interrupts first, then reads its four arguments)      # (a compiler runtime helper works in r0-r3: the arguments are still there after it. Zombie Revenge syRtcDateToCount copies a table with _quick_evn_mvn, then reads r4 and r5: it counted 0 arguments and its callers were generated passing none) not yet: the delay slot runs before the call and can still read an argument (Zombie Revenge ADXT_Stop)
            if mn=='rts': after_ret=2
        if early and maxi<0 and not scratch:      # (an error print under an `if`) from one every path makes: the liveness of the code decides.
            er=entry_reads(fname)                # Crazy Taxi kdSetSetCondition -> mpdrv_set_setcond: a debug print on one branch, the four
            if er:                               # arguments passed on untouched on the other; it counted 0 and pdVibStart called it with nothing
                maxi=max([int(r_[1:])-4 for r_ in er if re.fullmatch(r'r[4-7]',r_)]+[maxi])
        res=(basei+1,0) if scratch else (maxi+1,maxf+1)      # (Zombie Revenge FUN_0c0e3550 stores r0-r15 and fr0-fr15 into the buffer in r4: 1 argument, not 4 and 8 floats)
    except _PassThrough as e:
        res=None
        if e.args and e.args[0] and e.args[0]!=fname:
            _ARITY[fname]=None           # a cycle reads as unknown
            res=callee_arity(e.args[0])
        unresolved=res is None           # a table jump (the target is read from memory) or a target of unknown arity
    except Exception:
        res=None
    _SCAN[fname]=UNRESOLVED_PT if unresolved else res
    try:
        if _SCAN_SAVE:                      # off while tools/9-runtime/survey.py reads: it writes nothing in the project
            os.makedirs('state',exist_ok=True)
            json.dump(_SCAN,open(_SCAN_FILE+'.tmp','w')); os.replace(_SCAN_FILE+'.tmp',_SCAN_FILE)
    except Exception: pass
    return _combine_def(fname,res,unresolved)

_SDKAR={}
def sdk_arity(fname):
    """(integer, float) parameters the SDK's own source declares for a library function (sdk-source/<name>.c), or None. The library's
    declaration is what the function takes: the scan of its code also counts registers it only passes on (a `(void)` server was counted
    as taking three, and its callers passed three registers they never set)."""
    if fname in _SDKAR: return _SDKAR[fname]
    res=None
    try:
        txt=open(os.path.join('sdk-source',fname+'.c'),errors='replace').read()
        m=re.search(r'^[A-Za-z_][\w \t\*]*?\b%s\s*\(([^;{)]*)\)\s*\{?\s*$'%re.escape(fname),txt,re.M)
        if m:
            ps=[x.strip() for x in m.group(1).split(',') if x.strip() and x.strip()!='void']
            isf=lambda x:'*' not in x and re.match(r'(?:const\s+)?(?:float|Float|Float32|double)\b',x) is not None
            res=(sum(1 for x in ps if not isf(x)),sum(1 for x in ps if isf(x)))
            if res[0]>4 or res[1]>8: res=None                  # stack arguments: the scan's count is kept
    except (IOError,OSError):
        res=None
    _SDKAR[fname]=res
    return res
def _combine_def(fname,res,unresolved=False):
    s=sdk_arity(fname)
    if s is not None:                       # the library's own declaration
        _ARITY[fname]=s
        return s
    if unresolved and not res:              # a pass-through of unknown arity stays unknown: its own definition in src/ is a (void) the
        _ARITY[fname]=None                  # generator wrote for the same reason, and taking it as the arity drops the caller's arguments
        return None                         # (gdFsEntryErrFuncAll, gdFsOpenRange: jmp through the file system's table)
    d=def_used_arity(fname)                 # the function's own definition: the parameters its body uses (placeholders it never uses are not arguments)
    if d and res:
        res=(max(res[0],d[0]),max(res[1],d[1]))
    elif d:
        res=d
    _ARITY[fname]=res
    return res

_USED=None
def def_used_arity(fname):
    """(integer, float) parameters of the function's definition in src/ up to the last one its body uses, by position (a4 unused and a5
    used is still two), or None. A generated definition keeps placeholder parameters the body never uses (`void lock(int a4, int a5)`
    that reads neither): taken as arguments, every caller passed registers it never set, and the scan passed them on to the callers'
    callers."""
    global _USED
    if _USED is None:
        _USED={}
        for f in layout.c_files():
            txt=open(f,errors='replace').read()
            structs=set(re.findall(r'typedef\s+struct\s*\w*\s*\{[^{}]*\}\s*(\w+)\s*;',txt))|{'Stk%d'%k for k in range(1,65)}
            for m in re.finditer(r'^[A-Za-z_][\w \*]*?\b(\w+)\s*\(([^;{)]*)\)\s*\n\{',txt,re.M):
                if m.group(1) in _USED: continue
                depth=0; j=m.end()-1
                for j in range(m.end()-1,len(txt)):
                    if txt[j]=='{': depth+=1
                    elif txt[j]=='}':
                        depth-=1
                        if not depth: break
                body=txt[m.end():j]
                ps=[x.strip() for x in m.group(2).split(',') if x.strip() and x.strip()!='void' and not (x.split()[0] in structs and '*' not in x)]
                ni=nf=0; ki=kf=0
                for x in ps:
                    isf=x.startswith('float') and '*' not in x
                    nm=re.findall(r'(\w+)\s*(?:\[[^\]]*\])?$',x)
                    used=bool(nm) and re.search(r'\b%s\b'%re.escape(nm[0]),body) is not None
                    if isf:
                        kf+=1
                        if used: nf=kf
                    else:
                        ki+=1
                        if used: ni=ki
                _USED[m.group(1)]=(ni,nf)
    return _USED[fname] if fname in _USED else def_arity(fname)      # no body read (a definition known only by its parameters): all of them

_DEFS=None
def def_arity(fname):
    """(integer, float) parameters of the function's definition in src/, or None."""
    global _DEFS
    if _DEFS is None:
        _DEFS={}
        for f in layout.c_files():
            txt=open(f,errors='replace').read()
            structs=set(re.findall(r'typedef\s+struct\s*\w*\s*\{[^{}]*\}\s*(\w+)\s*;',txt))|{'Stk%d'%k for k in range(1,65)}
            for m in re.finditer(r'^[A-Za-z_][\w \*]*?\b(\w+)\s*\(([^;{)]*)\)\s*\n\{',txt,re.M):
                ps=[x.strip() for x in m.group(2).split(',') if x.strip() and x.strip()!='void' and not (x.split()[0] in structs and '*' not in x)]      # a structure by value goes on the stack
                _DEFS.setdefault(m.group(1),(sum(1 for x in ps if not (x.startswith('float') and '*' not in x)),sum(1 for x in ps if x.startswith('float') and '*' not in x)))      # a float pointer is an integer argument
    return _DEFS.get(fname)

_DEFSR=None
def def_struct_ret(fname):
    """Words of the structure a function's definition in src/ returns by value (`Stk3 vecMake(...)` is 3), or 0."""
    global _DEFSR
    if _DEFSR is None:
        _DEFSR={}
        for f in layout.c_files():
            for m in re.finditer(r'^Stk(\d+)\s+(\w+)\s*\([^;{)]*\)\s*\n\{',open(f,errors='replace').read(),re.M):
                _DEFSR.setdefault(m.group(2),int(m.group(1)))
    return _DEFSR.get(fname,0)

_DEFSW=None
def def_stack_words(fname):
    """Words a function's definition in src/ takes from the stack as a leading structure by value (`Stk4 s` is 4), or 0."""
    global _DEFSW
    if _DEFSW is None:
        _DEFSW={}
        for f in layout.c_files():
            txt=open(f,errors='replace').read()
            for m in re.finditer(r'^[A-Za-z_][\w \*]*?\b(\w+)\s*\(([^;{)]*)\)\s*\n\{',txt,re.M):
                w=[int(k.group(1)) for x in m.group(2).split(',') for k in [re.match(r'\s*Stk(\d+)\s+\w+\s*$',x)] if k]
                if w: _DEFSW.setdefault(m.group(1),w[0])
    return _DEFSW.get(fname,0)

_DEFTOT=None
def def_stack_total(fname):
    """Every word a function's definition in src/ takes from the stack: its structures by value and its integers past r4-r7 (floats
    past fr11 too), in any order (winPartsPut: four ints, Stk3, int is 4). 0 when it has no definition."""
    global _DEFTOT
    if _DEFTOT is None:
        _DEFTOT={}
        for f in layout.c_files():
            txt=open(f,errors='replace').read()
            for m in re.finditer(r'^[A-Za-z_][\w \*]*?\b(\w+)\s*\(([^;{)]*)\)\s*\n\{',txt,re.M):
                ni=nf=w=0
                for x in m.group(2).split(','):
                    x=x.strip(); k=re.match(r'Stk(\d+)\s+\w+$',x)
                    if not x or x=='void': continue
                    if k: w+=int(k.group(1))
                    elif re.match(r'(float|double)\b',x) and '*' not in x:
                        nf+=1; w+=1 if nf>8 else 0
                    else:
                        ni+=1; w+=1 if ni>4 else 0
                _DEFTOT.setdefault(m.group(1),w)
    return _DEFTOT.get(fname,0)


_DEFSK=None
def def_stack_kinds(fname):
    """The kinds of the words a function's definition in src/ takes from the stack, in order: 'i' an integer past r4-r7, 'f' a float
    past fr11 (`int a4..a10, float f4..f12` is iii and f), None when it has no definition or takes a structure by value."""
    global _DEFSK
    if _DEFSK is None:
        _DEFSK={}
        for f in layout.c_files():
            txt=open(f,errors='replace').read()
            for m in re.finditer(r'^[A-Za-z_][\w \*]*?\b(\w+)\s*\(([^;{)]*)\)\s*\n\{',txt,re.M):
                ni=nf=0; ks=[]; ok=True
                for x in m.group(2).split(','):
                    x=x.strip()
                    if not x or x=='void': continue
                    if re.match(r'Stk\d+\s+\w+$',x): ok=False; break
                    if re.match(r'(float|double)\b',x) and '*' not in x:
                        nf+=1
                        if nf>8: ks.append('f')
                    else:
                        ni+=1
                        if ni>4: ks.append('i')
                if ok: _DEFSK.setdefault(m.group(1),ks)
    return _DEFSK.get(fname)


def int_stack_words(fname):
    """Plain int words a callee takes past r4-r7: what its code reads above its frame (callee_stack_words), else what its definition in
    src/ declares past the fourth integer parameter (`int a4, ..., int a7, int a8` is 1). 0 for a definition taking a `Stk` structure
    (def_stack_words covers it)."""
    if def_stack_words(fname): return 0
    d=def_arity(fname)
    return callee_stack_words(fname) or (max(0,d[0]-4) if d else 0)


def variadic_seen(types): return '...' in types
def isfp(v): return isinstance(v,tuple) and v[0]=='fpend'      # a float kept on the pending stack
STACKY=('stack','read r15','addr of local','fpush','addr loop variable','ex (\'addr\'')
FLATTY=('flow braf','bloat','unstructured','too long','stack pointer differs','loop exits','recursion','stack local in a loop')
def run(name,passthru=False):
    """The first reading keeps the stack as symbolic values; when that fails on the stack, the whole frame becomes a C array
    (narrow accesses, locals changed in loops, addresses of locals and reads of unwritten slots are then plain memory). When the
    control flow has no if / while form (arms meeting at different joins, loops entered from a jump table, paths that multiply), the
    function is written flat: a label per block, every register a variable, goto between blocks.
    A trampoline whose target its code does not name (unresolved_thunk: a jump through a table) is read as passing its arguments on:
    written `(void)`, it handed nothing to its target and the arguments of its callers stopped there."""
    _FLOATRET.clear()
    if not passthru and unresolved_thunk(name): passthru=True
    if name in SPANS:                       # a trampoline to a variadic routine has no C form (classify.variadic_trampoline)
        import classify
        if classify.variadic_trampoline(BIN,BASE,SPANS[name][0],SPANS[name][1],{v[0]:v[1] for v in SPANS.values()}) is not None:
            raise Skip('a trampoline to a routine that reads a variable number of stack words: no C form')
    form=os.environ.get('GEN_FORM','')      # 'flat' or 'structured' forces one form (tools/7-reduction/shrink.py compiles both and keeps the smaller)
    if form=='flat':
        for _ in range(10):
            try: return _run(name,passthru,True,True)
            except Conflict as e: _CONFLICTS.add(e.fname)
            except Restart: continue
        raise Skip('proto conflict: %s'%', '.join(sorted(_CONFLICTS)))
    for _ in range(4):
        try:
            c_=_run_structured(name,passthru)
            if form=='structured': return c_
            shared=_SHARE[2]
            # arms that meet at different joins are written once per path: when that makes the text much longer than the
            # flat form (each block once), the flat form compiles far smaller (pedSpawn: 26,328 bytes structured, 676 flat)
            try:
                f_=_run(name,passthru,True,True)
                if len('\n'.join(map(str,c_.stmts)))>2*len('\n'.join(map(str,f_.stmts))): return f_
            except Exception: f_=None
            if shared and f_ is not None:
                # the nodes written once (share_join) made the structured text shorter: the choice of form stays the one the text
                # with every path written out gives (the flat form is the original's own blocks, the flags of the shared nodes cost more)
                on_=_SHARE[0]; _SHARE[0]=False
                try:
                    try: c0=_run_structured(name,passthru)
                    except Skip: return f_
                    except (Restart,RecursionError): return f_
                    if len('\n'.join(map(str,c0.stmts)))>2*len('\n'.join(map(str,f_.stmts))): return f_
                finally: _SHARE[0]=on_
            return c_
        except Restart: continue
        except RecursionError: break
        except Skip as e:
            if not any(k in str(e) for k in FLATTY): raise
            break
    for _ in range(10):
        try: return _run(name,passthru,True,True)
        except Conflict as e: _CONFLICTS.add(e.fname)
        except Restart: continue        # two sites give one callee different arguments: a cast at every site
    raise Skip('proto conflict: %s'%', '.join(sorted(_CONFLICTS)))
def _run_structured(name,passthru=False):
    _CONFLICTS.clear(); _IJOIN[0]=False
    for _ in range(10):
        try:
            try: return _run(name,passthru,False)
            except Skip as e:
                if not any(k in str(e) for k in STACKY): raise
            return _run(name,passthru,True)
        except Conflict as e: _CONFLICTS.add(e.fname)
        except Skip as e:
            if 'too long' in str(e) and not _IJOIN[0]: _IJOIN[0]=True; continue
            raise
    raise Skip('proto conflict: %s'%', '.join(sorted(_CONFLICTS)))
_ENDS_OK=('rts','rte','bra','braf','jmp','jsr','bsr','bsrf')      # a body may end here (a call that never returns included)
_BRANCHES=('bra','bt','bf','bt/s','bf/s')
def tail_region(t,own_end=0):
    """The instructions a branch to t runs in another function (a shared tail longer than an epilogue: Power Stone FUN_0c0fd240 ->
    0C0FC870, the rest of FUN_0c0fc812): every instruction control flow reaches from t, with the code lower in that function that a
    branch of the tail goes back to, within the host's listed range and at most 0x600 bytes around t. A set of addresses; None when
    the flow reaches no return or jump, or when t starts like a function (a register push: an entry the listing lacks, which the
    check that names the host refuses, as before)."""
    import shdis
    rd=lambda x: struct.unpack_from('<H',BIN,x-BASE)[0]
    if (rd(t)&0xFF0F)==0x2F06 or rd(t)==0x4F22: return None
    sp=sorted((v[0],v[0]+v[1]) for v in SPANS.values() if isinstance(v,tuple) and len(v)==2 and isinstance(v[0],int))
    host=[(s,e) for s,e in sp if s<=t<e]
    if host:
        lo,hi=host[0]
    else:
        # in no listed function: either the caller's own code just past its listed end, before the next entry (a size too short: the
        # guard refuses it), or code no entry owns beyond other functions, a tail in a gap (followed, between the entries around it)
        nxt=[s for s,e in sp if s>=own_end]
        if own_end and (not nxt or t<nxt[0]): return None
        lo=max([e for s,e in sp if e<=t] or [t-0x600]); hi=min([s for s,e in sp if s>t] or [t+0x600])
    lo=max(lo,t-0x600); hi=min(max(hi,t+0x20),t+0x600)
    entries=[t]; reach=set(); done=set()
    while entries:
        a=entries.pop()
        if a in done: continue
        done.add(a)
        r=shdis.reachable(BIN,BASE,a,hi)
        reach|=r
        for pc in r:
            d=shdis.decode(rd(pc),pc)
            if d[3] is not None and d[0].split()[0] in ('bra','bt','bf','bt/s','bf/s') and lo<=d[3]<hi and d[3] not in reach: entries.append(d[3])
    if not reach or not any(rd(pc)==0x000B or (rd(pc)&0xF0FF)==0x402B for pc in reach): return None
    return reach
def listed_size_guard(name,ins):
    """Skip a function whose listed size is shorter than its code (tools/1-2-baseline/checksizes.py names them: the sweep stopped at a
    literal pool in the middle of the body, and the code after it is outside the size). Read to the listed end, such a body gives C
    that stops where the listing does: a path that runs off the end becomes `return r0`, a branch past it a return too (Power Stone
    vmsfs_mount2: the call after the pool left out, the base address in r0 returned). Two cases, each skipped with the reason:
    a branch to an address outside the body that is no function's entry (and no epilogue or `B` body added to it above), and a body
    whose last instruction is no return or jump while the address after it is no function's entry (falling into the next function
    is a tail call, written as one)."""
    if not ins: return
    pcs={x[2] for x in ins}
    # only what control flow reaches from the entry is a branch of the function (shdis.reachable): a constant after the return, or a
    # table word, that decodes as a `bra` far away is data. A listing whose first address is not the entry (parts read on their own)
    # is judged whole, as before
    sp0=SPANS.get(name)
    code=shdis.reachable(BIN,BASE,sp0[0],sp0[0]+sp0[1]) if sp0 and sp0[0] in pcs and BASE<=sp0[0] and sp0[0]+sp0[1]<=BASE+len(BIN) else None
    for mn,ops,pc in ins:
        if mn not in _BRANCHES or not ops: continue
        if code is not None and sp0[0]<=pc<sp0[0]+sp0[1] and pc not in code: continue
        t=gen_cfg.target_of(ops)
        if t is None or t in pcs or canon(t) in FUNCS: continue
        if inside_of(t) is not None: continue      # into the middle of another listed function: the check that names that host refuses it
        raise Skip('branch past the listed size: %x -> %x (size of %s may be short, tools/1-2-baseline/checksizes.py)'%(pc,t,name))
    # the listed code: what lies in [start, start + size), plus the delay slot at the end; what was added to it (an epilogue branched to, a
    # `B` body) is another run and must not hide where this one ends. A pool in the middle leaves gaps, so no run of consecutive addresses
    sp=SPANS.get(name)
    run=[x for x in ins if sp[0]<=x[2]<=sp[0]+sp[1]] if sp else list(ins)
    if not run: return
    nxt=run[-1][2]+2
    body=list(run)
    while len(body)>1 and (body[-1][0].startswith('.') or (body[-1][0]=='nop' and body[-1][2]>body[-2][2])): body.pop()      # a literal pool inside the listed size; padding after the return's delay slot (or the slot itself, a nop)
    last=body[-1]
    if len(body)>1 and body[-2][0] in _ENDS_OK and body[-2][2]+2==last[2]: return      # the last instruction is the delay slot of a return or jump
    if last[0] in _ENDS_OK: return
    if canon(nxt) in FUNCS: return
    raise Skip('runs off the end of its listed size at %x: the next address is no function (size of %s may be short, tools/1-2-baseline/checksizes.py)'%(nxt,name))
def _run(name,passthru=False,frame=False,flat=False):
    out=_listing('--func',name)[2:]
    ins=[]
    for l in out:
        m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
        if m: ins.append((m.group(3),m.group(4),int(m.group(1),16)))
    if ins and ins[-1][0] in ('bra','bsr','jsr','jmp','rts','braf','bsrf','bt/s','bf/s'):      # a function whose size stops at its last branch: the delay slot is the next instruction in the binary
        nxt=ins[-1][2]+2
        for l in _listing('%x'%nxt,'%x'%(nxt+2)):
            m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
            if m and int(m.group(1),16)==nxt: ins.append((m.group(3),m.group(4),nxt)); break
    if ins:      # a branch into another function's epilogue or tail (sh4sim.shared_epilogue, tail_region): its instructions are this function's own ending
        lo_,hi_=ins[0][2],ins[-1][2]; seen_=set(); k_=0
        while k_<len(ins):      # the appended code is read for branches out of the function too
            mn_,ops_,pc_=ins[k_]; k_+=1
            t_=gen_cfg.target_of(ops_) if mn_ in ('bra','bt','bf','bt/s','bf/s') and ops_ else None
            if t_ is None or lo_<=t_<=hi_ or t_ in seen_ or t_ in FUNCS or any(x[2]==t_ for x in ins): continue
            e_=sh4sim.shared_epilogue(lambda x: struct.unpack_from('<H',BIN,x-BASE)[0],t_)
            if e_:
                wlo,whi=t_,e_; keep_=lambda pc,t_=t_,e_=e_: t_<=pc<e_
            else:
                rg_=tail_region(t_,hi_+4)
                if not rg_: continue
                have_={x[2] for x in ins}; wlo,whi=min(rg_),max(rg_)+4
                keep_=lambda pc,rg_=rg_,have_=have_: pc in rg_ and pc not in have_
            seen_.add(t_)
            for l in _listing('%x'%wlo,'%x'%whi):
                m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
                if m and keep_(int(m.group(1),16)): ins.append((m.group(3),m.group(4),int(m.group(1),16)))
    if ins and name in BODY:      # a body laid out before the entry (functions.txt `B`: a loop entered at its test): this function's own code
        b0_,b1_=BODY[name]; have_={pc_ for _,_,pc_ in ins}
        for l in _listing('%x'%b0_,'%x'%b1_):
            m=re.match(r'([0-9a-f]{8}) ([0-9a-f]{4})\s+(\S+)\s*(.*)',l)
            if m and b0_<=int(m.group(1),16)<b1_ and int(m.group(1),16) not in have_: ins.append((m.group(3),m.group(4),int(m.group(1),16)))
    listed_size_guard(name,ins)
    c=Ctx(name); c.nemit=0; c.emit_limit=10**9 if flat else 6*(SPANS.get(name,(0,0))[1]//2)+300; c.sz=False; c.XF={}; c.swapped=False; c.in_prologue=True; c.psaves=0; c.T=None; c.blocks=[c.stmts]; c.stack={}; c.protos={}; c.ncalls=0; c.ncalls_to={}; c.pcalls=0; c.argvars={}; c.tail=None; c.pt=passthru; c.start_pc=ins[0][2] if ins else 0
    TY={'l':('int',4),'w':('short',2),'b':('signed char',1)}
    def addr_expr(base,off):
        # base: value; off: int or value
        b=base
        if isint(b) and isint(off): return ('const',(b+off)&M)
        if isinstance(b,tuple) and b[0]=='addr': raise Skip('addr')
        return ('expr','(%s + %s)'%(ex(b),ex(off)))
    def pool(ad,n):
        # a read at a constant address inside this function's own code is a literal pool or table (a `mova` result): fold it
        sp=SPANS.get(c.name)
        if ad[0]=='const' and sp and sp[0]<=ad[1] and ad[1]+n<=ENDS.get(c.name,sp[0]+sp[1]): return ad[1]
    def load(sz,ad):
        pa=pool(ad,TY[sz][1])
        if pa is not None:
            if sz=='l': return rd32(pa)
            v=int.from_bytes(BIN[pa-BASE:pa-BASE+TY[sz][1]],'little'); h=1<<(8*TY[sz][1]-1)
            return ((v^h)-h)&M
        t='t%d'%c.ntemp; c.ntemp+=1
        ty=TY[sz][0]
        if ad[0]=='const': c.blocks[-1].append('%s %s = *(%s%s *)0x%X;'%('int',t,'volatile ' if is_device_addr(ad[1]) else '',ty,ad[1])); c.mem_addrs.append(('c',ad[1]))      # a device register: volatile, or the compiler may read it after a later one
        else: c.blocks[-1].append('int %s = *(%s *)(%s);'%(t,ty,ad[1])); c.mem_addrs.append(('e',ad[1]))
        return ('e',t)
    def store(sz,ad,val):
        T={'l':'unsigned int','w':'unsigned short','b':'unsigned char'}[sz]
        v=ex(val)
        if ad[0]=='const': c.blocks[-1].append('*(%s%s *)0x%X = %s;'%('volatile ' if is_device_addr(ad[1]) else '',T,ad[1],v)); c.mem_addrs.append(('c',ad[1]))
        else: c.blocks[-1].append('*(%s *)(%s) = %s;'%(T,ad[1],v)); c.mem_addrs.append(('e',ad[1]))
    def pend_gap():      # bytes of frame made below the pushed words still pending (0 when they are at SP)
        po=getattr(c,'pend_off',None)
        return po[1] if po and po[0]==len(c.pend) else 0
    def held(v):
        """A pushed word read back into a register. A word carried across a block is the expression that reads its frame cell
        (`*(int *)((int)stk + 28)`); in a register it must be the value it had when it was read, not the cell read again where the register
        is used: a store into that cell in between (the sum pushed again) changed what the use would read, and the addend was counted
        twice (selPortsExec, Virtua Tennis)."""
        if isinstance(v, tuple) and len(v) == 2 and v[0] == 'e' and isinstance(v[1], str) and v[1].startswith('*(int *)(') and not isfp(v):
            t = 't%d' % c.ntemp; c.ntemp += 1
            c.blocks[-1].append('int %s = %s;' % (t, v[1]))
            return ('e', t)
        return v
    def fload(ad):
        pa=pool(ad,4)
        if pa is not None: return rd32(pa)
        t='u%d'%c.ntemp; c.ntemp+=1
        if ad[0]=='const': c.blocks[-1].append('float %s = *(float *)0x%X;'%(t,ad[1])); c.mem_addrs.append(('c',ad[1]))
        else: c.blocks[-1].append('float %s = *(float *)(%s);'%(t,ad[1])); c.mem_addrs.append(('e',ad[1]))
        return ('e',t)
    def fstore(ad,val):
        if ad[0]=='const': c.blocks[-1].append('*(float *)0x%X = %s;'%(ad[1],fx(val))); c.mem_addrs.append(('c',ad[1]))
        else: c.blocks[-1].append('*(float *)(%s) = %s;'%(ad[1],fx(val))); c.mem_addrs.append(('e',ad[1]))
    def parse_mem(s):
        s=s.strip()
        m=re.match(r'@\(0x[0-9a-f]+,pc\)',s)
        if m: return ('pc',)
        m=re.match(r'@\((\d+),(r\d+)\)$',s)
        if m: return ('disp',int(m.group(1)),m.group(2))
        m=re.match(r'@\((\d+),gbr\)$',s)
        if m: return ('gbr',int(m.group(1)))
        m=re.match(r'@\(r0,(r\d+)\)$',s)
        if m: return ('r0',m.group(1))
        m=re.match(r'@(r\d+)$',s)
        if m: return ('ind',m.group(1))
        m=re.match(r'@(r\d+)\+$',s)
        if m: return ('post',m.group(1))
        m=re.match(r'@-(r\d+)$',s)
        if m: return ('pre',m.group(1))
        raise Skip('mem '+s)
    def memaddr(mm):
        k=mm[0]
        if k=='disp': return addr_expr(c.gi(mm[2]),mm[1])
        if k=='r0': return addr_expr(c.gi(mm[1]),c.gi('r0'))
        if k=='ind': return addr_expr(c.gi(mm[1]),0)
        if k=='gbr':                                     # GBR-relative: the base register through the SDK's own intrinsic
            c.protos['_builtin_get_gbr']=()
            return ('expr','((int)_builtin_get_gbr() + %d)'%mm[1])
        raise Skip('memaddr')
    def div1_lines(rv,dv,tv,mv,qv):
        """The C of one divide step on the architecture's state: rv the remainder register, dv the divisor, tv the T bit, mv and qv the M and Q
        variables. Q is the carry of the add or subtract xor the new Q xor M (the manual's four cases are that one rule)"""
        o_=fresh(False); t0_=fresh(False); t1_=fresh(False)
        return ['int %s = %s;'%(o_,qv),
                '%s = (int)((unsigned int)%s >> 31);'%(qv,rv),
                '%s = (int)(((unsigned int)%s << 1) | (unsigned int)%s);'%(rv,rv,tv),
                'int %s = %s;'%(t0_,rv),
                'int %s;'%t1_,
                'if (%s == %s) { %s = (int)((unsigned int)%s - (unsigned int)(%s)); %s = ((unsigned int)%s > (unsigned int)%s); }'%(o_,mv,rv,rv,dv,t1_,rv,t0_),
                'else { %s = (int)((unsigned int)%s + (unsigned int)(%s)); %s = ((unsigned int)%s < (unsigned int)%s); }'%(rv,rv,dv,t1_,rv,t0_),
                '%s = %s ^ %s ^ %s;'%(qv,t1_,qv,mv),
                '%s = (%s == %s);'%(tv,qv,mv)]

    def divrun(i):
        """How many instructions the run of `rotcl X` / `div1 D,R` pairs starting at i takes (four pairs or more, the same registers), 0 when
        there is none: the 32 steps of a division as one loop (tests/test_gen_div1). The text of 32 unrolled steps is 32 times the C."""
        if i+1>=len(ins) or ins[i][0]!='rotcl' or ins[i+1][0]!='div1': return 0
        X=parse_ops(ins[i][1])[0]; dr=parse_ops(ins[i+1][1])
        n=0; j=i
        while j+1<len(ins) and ins[j][0]=='rotcl' and parse_ops(ins[j][1])==[X] and ins[j+1][0]=='div1' and parse_ops(ins[j+1][1])==dr:
            n+=1; j+=2
        if n<4 or len(dr)!=2 or len({X,dr[0],dr[1]})<3: return 0
        if getattr(c,'Mv',None) is None: raise Skip('div1 without div0')
        if c.T is None: raise Skip('no T')
        D_,R_=dr
        xv_=fresh(False); rv_=fresh(False); dv_=fresh(False); tv_=fresh(False); k_=fresh(False)
        emit('int %s = %s;'%(xv_,ex(c.gi(X)))); emit('int %s = %s;'%(rv_,ex(c.gi(R_)))); emit('int %s = %s;'%(dv_,ex(c.gi(D_))))
        emit('int %s = ((%s) ? 1 : 0);'%(tv_,c.T)); emit('int %s;'%k_)
        o_=fresh(False)
        body=['int %s = (int)((unsigned int)%s >> 31);'%(o_,xv_),
              '%s = (int)(((unsigned int)%s << 1) | (unsigned int)%s);'%(xv_,xv_,tv_),
              '%s = %s;'%(tv_,o_)]+div1_lines(rv_,dv_,tv_,c.Mv,c.Qv)
        emit('for (%s = 0; %s < %d; %s++) {\n%s\n}'%(k_,k_,n,k_,'\n'.join('    '+l for l in body)))
        c.R[X]=('e',xv_); c.R[R_]=('e',rv_); setT('(%s != 0)'%tv_,'(%s == 0)'%tv_)
        return 2*n

    def exec1(mn,rawops):
        ops=rawops; com=''
        if ';' in rawops: ops,com=rawops.split(';',1); ops=ops.strip(); com=com.strip()
        a=[x.strip() for x in re.split(r',(?![^(]*\))',ops)] if ops else []
        for _i,_x in enumerate(a):
            if _x=='@(r0,r15)' and isinstance(c.R.get('r0'),int): a[_i]='@(%d,r15)'%c.R['r0']   # a stack slot by a constant in r0
        if mn=='nop': return
        if mn=='rts': return 'rts'
        base=mn.split('.')[0]
        # stack frame handling. c.D is how far r15 is below its value at entry; a slot is named by its distance from the
        # entry value (negative inside the frame, from 0 up the arguments the caller left)
        if mn=='sts.l' and a[0] in ('pr','macl','mach') and a[1]=='@-r15':
            c.D+=4; c.maxD=max(c.maxD,c.D)
            if c.in_prologue: c.psaves+=4      # a saved register: the compiler pushes its own below the frame array
            return
        if mn=='lds.l' and a[0]=='@r15+' and a[1] in ('pr','macl','mach'): c.D-=4; return
        if mn in('mov.l',) and a[0].startswith('r') and a[1]=='@-r15':
            n=int(a[0][1:])
            c.D+=4; c.maxD=max(c.maxD,c.D)
            if n==15 and not c.in_prologue:
                # the stack pointer itself pushed: the address of the frame, the hidden pointer a function returning a structure by value takes
                if not c.frame: raise Skip('stack address of the frame pushed')      # the first reading keeps the stack symbolic: read again with the frame as an array
                c.pend.append(('e','((int)stk + @@F:%d@@)'%(-(c.D-4)))); return
            if c.in_prologue and n>=8: c.psaves+=4
            if (c.in_prologue and n>=8) or (n>=8 and a[0] not in c.R): return      # a callee-saved register saved in the prologue; r4-r7 pushed there are arguments
            v=c.gi(a[0])                       # an argument pushed for the next call (or a value kept for a pop)
            if isinstance(v,tuple) and v[0]=='addr': raise Skip('addr arg')
            if isinstance(v,tuple) and v[0]=='e' and re.fullmatch(r'[tR]\d+',v[1]):
                # a variable the code may assign again before the pop (a loop's register variable): the word holds its value now
                t=fresh(False); emit('int %s = %s;'%(t,v[1])); v=('e',t)
            if c.frame: emit('*(int *)((int)stk + @@F:%d@@) = %s;'%(-c.D,ex(v)))      # in the frame too, as a float push is: a call that reads its
                                                 # structure from the frame at SP reads the word there (hudFadeNearPlayers -> camWorldToView)
            c.pend.append(v); return
        if mn=='fmov.s' and a[0].startswith('fr') and a[1]=='@-r15':
            n=int(a[0][2:])
            c.D+=4; c.maxD=max(c.maxD,c.D)
            if c.in_prologue: c.psaves+=4
            if c.in_prologue or (n>=12 and a[0] not in c.FR): return
            val=c.gf(a[0]); c.pend.append(('fpend',val))      # a float kept for a pop or passed on the stack
            if c.frame: fstore(('expr','((int)stk + @@F:%d@@)'%(-c.D)),val)     # still readable in place (fmov.s @r15,frN)
            else: c.stack[(-c.D,'f')]=val
            return
        if mn=='mov.l' and a[1].startswith('r') and c.pend and (a[0]=='@r15' or re.match(r'^@\((\d+),r15\)$',a[0])):      # a reload of a word pushed before a call that took none of it: the pending push, not memory
            dsp=(0 if a[0]=='@r15' else int(re.match(r'^@\((\d+),r15\)$',a[0]).group(1)))-pend_gap()      # past a frame made below the pushes (a second prologue
                                                 # inside the function: FUN_0c0658f0, Zombie Revenge, read its own local as a pushed register)
            if dsp>=0 and dsp%4==0 and dsp//4<len(c.pend) and not isfp(c.pend[-1-dsp//4]):
                c.R[a[1]]=held(c.pend[-1-dsp//4]); return
        if mn=='mov.l' and a[0]=='@r15+' and a[1].startswith('r'):
            ab=-c.D
            c.D-=4
            if c.pend:
                if isfp(c.pend[-1]):      # a float pushed, popped as an integer: its bits, through the frame word it was pushed to
                    if not c.frame: raise Skip('stack: float popped into integer register')
                    ad_=('expr','((int)stk + @@F:%d@@)'%ab)      # (ab: the depth before this pop)
                    fstore(ad_,c.pend.pop()[1])
                    c.R[a[1]]=('e','*(int *)((int)stk + @@F:%d@@)'%ab)
                else: c.R[a[1]]=held(c.pend.pop())
            elif a[1] in ('r0','r1','r2','r3','r4','r5','r6','r7') and ab<0:      # a word stored to the frame with a plain store and read back by a pop (an argument for a tail call): a load from that slot
                key=(ab,'i')
                if key in c.stack: c.R[a[1]]=c.stack[key]
                elif c.frame: c.R[a[1]]=load('l',('expr','((int)stk + @@F:%d@@)'%ab))
            return
        if mn=='fmov.s' and a[0]=='@r15+' :
            ab=-c.D
            c.D-=4
            if c.pend and isfp(c.pend[-1]): c.FR[a[1]]=c.pend.pop()[1]
            elif int(a[1][2:])<12 and ab<0:          # a float kept across calls that took the pending pushes (cpuDblReceivePos): the push
                if (ab,'f') in c.stack: c.FR[a[1]]=c.stack[(ab,'f')]      # stored it in the frame, read it back there; fr12-fr15 popped
                elif c.frame: c.FR[a[1]]=fload(('expr','((int)stk + @@F:%d@@)'%ab))      # are the epilogue's restores
            return
        if mn in('add','sub') and a[1]=='r15':
            if a[0].startswith('#'): n=int(a[0][1:])
            else:
                v=c.R.get(a[0])
                if isinstance(v,tuple) and v[0]=='e' and v[1] in c.lvconst: v=c.lvconst[v[1]]      # a loop variable the code just set to a constant
                if not isint(v): raise Skip('stack pointer step')
                n=v-(1<<32) if v&0x80000000 else v
                if mn=='sub': n=-n
            if n>0 and n%4==0 and c.pend: del c.pend[len(c.pend)-min(n//4,len(c.pend)):]      # arguments dropped after the call that read them
            if n<0 and c.pend: c.pend_off=(len(c.pend),pend_gap()-n)      # a frame made below pushed words: they are no longer at SP
            c.D-=n; c.maxD=max(c.maxD,c.D); return
        if mn=='mov' and a[0]=='r15':
            if not c.frame: raise Skip('addr of local')
            c.R[a[1]]=('e','((int)stk + @@F:%d@@)'%(-c.D)); return
        if mn=='mov' and a[1]=='r15': raise Skip('stack pointer set')
        m15=re.match(r'@\((\d+),r15\)$',a[1]) if len(a)>1 else None
        m15b=(a[1]=='@r15') if len(a)>1 else False
        if mn in('mov.l','mov.w','mov.b','fmov.s') and (m15 or m15b) and (a[0].startswith('r') or a[0].startswith('fr')):
            off=int(m15.group(1)) if m15 else 0
            ab=off-c.D; isf=a[0].startswith('fr')
            if ab>=0:
                # the callee owns the argument area the caller left: a store there is a write to its own copy of a stack argument
                if mn in ('mov.w','mov.b') and not isf:
                    # part of its own stack argument (a short or a byte; cameraExec, Virtua Tennis): a narrow read back sees the part, a
                    # whole-word read or a copy of the area the word with the part merged in (little-endian)
                    w_=ab&~3; sh_=8*(ab&3); mk_=0xFFFF if mn=='mov.w' else 0xFF
                    if mn=='mov.w' and ab%2: raise Skip('store into the caller frame')
                    pv_=fresh(False); emit('int %s;'%pv_); emit('%s = %s;'%(pv_,ex(c.gi(a[0]))))
                    old_=c.stack.get((w_,'i'))
                    if old_ is None:
                        c.iuse.add(8+w_//4); old_=('s','a%d'%(8+w_//4))
                    wv_=fresh(False); emit('int %s;'%wv_)
                    emit('%s = (%s & ~0x%X) | ((%s & 0x%X) << %d);'%(wv_,ex(old_),mk_<<sh_,pv_,mk_,sh_))
                    c.stack[(w_,'i')]=('e',wv_); c.argvars[(w_,'i')]=wv_
                    c.stack[(ab,'i')]=('e','((%s)%s)'%('short' if mn=='mov.w' else 'signed char',pv_))
                    if c.frame: store(mn[-1],('expr','((int)stk + @@F:%d@@)'%ab),('e',pv_))
                    return
                if ab%4 or mn not in ('mov.l','fmov.s'): raise Skip('store into the caller frame')
                key_=(ab,'f' if isf else 'i'); val_=c.gf(a[0]) if isf else c.gi(a[0])
                var_=c.argvars.get(key_)
                if var_ is None:
                    var_=fresh(isf); c.argvars[key_]=var_; emit('%s %s;'%('float' if isf else 'int',var_))
                emit('%s = %s;'%(var_,fx(val_) if isf else ex(val_)))
                if c.frame:         # the frame array mirrors the caller's words: a copy or a pointer into it reads the new value too (hudSignFirstPut)
                    ad_=('expr','((int)stk + @@F:%d@@)'%ab)
                    if isf: fstore(ad_,('e',var_))
                    else: store('l',ad_,('e',var_))
                c.stack[key_]=('e',var_); return
            val=c.gf(a[0]) if isf else c.gi(a[0])
            if c.frame:
                ad=('expr','((int)stk + @@F:%d@@)'%ab)
                if isf: fstore(ad,val)
                else: store(mn[-1],ad,val)
            else:
                if mn!='mov.l' and mn!='fmov.s': raise Skip('stack narrow')
                c.stack[(ab,'f' if isf else 'i')]=val
            return
        m15=re.match(r'@\((\d+),r15\)$',a[0]) if len(a)>1 else None
        m15b=(a[0]=='@r15') if len(a)>1 else False
        if mn in('mov.l','mov.w','mov.b','fmov.s') and (m15 or m15b) and (a[1].startswith('r') or a[1].startswith('fr')):
            off=int(m15.group(1)) if m15 else 0
            ab=off-c.D; isf=a[1].startswith('fr')
            key=(ab,'f' if isf else 'i')
            if ab>=0 and key in c.stack:                  # a stack argument slot this function wrote earlier
                if isf: c.FR[a[1]]=c.stack[key]
                else: c.R[a[1]]=c.stack[key]
                return
            if ab>=0:
                # an argument the caller passed on the stack
                if not isf and mn in ('mov.w','mov.b'):         # part of a stack argument: the low half or byte of the word the caller left (little-endian)
                    n=8+ab//4; part=ab%4
                    if (mn=='mov.w' and part%2) : raise Skip('stack argument read')
                    c.iuse.add(n)
                    c.R[a[1]]=('e','((%s)(a%d >> %d))'%('short' if mn=='mov.w' else 'signed char',n,8*part)); return
                if isf and mn=='fmov.s' and ab%4==0:        # a float the caller left on the stack: the stack parameter's bits, read as a float
                    n=8+ab//4; c.iuse.add(n); c.FR[a[1]]=('e','*(float *)&a%d'%n); return
                if isf or mn!='mov.l' or ab%4: raise Skip('stack argument read')
                n=8+ab//4
                c.iuse.add(n); c.R[a[1]]=('s','a%d'%n); return
            if c.frame:
                ad=('expr','((int)stk + @@F:%d@@)'%ab)
                if isf: c.FR[a[1]]=fload(ad)
                else: c.R[a[1]]=load(mn[-1],ad)
                return
            if key not in c.stack: raise Skip('stack read')
            if mn=='mov.l' or mn=='fmov.s':
                if isf: c.FR[a[1]]=c.stack[key]
                else: c.R[a[1]]=c.stack[key]
                return
            raise Skip('stack narrow')
        # constant loads
        if mn in('mov.l','mov.w') and re.match(r'@\(0x[0-9a-f]+,pc\)',a[0]):
            if mn=='mov.w':
                m2=re.match(r'=(-?\d+)',com); c.R[a[1]]=int(m2.group(1))&M
            else:
                mm=re.match(r'=([0-9a-fA-F]+)',com); c.R[a[1]]=int(mm.group(1),16)
            return
        if mn=='mova':
            m2=re.match(r'@\((0x[0-9a-f]+),pc\)',a[0]); c.R['r0']=int(m2.group(1),16); return   # the numeric address; reads of it fold in pool()
        if mn=='tas.b':                    # test and set: T = the byte was 0 (SHC's _builtin_tas returns that), and bit 7 is set
            e='_builtin_tas((char *)%s)'%ex(c.gi(a[0].strip('@')))
            c.protos['_builtin_tas']=('char *',)
            setT('(%s != 0)'%e,'(%s == 0)'%e); return
        if mn=='pref':                        # prefetch a cache line: SHC's prefetch(); no effect the check can see
            c.protos['_builtin_prefetch']=('void *',); c.blocks[-1].append('_builtin_prefetch((void *)%s);'%ex(c.gi(a[0].strip('@')))); return
        if mn=='stc' and a[0]=='sr':
            c.R[a[1]]=('srx',0,M,None,sr_mark(c)); return
        # control registers through the SDK's own intrinsics (smachine.h / umachine.h: get_vbr, set_vbr, get_gbr, set_gbr, get_fpscr, set_fpscr)
        if mn=='stc' and a[0] in ('vbr','gbr'):
            nm='_builtin_get_%s'%a[0]; c.protos[nm]=(); t='t%d'%c.ntemp; c.ntemp+=1
            emit('int %s = (int)%s();'%(t,nm)); c.R[a[1]]=('e',t); return      # SHC's own: it returns a pointer
        if mn=='ldc' and a[1] in ('vbr','gbr'):
            nm='_builtin_set_%s'%a[1]; c.protos[nm]=('int',)
            emit('%s((void *)(%s));'%(nm,ex(c.gi(a[0])))); return              # SHC's own: it takes a pointer
        if mn=='sts' and a[0]=='fpscr':
            c.protos['_builtin_get_fpscr']=(); t='t%d'%c.ntemp; c.ntemp+=1
            emit('int %s = _builtin_get_fpscr();'%t); c.R[a[1]]=('e',t); c.fpscr_saved=getattr(c,'fpscr_saved',set())|{t}; return
        if mn=='lds' and a[1]=='fpscr':
            v=c.gi(a[0])
            # only a restore of a value read earlier: the FPU mode the generator tracks (fschg, frchg) is then unchanged at the end
            if isinstance(v,tuple) and v[0]=='e' and v[1] in getattr(c,'fpscr_saved',set()):
                c.protos['_builtin_set_fpscr']=('int',); emit('_builtin_set_fpscr(%s);'%v[1]); return
            # a changed value: fine while the bits the generator tracks (SZ, FR) stay as they are
            mode=(1 if c.sz else 0)|(2 if c.swapped else 0)
            keep=False
            if isint(v): keep=((v>>20)&3)==mode
            elif isinstance(v,tuple) and v[0]=='e':
                mm=re.match(r'^\((t\d+) ([&|]) (0x[0-9A-Fa-f]+)\)$',v[1])
                if mm and mm.group(1) in getattr(c,'fpscr_saved',set()):
                    k=int(mm.group(3),16)
                    kb=(k>>20)&3
                    newmode=(mode&kb) if mm.group(2)=='&' else (mode|kb)
                    keep=(newmode&2)==(mode&2)                         # FR (the bank) must stay; SZ (the move size) follows the write
                    if keep: c.sz=bool(newmode&1)
            sv_=getattr(c,'fpscr_saved',set())      # a value built from the FPSCR read earlier (a merge with a word from memory: the context restore FUN_0c0e35b6)
            merged=bool(sv_) and isinstance(v,tuple) and v[0]=='e' and re.search(r'\b(%s)\b'%'|'.join(sorted(sv_)),v[1]) is not None
            if not keep and not merged and not (isinstance(v,tuple) and v[0]=='e' and re.match(r'^[tu]\d+$',v[1])): raise Skip('lds fpscr not a restore')
            # a value carried in a variable (through a join or a loop): written as it is; the check catches a mode the generator did not follow
            c.protos['_builtin_set_fpscr']=('int',); emit('_builtin_set_fpscr(%s);'%(ex(v))); return
        if mn=='ldc' and a[1]=='sr':
            v=c.gi(a[0])
            if isinstance(v,tuple) and v[0]=='srx' and v[1]==0 and v[2]!=0xFFFFFF0F:
                # SR changed beyond the interrupt mask (the BL bit, the register bank...): the whole word through the SDK's set_cr / get_cr
                # (the bits or-ed in are a constant, or a value the function computed)
                c.protos['_builtin_set_cr']=('int',); c.protos['_builtin_get_cr']=()
                val='(%s & 0x%X)'%(sr_read(c,v),v[2]) + ((' | 0x%X'%v[3] if isint(v[3]) else ' | (%s)'%ex(v[3])) if v[3] else '')
                c.blocks[-1].append('_builtin_set_cr(%s);'%val); c.sr_epoch=getattr(c,'sr_epoch',0)+1; return
            if not(isinstance(v,tuple) and v[0]=='srx' and v[1]==0 and v[2]==0xFFFFFF0F): raise Skip('ldc sr not set_imask')
            V=0 if v[3] is None else v[3]
            arg='0x%X'%((V&0xF0)>>4) if isint(V) else '((unsigned int)%s >> 4)'%ex(V)
            if isint(V) and V&~0xF0: raise Skip('ldc sr not set_imask')
            c.protos['_builtin_set_imask']=('int',)
            c.blocks[-1].append('_builtin_set_imask(%s);'%arg); c.sr_epoch=getattr(c,'sr_epoch',0)+1; return
        if mn=='mov' and a[0].startswith('#'): c.R[a[1]]=int(a[0][1:])&M; return
        if mn=='mov' and a[0].startswith('r'): c.R[a[1]]=c.gi(a[0]); return
        if mn in ('xor','sub','subc') and len(a)==2 and a[0]==a[1] and re.fullmatch(r'r\d+',a[0]):
            # a register combined with itself: 0, or -T for subc (SHC's `subc r0,r0; add #1,r0` is 1 - T), whatever it held. The register
            # is not read: a function ending that way stopped on "read r0" (tests/test_gen_selfclear). subc leaves T as it was
            if mn=='subc':
                if c.T is None: raise Skip('no T')
                t_=fresh(False); emit('int %s = (%s) ? -1 : 0;'%(t_,c.T)); c.R[a[1]]=('e',t_)
            else:
                c.R[a[1]]=0
            return
        if mn=='add' and a[0].startswith('#'):
            v=c.gi(a[1])
            if isinstance(v,tuple) and v[0]=='addr': raise Skip('addr')
            c.R[a[1]]=iop('add',v,int(a[0][1:])&M if int(a[0][1:])>=0 else int(a[0][1:])&M); return
        if mn in('add','sub','and','or','xor') and a[0].startswith('r'):
            x=c.gi(a[1]); y=c.gi(a[0])
            for v in (x,y):
                if isinstance(v,tuple) and v[0]=='addr': raise Skip('addr')
            c.R[a[1]]=iop(mn,x,y); sr_get_fin(c,a[1]); return
        if mn in('and','or','xor') and a[0].startswith('#'):
            v=c.gi(a[1]); c.R[a[1]]=iop(mn,v,int(a[0][1:])&0xff); sr_get_fin(c,a[1]); return
        if mn in ('not','neg'): c.R[a[1]]=iop(mn,c.gi(a[0])); return
        if mn in ('mul.l','muls.w','mulu.w'):
            x=c.gi(a[0]); y=c.gi(a[1])
            cast={'mul.l':'int','muls.w':'short','mulu.w':'unsigned short'}[mn]
            c.macl=('e','((%s)%s * (%s)%s)'%(cast,ex(y),cast,ex(x))) if mn!='mul.l' else ('e','(%s * %s)'%(ex(y),ex(x))); return
        if mn=='sts' and a[0]=='pr': c.R[a[1]]=('prsave',); return      # the return address kept in a register for after the calls
        if mn=='lds' and a[1]=='pr':
            if c.R.get(a[0])!=('prsave',): raise Skip('lds %s,pr of something that is not the saved pr'%a[0])
            return
        if mn=='sts' and a[0]=='macl':
            if getattr(c,'macl',None) is None: raise Skip('macl')
            c.R[a[1]]=c.macl; return
        if mn in ('shll','shal'):         # T = the bit shifted out (bit 31): a later bt, bf, rotcl, addc or movt reads it
            v=c.gi(a[0]); t_=fresh(False); emit('int %s = (int)(((unsigned int)%s) >> 31);'%(t_,ex(v)))
            c.R[a[0]]=(v<<1)&M if isint(v) else ('e','(%s << 1)'%ex(v)); setT('(%s != 0)'%t_,'(%s == 0)'%t_); return
        if mn in('shll2','shll8','shll16'):
            n={'shll2':2,'shll8':8,'shll16':16}[mn]; v=c.gi(a[0]); c.R[a[0]]=(v<<n)&M if isint(v) else ('e','(%s << %d)'%(ex(v),n)); return
        if mn in('shlr','shlr2','shlr8','shlr16'):
            n={'shlr':1,'shlr2':2,'shlr8':8,'shlr16':16}[mn]; v=c.gi(a[0])
            if isinstance(v,tuple) and v[0]=='srx':
                if v[3] is not None: raise Skip('sr shift')
                c.R[a[0]]=('srx',v[1]+n,v[2]>>n,None); sr_get_fin(c,a[0]); return
            if n==1:                       # T = the bit shifted out (bit 0)
                t_=fresh(False); emit('int %s = (int)(((unsigned int)%s) & 1);'%(t_,ex(v))); setT('(%s != 0)'%t_,'(%s == 0)'%t_)
            c.R[a[0]]=(v>>n) if isint(v) else ('e','((unsigned int)%s >> %d)'%(ex(v),n)); return
        if mn in ('shad','shld'):
            m=c.gi(a[0]); v=c.gi(a[1]); sg=mn=='shad'
            if isint(m):
                n=m-(1<<32) if m&0x80000000 else m
                if n>=0: c.R[a[1]]=(v<<(n&31))&M if isint(v) else ('e','(%s << %d)'%(ex(v),n&31))
                elif (-n)&31:
                    k=(-n)&31
                    c.R[a[1]]=('e','((%s)%s >> %d)'%('int' if sg else 'unsigned int',ex(v),k))
                    if isint(v): c.R[a[1]]=((((v^0x80000000)-0x80000000)>>k)&M) if sg else (v>>k)
                else: c.R[a[1]]=('e','((int)%s >> 31)'%ex(v)) if sg else 0
            else:
                # a shift by a register: SHC compiles `y << x` to one shad (int y) or shld (unsigned y), whose meaning for a negative count
                # (a right shift, zero or the sign past 31) is the hardware's, the same the ternary spelt out at 19 instructions a site
                # (Crazy Taxi 111 sites, Virtua Tennis 188; tools/7-reduction/textpass.py shift rewrites the C written before this)
                ty='int' if sg else 'unsigned int'
                x=ex(m); y=ex(v)
                c.R[a[1]]=('e','((%s)%s << (int)%s)'%(ty,y,x))
            return
        if mn=='shar':                    # T = bit 0, the bit shifted out
            v=c.gi(a[0]); t_=fresh(False); emit('int %s = (int)(((unsigned int)%s) & 1);'%(t_,ex(v)))
            c.R[a[0]]=('e','(%s >> 1)'%ex(v)) if not isint(v) else ((v>>1)|(v&0x80000000)); setT('(%s != 0)'%t_,'(%s == 0)'%t_); return
        if mn=='swap.w':
            v=c.gi(a[0]); c.R[a[1]]=((((v&0xffff)<<16)|((v>>16)&0xffff))&M) if isint(v) else ('e','((((unsigned int)%s) << 16) | (((unsigned int)%s) >> 16))'%(ex(v),ex(v))); return
        if mn=='xtrct':        # Rn = (Rm << 16) | (Rn >> 16)
            m=c.gi(a[0]); n=c.gi(a[1])
            c.R[a[1]]=((((m&0xffff)<<16)|((n>>16)&0xffff))&M) if isint(m) and isint(n) else ('e','((((unsigned int)%s) << 16) | (((unsigned int)%s) >> 16))'%(ex(m),ex(n))); return
        if mn=='swap.b':
            v=c.gi(a[0]); c.R[a[1]]=(((v&0xffff0000)|((v&0xff)<<8)|((v>>8)&0xff))&M) if isint(v) else ('e','((((unsigned int)%s) & 0xFFFF0000) | ((((unsigned int)%s) & 0xFF) << 8) | ((((unsigned int)%s) >> 8) & 0xFF))'%(ex(v),ex(v),ex(v))); return
        if mn=='extu.b': v=c.gi(a[0]); c.R[a[1]]=(v&0xff) if isint(v) else ('e','(unsigned char)%s'%ex(v)); return
        if mn=='extu.w': v=c.gi(a[0]); c.R[a[1]]=(v&0xffff) if isint(v) else ('e','(unsigned short)%s'%ex(v)); return
        if mn=='exts.b': v=c.gi(a[0]); c.R[a[1]]=('e','(signed char)%s'%ex(v)) if not isint(v) else (((v&0xff)^0x80)-0x80)&M; return
        if mn=='exts.w': v=c.gi(a[0]); c.R[a[1]]=('e','(short)%s'%ex(v)) if not isint(v) else (((v&0xffff)^0x8000)-0x8000)&M; return
        if mn in('mov.l','mov.w','mov.b'):
            sz=mn[-1]
            if a[0].startswith('r'):   # store
                mm=parse_mem(a[1]); v=c.gi(a[0])
                if isinstance(v,tuple) and v[0]=='addr': raise Skip('addr val')
                if mm[0]=='pre':
                    nb=c.gi(mm[1]); step={'l':4,'w':2,'b':1}[sz]; nb=iop('sub',nb,step); c.R[mm[1]]=nb; store(sz,addr_expr(nb,0),v); return
                store(sz,memaddr(mm),v); return
            else:   # load
                mm=parse_mem(a[0])
                if mm[0]=='post':
                    b=c.gi(mm[1]); t=load(sz,addr_expr(b,0)); step={'l':4,'w':2,'b':1}[sz]; c.R[mm[1]]=iop('add',b,step); c.R[a[1]]=t; return
                c.R[a[1]]=load(sz,memaddr(mm)); return
        if mn=='sett': setT('1','0'); return
        if mn=='clrt': setT('0','1'); return
        if mn=='div0u':
            # division set-up (SHC's division sequence, tests/test_gen_div1): M, Q and T cleared. M and Q are variables of the C
            mv_=fresh(False); qv_=fresh(False); emit('int %s = 0;'%mv_); emit('int %s = 0;'%qv_); c.Mv=mv_; c.Qv=qv_; setT('0','1'); return
        if mn=='div0s':
            mv_=fresh(False); qv_=fresh(False); tv_=fresh(False)
            emit('int %s = (int)((unsigned int)%s >> 31);'%(mv_,ex(c.gi(a[0])))); emit('int %s = (int)((unsigned int)%s >> 31);'%(qv_,ex(c.gi(a[1]))))
            emit('int %s = %s ^ %s;'%(tv_,mv_,qv_)); c.Mv=mv_; c.Qv=qv_; setT('(%s != 0)'%tv_,'(%s == 0)'%tv_); return
        if mn=='div1':
            if getattr(c,'Mv',None) is None: raise Skip('div1 without div0')
            if c.T is None: raise Skip('no T')
            rv_=fresh(False); tv_=fresh(False)
            emit('int %s = %s;'%(rv_,ex(c.gi(a[1])))); emit('int %s = ((%s) ? 1 : 0);'%(tv_,c.T))
            for l_ in div1_lines(rv_,ex(c.gi(a[0])),tv_,c.Mv,c.Qv): emit(l_)
            c.R[a[1]]=('e',rv_); setT('(%s != 0)'%tv_,'(%s == 0)'%tv_); return
        if mn in ('addc','subc','rotcl','rotcr','rotr','rotl','cmp/str'):
            U=lambda e:'(unsigned int)%s'%e
            if mn in ('addc','subc','rotcl','rotcr'):
                if c.T is None: raise Skip('no T')
                tbit='((%s) ? 1u : 0u)'%c.T
            if mn=='addc':
                x=ex(c.gi(a[1])); y=ex(c.gi(a[0])); s_=fresh(False); r_=fresh(False); f_=fresh(False)
                emit('int %s = (int)(%s + %s);'%(s_,U(x),U(y))); emit('int %s = (int)(%s + %s);'%(r_,U(s_),tbit))
                emit('int %s = ((%s < %s) | (%s < %s)) ? 1 : 0;'%(f_,U(s_),U(x),U(r_),U(s_)))
                c.R[a[1]]=('e',r_); setT('(%s != 0)'%f_,'(%s == 0)'%f_); return
            if mn=='subc':
                x=ex(c.gi(a[1])); y=ex(c.gi(a[0])); s_=fresh(False); r_=fresh(False); f_=fresh(False)
                emit('int %s = (int)(%s - %s);'%(s_,U(x),U(y))); emit('int %s = (int)(%s - %s);'%(r_,U(s_),tbit))
                emit('int %s = ((%s < %s) | (%s < %s)) ? 1 : 0;'%(f_,U(x),U(s_),U(s_),U(r_)))
                c.R[a[1]]=('e',r_); setT('(%s != 0)'%f_,'(%s == 0)'%f_); return
            if mn=='cmp/str':
                x='(%s ^ %s)'%(U(ex(c.gi(a[1]))),U(ex(c.gi(a[0]))))
                cond='(((%s & 0xFFu) == 0) || ((%s & 0xFF00u) == 0) || ((%s & 0xFF0000u) == 0) || ((%s & 0xFF000000u) == 0))'%(x,x,x,x)
                setT(cond,'(!%s)'%cond); return
            x=ex(c.gi(a[0])); r_=fresh(False); f_=fresh(False)
            xs=fresh(False); emit('int %s = %s;'%(xs,x))
            if mn=='rotcl': emit('int %s = (int)((%s << 1) | %s);'%(r_,U(xs),tbit)); emit('int %s = (int)(%s >> 31);'%(f_,U(xs)))
            elif mn=='rotcr': emit('int %s = (int)((%s >> 1) | (%s << 31));'%(r_,U(xs),tbit)); emit('int %s = %s & 1;'%(f_,xs))
            elif mn=='rotr': emit('int %s = (int)((%s >> 1) | (%s << 31));'%(r_,U(xs),U(xs))); emit('int %s = %s & 1;'%(f_,xs))
            else: emit('int %s = (int)((%s << 1) | (%s >> 31));'%(r_,U(xs),U(xs))); emit('int %s = (int)(%s >> 31);'%(f_,U(xs)))
            c.R[a[0]]=('e',r_); setT('(%s != 0)'%f_,'(%s == 0)'%f_); return
        if mn=='movt':                                           # the last comparison, as 1 or 0
            if c.T is None: raise Skip('no T')
            c.R[a[0]]=('e','((%s) ? 1 : 0)'%c.T); return
        # floats
        if mn=='fldi0': c.FR[a[0]]=0; return
        if mn=='fldi1': c.FR[a[0]]=0x3f800000; return
        if mn=='fsca' and a[0]=='fpul':
            if c.fpul is None: raise Skip('fpul unset')
            n_=int(a[1][2:]); ang=ex(c.fpul); sn=fresh(True); cs=fresh(True)
            emit('float %s = iaFscaS(%s);'%(sn,ang)); emit('float %s = iaFscaC(%s);'%(cs,ang))
            c.protos['iaFscaS']=('int',); c.protos['iaFscaC']=('int',)
            c.FR['fr%d'%n_]=('e',sn); c.FR['fr%d'%(n_+1)]=('e',cs); return
        if mn=='fsrra':
            t_=fresh(True); emit('float %s = iaFsrra(%s);'%(t_,fx(c.gf(a[0])))); c.protos['iaFsrra']=('float',); c.FR[a[0]]=('e',t_); return
        if mn in ('ocbi','ocbp','ocbwb'):
            nm={'ocbi':'iaOcbi','ocbp':'iaOcbp','ocbwb':'iaOcbwb'}[mn]; c.protos[nm]=('void *',)
            emit('%s((void *)%s);'%(nm,ex(c.gi(a[0].strip('@'))))); return
        if mn=='movca.l':
            p_=ex(c.gi(a[1].strip('@')))
            c.mem_addrs.append(('e',p_))      # a store like any other: the drawer gives the pointer RAM (recorded nowhere, it was drawn as a number and every case dropped)
            c.protos['iaMovca']=('int','void *'); emit('iaMovca(%s, (void *)%s);'%(ex(c.gi('r0')),p_)); return
        if mn=='fschg': c.sz=not c.sz; return
        if mn=='frchg':
            if c.swapped and c.FR and not c.sz:      # leaving the back bank after writing registers into it: the matrix keeps them
                regs_=sorted(int(k[2:]) for k in c.FR if k.startswith('fr'))
                if any(c.FR[k]==DIRTY for k in c.FR): raise Skip('xf bank dirty')
                m_=fresh(True); emit('float %s[16];'%m_)
                c.protos['_builtin_st_ext']=('float (*)[4]',); c.protos['_builtin_ld_ext']=('float (*)[4]',)
                emit('_builtin_st_ext((float (*)[4])%s);'%m_)
                for i in regs_: emit('%s[%d] = %s;'%(m_,i,fx(c.FR['fr%d'%i])))
                emit('_builtin_ld_ext((float (*)[4])%s);'%m_)
                c.FR,c.XF=c.XF,{}; c.swapped=False; c.xf_entry=True; return
            c.FR,c.XF=c.XF,c.FR; c.swapped=not c.swapped; return
        if c.sz and mn in ('fmov','fmov.s'):       # size mode 1: a move takes a register pair; an odd register number names the other bank
            def pair_get(k):
                bank=c.XF if k&1 else c.FR
                names=('fr%d'%(k&14),'fr%d'%((k&14)+1))
                if bank is c.FR: return c.gf(names[0]),c.gf(names[1])
                if names[0] not in bank or names[1] not in bank:
                    if bank is c.XF and not c.swapped: c.xf_snapshot(bank)
                    else: raise Skip('xf bank unset')
                return bank[names[0]],bank[names[1]]
            def pair_put(k,hi,lo):
                bank=c.XF if k&1 else c.FR
                bank['fr%d'%(k&14)]=hi; bank['fr%d'%((k&14)+1)]=lo
                if bank is c.XF and not c.swapped:            # a write to the back bank (XD register): the matrix keeps it
                    if hi==DIRTY or lo==DIRTY: raise Skip('xf bank dirty')
                    m_=fresh(True); emit('float %s[16];'%m_)
                    c.protos['_builtin_st_ext']=('float (*)[4]',); c.protos['_builtin_ld_ext']=('float (*)[4]',)
                    emit('_builtin_st_ext((float (*)[4])%s);'%m_)
                    emit('%s[%d] = %s;'%(m_,k&14,fx(hi))); emit('%s[%d] = %s;'%(m_,(k&14)+1,fx(lo)))
                    emit('_builtin_ld_ext((float (*)[4])%s);'%m_)
                    c.xf_entry=True
            def plus4(ad): return ('const',(ad[1]+4)&M) if ad[0]=='const' else ('expr','(%s + 4)'%ad[1])
            num=lambda r:int(r[2:])
            if mn=='fmov':
                pair_put(num(a[1]),*pair_get(num(a[0]))); return
            if a[0].startswith('fr'):                # store the pair: the odd register at the address, the even one 4 above
                hi,lo=pair_get(num(a[0])); mm=parse_mem(a[1])
                if mm[0]=='pre':
                    nb=iop('sub',c.gi(mm[1]),8); c.R[mm[1]]=nb; ad=addr_expr(nb,0)
                else: ad=memaddr(mm)
                fstore(ad,hi); fstore(plus4(ad),lo); return
            mm=parse_mem(a[0])
            if mm[0]=='post':
                b=c.gi(mm[1]); ad=addr_expr(b,0); c.R[mm[1]]=iop('add',b,8)
            else: ad=memaddr(mm)
            hi=fload(ad); lo=fload(plus4(ad)); pair_put(num(a[1]),hi,lo); return      # in order, as tools/sim/sh4sim.py moves pairs
        if mn=='ftrv' and a[0]=='xmtrx':
            vn=int(a[1][2:]); names=['fr%d'%i for i in range(16)]
            if (not c.XF or getattr(c,'xf_entry',False)) and not c.swapped:           # the matrix is whatever the caller left in the back bank: use it as it is
                c.xf_entry=True; v_=fresh(True); emit('float %s[4];'%v_)
                for i in range(4): emit('%s[%d] = %s;'%(v_,i,fx(c.gf('fr%d'%(vn+i)))))
                c.protos['_builtin_ftrv']=('float *','float *'); emit('_builtin_ftrv(%s, %s);'%(v_,v_))
                for i in range(4): c.FR['fr%d'%(vn+i)]=('e','%s[%d]'%(v_,i))
                return
            if any(r not in c.XF for r in names): raise Skip('xmtrx unset')
            m_=fresh(True); v_=fresh(True)
            emit('float %s[16];'%m_); emit('float %s[4];'%v_)
            for i in range(16): emit('%s[%d] = %s;'%(m_,i,fx(c.XF['fr%d'%i])))
            for i in range(4): emit('%s[%d] = %s;'%(v_,i,fx(c.gf('fr%d'%(vn+i)))))
            c.protos['_builtin_ld_ext']=('float (*)[4]',); c.protos['_builtin_ftrv']=('float *','float *')
            emit('_builtin_ld_ext((float (*)[4])%s);'%m_); emit('_builtin_ftrv(%s, %s);'%(v_,v_))
            for i in range(4): c.FR['fr%d'%(vn+i)]=('e','%s[%d]'%(v_,i))
            return
        if mn=='fipr':
            vm=int(a[0][2:]); vn=int(a[1][2:])
            if c.sz: raise Skip('fipr in size mode 1')
            x_=fresh(True); y_=fresh(True); r_=fresh(True)
            emit('float %s[4];'%x_); emit('float %s[4];'%y_)
            for i in range(4): emit('%s[%d] = %s;'%(x_,i,fx(c.gf('fr%d'%(vm+i)))))
            for i in range(4): emit('%s[%d] = %s;'%(y_,i,fx(c.gf('fr%d'%(vn+i)))))
            c.protos['_builtin_fipr']=('float *','float *','->float')
            emit('float %s = _builtin_fipr(%s, %s);'%(r_,x_,y_))
            c.FR['fr%d'%(vn+3)]=('e',r_); return
        if mn=='fmov' and a[0].startswith('fr'): c.FR[a[1]]=c.gf(a[0]); return
        if mn=='fmov.s':
            if a[0].startswith('fr'):   # store
                mm=parse_mem(a[1]); v=c.gf(a[0])
                if mm[0]=='pre':
                    nb=iop('sub',c.gi(mm[1]),4); c.R[mm[1]]=nb; fstore(addr_expr(nb,0),v); return
                fstore(memaddr(mm),v); return
            else:
                mm=parse_mem(a[0])
                if mm[0]=='post':
                    b=c.gi(mm[1]); c.FR[a[1]]=fload(addr_expr(b,0)); c.R[mm[1]]=iop('add',b,4); return
                c.FR[a[1]]=fload(memaddr(mm)); return
        if mn in('fadd','fsub','fmul','fdiv'):
            x=c.gf(a[1]); y=c.gf(a[0]); op={'fadd':'+','fsub':'-','fmul':'*','fdiv':'/'}[mn]
            neg=lambda v: isint(v) and v&0x80000000 and (v&0x7F800000)!=0x7F800000
            if mn=='fmul' and (neg(x) or neg(y)) and not (isint(x) and isint(y)):
                # times a negative constant: SHC writes x * -k as -(x * k) (fmul then fneg, which flips the sign of a NaN); as
                # a compound assignment it keeps the negative constant, as the original's fmul does
                v,k=(x,y) if neg(y) else (y,x)
                t=fresh(True); emit('float %s = %s;'%(t,fx(v))); emit('%s *= %s;'%(t,fx(k)))
                c.FR[a[1]]=('e',t); return
            if mn=='fmul':
                # a product of a product: SHC reorders a chain of multiplies (rounding differs); a statement of its own keeps the order
                if not isint(x) and ' * ' in fx(x): t=fresh(True); emit('float %s = %s;'%(t,fx(x))); x=('e',t)
                if not isint(y) and ' * ' in fx(y): t=fresh(True); emit('float %s = %s;'%(t,fx(y))); y=('e',t)
            if mn in ('fadd','fsub'):
                # the original rounded the product (fmul), then added it (fadd): two roundings. Inline in the sum the compiler fuses them
                # into an fmac (one rounding) and the written float is a bit off (FUN_0c0d3f0c): the product is a statement of its own
                if not isint(x) and ' * ' in fx(x): t=fresh(True); emit('float %s = %s;'%(t,fx(x))); x=('e',t)
                if not isint(y) and ' * ' in fx(y): t=fresh(True); emit('float %s = %s;'%(t,fx(y))); y=('e',t)
                # nor a sum or a difference: `(a + b) - c` in one expression is regrouped by the compiler and comes out a bit off, where
                # the add and the subtract as two statements agree with the original (compiled both ways on Jet Set Radio)
                if not isint(x) and top_additive(fx(x)): t=fresh(True); emit('float %s = %s;'%(t,fx(x))); x=('e',t)
                if not isint(y) and top_additive(fx(y)): t=fresh(True); emit('float %s = %s;'%(t,fx(y))); y=('e',t)
            c.FR[a[1]]=('e','(%s %s %s)'%(fx(x),op,fx(y))); return
        if mn=='fsqrt':
            c.protos['_builtin_sqrtf']=('float','->float'); c.FR[a[0]]=('e','_builtin_sqrtf(%s)'%fx(c.gf(a[0]))); return
        if mn=='fsts' and a[0]=='fpul':     # the bits of fpul as a float
            v=c.fpul
            if v is None: raise Skip('fpul unset')
            if isint(v): c.FR[a[1]]=v; return
            t=fresh(False); emit('int %s = %s;'%(t,ex(v))); c.FR[a[1]]=('e','(*(float *)&%s)'%t); return
        if mn=='flds' and a[1]=='fpul':     # the bits of a float in fpul
            v=c.gf(a[0])
            if isint(v): c.fpul=v; return
            t=fresh(True); emit('float %s = %s;'%(t,fx(v))); c.fpul=('e','(*(int *)&%s)'%t); return
        if mn=='fneg':
            v=c.gf(a[0])
            if isint(v) and (v&0x7F800000)!=0x7F800000: c.FR[a[0]]=(v^0x80000000)&0xFFFFFFFF; return      # a constant negated is a constant (its bits with the sign flipped), so a product with it keeps the negative literal
            if not isint(v) and re.search(r' [-+] ',fx(v)):
                # a negated sum or difference through a temporary: inline, SHC folds -(a - b) to b - a, +0.0 where the original's
                # fsub then fneg gives -0.0 (vecAnglesTo, Virtua Tennis)
                t=fresh(True); emit('float %s = %s;'%(t,fx(v))); emit('%s = -%s;'%(t,t))      # two statements, as fmac: not folded back inline
                c.FR[a[0]]=('e',t); return
            c.FR[a[0]]=('e','(-%s)'%fx(v)); return
        if mn=='fmac' and len(a)==3 and a[0]=='fr0':       # frn += fr0 * frm
            acc=c.gf(a[2]); x=c.gf(a[0]); y=c.gf(a[1])
            def atom_(v):
                # a product or sum feeding the fmac is a value the original had rounded once, in a register: a statement of its own, or the
                # compiler re-associates (a * b) * c as a * (b * c) and the written float differs by a bit (FUN_0c0a8016, FUN_0c0a80e2)
                s_=fx(v)
                if not isint(v) and re.search(r' [-+*/] ',s_):
                    u_=fresh(True); emit('float %s = %s;'%(u_,s_)); return u_
                return s_
            xs_=atom_(x); ys_=atom_(y)
            t=fresh(True); emit('float %s = %s;'%(t,fx(acc))); emit('%s = %s + %s * %s;'%(t,t,xs_,ys_))      # a statement of its own, as the source has it: the compiler then selects fmac (one rounding)
            c.FR[a[2]]=('e',t); return
        if mn=='fabs':
            c.FR[a[0]]=('e','_builtin_fabsf(%s)'%fx(c.gf(a[0]))); return      # the compiler's own fabs (it clears the sign bit: fabs(-0.0) is +0.0); built in, not declared
        if mn=='lds' and a[1]=='fpul': c.fpul=c.gi(a[0]); return
        if mn=='lds.l' and a[1]=='fpul' and re.match(r'@r\d+\+$',a[0]):      # a word into FPUL, the register moved on (a pool constant after mova)
            rn=a[0][1:-1]; b=c.gi(rn); c.fpul=load('l',addr_expr(b,0)); c.R[rn]=iop('add',b,4); return
        if mn=='float' and a[0]=='fpul':
            s_=ex(c.fpul)
            if re.search(r'\b0x[89A-Fa-f][0-9A-Fa-f]{7}\b',s_) and not s_.startswith('(int)'): s_='(int)%s'%s_      # a constant above 0x7FFFFFFF is unsigned in C: the sum would convert as unsigned
            c.FR[a[1]]=('e','(float)%s'%s_); return
        if mn=='ftrc': c.fpul=('e','(int)%s'%fx(c.gf(a[0]))); return
        if mn=='sts' and a[0]=='fpul': c.R[a[1]]=c.fpul; return
        raise Skip(mn+' '+rawops)
    addr2idx={x[2]:i for i,x in enumerate(ins)}
    try: CALLC=call_constants(ins,addr2idx)        # a callee loaded into a register in another block
    except Exception: CALLC={}
    def ind_variadic_hint(fname):
        return printf_like(fname)
    def note_span(n,d,sr):
        # a block copy reads n bytes from its source and writes n to its destination, but only their first addresses appear in the C:
        # the stack words counted from the C would stop at the first (hudFontNumPut, Virtua Tennis: a 12-byte point copied from the caller's area)
        c.spans=getattr(c,'spans',[])+[(ex(d),n),(ex(sr),n)]
    def note_sarg(n,d,sr):
        # a block copy whose destination is the stack pointer itself: a structure passed by value (SHC builds the outgoing arguments
        # there), taken by the next call at the same stack depth as its argument after the register ones
        try:
            # the argument is the copy at SP, the bytes the callee receives: not the source, whose register (a C variable in the flat and
            # loop forms) can be reused before the call (hudFontNumPut, Virtua Tennis: r2 held the point, then the callee's address)
            if 1<=n<=256 and ex(d)=='((int)stk + @@F:%d@@)'%(-c.D):        # a size short of whole words fills its last one (three
                c.sarg=((n+3)//4,ex(d),c.D)                                  # shorts: miniTargetInit -> bodyCreate, Virtua Tennis)
                c.sargs=[s_ for s_ in getattr(c,'sargs',[]) if s_[2]!=c.D]+[c.sarg]      # every structure copied to SP: two by value (cpuLineXAtZ)
        except Exception: pass
    def do_call(fname,tail=False,ind=None,after=None,after2=None):
        fname=HELPER_OF.get(fname,fname)
        if c.sz or c.swapped: raise Skip('call with the FPU mode changed')
        if tail and fname in SPANS and frame_piece(SPANS[fname][0]):
            # a branch into code that runs in this function's frame: the rest of this function listed apart, not a tail call (Zombie Revenge
            # FUN_0c0b8bcc `bra` FUN_0c0b954e: written as a call, the piece closed the original's 28-byte frame inside the C's 120 and returned to the heap)
            raise Skip('branches into %s, the rest of this function (it uses this frame): merge them (checksizes.py --merge)'%fname)
        if fname=='@indirect' and isinstance(ind,str) and re.fullmatch(r'0x[0-9A-Fa-f]+',ind):
            host=inside_of(int(ind,16))
            if host:
                # a call or jump to an address inside another listed function: a function functions.txt does not list (Zombie Revenge
                # FUN_0c018142 `bra 0C017AE2` inside FUN_0c017aca: written as a call to 0xC017AE2, which the movable build sent into a
                # trimmed data copy, and the game ran zeros after the intro video)
                raise Skip('calls %s, inside %s: an entry functions.txt does not list (checksizes.py --inner)'%(ind,host))
        if fname in ('_divls','_divlu','_modls','_modlu'):
            # the compiler's division helpers: dividend r1, divisor r0, result r0 (r1 is used up, the others come back unchanged)
            if tail: raise Skip('helper as a tail call')
            ty='int' if fname.endswith('s') else 'unsigned int'
            t=fresh(False); emit('int %s = (int)((%s)%s %s (%s)%s);'%(t,ty,ex(c.gi('r1')),'/' if fname.startswith('_div') else '%',ty,ex(c.gi('r0'))))
            c.R['r0']=('e',t); c.R.pop('r1',None); return
        if fname=='_divws':
            # the 16-bit signed division helper: dividend r1, divisor r0 (both as shorts), result r0 as a short; r1 is used up
            if tail: raise Skip('helper as a tail call')
            t=fresh(False); emit('int %s = (int)(short)((short)%s / (short)%s);'%(t,ex(c.gi('r1')),ex(c.gi('r0'))))
            c.R['r0']=('e',t); c.R.pop('r1',None); return
        if fname=='_slow_strcpy':
            # the compiler's string copy: destination r0, source r1. It pushes and pops r3 and r4 (the aligned path quick_strcpy1 also r5 and
            # r6) and returns r0 = the destination; r1 is advanced, r2 and r7 are not touched (Zombie Revenge FUN_0c0c0f84 keeps a pointer in r4)
            if tail: raise Skip('helper as a tail call')
            d0=c.gi('r0'); d_=ex(d0); s_=ex(c.gi('r1')); k=fresh(False)
            emit('int %s;'%k)
            emit('for (%s = 0; ; %s++) { *(unsigned char *)(%s + %s) = *(unsigned char *)(%s + %s); if (*(unsigned char *)(%s + %s) == 0) break; }'%(k,k,d_,k,s_,k,s_,k))
            c.R.pop('r1',None); c.R['r0']=d0
            return
        if fname=='_allzero':
            # the compiler's test that n bytes at p are all zero: p r4, n r5, result r0 (1 when all zero); r1-r7 are used up
            if tail: raise Skip('helper as a tail call')
            p_=ex(c.gi('r4')); n_=ex(c.gi('r5')); t=fresh(False); k=fresh(False)
            emit('int %s = 1;'%t); emit('int %s;'%k)
            emit('for (%s = 0; %s < (int)%s; %s++) { if (*(unsigned char *)(%s + %s) != 0) { %s = 0; break; } }'%(k,k,n_,k,p_,k,t))
            c.kept={}
            for n_r in range(1,8): c.R.pop('r%d'%n_r,None)
            c.R['r0']=('e',t); return
        if fname in ('_quick_odd_mvn','_quick_evn_mvn','_quick_mvn','_slow_mvn'):
            # a block copy: length r0 (bytes), destination r1, source r2; r0 is left unknown (and r1 for the byte copy), r2-r7 are kept
            n=c.gi('r0')
            if isinstance(n,tuple) and n[0]=='e' and n[1] in c.lvconst: n=c.lvconst[n[1]]      # a loop variable the code just set to the length
            if tail: raise Skip('block copy tail')
            d=c.gi('r1'); sr=c.gi('r2')
            if fname=='_quick_mvn' and isint(n) and n>64:
                # its path for more than 64 bytes: whole words while the source pointer stays at or below source + size (unsigned, so a
                # source near the top of the address space copies nothing), as the helper's loop does
                p_=fresh(False); e_=fresh(False); d_=fresh(False); w_=fresh(False)
                emit('int %s = %s;'%(p_,ex(sr))); emit('int %s = (%s + %s);'%(e_,ex(sr),n)); emit('int %s = %s;'%(d_,ex(d))); emit('int %s;'%w_)
                emit('for (;;) { %s = *(int *)%s; %s = (%s + 4); if ((unsigned int)%s < (unsigned int)%s) break; *(unsigned int *)%s = %s; %s = (%s + 4); }'%(w_,p_,p_,p_,e_,p_,d_,w_,d_,d_))
            elif isint(n) and n%4==0 and 8<=n<=256 and fname in ('_quick_odd_mvn','_quick_evn_mvn','_quick_mvn') and os.environ.get('GEN_STRUCT_COPY','1')=='1':
                # a block of whole words: a struct assignment of that size, which the compiler turns back into the same helper call
                # (what the source wrote: a vector or table copied as a struct), instead of one load and store per word
                k_=n//4
                emit('{ struct mv%d { int w[%d]; }; *(struct mv%d *)(%s) = *(struct mv%d *)(%s); }'%(k_,k_,k_,ex(d),k_,ex(sr)))
                note_sarg(n,d,sr); note_span(n,d,sr)
            elif isint(n) and n%4==0 and n<=256 and fname in ('_quick_odd_mvn','_quick_evn_mvn'):
                # these two read one word ahead of the store (the last word is read before the jump into the copy)
                w=load('l',addr_expr(sr,n-4))
                for off in range(n-8,-1,-4):
                    nw=load('l',addr_expr(sr,off)); store('l',addr_expr(d,off+4),w); w=nw
                store('l',addr_expr(d,0),w)
            elif isint(n) and n%4==0 and n<=256 and fname!='_slow_mvn':
                for off in range(n-4,-1,-4): store('l',addr_expr(d,off),load('l',addr_expr(sr,off)))
            elif isint(n) and fname=='_slow_mvn' and 8<=n<=256 and os.environ.get('GEN_STRUCT_COPY','1')=='1':
                # the byte mover: a struct of chars assigned, which the compiler turns back into the same call (one call, not a load and a store per byte)
                emit('{ struct mvb%d { char b[%d]; }; *(struct mvb%d *)(%s) = *(struct mvb%d *)(%s); }'%(n,n,n,ex(d),n,ex(sr)))
                note_sarg(n,d,sr); note_span(n,d,sr)
            elif isint(n) and n<=64:
                for off in range(n): store('b',addr_expr(d,off),load('b',addr_expr(sr,off)))
                if fname=='_slow_mvn': note_sarg(n,d,sr)      # a small structure copied to SP byte by byte is passed by value too
            else:                                   # any other length: a byte loop
                k=fresh(False)
                emit('int %s = 0;'%k)
                emit('for (; %s < (int)%s; %s++) *(unsigned char *)(%s + %s) = *(unsigned char *)(%s + %s);'%(k,ex(n),k,ex(d),k,ex(sr),k))
            c.R['r0']=DIRTY
            if fname=='_slow_mvn': c.R['r1']=DIRTY
            return
        if fname in ('_bfxlu','_bfslu'):
            # bit fields, unsigned: r1 = (offset << 8) | width-end, r2 = the address of the word; _bfxlu returns the field in r0,
            # _bfslu stores r0 into the field (and leaves the value masked to the field in r0). r1 and r2 are kept
            desc=c.gi('r1'); p=c.gi('r2')
            if tail or not isint(desc): raise Skip('bit field descriptor')
            a=(desc>>8)&0xff; w=desc&0xff
            if w<1 or w>32: raise Skip('bit field descriptor')
            sh=32-w-a
            if sh<0: raise Skip('bit field descriptor')
            wmask=(1<<w)-1
            old=load('l',addr_expr(p,0))
            if fname=='_bfxlu':
                t=fresh(False); emit('int %s = (int)(((unsigned int)%s >> %d) & 0x%X);'%(t,ex(old),sh,wmask)); c.R['r0']=('e',t); return
            v=c.gi('r0')
            t=fresh(False); emit('int %s = (int)((unsigned int)%s & 0x%X);'%(t,ex(v),wmask))
            store('l',addr_expr(p,0),('e','((%s & 0x%X) | ((unsigned int)%s << %d))'%(ex(old),(~(wmask<<sh))&M,t,sh)))
            c.R['r0']=('e',t); return
        if fname.startswith('_') and _custom_convention(fname): raise Skip('compiler helper %s'%fname)      # a helper with its own register convention; one with the normal one is an ordinary call
        iargs=[]; 
        avail=[]
        for n in range(4,8):
            r='r%d'%n
            if r in c.R and c.R[r]!=DIRTY: avail.append(n)
            elif r not in c.R and c.pt and c.ncalls==0: avail.append(n)
        fav=[]
        for n in range(4,12):
            r='fr%d'%n
            if r in c.FR and c.FR[r]!=DIRTY: fav.append(n)
        ar=None if ind else callee_arity(fname)
        def isadd(x):                  # an add to r15 that drops exactly the words pushed for this call (a bigger one is the frame's teardown)
            if not (x and x[0]=='add' and parse_ops(x[1])[-1]=='r15'): return False
            o_=parse_ops(x[1])[0]
            if o_.startswith('#') and c.pend:
                try: return int(o_[1:],0)==4*len(c.pend)
                except ValueError: return True
            return True
        def teardown(x):                 # an instruction of the epilogue: the add before it frees the frame, not the call's arguments
            return bool(x) and (x[0]=='rts' or (x[0] in ('lds.l','mov.l','fmov.s') and '@r15+' in (x[1] or '')))
        nsw=0 if ind else max(callee_stack_words(fname),def_stack_words(fname),def_stack_total(fname))      # what its code reads, or its definition takes when more:
                                                 # a variadic print reads only its format directly (ADXERR_CallErrFunc's Stk3: three words pushed);
                                                 # integers it takes and never reads count too (kmiGetVertexBasePointer: seven integers, one read)
        own_stack=bool(nsw) and len(c.pend)>=nsw
        if own_stack and not (not ind and callee_takes_stack_address(fname) and not def_stack_words(fname)): c.pend=c.pend[-nsw:]      # (a callee that takes the address of its stack words is variadic: every word pushed for it is an argument)      # the words below this callee's own are earlier calls': their stack adjustment was deferred to this one
        # a callee whose definition returns a structure by value, called with one word pushed: the word is SHC's hidden return pointer,
        # whatever holds it (a local's address, the caller's own pointer, a register variable in the flat form: cameraExec), and the call
        # is an assignment of the structure (vecMake's callers, Virtua Tennis)
        sret=0 if ind else def_struct_ret(fname)
        if sret and not (len(c.pend)==1 and not isfp(c.pend[0])): sret=0
        # words pushed before a structure copied to SP for this call sit above it on the stack: arguments after the structure, when the
        # callee takes more stack words than the structures hold (winDrawA -> winPartsPut, Virtua Tennis: an int pushed, then a point
        # copied below it). Not a spill, and not before the structure in the argument list
        # words pushed after a structure was copied to SP sit below it: the leading words of one structure by value, when the callee's
        # definition takes a structure that holds both (hudFadeNearPlayers -> camWorldToView(Stk4), footMarkCheck -> vecSub(Stk5), Virtua
        # Tennis: the result pointer pushed in the call's delay slot was taken for a spill, and word 0 of the structure was never set)
        sa0=getattr(c,'sarg',None)
        dsw=0 if ind else def_stack_words(fname)
        if (c.pend and sa0 and not ind and not sret and sa0[2]==c.D-4*len(c.pend) and not any(isfp(v) for v in c.pend)
                and dsw>=len(c.pend)+sa0[0]):
            if not c.frame: raise Skip('stack words of the callee read from the frame')      # the first reading keeps the stack symbolic: read again with the frame as an array
            for k_,v in enumerate(reversed(c.pend)):
                c.blocks[-1].append('*(int *)((int)stk + @@F:%d@@) = %s;'%(-(c.D-4*k_),ex(v)))
            c.sarg=(len(c.pend)+sa0[0],'((int)stk + @@F:%d@@)'%(-c.D),c.D)
            c.sargs=[s_ for s_ in getattr(c,'sargs',[]) if s_[2]!=sa0[2]]+[c.sarg]
            c.pend=[]
        # the same when the definition takes those words as plain ints past a7: the words pushed and the structures copied to SP, all in
        # the frame (a push is stored there too), are its stack arguments, read from the frame (miniTargetInit -> bodyCreate, Virtua
        # Tennis: a pointer pushed in the delay slot below a point and three shorts; the C passed the pointer alone)
        fromframe=False
        isw=0 if (ind or dsw) else max(int_stack_words(fname),def_stack_total(fname))      # every word the definition takes, not
                                                 # only those its code reads directly (bodyCreate reads two of its five)
        if isw and not sret and c.pend and not any(isfp(v) for v in c.pend):
            byD1={s_[2]:s_ for s_ in getattr(c,'sargs',[])}; d1=c.D-4*len(c.pend); cw1=0
            while d1 in byD1: cw1+=byD1[d1][0]; d1-=4*byD1[d1][0]
            if cw1 and len(c.pend)+cw1>=isw:
                if not c.frame: raise Skip('stack words of the callee read from the frame')
                c.pend=[]; c.sarg=None; c.sargs=[]; fromframe=True
        post=[]
        sa0=getattr(c,'sarg',None)
        if c.pend and sa0 and sa0[2]==c.D and not ind and not sret:
            byD0={s_[2]:s_ for s_ in getattr(c,'sargs',[])}; d0=c.D; cw=0
            while d0 in byD0: cw+=byD0[d0][0]; d0-=4*byD0[d0][0]
            if max(nsw,def_stack_total(fname))>cw:
                k0=min(len(c.pend),max(nsw,def_stack_total(fname))-cw); post=list(reversed(c.pend))[:k0]; c.pend=c.pend[:len(c.pend)-k0]
        cleanup=(isadd(after) and (not teardown(after2) or (bool(c.pend) and c.D-4*len(c.pend)>=getattr(c,'pro_D',0)))) or (bool(after) and (after[0] in ('bra','bsr') or after[0].startswith(('bt','bf'))) and isadd(after2))   # arguments are dropped right after the call, or in the delay slot of the branch after it
        spill=bool(c.pend) and not cleanup and not own_stack and not sret and not ind_variadic_hint(fname) and ((bool(ar) and ar[0]<=4 and not (not ind and callee_stack_words(fname))) or (ar is None and not ind_variadic_hint(fname)))      # (a callee with no C definition that reads stack words: what was pushed is its first stack arguments, the words it reads past them are leftovers: kmiSetTAEnvironment -> kmiCreateRegionArray)    # a callee taking at most four integer arguments (or one whose arity is unknown, a pointer or an unnamed prototype) and no cleanup: what is on the stack was saved, not passed
        positional=not c.pend and not ind and int_stack_words(fname)      # stack words written through the frame, none pushed: r4-r7 come
                                                 # before them and are the first arguments as set (courtDrawStageModels' callers)
        if ar and not positional and (not c.pend or spill or sret or (ar[0]==0 and not ar[1])):      # (a callee reading no register argument: everything it takes is on the stack)                    # the registers the callee reads: leftovers set for other reasons are not arguments
                                                 # (with arguments on the stack all four registers are positional: not trimmed)
            avail=[n for n in avail if n<4+ar[0]]
            fav=[n for n in fav if n<4+ar[1]]
        if ar: fav=[n for n in fav if n<4+ar[1]]      # pushed words make r4-r7 positional, never fr4-fr11: a float past the callee's is a leftover (rankNameEntryExec -> fadeScreenStart)
        if ar and not c.pend and c.pcalls==0 and not c.pt:
            # the callee reads more argument registers than this function set: one it has not touched (and no call has
            # changed) is its own incoming argument, passed on as it came (a wrapper, a thunk, a dispatcher)
            for n in range(4,4+min(ar[0],4)):
                if n not in avail and 'r%d'%n not in c.R: avail.append(n)
            for n in range(4,4+min(ar[1],8)):
                if n not in fav and 'fr%d'%n not in c.FR: fav.append(n)
            avail.sort(); fav.sort()
        if ind and not c.pend and not c.pt and avail and max(avail)<8:
            # a call through a pointer: its target may take every argument register, and one this function never set is its own incoming
            # argument, passed on as it came (when an earlier call ran on the way, the register is a leftover and not compared): Zombie
            # Revenge FUN_0c021eba, a handler called through the object with r5-r7 as they came in
            for n in range(4,8):
                if n not in avail and 'r%d'%n not in c.R:
                    c.R['r%d'%n]=('s','a%d'%n); c.iuse.add(n); avail.append(n)
            avail.sort()
        if avail and c.pcalls==0 and not c.pt:           # a register below the highest one set that the function never touched is its own incoming argument, passed straight on
            hole=[n for n in range(4,max(avail)) if n not in avail and 'r%d'%n not in c.R]
            if hole and all(n in (4,5,6,7) for n in hole): avail=sorted(set(avail)|set(hole))
        elif avail and not c.pt:
            # a call after an earlier call: the check compares only the argument registers the function changed, so a register below
            # the highest one set that it never set (clobbered by earlier calls) goes as 0 (an unknown arity, an address or a function
            # pointer; and a known one: Zombie Revenge FUN_0c09ec84, r5 and r7 of the tail call to FUN_0c0cc3f8)
            hole=[n for n in range(4,max(avail)) if n not in avail and 'r%d'%n not in c.R]
            if hole and all(n in (4,5,6,7) for n in hole):
                for n in hole: c.R['r%d'%n]=0
                avail=sorted(set(avail)|set(hole))
        five=bool(ar) and ar[0]>4          # a callee whose definition takes five or more integers: the pushed word is its fifth, not a hidden pointer or a variadic argument
        if (c.pend and not spill and not sret and (avail or five) and len(avail)<4 and not c.pt
                and (five or not (len(c.pend)==1 and not isfp(c.pend[0]) and '@@F' in ex(c.pend[0])))):
            # a word pushed for this call is an argument past the fourth, so r4-r7 are all positional: one this function never touched
            # is its own incoming argument, passed on as it came (mwlRnaStartCopy, serveGetPos in playerInit); one an earlier call has changed
            # is a leftover and goes as 0.
            # The hidden pointer of a returned structure is the one pushed word that is not
            for n in range(4,8):
                if n not in avail and 'r%d'%n not in c.R:
                    if c.pcalls: c.R['r%d'%n]=0         # an earlier call has changed it: a leftover, passed as 0 (the check compares only registers the function set)
                    avail.append(n)
            avail.sort()
        ia=[]
        k=4
        while k in avail: ia.append(k); k+=1
        if any(x>=k for x in avail): raise Skip('arg gap')
        if fav and not c.pt and (c.pcalls==0 or ar is None):      # a float argument register below the highest one set: the function's own incoming argument passed on, or 0 for an unknown-arity call
            fhole=[n for n in range(4,max(fav)) if n not in fav and 'fr%d'%n not in c.FR]
            if fhole:
                if c.pcalls!=0:
                    for n in fhole: c.FR['fr%d'%n]=('e','0.0f')
                fav=sorted(set(fav)|set(fhole))
        fa=[]; k=4
        while k in fav: fa.append(k); k+=1
        if any(x>=k for x in fav): raise Skip('farg gap [%s: fr%s set, arity %s]'%(fname,','.join(str(x) for x in fav),ar))      # which call, for the ledger
        args=[]; types=[]
        for n in ia:
            v=c.gi('r%d'%n)
            if isinstance(v,tuple) and v[0]=='addr': raise Skip('addr arg')
            args.append(ex(v)); types.append('int')
            if '@@F' in args[-1]: c.frame_regs.add('r%d'%n)
        hidden=None
        pushed=bool(c.pend) and not spill
        if c.pend and not spill:
            # arguments pushed on the stack: the first of them was pushed last
            variadic=False
            if sret:
                hidden=ex(c.pend[0]); c.frame_stack_call=True
            elif len(ia)==0 and not fa and not ind:    # every argument on the stack: a call to a function declared with `...`
                variadic=True
            elif len(ia)<4 and len(c.pend)==1 and not isfp(c.pend[0]) and (ia or fa) and '@@F' in ex(c.pend[0]):
                # the address of a local pushed alone, with the other arguments in registers: SHC passes the hidden return pointer of a
                # function that returns a structure by value on the stack. Declared variadic after its real arguments, the compiler puts
                # the pointer on the stack too, whatever the structure's size is.
                hidden=ex(c.pend[0]); c.frame_stack_call=True
            elif len(ia)<4: raise Skip('stack arguments without four in registers [%s: %d in registers%s, %d on the stack; %d float registers, stack %s]'%(fname,len(ia),' + floats' if fa else '',len(c.pend),len(fa),''.join('f' if isfp(v) else 'i' for v in c.pend)))
            dsk=None if ind else def_stack_kinds(fname)
            for j_,v in enumerate([] if hidden else reversed(c.pend)):
                if isfp(v) and dsk and j_<len(dsk) and dsk[j_]=='i':
                    if not c.frame: raise Skip('stack words of the callee read from the frame')      # the first reading keeps the stack symbolic: read again with the frame as an array
                    # a float word where the definition takes an integer: its bits, as the word in the frame holds them (a plain value would be
                    # converted to an integer: Zombie Revenge FUN_0c056588 -> FUN_0c0a7064, seven integers past a7 with floats pushed in them)
                    args.append('*(int *)((int)stk + @@F:%d@@%s)'%(-c.D,' + %d'%(4*j_) if j_ else '')); types.append('int')
                elif isfp(v): args.append(fx(v[1])); types.append('float')
                else: args.append(ex(v)); types.append('int')
            if (not ind and not hidden and c.frame and callee_takes_stack_address(fname)
                    and not any(isfp(v) for v in c.pend)):
                # a variadic print given a pointer to the words after the ones pushed: those the function stored in its frame before the
                # pushes (up to the pointer) are its arguments too (Power Stone 2 FUN_0c03e46a: a4 stored at @r15, two words pushed, r15+12
                # passed; the print reads three stack words)
                for a_ in args[:len(ia)]:
                    mp_=re.fullmatch(r'\(\(\(int\)stk \+ @@F:%d@@\) \+ (0x[0-9A-Fa-f]+|\d+)\)'%(-c.D),a_)
                    if mp_:
                        for off_ in range(4*len(c.pend),int(mp_.group(1),0),4):
                            args.append('*(int *)((int)stk + @@F:%d@@ + %d)'%(-c.D,off_)); types.append('int')
                        break
            if variadic: types=['int','...']
            c.pend=[]
        sa=getattr(c,'sarg',None); c.sarg=None
        chain=[]                       # the structures by value: the one at SP, then each one copied right above the one before it
        if sa and sa[2]==c.D:
            byD={s_[2]:s_ for s_ in getattr(c,'sargs',[])}; d_=c.D
            while d_ in byD:
                chain.append(byD[d_]); d_-=4*byD[d_][0]
        c.sargs=[]
        if chain and not ind and not hidden and not variadic_seen(types):
            for s_ in chain: args.append('*(Stk%d *)(%s)'%(s_[0],s_[1])); types.append('Stk%d'%s_[0])       # by value, after the integer arguments
            got=sum(s_[0] for s_ in chain); d_=def_arity(fname)
            need=def_stack_words(fname) or (max(0,d_[0]-4) if d_ else 0)     # what the definition takes (its code may read fewer directly)
            if need>got and not post and c.frame:
                # the callee takes more stack words than the copies give: the rest are the caller's frame words right above them (selCursorInputC
                # -> windowFrameDraw, Virtua Tennis: a 12-byte copy to SP, then mov.l r5,@(12,r15), a definition of four stack words)
                # as a structure: an int would go in a free r4-r7 (hudCallAdvDraw -> hudBarDrawAlt(Stk4, float, float), Virtua Tennis)
                args.append('*(Stk%d *)((int)stk + @@F:%d@@ + %d)'%(need-got,-c.D,4*got)); types.append('Stk%d'%(need-got))
            for v in post:
                if isfp(v): args.append(fx(v[1])); types.append('float')
                else: args.append(ex(v)); types.append('int')
        elif not sa and not pushed and not ind and not hidden and not variadic_seen(types) and not tail and def_stack_words(fname):
            # nothing pushed and nothing copied to SP, but the callee's definition takes words from the stack: it reads the caller's own frame
            # at SP (a debug print called without its pushed arguments). The frame the C keeps holds the same words
            if not c.frame: raise Skip('stack words of the callee read from the frame')      # the first reading keeps the stack symbolic: read again with the frame as an array
            n_=def_stack_words(fname); args.append('*(Stk%d *)((int)stk + @@F:%d@@)'%(n_,-c.D)); types.append('Stk%d'%n_)
        elif (not sa and not pushed and not ind and not hidden and not variadic_seen(types) and not tail and ia==list(range(4,4+len(ia)))
              and (len(ia)==4 or c.pcalls or fromframe) and (not fa or fromframe) and int_stack_words(fname)):
            # the same with a definition that takes its stack words as plain ints past a7 (adxf_read_sj32 -> ADXERR_CallErrFunc, Crazy Taxi).
            # r4-r7 are then positional: after an earlier call one not set here is a leftover and goes as 0, as for pushed words (stackclobberfn)
            if not c.frame: raise Skip('stack words of the callee read from the frame')
            for n in range(4+len(ia),8):
                args.append('0x0'); types.append('int')
            for k_ in range(isw if fromframe else int_stack_words(fname)):
                args.append('*(int *)((int)stk + @@F:%d@@%s)'%(-c.D,' + %d'%(4*k_) if k_ else '')); types.append('int')
        elif (ind and not ind.startswith('0x') and not tail and not sa and not pushed and not hidden and not fa and ia==list(range(4,4+len(ia))) and ia
              and c.frame and c.D>getattr(c,'psaves',0)):
            # a call through a pointer with the frame's words at SP: the target is not known, and one that takes stack arguments reads
            # them (the words the function itself stored there are its first). The frame the C keeps holds the same words, passed as the
            # integers a callee takes past a7, seven of them (the C's own words past the array are its compiler's, not the original's): FUN_0c0e15d4, Zombie Revenge: a ring walker's local at SP, a handler called through the node)
            for n in range(4+len(ia),8):
                args.append('0x0'); types.append('int')
            for k_ in range(7):
                args.append('*(int *)((int)stk + @@F:%d@@%s)'%(-c.D,' + %d'%(4*k_) if k_ else '')); types.append('int')
        if hidden and not sret and (ia or fa):
            # declared `...`, SHC puts the last named argument on the stack too (fr7 above the pointer: playerChooseSwing ->
            # playerStartSwing, Virtua Tennis), so the pointer was not at SP. As plain ints: the integer registers not set here go as
            # 0 (positional, as for pushed words), the pointer is the fifth int, on the stack at SP
            for n in range(4+len(ia),8):
                args.append('0x0'); types.append('int')
            args.append(hidden); types.append('int'); hidden=None
        for n in fa: args.append(fx(c.gf('fr%d'%n))); types.append('float')
        if hidden and not sret: args.append(hidden); types.append('...')
        sig=tuple(types)
        isf=(not ind) and ((fname in c.protos and c.protos[fname][-1:]==('->float',)) or fname in _FLOATRET)
        if not ind: c.ncalls_to[fname]=c.ncalls_to.get(fname,0)+1
        if not ind:
            if fname not in _CONFLICTS and fname in c.protos and tuple(x for x in c.protos[fname] if not x.startswith('->'))!=sig: raise Conflict(fname)
            if fname in _CONFLICTS: c.protos[fname]=('()',)+(('->float',) if isf else ())
            elif sret: c.protos[fname]=sig+('->Stk%d'%sret,)
            elif not isf: c.protos[fname]=sig
            elif fname not in c.protos: c.protos[fname]=sig+('->float',)
        if ind: call='((int (*)(%s))(%s))(%s)'%(', '.join(sig) or 'void',ind,', '.join(args))
        elif fname in _CONFLICTS or fname==c.name:      # a call to itself: its own definition, being written, is the prototype in this file and
            # may take more than the call sets (the rest are an earlier call's leftovers): sklDrawNodeTrnsl, playerSolveArmReach, Virtua Tennis
            call='((%s (*)(%s))(%s))(%s)'%('float' if isf else 'int',', '.join(sig) or 'void',fname,', '.join(args))
        else: call='%s(%s)'%(fname,', '.join(args))
        if sret:
            if tail: raise Skip('structure returned by a tail call')
            c.blocks[-1].append('*(Stk%d *)(%s) = %s;'%(sret,hidden,call))
            c.lastcall=None; c.ncalls+=1; c.pcalls+=1; c.kept={}
            for n in range(1,8): c.R.pop('r%d'%n,None)
            for n in range(0,12): c.FR.pop('fr%d'%n,None)
            c.R['r0']=DIRTY; c.fpul=None
            return
        if tail:
            c.tail=call; c.blocks[-1].append('@@TAIL:%s@@'%call); return
        t='t%d'%c.ntemp; c.ntemp+=1
        c.blocks[-1].append('%s %s = %s;'%('float' if isf else 'int',t,call))
        c.lastcall=None if ind else (c.blocks[-1],len(c.blocks[-1])-1,t,fname)
        c.ncalls+=1; c.pcalls+=1
        held={}                              # r4-r7 the callee's code never names (kept_by): a constant or a variable set before the call is still there. Kept apart
        for r_ in (() if ind else kept_by(fname)):         # from c.R: a later call gets no argument from it (tests/test_gen_leftover), only the function's own reads do
            v_=c.R.get(r_,getattr(c,'kept',{}).get(r_))
            if isinstance(v_,int) and not isinstance(v_,bool) or (isinstance(v_,tuple) and len(v_)==2 and v_[0] in ('s','e') and re.fullmatch(r'[A-Za-z_]\w*',str(v_[1]))): held[r_]=v_
        c.kept=held
        for n in range(1,8):
            c.R.pop('r%d'%n,None)
        for n in range(0,12): c.FR.pop('fr%d'%n,None)
        if isf: c.R.pop('r0',None); c.FR['fr0']=('e',t); c.lastcall=None
        else: c.R['r0']=('e',t)
        c.fpul=None
        pp=0 if ind else callee_pops(fname)
        if pp:      # the callee took its arguments off the stack itself
            c.D-=pp
            if c.pend: del c.pend[max(0,len(c.pend)-pp//4):]

    # ---- conditions: every T comes with its negation, so `if` and `while` read the way the source would ----
    c.neg={}
    def setT(pos,neg):
        c.T=pos; c.neg[pos]=neg; c.neg[neg]=pos
    def negate(s):
        if s in c.neg: return c.neg[s]
        if '(%s)'%s in c.neg: return c.neg['(%s)'%s]
        if re.match(r'^\w+$',s): return '!'+s
        return '!(%s)'%s
    def uw(s):
        # drop one pair of outer parentheses when they enclose the whole text
        if s.startswith('(') and s.endswith(')'):
            d=0
            for k,ch in enumerate(s):
                d+=(ch=='(')-(ch==')')
                if d==0 and k<len(s)-1: return s
            return s[1:-1]
        return s
    def set_T(mn,a):
        def v(x):
            if x.startswith('#'): return str(int(x[1:]))
            return ex(c.gi(x))
        if mn=='tst':
            if a[0].startswith('#'): x=ex(c.gi('r0')); setT('((%s & %d) == 0)'%(x,int(a[0][1:])&0xff),'((%s & %d) != 0)'%(x,int(a[0][1:])&0xff))
            elif a[0]==a[1]: x=ex(c.gi(a[0])); setT('(%s == 0)'%x,'(%s != 0)'%x)
            else: x=ex(c.gi(a[1])); y=ex(c.gi(a[0])); setT('((%s & %s) == 0)'%(x,y),'((%s & %s) != 0)'%(x,y))
            return
        if mn.startswith('cmp/'):
            op=mn[4:]
            if op=='eq':
                x=ex(c.gi(a[1])); y=str(int(a[0][1:])) if a[0].startswith('#') else ex(c.gi(a[0]))
                setT('(%s == %s)'%(x,y),'(%s != %s)'%(x,y))
            elif op=='pl': x=ex(c.gi(a[0])); setT('((int)%s > 0)'%x,'((int)%s <= 0)'%x)
            elif op=='pz': x=ex(c.gi(a[0])); setT('((int)%s >= 0)'%x,'((int)%s < 0)'%x)
            else:
                x=ex(c.gi(a[1])); y=ex(c.gi(a[0]))
                if op=='ge': setT('((int)%s >= (int)%s)'%(x,y),'((int)%s < (int)%s)'%(x,y))
                elif op=='gt': setT('((int)%s > (int)%s)'%(x,y),'((int)%s <= (int)%s)'%(x,y))
                elif op=='hi': setT('((unsigned int)%s > (unsigned int)%s)'%(x,y),'((unsigned int)%s <= (unsigned int)%s)'%(x,y))
                elif op=='hs': setT('((unsigned int)%s >= (unsigned int)%s)'%(x,y),'((unsigned int)%s < (unsigned int)%s)'%(x,y))
                else: raise Skip(mn)
            return
        if mn=='fcmp/gt': p='(%s > %s)'%(fx(c.gf(a[1])),fx(c.gf(a[0]))); setT(p,'!'+p); return
        if mn=='fcmp/eq': p='(%s == %s)'%(fx(c.gf(a[1])),fx(c.gf(a[0]))); setT(p,'(%s != %s)'%(fx(c.gf(a[1])),fx(c.gf(a[0])))); return
        raise Skip(mn)
    def parse_ops(raw):
        ops=raw
        if ';' in raw: ops=raw.split(';',1)[0].strip()
        return [x.strip() for x in re.split(r',(?![^(]*\))',ops)] if ops else []
    def target_of(raw):
        t=gen_cfg.target_of(raw)
        if t is None: raise Skip('target')
        return t

    # ---- text of nested statements ----
    def ind(lst): return '\n'.join('    '+l for x in lst for l in x.split('\n'))
    def blk(lst):
        if len(lst)==1 and lst[0] in ('break;','continue;'): return lst[0]
        return '{\n%s\n}'%ind(lst)
    def mkif(cond,A,B):
        if not A and not B: return None
        if not A: cond,A,B=negate(cond),B,[]
        s='if (%s) %s'%(uw(cond),blk(A))
        if B:
            if len(B)==1 and B[0].startswith('if ('): s+=' else '+B[0]
            else: s+=' else '+blk(B)
        return s
    def emit(s):
        if s:
            c.blocks[-1].append(s)
            c.nemit+=1; _SHARE[3]+=1          # c.nemit goes back with a restore, the count of the work done does not (share_spent)
            if c.nemit>c.emit_limit: raise Skip('bloat: arms that meet at different joins were written out once per path (%d statements)'%c.nemit)      # the flat form is linear in the function's size

    # ---- machine state ----
    def regs_state(): return (dict(c.R),dict(c.FR),c.fpul,dict(c.stack),c.macl,c.D,list(c.pend),(c.sz,c.swapped,dict(c.XF)),c.pcalls)
    def set_regs(st):
        c.kept={}                            # a value kept across a call (kept_by) is followed in a straight line only
        c.R,c.FR,c.fpul,c.stack,c.macl,c.D,c.pend=dict(st[0]),dict(st[1]),st[2],dict(st[3]),st[4],st[5],list(st[6])
        if len(st)>7: c.sz,c.swapped,c.XF=st[7][0],st[7][1],dict(st[7][2])
        if len(st)>8: c.pcalls=st[8]
    # a snapshot keeps the statement lists themselves (their callers hold them) and restores their contents
    def snap():
        d={k:v for k,v in c.__dict__.items() if k not in ('blocks','stmts','sr_marks','live')}
        marks=[list(m) for m in c.__dict__.get('sr_marks',[])]       # each mark holds its statement list itself: a deep copy would hold another list
        d=copy.deepcopy(d); d['live']=c.__dict__.get('live')        # the liveness is computed once and never changed: kept as it is (the largest part of a snapshot, FUN_0c0bc420: 117 of 250 KB)
        return d,[(b,list(b)) for b in c.blocks],marks
    def restore(s):
        d,bl,marks=s
        live_=d.get('live')
        c.__dict__.clear(); c.__dict__.update(copy.deepcopy({k:v for k,v in d.items() if k!='live'})); c.live=live_
        if marks: c.sr_marks=[list(m) for m in marks]
        for b,saved in bl: b[:]=saved
        c.blocks=[b for b,_ in bl]; c.stmts=c.blocks[0]
    def fresh(isf):
        t=('u%d' if isf else 't%d')%c.ntemp; c.ntemp+=1; return t
    def xf_snapshot(bank):
        """Fill the unset registers of bank (the matrix bank as the caller left it) with the values st_ext reads from the hardware."""
        m_=fresh(True); emit('float %s[16];'%m_)
        c.protos['_builtin_st_ext']=('float (*)[4]',)
        emit('_builtin_st_ext((float (*)[4])%s);'%m_)
        for i in range(16):
            if 'fr%d'%i not in bank: bank['fr%d'%i]=('e','%s[%d]'%(m_,i))
        c.xf_entry=True
    c.xf_snapshot=xf_snapshot
    def uninit(r):
        isf=r.startswith('fr')
        v=fresh(isf); emit('%s %s;'%('float' if isf else 'int',v)); (c.FR if isf else c.R)[r]=('e',v)
    c.uninit=uninit
    c.wrote_somewhere={'r%d'%int(m_.group(1)) for x_ in ins for m_ in [re.search(r',r(\d+)\s*(;|$)',x_[1].split(';')[0])] if m_ and x_[0] not in ('cmp/eq','cmp/ge','cmp/gt','cmp/hi','cmp/hs','tst') and 8<=int(m_.group(1))<=14}
    c.wrote_somewhere|={'fr%d'%int(m_.group(1)) for x_ in ins for m_ in [re.search(r'(?:^|,)\s*fr(\d+)\s*$',x_[1].split(';')[0].strip())]      # float registers too, but
                        if m_ and x_[0].startswith('f') and not x_[0].startswith('fcmp') and not 4<=int(m_.group(1))<=11}   # not the arguments fr4-fr11

    # registers that a loop changes from one pass to the next are C variables updated where the instruction runs;
    # everything else stays a symbolic expression
    def commit():
        if not c.lv: return
        pend=[]
        for r in sorted(c.lv):
            isf=r.startswith('fr'); v=(c.FR if isf else c.R).get(r); var=c.lv[r]
            if v is None or v==DIRTY or v==('e',var): continue
            if isinstance(v,int) and c.lvk.get(r)==v: continue                       # a function's address already stored in the variable and kept as the constant
            if isinstance(v,tuple) and v[0]=='addr': raise Skip('addr loop variable')
            pend.append([r,var,v,isf])
        if not pend: return
        pat=re.compile(r'\b(%s)\b'%'|'.join(p[1] for p in pend))
        def old(v): return isinstance(v,tuple) and v[0]=='e' and pat.search(v[1])
        pr={p[0] for p in pend}
        def keep(expr,isf):
            t=fresh(isf); emit('%s %s = %s;'%('float' if isf else 'int',t,expr)); return ('e',t)
        for m,isf in ((c.R,False),(c.FR,True)):
            for r,v in list(m.items()):
                if r not in pr and old(v): m[r]=keep(v[1],isf)
        for k,v in list(c.stack.items()):
            if old(v): c.stack[k]=keep(v[1],k[1]=='f')
        if c.T is not None and pat.search(c.T):
            t=keep(c.T,False)[1]; c.neg[t]='!'+t; c.T=t
        if c.fpul is not None and old(c.fpul): c.fpul=keep(c.fpul[1],False)
        if c.macl is not None and old(c.macl): c.macl=keep(c.macl[1],False)
        left=list(pend)
        while left:
            pick=None
            for p in left:
                if not any(q is not p and isinstance(q[2],tuple) and re.search(r'\b%s\b'%p[1],q[2][1]) for q in left): pick=p; break
            if pick is None:
                # a cycle (a swap): copy one new value out first
                q=[q for q in left if isinstance(q[2],tuple) and any(o is not q and re.search(r'\b%s\b'%o[1],q[2][1]) for o in left)][0]
                q[2]=keep(q[2][1],q[3]); continue
            emit('%s = %s;'%(pick[1],fx(pick[2]) if pick[3] else ex(pick[2])))
            if isinstance(pick[2],int) and not pick[3]: c.lvconst[pick[1]]=pick[2]      # the variable holds this constant until it is assigned again
            else: c.lvconst.pop(pick[1],None)
            if isinstance(pick[2],int) and not pick[3] and canon(pick[2]) in FUNCS:
                c.lvk[pick[0]]=pick[2]           # a call target: the call must still see the constant, so the register keeps it (the variable has it too)
            else:
                (c.FR if pick[3] else c.R)[pick[0]]=('e',pick[1])
            left.remove(pick)

    def step(i):
        c.nstep=getattr(c,'nstep',0)+1
        if c.nstep>40*c.emit_limit: raise Skip('bloat: the reading walked %d instructions (paths that multiply)'%c.nstep)      # the flat form is linear in the function's size
        mn,ops,pc=ins[i]
        if c.in_prologue and not (mn=='sts.l' or (mn in('mov.l','fmov.s') and parse_ops(ops)[1:]==['@-r15']) or (mn=='add' and parse_ops(ops)[1:]==['r15'])):
            c.in_prologue=False; c.pro_D=c.D      # the depth the prologue left: an add that stays at or above it frees pushed words, not the frame
        if mn in ('tst.b','and.b','or.b','xor.b') and parse_ops(ops)[1:]==['@(r0,gbr)']:
            # a byte at GBR + r0 read, combined with an immediate and written back (tst.b only sets T)
            imm=int(parse_ops(ops)[0].lstrip('#'),0)&0xff
            c.protos['_builtin_get_gbr']=()
            ad=('expr','(%s + (int)_builtin_get_gbr())'%ex(c.gi('r0')))
            v=load('b',ad)
            if mn=='tst.b':
                x='((unsigned char)%s & %d)'%(ex(v),imm); setT('(%s == 0)'%x,'(%s != 0)'%x)
            else:
                op={'and.b':'&','or.b':'|','xor.b':'^'}[mn]
                store('b',ad,('e','((unsigned char)%s %s %d)'%(ex(v),op,imm)))
        elif mn.startswith('cmp') or mn.startswith('tst') or mn.startswith('fcmp'): set_T(mn,parse_ops(ops))
        elif mn=='dt':
            r=parse_ops(ops)[0]; c.R[r]=iop('sub',c.gi(r),1); commit(); x=ex(c.R[r]); setT('(%s == 0)'%x,'(%s != 0)'%x)
        elif mn=='trapa':                               # a trap (an assertion, a system call): the SDK's own intrinsic
            c.protos['_builtin_trapa']=('int',)
            emit('_builtin_trapa(%d);'%(int(parse_ops(ops)[0].lstrip('#'),0)&0xff))
        elif mn in ('braf','bsrf','rte'): raise Skip('flow '+mn)
        else:
            try:
                if exec1(mn,ops) == 'rts': raise Skip('rts in slot')
            except Skip as e:
                if '@@' not in str(e) and not str(e).endswith(')'): e.args=(str(e)+' @%x'%pc,)
                raise
        commit()

    def merge_arms(stA,stB,A,B):
        """The state after an if / else whose arms both reach the same place. A and B are the arms' statements; a register
        the arms leave different becomes a variable assigned in each arm."""
        ea,eb=not A,not B
        pendM=list(stA[6])
        if stA[5]==stB[5] and len(stA[6])!=len(stB[6]):      # the same depth, but one arm's call took the pushed words as its arguments and the other's did not: nothing stays pending
            pendM=[]; stA=stA[:6]+([],)+stA[7:]; stB=stB[:6]+([],)+stB[7:]
        if stA[5]!=stB[5] or len(stA[6])!=len(stB[6]): raise Skip('stack pointer differs (%s vs %s, pending %d vs %d) at %x join %s'%(stA[5],stB[5],len(stA[6]),len(stB[6]),ins[getattr(c,'_bi',0)][2],('%x'%ins[c._bj][2]) if getattr(c,'_bj',-1)>=0 else 'none'))
        for k_,(pa_,pb_) in enumerate(zip(stA[6],stB[6])):
            if pa_==pb_: continue
            # a pushed value (an argument for a call after the join) that the arms set differently: a variable assigned in each arm
            fa_=isfp(pa_); fb_=isfp(pb_)
            if fa_!=fb_ or (not fa_ and (isinstance(pa_,tuple) and pa_[0]=='addr' or isinstance(pb_,tuple) and pb_[0]=='addr')): raise Skip('stack pointer differs (pushed values differ in kind)')
            xa_=pa_[1] if fa_ else pa_; xb_=pb_[1] if fb_ else pb_
            f_=fx if fa_ else ex
            var_=fresh(fa_); emit('%s %s;'%('float' if fa_ else 'int',var_))
            A.append('%s = %s;'%(var_,f_(xa_))); B.append('%s = %s;'%(var_,f_(xb_)))
            pendM[k_]=('fpend',('e',var_)) if fa_ else ('e',var_)
        if stA[7]!=stB[7]: raise Skip('FPU bank or size mode differs')
        R={}; FR={}
        for sa,sb,out,isf in ((stA[0],stB[0],R,False),(stA[1],stB[1],FR,True)):
            for r in sorted(set(sa)|set(sb)):
                va=sa.get(r); vb=sb.get(r)
                if va==vb:
                    if va is not None: out[r]=va
                    continue
                bad=lambda v: v is not None and (v==DIRTY or (isinstance(v,tuple) and v[0] in ('addr','srx')))
                if (not isf and isinstance(va,tuple) and isinstance(vb,tuple) and va[0]=='srx' and vb[0]=='srx' and va[1:3]==vb[1:3]
                        and (va[2]==0xFFFFFF0F or va[4:]==vb[4:])):
                    # the same SR word built with a different value or-ed in on each arm (the next interrupt mask): the values go into one
                    # variable, and the word after the join is the SR bits with that variable. set_imask takes it; the restore of SR
                    # (sr_read) comes from the mark both arms read it at (the same, or the mask form which does not use it)
                    Va=0 if va[3] is None else va[3]; Vb=0 if vb[3] is None else vb[3]
                    var=fresh(False); emit('int %s;'%var)
                    A.append('%s = %s;'%(var,ex(Va))); B.append('%s = %s;'%(var,ex(Vb)))
                    out[r]=('srx',va[1],va[2],('e',var))+va[4:]; continue
                if bad(va) or bad(vb) or (va is None and vb is None):
                    out[r]=DIRTY; c.dwhy[r]='%s | %s'%(str(va)[:40],str(vb)[:40]); continue
                own=('s','a%d'%int(r[1:])) if not isf and r[1:].isdigit() and 4<=int(r[1:])<=7 else ('s','f%d'%int(r[2:])) if isf and r[2:].isdigit() and 4<=int(r[2:])<=11 else None
                if own:         # an argument register an arm never touched, with no call made yet, still holds the function's own argument
                    if va is None and stA[8]==0: va=own
                    if vb is None and stB[8]==0: vb=own
                    if own in (va,vb): (c.fuse if isf else c.iuse).add(int(own[1][1:]))      # the argument is now read: it is a parameter
                    if va==vb:
                        out[r]=va; continue
                if isf and r=='fr0' and ((va is None and stA[8]) or (vb is None and stB[8])):
                    out[r]=DIRTY; c.dwhy[r]='fr0 left by a call on one arm'; continue      # the arm that called holds its callee's float result, which C cannot name (a void callee)
                if va is None or vb is None:
                    # one arm never sets the register: the code after the join reads it only where it was set (the compiler keeps the two
                    # in step), so it becomes a variable assigned on the arm that sets it
                    var=fresh(isf); ty='float' if isf else 'int'; f=fx if isf else ex
                    emit('%s %s;'%(ty,var))
                    (A if va is not None else B).append('%s = %s;'%(var,f(va if va is not None else vb)))
                    out[r]=('e',var); continue
                var=fresh(isf); ty='float' if isf else 'int'; f=fx if isf else ex
                late=c.cond_tmps and re.search(r'\b(%s)\b'%'|'.join(sorted(c.cond_tmps)),f(va)+' '+f(vb))     # a value the folded condition computes
                if (not ea and not eb) or late:
                    emit('%s %s;'%(ty,var)); A.append('%s = %s;'%(var,f(va))); B.append('%s = %s;'%(var,f(vb)))
                elif eb:
                    emit('%s %s = %s;'%(ty,var,f(vb))); A.append('%s = %s;'%(var,f(va)))
                else:
                    emit('%s %s = %s;'%(ty,var,f(va))); B.append('%s = %s;'%(var,f(vb)))
                out[r]=('e',var)
        argslots={}
        for k in sorted(set(stA[3])|set(stB[3])):
            if k[0]>=0 and stA[3].get(k)!=stB[3].get(k):          # a stack argument slot the arms left different: a variable carries it
                nslot=8+k[0]//4
                if k[1]=='f':           # the float form: the arm that did not write it leaves the parameter's bits, read as a float (sprPutCropH)
                    tv=fresh(True); emit('float %s;'%tv)
                    for blk_,st_ in ((A,stA),(B,stB)):
                        v_=st_[3].get(k)
                        if v_ is None: c.iuse.add(nslot); v_=('e','*(float *)&a%d'%nslot)
                        blk_.append('%s = %s;'%(tv,fx(v_)))
                    argslots[k]=('e',tv); continue
                tv=fresh(False); emit('int %s = 0;'%tv)
                for blk_,st_ in ((A,stA),(B,stB)):
                    v_=st_[3].get(k)
                    if v_ is None: c.iuse.add(nslot); v_=('s','a%d'%nslot)
                    blk_.append('%s = %s;'%(tv,ex(v_)))
                argslots[k]=('e',tv)
        stack={k:v for k,v in stA[3].items() if stB[3].get(k)==v}
        stack.update(argslots)
        def special(a_,b_):
            # fpul / macl: equal, or set on both arms to different values (a variable assigned in each arm)
            if a_==b_: return a_
            if a_ is None or b_ is None or a_==DIRTY or b_==DIRTY or isinstance(a_,tuple) and a_[0] in ('addr','srx') or isinstance(b_,tuple) and b_[0] in ('addr','srx'): return None
            v_=fresh(False); emit('int %s;'%v_); A.append('%s = %s;'%(v_,ex(a_))); B.append('%s = %s;'%(v_,ex(b_)))
            return ('e',v_)
        set_regs((R,FR,special(stA[2],stB[2]),stack,special(stA[4],stB[4]),stA[5],pendM)); c.pcalls=max(stA[8],stB[8])

    def outer_join(J):
        """A join inside a loop that is not running (one arm entered the cycle partway) is where that loop leaves."""
        for _ in range(8):
            if J==gen_cfg.EXIT: return J
            hl=G.innermost(J)
            if hl is None or hl in c.active: return J
            E,_o=G.loop_exit(hl)
            if E is None: return J
            J=E
        return J
    # ---- compound conditions: a block that only tests (loads, moves, compares) and branches to where the branch before it goes
    # is the second half of `a && b` / `a || b`; folded into one condition, the code both reach is written once, not once per test ----
    _PURE=re.compile(r'^(mov|mov\.[bwl]|cmp/\w+|tst|fcmp/\w+|exts\.[bw]|extu\.[bw]|and|or|xor|add|sub|neg|not|shll\d*|shlr\d*|shal|shar|'
                     r'fmov|fmov\.s|fldi[01]|mova|nop)$')
    def pure_ins(k):
        mn,ops,pc=ins[k]; a=parse_ops(ops)
        if not _PURE.match(mn): return False
        if a and '@' in a[-1]: return False                 # a store
        return not any(x.startswith('@-') for x in a)
    def cond_block(x):
        """Nodes x..k entered only from the one before, all pure, ending in bt/bf (a delayed one with a pure slot): k, or None."""
        k=x
        for _ in range(12):
            if k not in G.succ: return None
            mn=ins[k][0]
            if mn in ('bt','bf','bt/s','bf/s'):
                return k if not mn.endswith('/s') or (k+1<len(ins) and pure_ins(k+1)) else None
            if not pure_ins(k) or G.succ[k]!=[k+1] or len(G.pred.get(k+1,[]))!=1: return None
            k+=1
        return None
    def written(a_,b_):
        w={'T'}
        for k in range(a_,b_+1):
            mn,ops,pc=ins[k]; a=parse_ops(ops)
            if mn.startswith(('cmp','tst','fcmp')): continue
            for x in a:
                if x.startswith('@') and x.endswith('+'): w|=set(re.findall(r'\b(f?r\d+)\b',x))
            if a and not a[-1].startswith('@'):
                for r_ in re.findall(r'\b(f?r\d+|dr\d+)\b',a[-1]):
                    w|={'fr%d'%int(r_[2:]),'fr%d'%(int(r_[2:])+1)} if r_.startswith('dr') else {r_}
        return w
    def logic(op,a,b):
        p='(%s %s %s)'%(a,op,b); n='(%s %s %s)'%(negate(a),'||' if op=='&&' else '&&',negate(b))
        c.neg[p]=n; c.neg[n]=p; return p
    def test_at(x,st,depth,inside,keep=frozenset()):
        """The test chain starting at node x, run from state st: (taken, fall, cond that holds when it falls, state on the taken
        side, state on the falling side, registers it writes, its nodes), or None when x does not start one. Every way into x
        must come from inside the condition being built (the nodes in inside)."""
        if depth>30 or not isinstance(x,int) or x in keep or x not in G.succ or not G.pred.get(x) or not set(G.pred[x])<=inside: return None
        k=cond_block(x)
        if k is None: return None
        mn,ops,pc=ins[k]
        t2=addr2idx.get(gen_cfg.target_of(ops)); f2=k+(2 if mn.endswith('/s') else 1)
        if t2 is None or t2==f2: return None
        before=regs_state(); T0=c.T
        set_regs(st)
        lines=[]; c.blocks.append(lines)
        try:
            for k_ in range(x,k): step(k_)
            if mn.endswith('/s'): step(k+1)
            ok=c.T is not None
        except Skip: ok=False
        c.blocks.pop()
        pref=[]; decl=[]
        for l_ in lines:
            m_=re.match(r'^(?:(int|float) )?([tu]\d+)(?: = (.*))?;$',l_)
            if not m_: ok=False; break
            if m_.group(1): decl.append('%s %s;'%(m_.group(1),m_.group(2)))
            if m_.group(3) is not None: pref.append('%s = %s'%(m_.group(2),m_.group(3)))
        if not ok:
            set_regs(before); c.T=T0; return None
        for d_ in decl: emit(d_)
        c2=c.T if mn.startswith('bf') else negate(c.T)        # holds when the block falls through
        if pref:
            c.cond_tmps|={p_.split(' = ',1)[0] for p_ in pref}       # assigned inside the condition: not known before the if
            P=', '.join(pref); n2=negate(c2)
            q='(%s, %s)'%(P,uw(c2)); nq='(%s, %s)'%(P,uw(n2)); c.neg[q]=nq; c.neg[nq]=q; c2=q
        after=regs_state(); set_regs(before); c.T=T0
        w=written(x,k+1 if mn.endswith('/s') else k-1)
        mine=set(range(x,k+1))
        j_,f_,c_,sf,sj,w2,_,n2=fold(t2,f2,c2,after,depth+1,inside|mine,keep)
        return j_,f_,c_,sj or after,sf or after,w|w2,mine|n2
    def fold(j,f,cond,pre=None,depth=0,inside=frozenset(),keep=frozenset()):
        """Folds the test chains at the head of either arm into cond. Returns (j, f, cond, state for A, state for B, registers the
        folded tests write, folded, the folded nodes)."""
        if getattr(c,'flat',False) or getattr(c,'live',None) is None: return j,f,cond,None,None,set(),False,set()
        if pre is None: pre=regs_state()
        sA=sB=None; folded=False; W=set(); N=set(inside)
        for _ in range(8):
            moved=False
            for side in ('A','B'):
                x=f if side=='A' else j
                r=test_at(x,(sA if side=='A' else sB) or pre,depth,N,keep|{j if side=='A' else f})      # a nested chain must not swallow the other arm
                if r is None: continue
                tj,tf,tc,sa,sb,w,nodes=r
                if side=='A':           # A is the chain: it ends at j (the shared place) or goes on
                    if w & c.live.get(j,_ALLREGS|{'T'}): continue
                    if tj==j: f,cond,sA=tf,logic('&&',cond,tc),sb
                    elif tf==j: f,cond,sA=tj,logic('&&',cond,negate(tc)),sa
                    else: continue
                else:                   # B is the chain: it ends at f or goes on
                    if w & c.live.get(f,_ALLREGS|{'T'}): continue
                    if tf==f: j,cond,sB=tj,logic('||',cond,tc),sa
                    elif tj==f: j,cond,sB=tf,logic('||',cond,negate(tc)),sb
                    else: continue
                W|=w; N|=nodes; moved=folded=True
            if not moved: break
        return j,f,cond,sA,sB,W,folded,N-set(inside)

    def branch(i,j,f,cond,stops,tA=None):
        T0=c.T
        c._tends=[]; c._tvar=None
        j,f,cond,sA,sB,_w,folded,_n=fold(j,f,cond,None,0,frozenset([i]))
        if folded: tA=None
        c._fold=(sA,sB); c._foldn=_n
        r=branch0(i,j,f,cond,stops,tA)
        ends=c._tends
        # after the join the flag is what it was before the branch if neither arm changed it (the compiler reuses it: movt after the
        # join), what the one arm that goes on left it, and unknown otherwise
        if tA is not None and len(ends)==2 and ends[0]==('1' if tA else '0') and ends[1]==('0' if tA else '1'): c.T=T0
        elif tA is not None and len(ends)==1: c.T=ends[0]
        elif c._tvar: c.T=c._tvar
        else: c.T=None
        return r
    def share_entry(i,j,f,cond,stops2,J,tA,_KT,stops=None,own=frozenset()):
        """A body the original enters from two places is written once. The taken arm of the branch at i is a straight run of code R that
        FALLS INTO the node X (an init, then the body), and the fall-through arm starts with a test whose taken side is X itself (a
        later state, jumping straight to the body) and whose other side goes on to J without X. The arms meet only at J, so each was
        walked on its own and X written once per arm. Written as `if (cond) {D} else {R}` (D: what merging the two ways into X
        needs) and then `if (!cond || taken) {X} else {the way past it}`. Returns what branch0 returns, or None (nothing changed)
        when the code is not that shape or reading it this way fails. J is where the arms meet (EXIT when they end at separate
        returns). cond is read twice, so it must name only variables R does not assign."""
        if getattr(c,'flat',False) or getattr(c,'live',None) is None or c.loopstack: return None
        if re.search(r'\*|\w\(|\[|->|@@',cond): return None
        before=snap()
        def undo(): restore(before); return None
        pre=regs_state(); T0=c.T
        try:
            r=test_at(f,pre,0,frozenset([i]),frozenset([j]))
        except Skip: return undo()
        if r is None: return undo()
        X,tf,tc,sa,sb,_w,nodes=r
        k=max(nodes)
        if not isinstance(X,int) or X in (j,J,tf) or X not in G.succ or tf==J and False: return undo()
        if X in G.reach(tf) or X in G.loops or j in G.loops or i in G.loops: return undo()
        seq=[]; n=j
        for _ in range(400):
            if n==X: break
            if n in seq or n not in G.succ or len(G.succ[n])!=1 or len(G.pred[n])!=1: return undo()
            seq.append(n); n=G.succ[n][0]
        else: return undo()
        if not seq or G.pred[j]!=[i] or sorted(G.pred[X])!=sorted([seq[-1],k]): return undo()
        try:
            # the way into X from the taken arm: R, then X
            set_regs(pre); c.T=_KT
            if tA is not None: setT('0','1') if tA else setT('1','0')
            stopsR=dict(stops2); stopsR[X]='join'
            R=[]; c.blocks.append(R); oR=exec_from(j,stopsR,False); stR=regs_state(); c.blocks.pop()
            if oR!=('reach',X): return undo()
            names=set(re.findall(r'\b[A-Za-z_]\w*\b',cond))-{'int','unsigned','signed','char','short','float','long'}
            if any(re.search(r'\b%s\s*=(?!=)'%re.escape(v),x) for x in R for v in names): return undo()
            D=[]
            merge_arms(stR,sa,R,D)                     # both ways into X leave the registers one way: a variable assigned on each
            emit(mkif(cond,D,R))
            c.T=None
            stopsX=stops2
            if isinstance(stops2.get(X),tuple):        # X is also a shared node of this branch (share_join): written here, by this form
                stopsX=dict(stops2); del stopsX[X]
            Xl=[]; c.blocks.append(Xl); oX=exec_from(X,stopsX,False); stX=regs_state(); c.blocks.pop()
            set_regs(sb); c.T=None
            S=[]; c.blocks.append(S); oS=exec_from(tf,stops2,False); stS=regs_state(); c.blocks.pop()
            K=logic('||',negate(cond),negate(tc))
            if c.shr_open:                              # a path inside ends at a shared node (share_join): nothing may run after it on that path
                if softs(R) or softs(D): return undo()
                sf_=(softs(Xl)|softs(S))-own
                if sf_ and not (oX[0]=='end' and oS[0]=='end') and not (oX[0]=='reach' and oX[1] in share_safe(sf_)): return undo()
            if oX[0]=='end' and oS[0]=='end':          # both leave the function (return, break or continue): nothing to merge
                emit(mkif(K,Xl,S))
                c._tends=[]
                return ('end',)
            if oX[0]!='reach' or oS[0]!='reach' or oX[1]!=oS[1]: return undo()
            merge_arms(stX,stS,Xl,S)
            emit(mkif(K,Xl,S))
        except Skip: return undo()
        c._tends=[]
        return oX

    # ---- a node several paths reach before the place where all of them meet is written once ----
    # The arms of a branch (or of a jump table) are read up to their join J. A node X that two of those paths reach and a third skips
    # is not J, so each path ran on through X by itself and X was written once per path (a state's body that the state before falls
    # into, a tail several arms share, the fail code of a ladder of tests). X belongs to the branch that is the last node every way
    # into X passes (its immediate dominator): while that branch's arms are read, a path that reaches X ENDS there (a mark is left in
    # its place), and X is written once after the branch:
    #       int g = 0;  if (..) { ..; g = 1; } else { .. }      the mark: what the paths into X leave different, and which node
    #       if (g == 1) { X }                                    no test when every path that goes on goes to X
    # (under a flag only when X holds a branch and is long enough: share_join1). Any failure of this reading leaves the branch written
    # the old way. GEN_SHARE=0 switches it off; GEN_SHARE_LOG=1 lists on stderr each node written once and each try given up.
    # A path that ended at a mark must run nothing more before X: a statement holding a mark is always the last of its block. So an
    # if with a mark inside keeps its other arm in the else (never after it), and an arm that goes on reads on, inside the arm, to a
    # join the owning branch itself stops at (share_safe): the code after any join nearer than that would run on the marked path too.
    _SHRP=re.compile(r'@@SHR(\d+)\.(\d+)@@')
    _SHARE_MIN=4          # instructions from the node to the join: fewer cost less written twice than a flag set and tested
    def softs(lst):
        """The shared nodes (their numbers) that marks inside these statements wait for."""
        return {int(m_.group(1)) for x in lst if isinstance(x,str) and '@@SHR' in x for m_ in _SHRP.finditer(x)}
    def share_check(n,stops):
        """The reading is about to go on at node n in the current block: no statement of that block may hold a mark (the path that
        ended there would run what follows). A last check behind the rules that keep it so."""
        if c.shr_open and stops.get(n)!='join' and softs(c.blocks[-1]): raise Skip('shared node: code would follow a path that waits for it')
    def share_safe(ids):
        """The joins a path may stop at while marks of these shared nodes wait: the ones their owning branches stop at."""
        return frozenset.intersection(*[c.shr_safe[k] for k in ids])
    def share_stops(stops,safe):
        """stops without the joins that are not safe: the reading goes on through them."""
        return {n:k for n,k in stops.items() if k!='join' or n in safe}
    _SKIDS={}
    def share_kids(d):
        if not _SKIDS:
            _SKIDS[None]=[]
            for n in G.nodes:
                if len(G.pred[n])>=2 and G.idom.get(n) is not None: _SKIDS.setdefault(G.idom[n],[]).append(n)
        return _SKIDS.get(d,[])
    def join_of(i,stops,J):
        """The join of the branch at i as its arms see it, and the stops with it."""
        J=outer_join(J)
        if c.loopstack and J!=gen_cfg.EXIT and J not in G.loops[c.loopstack[-1]]:
            J2=G.ijoin_in(i,G.loops[c.loopstack[-1]])           # the real join is outside the loop (the arms leave it): meet inside it instead
            if J2!=gen_cfg.EXIT: J=J2
        stops2=dict(stops)
        if J!=gen_cfg.EXIT and (J not in stops2 or stops2[J]=='cont'):
            if not c.loopstack or J in G.loops[c.loopstack[-1]]: stops2[J]='join'
        return J,stops2
    _SAFE=re.compile(r'^\w+ = [^*/%\[]*;$')
    def safe_sets(lines):
        """Assignments that read no memory and call nothing: harmless on a path that does not need them."""
        return all(_SAFE.match(l) and not re.search(r'\w\(|->|@@',l) for l in lines)
    def merge_many(sts,lists,live):
        """The state at a node several paths reach (sts: the state each leaves, lists: where each one's assignments go): what all
        agree on stays, a register they leave different that the code from the node on reads (live) becomes a variable assigned on
        each path, the others are unknown from there on. As merge_arms, for any number of paths."""
        s0=sts[0]
        if any(st[5]!=s0[5] or st[6]!=s0[6] for st in sts): raise Skip('shared node: stack pointer differs')
        if any(st[7]!=s0[7] for st in sts): raise Skip('shared node: FPU bank or size mode differs')
        bad=lambda v: v is not None and (v==DIRTY or (isinstance(v,tuple) and v[0] in ('addr','srx')))
        R={}; FR={}
        for k,isf,out in ((0,False,R),(1,True,FR)):
            for r in sorted(set().union(*[set(st[k]) for st in sts])):
                vs=[st[k].get(r) for st in sts]
                if all(v==vs[0] for v in vs):
                    if vs[0] is not None: out[r]=vs[0]
                    continue
                if any(bad(v) for v in vs):
                    out[r]=DIRTY; c.dwhy[r]='paths into a shared node differ'; continue
                own=('s','a%d'%int(r[1:])) if not isf and r[1:].isdigit() and 4<=int(r[1:])<=7 else ('s','f%d'%int(r[2:])) if isf and r[2:].isdigit() and 4<=int(r[2:])<=11 else None
                if own:         # an argument register a path never touched, with no call made yet, still holds the function's own argument
                    vs=[own if v is None and st[8]==0 else v for v,st in zip(vs,sts)]
                    if all(v==vs[0] for v in vs):
                        (c.fuse if isf else c.iuse).add(int(own[1][1:])); out[r]=vs[0]; continue
                elif live is not None and r not in live:
                    out[r]=DIRTY; c.dwhy[r]='not read after the shared node'; continue
                if isf and r=='fr0' and any(v is None and st[8] for v,st in zip(vs,sts)):
                    out[r]=DIRTY; c.dwhy[r]='fr0 left by a call on one path'; continue
                if own and own in vs: (c.fuse if isf else c.iuse).add(int(own[1][1:]))
                var=fresh(isf); emit('%s %s;'%('float' if isf else 'int',var))
                for v,l in zip(vs,lists):
                    if v is not None: l.append('%s = %s;'%(var,(fx if isf else ex)(v)))
                out[r]=('e',var)
        if 'fr0' not in FR and any(st[8] for st in sts):
            FR['fr0']=DIRTY; c.dwhy['fr0']='left by a call on a path into a shared node'      # a callee's float result, which only the code right after that call can name
        stack={k:v for k,v in s0[3].items() if all(st[3].get(k)==v for st in sts)}
        for k in sorted(set().union(*[set(st[3]) for st in sts])):
            if k[0]>=0 and any(st[3].get(k)!=s0[3].get(k) for st in sts):          # a stack argument slot the paths left different: a variable carries it
                nslot=8+k[0]//4; isf=k[1]=='f'
                tv=fresh(isf); emit('float %s;'%tv if isf else 'int %s = 0;'%tv)
                for st,l in zip(sts,lists):
                    v_=st[3].get(k)
                    if v_ is None: c.iuse.add(nslot); v_=('e','*(float *)&a%d'%nslot) if isf else ('s','a%d'%nslot)
                    l.append('%s = %s;'%(tv,(fx if isf else ex)(v_)))
                stack[k]=('e',tv)
        def special(k):
            vs=[st[k] for st in sts]
            if all(v==vs[0] for v in vs): return vs[0]
            if any(v is None or bad(v) for v in vs): return None
            v_=fresh(False); emit('int %s;'%v_)
            for v,l in zip(vs,lists): l.append('%s = %s;'%(v_,ex(v)))
            return ('e',v_)
        set_regs((R,FR,special(2),stack,special(4),s0[5],list(s0[6]),s0[7])); c.pcalls=max(st[8] for st in sts)

    def share_join(doms,stops,J,stops2,runner):
        skip=set()
        for _ in range(4):
            r=share_join1(doms,stops,J,stops2,runner,skip)
            if not isinstance(r,set): return r
            skip|=r                 # nodes only one path reached: nothing to share, read again without them
        return None
    def share_size(X,cut):
        """Instructions from X to the next join or shared node, the function's ending left out (the pops and the return: C writes
        `return` for them at no cost, wherever it stands)."""
        def ending(k):
            mn,ops,pc=ins[k]
            return mn in ('rts','nop','bra') or '@r15+' in (ops or '') or (mn=='add' and (ops or '').split(';')[0].strip().endswith(',r15'))
        return sum(1 for k in G.reach_cut(X,cut-{X}) if not ending(k))
    def share_join1(doms,stops,J,stops2,runner,skip):
        """Reads the branch (runner) with the nodes it owns as shared nodes, then writes each once. doms: the branch's nodes (its
        folded tests included). Returns what the branch returns, or None (nothing changed) when it owns no such node or the reading
        fails: the caller then writes it the old way."""
        if not _SHARE[0] or _SHARE[1]>=48 or getattr(c,'flat',False): return None
        if share_spent(_SHARE[3],c.emit_limit):
            if os.environ.get('GEN_SHARE_LOG') and _SHARE[0] is True: _SHARE[0]=1; _tp_sys.stderr.write('share_join: no more tries, %d statements written\n'%_SHARE[3])
            return None
        cur_loop=c.loopstack[-1] if c.loopstack else None
        Xs=[]
        for d in doms:
            for X in share_kids(d):
                if X==J or X in stops or X in G.loops or X in Xs or X in skip or G.innermost(X)!=cur_loop: continue
                Xs.append(X)
        cut=set(stops2)|set(Xs)
        Xs=[X for X in Xs if share_size(X,cut)>=_SHARE_MIN]
        if not Xs or len(Xs)>24: return None
        Xs.sort(key=lambda X:(-len(G.reach(X)),X))
        if any(Xs[a] in G.reach(Xs[b]) for a in range(len(Xs)) for b in range(a+1,len(Xs))): return None
        before=snap()
        try:
            ids=[]; stopsX=dict(stops)
            for X in Xs:
                c.nshr+=1; c.shr[c.nshr]=[]; stopsX[X]=('share',c.nshr); ids.append(c.nshr)
                c.shr_safe[c.nshr]=frozenset(n_ for n_,k_ in stops2.items() if k_=='join')
            c.shr_open+=1
            out=[]; c.blocks.append(out)
            try: o=runner(stopsX,frozenset(ids))
            finally: c.blocks.pop()
            if not any(c.shr[k] for k in ids):          # no path reached one: as before
                for k in ids: del c.shr[k]; del c.shr_safe[k]
                c.shr_open-=1; c.blocks[-1].extend(out); return o
            cur=regs_state() if o[0]!='end' else None; Z=o[1] if o[0]!='end' else None
            pre=[]; g=None; sub={}; once=set(); tested=[]
            base=stops2
            if softs(out)-set(ids): base=share_stops(stops2,share_safe(softs(out)-set(ids)))      # a path waits for a node of an outer branch: the code here reads on to a join that branch stops at, as the arms did
            for n,(X,k) in enumerate(zip(Xs,ids)):
                arr=c.shr[k]
                if not arr: continue
                if len(arr)==1: once.add(X)
                later=any(c.shr[k2] for k2 in ids[n+1:])
                foreign=bool(softs(out)-set(ids))
                guarded=cur is not None or later or foreign
                if guarded:
                    # under a flag only where that is smaller than the code written again: not for a few instructions (the flag is set
                    # on each way in and tested once), and not for code with no branch in it, which the compiler itself merges when
                    # it ends two arms (shc: one copy of a tail both arms end with, but two of a tail that holds an if)
                    if (len(arr)-1)*share_size(X,cut)<len(arr)+4 or all(len(G.succ[k_])==1 for k_ in G.reach_cut(X,cut-{X})): once.add(X)      # the flag (set on each way in, tested once) costs more than the code written again
                # the state at X: what every way in agrees on, a variable (assigned at each mark) for what they leave different
                lists=[['@'] for _ in arr]
                c.blocks.append(pre)
                try:
                    merge_many([a_[0] for a_ in arr],lists,c.live.get(X) if c.live is not None else None)
                    if guarded and g is None:
                        g=fresh(False); emit('int %s = 0;'%g)
                finally: c.blocks.pop()
                for h,l in enumerate(lists): sub[(k,h)]=l[1:]+(['%s = %d;'%(g,n+1)] if guarded else [])
                c.T=None; c.lastcall=None          # the flag and a call's float result do not carry over from one of the ways in
                c.lvconst={}; c.lvk={}             # nor does what one of them knew a loop variable to hold
                stopsB=dict(base)
                for X2,k2 in list(zip(Xs,ids))[n+1:]: stopsB[X2]=('share',k2)
                Xl=[]; c.blocks.append(Xl)
                try: oX=exec_from(X,stopsB,False); stX=regs_state()
                finally: c.blocks.pop()
                if oX[0]!='end' and Z is not None and oX[1]!=Z: raise Skip('shared node: its code and the paths past it meet at different joins')
                if not guarded:
                    out.extend(Xl)
                    if oX[0]!='end': cur=stX; Z=oX[1]
                    continue
                E=['@']
                if oX[0]!='end' and cur is not None:
                    n0=len(Xl)
                    if not Xl: Xl.append('@')
                    c.blocks.append(pre)
                    try: merge_many([stX,cur],[Xl,E],c.live.get(Z) if c.live is not None else None); cur=regs_state()
                    finally: c.blocks.pop()
                    if Xl and Xl[0]=='@': del Xl[0]
                    # what the merge added runs after every path of X's code and of the code before it: where a path waits for a later
                    # node (its flag is higher) only harmless ones may run, the others go under a test of the flag
                    q='(%s == %d)'%(g,n+1); nq='(%s != %d)'%(g,n+1); c.neg[q]=nq; c.neg[nq]=q
                    if softs(Xl[:n0]) and not safe_sets(Xl[n0:]):
                        if softs(Xl[:n0])-set(ids): raise Skip('shared node: a value set after a path that waits for a node of an outer branch')
                        Xl[n0:]=[mkif(q,Xl[n0:],[])]
                    if not safe_sets(E[1:]):
                        if foreign: raise Skip('shared node: a value set on a path that waits for a node of an outer branch')
                        if later:
                            q2='(%s < %d)'%(g,n+1); nq2='(%s >= %d)'%(g,n+1); c.neg[q2]=nq2; c.neg[nq2]=q2
                            E[1:]=[mkif(q2,E[1:],[])]; tested.append((-1,0))
                elif oX[0]!='end': cur=stX; Z=oX[1]
                q='(%s == %d)'%(g,n+1); nq='(%s != %d)'%(g,n+1); c.neg[q]=nq; c.neg[nq]=q
                s_=mkif(q,Xl,E[1:])
                if s_: out.append(s_)
                tested.append((len(out)-1 if s_ else -1,n+1))
            if once:
                restore(before); return once
            if len(tested)==1:          # one flag value only: tested as a flag
                at_,n_=tested[0]
                if at_>=0 and out[at_].startswith('if (%s == %d) {'%(g,n_)): out[at_]='if (%s) {'%g+out[at_][len('if (%s == %d) {'%(g,n_)):]
            # the marks: what each way into the node sets
            def fill(x):
                res=[]
                for l in x.split('\n'):
                    m_=re.match(r'^(\s*)@@SHR(\d+)\.(\d+)@@$',l)
                    if m_ and int(m_.group(2)) in ids:
                        if (int(m_.group(2)),int(m_.group(3))) not in sub: raise Skip('shared node: reached again from the code after it')
                        res.extend(m_.group(1)+a_ for a_ in sub[(int(m_.group(2)),int(m_.group(3)))])
                    else: res.append(l)
                return '\n'.join(res) if res else None
            out=[y for y in (fill(x) if isinstance(x,str) and '@@SHR' in x else x for x in out) if y is not None]
            left=softs(out)
            if left & set(ids): raise Skip('shared node: a mark was not filled')
            if left and cur is not None and Z not in share_safe(left): raise Skip('shared node: the code goes on after a path that waits for a node of an outer branch')
            _SHARE[2]+=1
            if os.environ.get('GEN_SHARE_LOG'):
                for X,k in zip(Xs,ids):
                    if c.shr[k]:
                        nt=sum(1 for p_ in G.pred[X] if ins[p_][0] in ('bt','bf','bt/s','bf/s')); nc=len(G.pred[X])-nt
                        _tp_sys.stderr.write('shared %x at %x: %s, %d ways in, %s\n'%(ins[X][2],ins[doms[0]][2],'tests only' if not nc else 'code only' if not nt else 'code and tests',len(c.shr[k]),'switch' if ins[doms[0]][0]=='braf' else 'branch'))
            for k in ids: del c.shr[k]; del c.shr_safe[k]
            c.shr_open-=1
            c.blocks[-1].extend(pre+out)
            c._tends=[]; c._tvar=None; c.T=None; c.lastcall=None; c.lvconst={}; c.lvk={}
            if cur is None: return ('end',)
            set_regs(cur); return ('reach',Z)
        except (Restart,Conflict,RecursionError): raise
        except Exception as e:          # a Skip, or anything this reading tripped over: written the old way
            # (not the function's own emit limit: the old way writes more, not less, and each enclosing try would catch it in turn and
            # read its whole branch again up to the same limit, FUN_0c0bc420 ten levels deep)
            if isinstance(e,Skip) and str(e).startswith('bloat'): raise
            if os.environ.get('GEN_SHARE_LOG'): _tp_sys.stderr.write('share_join %x: %s%s\n'%(ins[doms[0]][2],'' if isinstance(e,Skip) else 'ERROR %s '%type(e).__name__,e))
            restore(before); _SHARE[1]+=1; return None

    def branch0(i,j,f,cond,stops,tA=None):
        """cond holds when the fall-through arm (starting at f) runs; j is where the branch goes. tA: the T flag on the fall-through
        arm (True for a bf that fell through, False for a bt), the opposite on the taken arm: a second branch there may use it."""
        J,stops2=join_of(i,stops,G.ijoin(i) if _IJOIN[0] else G.ipdom(i))
        r=share_join([i]+sorted(getattr(c,'_foldn',None) or ()),stops,J,stops2,lambda stopsX,own:branch1(i,j,f,cond,stopsX,tA,own))
        if r is not None: return r
        return branch1(i,j,f,cond,stops,tA)
    def branch1(i,j,f,cond,stops,tA=None,own=frozenset()):
        c._bi=i
        _KT=getattr(c,'_keepT',None); c._keepT=None       # T at the start of each arm: the delay slot's, when it set T (the slot ran before the branch on both arms)
        sA0,sB0=getattr(c,'_fold',(None,None)); c._fold=(None,None)       # the arms' start states when fold() ran their tests
        J,stops2=join_of(i,stops,G.ijoin(i) if _IJOIN[0] else G.ipdom(i))
        c._bj=J
        c.T=_KT
        if not sA0 and not sB0:
            shared=share_entry(i,j,f,cond,stops2,J,tA,_KT,stops,own)
            if shared is not None: return shared
        pre=regs_state()
        if sA0: set_regs(sA0)
        if tA is not None: setT('1','0') if tA else setT('0','1')
        A=[]; c.blocks.append(A); oA=exec_from(f,stops2,False); stA=regs_state(); c.blocks.pop()
        endA=c.T
        set_regs(sB0 or pre); c.T=_KT
        if tA is not None: setT('0','1') if tA else setT('1','0')
        B=[]; c.blocks.append(B)
        if j in FUNCS:                      # the branch goes to another function: a tail call
            do_call(FUNCS[j],tail=True); oB=('end',)
        elif isinstance(j,int) and in_ram(j) and j not in G.succ:      # to a code address that is no function's entry: a tail call by address
            do_call('@indirect',tail=True,ind='0x%X'%j); oB=('end',)
        else: oB=exec_from(j,stops2,False)
        stB=regs_state(); c.blocks.pop()
        endB=c.T
        mA=mB=False
        if c.shr_open:
            sf_=(softs(A)|softs(B))-own
            if sf_:
                # a path inside ends at a shared node of an outer branch: nothing may run after this if on that path, so each arm that
                # goes on reads on to a join that branch stops at (the code after this branch's own join is then inside the arms)
                safe=share_safe(sf_); ext=share_stops(stops,safe)
                if oA[0]!='end' and oA[1] not in safe:
                    if softs(A): raise Skip('shared node: an arm with a path that waits for it goes on past a join')
                    set_regs(stA); c.T=endA; c.blocks.append(A); oA=exec_from(oA[1],ext,False); stA=regs_state(); endA=c.T; c.blocks.pop()
                if oB[0]!='end' and oB[1] not in safe:
                    if softs(B): raise Skip('shared node: an arm with a path that waits for it goes on past a join')
                    set_regs(stB); c.T=endB; c.blocks.append(B); oB=exec_from(oB[1],ext,False); stB=regs_state(); endB=c.T; c.blocks.pop()
                if (oA[0]!='end' and oA[1] not in safe) or (oB[0]!='end' and oB[1] not in safe): raise Skip('shared node: an arm stops short of the owning branch\'s joins')
            mA=bool(softs(A)); mB=bool(softs(B))
        ta=oA[0]=='end'; tb=oB[0]=='end'
        c._tends=([endA] if not ta else [])+([endB] if not tb else [])
        if not ta and not tb: c._tends=[endA,endB]
        if ta and tb:
            if mA: emit(mkif(cond,A,B)); return ('end',)       # a path of A ends at a mark, not at a return: B is the else, not the code after
            emit(mkif(cond,A,[])); c.blocks[-1].extend(B); return ('end',)
        if ta:
            if mA: emit(mkif(cond,A,B)); set_regs(stB); return oB
            emit(mkif(cond,A,[])); c.blocks[-1].extend(B); set_regs(stB); return oB
        if tb:
            if mB: emit(mkif(cond,A,B)); set_regs(stA); return oA
            emit(mkif(negate(cond),B,[])); c.blocks[-1].extend(A); set_regs(stA); return oA
        oA0,oB0=oA,oB
        for _ext in range(4):
            if oA[0]=='end' or oB[0]=='end' or oA[1]==oB[1]: break
            # one arm stopped at a join that leads on to the other arm's: that arm goes on to it (its code stays inside its arm)
            X,Y=oA[1],oB[1]
            if (mA or mB) and c.shr_open: raise Skip('shared node: arms with a path that waits for it meet at different joins')
            if X in G.reach(Y) and Y!=X and Y not in G.reach(X):          # B stopped first: B goes on to X
                set_regs(stB); c.T=_KT
                stops3=dict(stops2); stops3.pop(Y,None)
                c.blocks.append(B); oB=exec_from(Y,stops3,False); stB=regs_state(); c.blocks.pop()
            elif Y in G.reach(X) and X!=Y and X not in G.reach(Y):        # A stopped first: A goes on to Y
                set_regs(stA); c.T=_KT
                stops3=dict(stops2); stops3.pop(X,None)
                c.blocks.append(A); oA=exec_from(X,stops3,False); stA=regs_state(); c.blocks.pop()
            else: break
        if oA[0]!='end' and oB[0]!='end' and oA[1]!=oB[1]:
            if True: raise Skip('unstructured %x %s %s'%(ins[i][2],oA[1] if len(oA)>1 else '-',oB[1] if len(oB)>1 else '-'))
        nA,nB=len(A),len(B)
        merge_arms(stA,stB,A,B)
        if oA is oA0 and oB is oB0 and endA is not None and endB is not None and endA!=endB:
            # the two arms leave T as different things (1 here, a compare there): the code after the join may read it (rotcr, movt, a branch);
            # a variable carries it
            tv=fresh(False); emit('int %s = 0;'%tv)
            A.append('%s = (%s);'%(tv,endA)); B.append('%s = (%s);'%(tv,endB))
            c._tvar=tv; c.neg[tv]='!'+tv; c.neg['!'+tv]=tv
        if (mA and not safe_sets(A[nA:])) or (mB and not safe_sets(B[nB:])):       # what the merge set runs on the path that ended at a mark too
            raise Skip('shared node: a value set after a path that waits for it')
        emit(mkif(cond,A,B))
        return oA

    def switch_at(b,rx,tg,stops):
        J=G.ipdom(b)
        stops2=dict(stops)
        if J!=gen_cfg.EXIT and (J not in stops2 or stops2[J]=='cont'):
            if not c.loopstack or J in G.loops[c.loopstack[-1]]: stops2[J]='join'
        r=share_join([b],stops,J,stops2,lambda stopsX,own:switch1(b,rx,tg,stopsX,own))
        if r is not None: return r
        return switch1(b,rx,tg,stops)
    def switch1(b,rx,tg,stops,own=frozenset()):
        """A jump table at node b: a C switch on the index register (twice the index), one case group per distinct target, the last
        one the default; the arms that reach the same place merge their states like the two arms of a branch."""
        J=G.ipdom(b)
        stops2=dict(stops)
        if J!=gen_cfg.EXIT and (J not in stops2 or stops2[J]=='cont'):
            if not c.loopstack or J in G.loops[c.loopstack[-1]]: stops2[J]='join'
        idx=ex(c.gi(rx))
        groups={}
        for k,t in enumerate(tg): groups.setdefault(t,[]).append(SWSC.get(b,2)*k)
        order=sorted(groups.items(),key=lambda kv:kv[1][0])
        c.R['r0']=DIRTY; c.T=None
        pre=regs_state(); arms=[]
        for t,ks in order:
            set_regs(pre); c.T=None
            A=[]; c.blocks.append(A); o=exec_from(t,stops2,False); st=regs_state(); c.blocks.pop()
            arms.append((ks,A,st,o))
        live=[(st,A,o) for ks,A,st,o in arms if o[0]!='end']
        marked=[bool(c.shr_open and softs(A)) for ks,A,st,o in arms]      # an arm with a path that ends at a shared node: it leaves the switch there
        if live and c.shr_open and set().union(*[softs(A) for ks,A,st,o in arms])-own:
            raise Skip('shared node: reached from a switch arm while other arms go on')
        if live:
            if any(o[1]!=live[0][2][1] for st,A,o in live): raise Skip('unstructured')
            if any(st[5]!=live[0][0][5] or st[6]!=live[0][0][6] for st,A,o in live): raise Skip('stack pointer differs')
            if any(st[7]!=live[0][0][7] for st,A,o in live): raise Skip('FPU bank or size mode differs')
        if len(live)>1:
            R={}; FR={}
            for k,isf,out in ((0,False,R),(1,True,FR)):
                for r in sorted(set().union(*[set(st[k]) for st,A,o in live])):
                    vs=[st[k].get(r) for st,A,o in live]
                    if all(v==vs[0] for v in vs):
                        if vs[0] is not None: out[r]=vs[0]
                        continue
                    if any(v is not None and (v==DIRTY or (isinstance(v,tuple) and v[0] in ('addr','srx'))) for v in vs) or all(v is None for v in vs):
                        out[r]=DIRTY; c.dwhy[r]='switch arms differ'; continue
                    var=fresh(isf); ty='float' if isf else 'int'; f=fx if isf else ex
                    emit('%s %s;'%(ty,var))
                    for (st,A,o),v in zip(live,vs):
                        if v is not None:
                            A.append('%s = %s;'%(var,f(v)))
                            if c.shr_open and softs(A) and not safe_sets(A[-1:]): raise Skip('shared node: a value set after a path that waits for it')
                    out[r]=('e',var)
            st0=live[0][0]
            stack={k2:v for k2,v in st0[3].items() if all(st[3].get(k2)==v for st,A,o in live)}
            set_regs((R,FR,st0[2] if all(st[2]==st0[2] for st,A,o in live) else None,stack,st0[4] if all(st[4]==st0[4] for st,A,o in live) else None,st0[5],list(st0[6]))); c.pcalls=max(st[8] for st,A,o in live)
            cur=regs_state()
        elif live: cur=live[0][0]
        if any('@@BRK' in x for ks,A,st,o in arms for x in A if isinstance(x,str)) or any('@@BRK' in blk(A) for ks,A,st,o in arms):
            raise Skip('unstructured: a loop exit inside a switch arm (a C break would only leave the switch)')
        txt='switch (%s) {\n'%idx
        for n,(ks,A,st,o) in enumerate(arms):
            last=n==len(arms)-1
            labels=['default:'] if last else ['case %d:'%v for v in ks]
            txt+='\n'.join('    '+l for l in labels)+'\n'+ind([blk(A)])+'\n'+('' if o[0]=='end' and not marked[n] else '        break;\n')
        txt+='}'
        emit(txt)
        if not live: return ('end',)
        set_regs(cur); return live[0][2]

    def exec_loop(h):
        c.nloops=getattr(c,'nloops',0)+1
        if c.nloops>400: raise Skip('bloat: nested loops read %d times (each pass re-reads the loops inside it)'%c.nloops)      # the flat form reads each block once
        E,_=G.loop_exit(h)
        if E is None and _ is None and not G.never_leaves(h): raise Skip('loop exits')
        stl={h:'cont'}
        if E is not None: stl[E]='break'
        s0=snap(); entR=dict(c.R); entF=dict(c.FR); entS=dict(c.stack)
        def run_pass(marked):
            """One symbolic pass over the loop body. marked: registers whose entry value is replaced by a marker, to see
            which of them the next pass needs. Returns (states at the end of each pass, text produced)."""
            for r,isf in marked: (c.FR if isf else c.R)[r]=('e','@%s@'%r)
            c.conts=[]; c.exits=[]; c.loopstack.append(h); c.nbreak.append(0); c.ncont.append(0); c.active.append(h)
            lb=[]; c.blocks.append(lb)
            exec_from(h,stl,True)
            return c.conts,c.exits,lb
        conts,_,_=run_pass([])
        restore(s0)
        pre=sorted({k for st in conts for k in st[3] if k[0]>=0 and k not in entS and k[1]=='i'})
        if pre:
            for k in pre:
                var_=c.argvars.get(k)
                if var_ is None:
                    var_=fresh(False); c.argvars[k]=var_; emit('int %s;'%var_)
                n_=8+k[0]//4; c.iuse.add(n_); emit('%s = a%d;'%(var_,n_)); c.stack[k]=('e',var_)
            s0=snap(); entR=dict(c.R); entF=dict(c.FR); entS=dict(c.stack)
            conts,_,_=run_pass([])
            restore(s0)
        for st in conts:
            if st[3]!=entS: raise Skip('stack local in a loop')
        cand=[]; undef=set()
        def find_cand(conts):
          for k,(ent,isf) in enumerate(((entR,False),(entF,True))):
            for st in conts:
                for r,v in st[k].items():
                    if r in c.lv or (r,isf) in cand: continue
                    n=int(r[2:] if isf else r[1:])
                    e=ent.get(r,('s',('f%d' if isf else 'a%d')%n) if 4<=n<=(11 if isf else 7) else None)
                    if e==DIRTY and v is not None and v!=DIRTY and not (isinstance(v,tuple) and v[0] in ('addr','srx')):
                        cand.append((r,isf)); undef.add((r,isf))       # unreadable on entry (a helper clobbered it) and the first pass read nothing of it: like undefined
                    elif e is not None and v!=e and v!=DIRTY: cand.append((r,isf))
                    elif e is None and r not in ent and v is not None and v!=DIRTY and not (isinstance(v,tuple) and v[0] in ('addr','srx')):
                        cand.append((r,isf)); undef.add((r,isf))       # undefined on entry, set by the loop and read on the next pass: a variable with no initial value
        find_cand(conts)
        W=[]
        for _round in range(6):
            if not cand: break
            cand.sort(key=lambda w:(w[1],int(w[0][2:] if w[1] else w[0][1:])))
            for r,isf in cand:
                if (r,isf) not in undef: c.gf(r) if isf else c.gi(r)         # an argument the loop changes is read here
            s1=snap()
            conts2,exits_,lb=run_pass(cand)
            text='\n'.join(map(str,lb))+'\n'+repr([st[:2] for st in conts2+exits_])
            restore(s1)
            W=[(r,isf) for r,isf in cand if '@%s@'%r in text]
            restore(s0)
            n0=len(cand); find_cand(conts2)          # a register that copies a loop variable (r5 = r4 each pass) changes too: found on the marked pass
            if len(cand)==n0: break
        added=[]
        for r,isf in W:
            if (r,isf) in undef:
                var=fresh(isf); emit('%s %s;'%('float' if isf else 'int',var))
                (c.FR if isf else c.R)[r]=('e',var); c.lv[r]=var; added.append(r); continue
            val=c.gf(r) if isf else c.gi(r)
            if isinstance(val,tuple) and val[0]=='srx':         # an SR value (set_imask arithmetic) the loop overwrites: no C value to start from, like a register undefined on entry
                var=fresh(isf); emit('%s %s;'%('float' if isf else 'int',var))
                (c.FR if isf else c.R)[r]=('e',var); c.lv[r]=var; added.append(r); continue
            if isinstance(val,tuple) and val[0]=='addr': raise Skip('addr loop variable')
            var=fresh(isf)
            emit('%s %s = %s;'%('float' if isf else 'int',var,fx(val) if isf else ex(val)))
            (c.FR if isf else c.R)[r]=('e',var); c.lv[r]=var; added.append(r)
        c.has_loop=True
        outer=(c.exits,c.conts)
        c.exits=[]; c.conts=[]
        lb=[]; c.loopstack.append(h); c.nbreak.append(0); c.ncont.append(0); c.active.append(h); c.blocks.append(lb)
        exec_from(h,stl,True)
        c.blocks.pop(); c.active.pop(); c.loopstack.pop(); nb=c.nbreak.pop(); nc=c.ncont.pop()
        exits_=c.exits; c.exits,c.conts=outer
        for r in added: c.lv.pop(r,None)
        # registers the exits leave different: a variable assigned before each break, so the code after the loop can read it
        repl={}; newreg={}
        if exits_ and len(exits_)>1:
            for k,isf in ((0,False),(1,True)):
                for r in sorted(set().union(*[set(o[k]) for o in exits_])):
                    vs=[o[k].get(r) for o in exits_]
                    if all(v==vs[0] for v in vs): continue
                    if any(v is not None and (v==DIRTY or (isinstance(v,tuple) and v[0] in ('addr','srx'))) for v in vs) or all(v is None for v in vs): continue
                    if any(isinstance(v,tuple) and v[0]=='e' and re.search(r'@\w+@',v[1]) for v in vs if v is not None): continue
                    var=fresh(isf); newreg[(k,r)]=(var,isf)
                    for xi,v in enumerate(vs):
                        if v is not None: repl.setdefault(xi,[]).append('%s = %s;'%(var,(fx if isf else ex)(v)))
        lb=[re.sub(r'@@BRK(\d+)@@break;',lambda m_:(' '.join(repl.get(int(m_.group(1)),[]))+' ' if repl.get(int(m_.group(1))) else '')+'break;',x) if isinstance(x,str) else x for x in lb]
        for (k,r),(var,isf) in sorted(newreg.items()): emit('%s %s;'%('float' if isf else 'int',var))
        if lb and lb[-1]=='continue;': lb.pop(); nc-=1
        pat=re.compile(r'^if \((.*)\) break;$',re.S)
        m1=pat.match(lb[0]) if lb else None; m2=pat.match(lb[-1]) if lb else None
        if nb==1 and m1:
            emit('while (%s) {\n%s\n}'%(uw(negate(m1.group(1))),ind(lb[1:])))
        elif nb==1 and nc==0 and m2:
            emit('do {\n%s\n} while (%s);'%(ind(lb[:-1]),uw(negate(m2.group(1)))))
        else:
            emit('for (;;) {\n%s\n}'%ind(lb))
        if not exits_: return None
        # state after the loop: what every exit agrees on
        st=exits_[0]; R=dict(st[0]); FR=dict(st[1])
        for o in exits_[1:]:
            for mm,k in ((R,0),(FR,1)):
                for r in set(mm)|set(o[k]):
                    if mm.get(r)!=o[k].get(r): mm[r]=DIRTY
        for (k,r),(var,isf) in newreg.items(): (FR if isf else R)[r]=('e',var)
        if any(o[7][:2]!=st[7][:2] for o in exits_): raise Skip('FPU bank or size mode differs')
        # the FPU mode is the exits': c.sz was whatever the last path read inside the loop left (a tail with fschg back and rts read there)
        set_regs((R,FR,st[2] if all(o[2]==st[2] for o in exits_) else None,{k:v for k,v in st[3].items() if all(o[3].get(k)==v for o in exits_)},st[4] if all(o[4]==st[4] for o in exits_) else None,st[5],list(st[6]),(st[7][0],st[7][1],dict(c.XF)))); c.pcalls=max(o[8] for o in exits_)
        c.T=None
        return E

    def exec_from(i,stops,first):
        """Runs the code from node i, following jumps, until it reaches a node in stops or the function returns. Returns
        ('reach', node) at a join, ('end',) when every path left by return, break or continue, ('ret',) at the function's
        own final return."""
        while True:
            c.steps+=1
            if c.steps>1500000: raise Skip('too long')      # some shapes need far more than 30,000 symbolic steps; the time limit per function guards against a runaway
            if i not in G.succ:
                if ins and i==len(ins):
                    # no return at the end: the code runs on into the next function, which is a tail call to the address after the last
                    # instruction (its registers are set up above)
                    tgt=ins[-1][2]+2
                    if tgt in addr2idx and addr2idx[tgt] in G.succ:      # its own code: a body laid out before the entry (functions.txt `B`)
                        i=addr2idx[tgt]; continue                        # runs on into the entry, the loop test (FUN_0c016d20), not a call
                    if tgt in FUNCS: do_call(FUNCS[tgt],tail=True)
                    elif in_ram(tgt): do_call('@indirect',tail=True,ind='0x%X'%tgt)
                    else: raise Skip('runs off the code')
                    return ('end',)
                raise Skip('runs off the code')
            if i in stops and not first:
                k=stops[i]
                if k=='join': return ('reach',i)
                if isinstance(k,tuple):         # a shared node (share_join): this path ends here, the node's code is written once after the branch that owns it
                    c.shr[k[1]].append((regs_state(),c.T)); emit('@@SHR%d.%d@@'%(k[1],len(c.shr[k[1]])-1))
                    return ('end',)
                if k=='break':
                    c.exits.append(regs_state()); c.nbreak[-1]+=1; emit('@@BRK%d@@break;'%(len(c.exits)-1))
                else:
                    c.conts.append(regs_state()); c.ncont[-1]+=1; emit('continue;')
                return ('end',)
            if i in G.loops and i not in c.active:
                i=exec_loop(i)
                if i is None: return ('end',)
                continue
            first=False
            if i in SW0:
                b=SW0[i]; r=switch_at(b,SWV[b][1],SWV[b][2],stops)
                if r[0]=='end': return r
                share_check(r[1],stops)
                i=r[1]; continue
            mn,ops,pc=ins[i]
            if mn in ('jsr','bsr','bsrf'):
                if mn=='bsr': tgt=target_of(ops)
                elif mn=='bsrf':                               # pc-relative call through a register: the target is the address of the next instruction after the delay slot plus the register
                    rg=parse_ops(ops)[0]
                    v=c.gi(rg)
                    if not isint(v):                              # a register the generator holds as a variable (a loop carries it): the code loaded it from a pool just before
                        for k_ in range(i-1,max(i-9,-1),-1):
                            m_=ins[k_]
                            mm_=re.match(r'^@\(0x[0-9a-f]+,pc\),%s\s*;\s*=([0-9a-fA-F]+)'%rg,m_[1]) if m_[0]=='mov.l' else None
                            if mm_: v=int(mm_.group(1),16); break
                            if re.search(r',\s*%s\s*(;|$)'%rg,m_[1]) or m_[0] in ('bra','jsr','bsr','bsrf','rts','jmp','bt','bf','bt/s','bf/s'): break
                    if not isint(v): raise Skip('flow bsrf')
                    tgt=(pc+4+v)&0xFFFFFFFF
                else:
                    v=c.gi(parse_ops(ops)[0].strip('@'))
                    if not isinstance(v,int) and CALLC.get(i) is not None and canon(CALLC[i]) in FUNCS: v=CALLC[i]
                    if not isinstance(v,int):
                        # a call through an address worked out or loaded: the register holds it before the delay slot runs
                        if isinstance(v,tuple) and v[0]=='addr': raise Skip('indirect call')
                        texpr=ex(v)
                        step(i+1)
                        do_call('@indirect',ind=texpr,after=ins[i+2] if i+2<len(ins) else None,after2=ins[i+3] if i+3<len(ins) else None); commit(); i+=2; continue
                    tgt=v
                tgt=canon(tgt)   # the cached/uncached mirror of a function
                if tgt not in FUNCS:
                    if not (in_ram(tgt)): raise Skip('callee unknown %x'%tgt)
                    # a code address that is not a function entry (a shared tail, an entry into the middle of another function): called
                    # through a cast of its address, checked by address like any call through a pointer
                    step(i+1)
                    do_call('@indirect',ind='0x%X'%tgt,after=ins[i+2] if i+2<len(ins) else None,after2=ins[i+3] if i+3<len(ins) else None); commit(); i+=2; continue
                step(i+1)
                do_call(FUNCS[tgt],after=ins[i+2] if i+2<len(ins) else None,after2=ins[i+3] if i+3<len(ins) else None); commit(); i+=2; continue
            if mn=='braf' and isint(c.R.get(parse_ops(ops)[0])):
                # braf through a constant (not a jump table): a goto, or a tail call to a fixed address
                tgt=(pc+4+c.R[parse_ops(ops)[0]])&0xFFFFFFFF
                if tgt in addr2idx: step(i+1); i=addr2idx[tgt]; continue
                tgt=canon(tgt)
                step(i+1)
                if tgt in FUNCS: do_call(FUNCS[tgt],tail=True)
                elif in_ram(tgt): do_call('@indirect',tail=True,ind='0x%X'%tgt)
                else: raise Skip('tail unknown')
                return ('end',)
            if mn=='bra' or mn=='jmp':
                if mn=='bra':
                    tgt=target_of(ops)
                    if tgt in addr2idx: step(i+1); i=addr2idx[tgt]; continue
                else:
                    v=c.gi(parse_ops(ops)[0].strip('@'))
                    if not isinstance(v,int) and CALLC.get(i) is not None and canon(CALLC[i]) in FUNCS: v=CALLC[i]
                    if not isinstance(v,int):
                        # a tail call through a pointer (a callback, a method table): the delay slot restores the frame
                        if isinstance(v,tuple) and v[0]=='addr': raise Skip('indirect jmp')
                        texpr=ex(v); step(i+1)
                        do_call('@indirect',tail=True,ind=texpr)
                        return ('end',)
                    tgt=own_address(v,addr2idx)
                    if tgt in addr2idx: step(i+1); i=addr2idx[tgt]; continue      # the compiler's long-range goto: a constant address inside the function, like a bra
                tgt=canon(tgt)
                if tgt not in FUNCS:
                    if not (in_ram(tgt)): raise Skip('tail unknown')
                    step(i+1)
                    do_call('@indirect',tail=True,ind='0x%X'%tgt)
                    return ('end',)
                step(i+1)
                do_call(FUNCS[tgt],tail=True)
                return ('end',)
            if mn=='rts':
                step(i+1) if i+1<len(ins) else None
                r0=c.R.get('r0'); f0=c.FR.get('fr0')
                if c.sz or c.swapped: raise Skip('FPU mode not restored')
                rs='None' if r0 is None or r0==DIRTY or (isinstance(r0,tuple) and r0[0] in ('addr','srx')) else ex(r0)
                fs='None' if f0 is None or f0==DIRTY else fx(f0)
                c.rets.append((rs,fs))
                if len(c.blocks)==1: return ('ret',)
                emit('@@RET:%s@|@%s@@'%(rs,fs))
                return ('end',)
            if mn in ('bt','bf','bt/s','bf/s'):
                tgt=target_of(ops)
                if tgt not in addr2idx and tgt not in FUNCS and not (in_ram(tgt)): raise Skip('branch out')
                delay=mn.endswith('/s')
                T0=c.T; slotT=False
                if T0 is None: raise Skip('no T')
                cond0=T0 if mn.startswith('bf') else negate(T0)
                if delay:
                    # the branch decides on T as it was before the slot; the slot may set T (shlr, cmp...) or change a variable the condition names:
                    # then the condition is taken into a temporary ahead of it (LZ decompressor: `dt r7; bf/s L; shlr r6`)
                    n0=len(c.blocks[-1]); step(i+1)
                    asg=set()
                    for l_ in c.blocks[-1][n0:]:
                        m_=re.match(r'^\s*(?:(?:register int|int|float|unsigned int) )?(\w+) = ',l_)
                        if m_: asg.add(m_.group(1))
                    slotT=c.T!=T0           # the slot set T: the arms do not know T from the branch (it is the slot's, on both)
                    if slotT: c._keepT=c.T
                    if slotT or (asg & set(re.findall(r'\b[A-Za-z_]\w*\b',cond0))):
                        k_=fresh(False); c.blocks[-1].insert(n0,'int %s = %s;'%(k_,uw(cond0))); cond0=k_
                cond=cond0
                r=branch(i,addr2idx.get(tgt,tgt),i+(2 if delay else 1),cond,stops,None if slotT else mn.startswith('bf'))
                if r[0]=='end': return r
                share_check(r[1],stops)
                i=r[1]; continue
            k_=divrun(i)
            if k_: commit(); i+=k_; continue
            step(i); i+=1

    c.D=0; c.maxD=0; c.spans=[]; c.pend=[]; c.frame_regs=set(); c.frame=bool(frame) or any(x[0]=='mov' and x[1].startswith('r15,') for x in ins)
    c.shr={}; c.shr_safe={}; c.nshr=0; c.shr_open=0; _SHARE[1]=0; _SHARE[2]=0; _SHARE[3]=0
    c.rets=[]; c.lvk={}; c.lvconst={}; c.lv={}; c.exits=[]; c.conts=[]; c.nbreak=[]; c.ncont=[]; c.active=[]; c.loopstack=[]; c.steps=0; c.macl=None; c.direct=False; c.has_loop=False
    # jump tables: `mova table,r0; mov.w @(r0,rX),r0; braf r0` and a table of 16-bit offsets from the braf + 4; rX holds twice the index
    SWSC={}          # a jump table's node -> the index register's scale: 2 for a table of 16-bit offsets, 4 for one of absolute addresses
    def find_switches():
        """{jump node: (mova node, index register, target nodes)} for the function's jump tables (table_jump): `mova table,r0`, the
        entry loaded by `mov.w @(r0,rX),rN` and `braf rN` (16-bit offsets, rX twice the index) or by `mov.l @(r0,rX),rN` and `jmp @rN`
        (32-bit addresses, rX four times the index), rN any register: a jump through r3 was read as a call into the function's own
        table. A table shorter than its bounds check says is not taken for one."""
        sw={}
        for i in range(2,len(ins)):
            t=table_jump(ins,i,addr2idx)
            if not t or (t['count'] is not None and len(t['nodes'])!=t['count']): continue
            sw[i]=(t['node'],t['index'],t['nodes'])
            if t['width']==4: SWSC[i]=4
        return sw
    SWV=find_switches()
    SW0={v[0]:b for b,v in SWV.items()}                  # the mova node -> its braf node
    # long-range gotos: `mov.l @(pc),rN ; jmp @rN` with the pool constant an address inside this function: an edge in the graph
    GOTO={}
    for i_,x_ in enumerate(ins):
        if x_[0]=='jmp' and re.match(r'@r\d+$',(x_[1] or '').strip()):
            reg_=(x_[1] or '').strip()[1:]
            for j_ in range(i_-1,max(i_-5,-1),-1):
                m_=re.match(r'@\(0x[0-9a-f]+,pc\),%s\s*;\s*=([0-9a-f]{8})'%reg_,(ins[j_][1] or '').strip()) if ins[j_][0]=='mov.l' else None
                if m_:
                    t_=int(m_.group(1),16)
                    if t_ in addr2idx: GOTO[i_]=[addr2idx[t_]]
                    break
    for i_,x_ in enumerate(ins):                       # a jump to its own code by another mirror: the same edge
        if x_[0]=='jmp' and i_ not in GOTO:
            t_=own_jump(ins,i_,addr2idx)
            if t_ is not None: GOTO[i_]=[t_]
    # `and #K,r0 ; braf r0` over a table of two-word stubs (bra / delay slot) at the braf + 4: the masked value is a multiple of 4 under
    # the mask K, so the jump goes to one of those stubs (Zombie Revenge FUN_0c9e2048)
    BRAFM={}
    for i_,x_ in enumerate(ins):
        if x_[0]!='braf' or (x_[1] or '').strip()!='r0' or i_<1 or i_ in GOTO or i_ in {b_ for b_ in SWV}: continue
        m_=re.match(r'#(\d+),r0$',(ins[i_-1][1] or '').strip()) if ins[i_-1][0]=='and' else None
        if not m_ or int(m_.group(1))&3 or not 0<int(m_.group(1))<256: continue
        K_=int(m_.group(1)); vals_=sorted(v_ for v_ in range(0,K_+1,4) if v_&~K_==0)
        if all(x_[2]+4+v_ in addr2idx for v_ in vals_): BRAFM[i_]=(vals_,[addr2idx[x_[2]+4+v_] for v_ in vals_])
    for i_,(vals_,tg_) in BRAFM.items(): GOTO[i_]=sorted(set(tg_))
    swg={b:sorted(set(v[2])) for b,v in SWV.items()}
    swg.update(GOTO)
    G=gen_cfg.Graph(ins,addr2idx,swg) if ins else None
    if G is None: raise Skip('empty')
    # the liveness passes follow a table of addresses too (`jmp @r0`): without its edges a register read only in an arm was dead before
    # the table, never written back, and the arm read a variable nothing set. A `braf` table without an edge reaches everything already
    JUMPS=dict(GOTO)
    JUMPS.update({b_:sorted(set(v_[2])) for b_,v_ in SWV.items() if ins[b_][0]=='jmp'})
    c.live=None; c.cond_tmps=set()
    if os.environ.get('GEN_FOLD','1')!='0':
        try: c.live=reg_liveness(ins,addr2idx,JUMPS)
        except Exception: c.live=None

    def exec_flat():
        """The function as labelled blocks: every register a C variable (R0-R14, F0-F15, T_ for the T flag) written back at the end of each
        block, branches as `if (...) goto`, jump tables as a switch of gotos, the stack frame as memory."""
        ints=sorted({int(n) for x in ins for n in re.findall(r'\br(\d+)\b',(x[1] or '').split(';')[0]) if int(n)<=14}|{0})
        flts=sorted({int(n) for x in ins for n in re.findall(r'\bfr(\d+)\b',(x[1] or '').split(';')[0])}|{2*int(n)+k for x in ins for n in re.findall(r'\bdr(\d+)\b',(x[1] or '').split(';')[0]) for k in (0,1)})
        V=lambda r:'R%s'%r[1:]
        FV=lambda f:'F%s'%f[2:]
        for n in ints: emit('int R%d;'%n)
        for n in flts: emit('float F%d;'%n)
        emit('int T_;')
        # FPUL set in one block and read in the next (a shared `float fpul` tail: Virtua Tennis FUN_8c07b7aa 8c07bada bra 8c07bb1a): a variable too
        fpulvar=any(x[0] in ('float','sts','fsca','fsts') and (x[1] or '').split(';')[0].split(',')[0].strip()=='fpul' for x in ins)
        if fpulvar: emit('int FPUL_;')
        live0=c.live.get(0) if c.live else None      # the registers live at entry: only those are parameters (one written before it is read is not)
        for n in ints:
            if 4<=n<=7 and (live0 is None or 'r%d'%n in live0): c.iuse.add(n); emit('R%d = a%d;'%(n,n))
        for n in flts:
            if 4<=n<=11 and (live0 is None or 'fr%d'%n in live0): c.fuse.add(n); emit('F%d = f%d;'%(n,n))
        lead={0}
        for i_,(mn_,ops_,pc_) in enumerate(ins):
            if mn_ in ('bt','bf','bt/s','bf/s','bra'):
                t_=target_of(ops_)
                if t_ in addr2idx: lead.add(addr2idx[t_])
                lead.add(i_+(2 if mn_ in ('bt/s','bf/s','bra') else 1))
            if mn_ in ('rts','jmp','braf','rte'): lead.add(i_+2)
        for b_,v_ in SWV.items(): lead.update(v_[2])
        for v_ in GOTO.values(): lead.update(v_)
        lead={x for x in lead if x<len(ins)}
        CARRY={}                 # stack depth -> the words pushed for a call that a later block makes: (depth, float?)
        try: LIVE=reg_liveness(ins,addr2idx,JUMPS)
        except Exception: LIVE=None
        def fresh_state(D):
            c.R={'r%d'%n:('e','R%d'%n) for n in ints}; c.FR={'fr%d'%n:('e','F%d'%n) for n in flts}
            c.D=D; c.fpul=('e','FPUL_') if fpulvar else None; c.macl=None; c.stack={}; c.lastcall=None
            c.pend=[(('fpend',('e','*(float *)((int)stk + @@F:%d@@)'%(-d))) if f else ('e','*(int *)((int)stk + @@F:%d@@)'%(-d))) for d,f in CARRY.get(D,[])]
            setT('T_','!T_')
        def spill(succ=None):
            live=None
            if LIVE is not None and succ: live=set().union(*[LIVE.get(x,_ALLREGS) for x in succ])
            if c.pend:
                # words pushed for a call a later block makes: they are in the frame (it is memory here); the next block reads them back
                if not c.frame: raise Skip('flat: a pushed word crosses a block')
                n_=len(c.pend); slots=[]
                for k_,v_ in enumerate(c.pend):
                    d_=c.D-4*(n_-1-k_); ad_=('expr','((int)stk + @@F:%d@@)'%(-d_))
                    if isfp(v_): fstore(ad_,v_[1])
                    else: store('l',ad_,v_)
                    slots.append((d_,isfp(v_)))
                if CARRY.get(c.D,slots)!=slots: raise Skip('flat: blocks push different words at one depth')
                CARRY[c.D]=slots; c.pend=[]
            if c.XF: raise Skip('flat: the other register bank across a block')
            for x_ in (succ or []):      # the FPU size and bank mode the block is entered in: every path into it has the same one
                if ENTRY_MODE.setdefault(x_,(c.sz,c.swapped))!=(c.sz,c.swapped): raise Skip('flat: FPU mode differs at a join')
            pairs=[]
            for r,v in sorted(c.R.items()):
                if r=='r15' or r[1:]=='' or not r[1:].isdigit() or int(r[1:])>14 or v is None or v==DIRTY or v==('e',V(r)): continue
                if live is not None and r not in live: continue      # nothing reads it on any path from here: no write-back
                if isinstance(v,tuple) and v[0] in ('addr','srx'): raise Skip('flat: an address or SR value crosses a block')
                pairs.append((V(r),ex(v),False))
            for f,v in sorted(c.FR.items()):
                if v is None or v==DIRTY or v==('e',FV(f)): continue
                if live is not None and f not in live: continue
                pairs.append((FV(f),fx(v),True))
            if c.T is not None and c.T!='T_' and (live is None or 'T' in live): pairs.append(('T_','(%s)'%c.T,False))
            if fpulvar and c.fpul is not None and c.fpul!=DIRTY and c.fpul!=('e','FPUL_'):     # no liveness for FPUL: written back whenever set
                if isinstance(c.fpul,tuple) and c.fpul[0] in ('addr','srx'): raise Skip('flat: an address or SR value crosses a block')
                pairs.append(('FPUL_',ex(c.fpul),False))
            tmp=[]
            for var,e,isf in pairs:
                t=fresh(isf); emit('%s %s = %s;'%('float' if isf else 'int',t,e)); tmp.append((var,t))
            for var,t in tmp: emit('%s = %s;'%(var,t))
        def label(i): return 'L_%X'%ins[i][2]
        ENTRY_MODE={}
        def block(i,D):
            fresh_state(D)
            c.sz,c.swapped=ENTRY_MODE.get(i,(False,False)); c.XF={}
            emit('%s:;'%label(i))
            start=i
            while True:
                if i>=len(ins): raise Skip('runs off the code')
                if i!=start and i in lead:
                    spill([i]); emit('goto %s;'%label(i)); return [(i,c.D)]
                if i in SW0:
                    b=SW0[i]; mv,rx,tg=SWV[b]
                    idx=c.gi(rx)
                    step(b+1)                                    # the delay slot of the braf runs before the jump
                    sw_=fresh(False); emit('int %s = %s;'%(sw_,ex(idx)))      # taken before the registers are written back: idx is in terms of their values at the block's start
                    spill(list(tg))
                    emit('switch (%s) { %s }'%(sw_,' '.join('case %d: goto %s;'%(SWSC.get(b,2)*k,label(t)) for k,t in enumerate(tg))))
                    return [(t,c.D) for t in sorted(set(tg))]
                mn,ops,pc=ins[i]
                if mn in ('jsr','bsr','bsrf'):
                    if mn=='bsr': tgt=target_of(ops)
                    elif mn=='bsrf':
                        v=c.gi(parse_ops(ops)[0])
                        if not isint(v): raise Skip('flow bsrf')
                        tgt=(pc+4+v)&0xFFFFFFFF
                    else:
                        v=c.gi(parse_ops(ops)[0].strip('@'))
                        if not isinstance(v,int) and CALLC.get(i) is not None and canon(CALLC[i]) in FUNCS: v=CALLC[i]
                        if not isinstance(v,int):
                            if isinstance(v,tuple) and v[0]=='addr': raise Skip('indirect call')
                            texpr=ex(v); step(i+1)
                            do_call('@indirect',ind=texpr,after=ins[i+2] if i+2<len(ins) else None,after2=ins[i+3] if i+3<len(ins) else None); i+=2; continue
                        tgt=v
                    tgt=canon(tgt)
                    step(i+1)
                    if tgt in FUNCS: do_call(FUNCS[tgt],after=ins[i+2] if i+2<len(ins) else None,after2=ins[i+3] if i+3<len(ins) else None)
                    elif in_ram(tgt): do_call('@indirect',ind='0x%X'%tgt,after=ins[i+2] if i+2<len(ins) else None,after2=ins[i+3] if i+3<len(ins) else None)
                    else: raise Skip('callee unknown %x'%tgt)
                    i+=2; continue
                if mn=='braf' and i in BRAFM:
                    vals_,tg_=BRAFM[i]
                    idx=c.gi('r0')
                    step(i+1)                                    # the delay slot of the braf runs before the jump
                    sw_=fresh(False); emit('int %s = %s;'%(sw_,ex(idx)))
                    spill(list(tg_))
                    emit('switch (%s) { %s }'%(sw_,' '.join('case %d: goto %s;'%(v_,label(t_)) for v_,t_ in zip(vals_,tg_))))
                    return [(t_,c.D) for t_ in sorted(set(tg_))]
                if mn in ('bra','jmp','braf'):
                    if mn=='bra': tgt=target_of(ops)
                    else:
                        v=c.gi(parse_ops(ops)[0].strip('@'))
                        if not isinstance(v,int) and CALLC.get(i) is not None and canon(CALLC[i]) in FUNCS: v=CALLC[i]
                        if not isint(v):
                            if mn=='braf' or (isinstance(v,tuple) and v[0]=='addr'): raise Skip('flat: '+mn)
                            texpr=ex(v); step(i+1); do_call('@indirect',tail=True,ind=texpr); return []
                        tgt=own_address(v,addr2idx) if mn=='jmp' else (pc+4+v)&0xFFFFFFFF
                    step(i+1)
                    if tgt in addr2idx:
                        spill([addr2idx[tgt]]); emit('goto %s;'%label(addr2idx[tgt])); return [(addr2idx[tgt],c.D)]
                    tgt=canon(tgt)
                    if tgt in FUNCS: do_call(FUNCS[tgt],tail=True)
                    elif in_ram(tgt): do_call('@indirect',tail=True,ind='0x%X'%tgt)
                    else: raise Skip('tail unknown')
                    return []
                if mn=='rts':
                    if i+1<len(ins): step(i+1)
                    r0=c.R.get('r0'); f0=c.FR.get('fr0')
                    if c.sz or c.swapped: raise Skip('FPU mode not restored')
                    rs='None' if r0 is None or r0==DIRTY or (isinstance(r0,tuple) and r0[0] in ('addr','srx')) else ex(r0)
                    fs='None' if f0 is None or f0==DIRTY else fx(f0)
                    c.rets.append((rs,fs)); emit('@@RET:%s@|@%s@@'%(rs,fs))
                    return []
                if mn in ('bt','bf','bt/s','bf/s'):
                    tgt=target_of(ops)
                    if tgt not in addr2idx: raise Skip('flat: branch out')
                    if c.T is None: raise Skip('no T')
                    cond=negate(c.T) if mn.startswith('bf') else c.T
                    k=fresh(False); emit('int %s = %s;'%(k,uw(cond)))
                    delay=mn.endswith('/s')
                    if delay: step(i+1)
                    nxt=i+(2 if delay else 1)
                    spill([addr2idx[tgt],nxt])
                    emit('if (%s) goto %s;'%(k,label(addr2idx[tgt])))
                    emit('goto %s;'%label(nxt))
                    return [(addr2idx[tgt],c.D),(nxt,c.D)]
                if mn in ('rte',): raise Skip('flow rte')
                step(i); i+=1
        seen={}
        work=[(0,0)]
        while work:
            i,D=work.pop()
            if i in seen:
                if seen[i]!=D: raise Skip('flat: stack depth differs at %x'%ins[i][2])
                continue
            seen[i]=D
            work.extend(block(i,D))
        c.flat=True
        return ('end',)
    out=exec_flat() if flat else exec_from(0,{},False)
    c.terminated=out[0]=='end'
    return c

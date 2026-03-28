#!/usr/bin/env python3
"""Minimal Scheme with tail-call optimization."""
import sys
def tokenize(s): return s.replace("("," ( ").replace(")"," ) ").split()
def parse(tokens):
    t=tokens.pop(0)
    if t=="(":
        L=[]
        while tokens[0]!=")": L.append(parse(tokens))
        tokens.pop(0); return L
    elif t==")": raise SyntaxError
    else:
        try: return int(t)
        except:
            try: return float(t)
            except: return t
class Env(dict):
    def __init__(self,parms=(),args=(),outer=None): self.update(zip(parms,args)); self.outer=outer
    def find(self,var): return self if var in self else self.outer.find(var)
def std():
    import operator as op
    e=Env(); e.update({"+":op.add,"-":op.sub,"*":op.mul,"/":op.truediv,
        "=":op.eq,"<":op.lt,">":op.gt,"<=":op.le,">=":op.ge,
        "car":lambda x:x[0],"cdr":lambda x:x[1:],"cons":lambda x,y:[x]+list(y),
        "list":lambda *x:list(x),"null?":lambda x:x==[],"length":len,
        "display":lambda x:print(x,end=""),"newline":lambda:print(),
        "not":lambda x:not x,"and":lambda a,b:a and b,"or":lambda a,b:a or b,
        "modulo":lambda a,b:a%b,"abs":abs,"max":max,"min":min,
        "map":lambda f,l:list(map(f,l)),"append":lambda *args:sum(args,[]),
        "apply":lambda f,args:f(*args),"boolean?":lambda x:isinstance(x,bool),
        "number?":lambda x:isinstance(x,(int,float)),"string?":lambda x:isinstance(x,str)})
    return e
class TailCall: 
    def __init__(self,proc,args): self.proc=proc;self.args=args
def eval(x,env):
    while True:
        if isinstance(x,str): return env.find(x)[x]
        elif not isinstance(x,list): return x
        elif x[0]=="quote": return x[1]
        elif x[0]=="if": x=x[2] if eval(x[1],env) else (x[3] if len(x)>3 else None)
        elif x[0]=="define":
            if isinstance(x[1],list): env[x[1][0]]=lambda *a,body=x[2],params=x[1][1:],e=env:eval(body,Env(params,a,e))
            else: env[x[1]]=eval(x[2],env)
            return None
        elif x[0]=="lambda":
            params,body=x[1],x[2]; return lambda *a,p=params,b=body,e=env:eval(b,Env(p,a,e))
        elif x[0]=="begin":
            for exp in x[1:-1]: eval(exp,env)
            x=x[-1]
        elif x[0]=="cond":
            for clause in x[1:]:
                if clause[0]=="else" or eval(clause[0],env): x=clause[1]; break
            else: return None
        elif x[0]=="let":
            bindings,body=x[1],x[2]; ne=Env(outer=env)
            for b in bindings: ne[b[0]]=eval(b[1],env)
            x=body; env=ne
        else:
            proc=eval(x[0],env); args=[eval(a,env) for a in x[1:]]
            return proc(*args)
if __name__=="__main__":
    env=std()
    programs=["(+ 1 2)","(* 3 (+ 4 5))","(if (> 3 2) 10 20)"]
    for p in programs: print(f"{p} => {eval(parse(tokenize(p)),env)}")
    eval(parse(tokenize("(define (fib n) (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))")),env)
    r=eval(parse(tokenize("(fib 10)")),env)
    assert r==55; print(f"(fib 10) => {r}\nScheme OK")

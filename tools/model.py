"""Independent executable architectural model. pin inputs are already synchronised.
Each step is one engine clock, excluding host command synchronisation/start.
"""
from dataclasses import dataclass
@dataclass
class Machine:
    program: list
    pc: int=0; tx: int=0; rx: int=0; count: int=0
    data: int=0; oe: int=0; delay: int=0; misses: int=0
    state: str='running'; cycles: int=0
    budget: int=0xffffff; allowed: int=255; od_only: int=0; reason: int=0
    def stop(self,s,reason=0): self.state=s;self.oe=0;self.reason=reason
    def step(self,pins=0):
        if self.state!='running': return
        self.cycles+=1
        if self.cycles>self.budget or (self.cycles==self.budget and (self.delay or not 0<=self.pc<len(self.program) or self.program[self.pc]>>28!=0)):
            self.stop('fault',4);return
        if self.delay: self.delay-=1;return
        if not 0<=self.pc<len(self.program): self.stop('fault',1);return
        w=self.program[self.pc];op=w>>28;m=(w>>20)&255;v=(w>>12)&255;pin=(w>>25)&7;msb=bool(w&(1<<24));self.pc+=1
        def merge(old,mask,val):return (old&~mask)|(val&mask)
        old_data,old_oe,old_tx=self.data,self.oe,self.tx
        if op==0:self.stop('done')
        elif op==1:self.data=merge(self.data,m,v);self.oe=merge(self.oe,m,w>>4)
        elif op==2:
            d=w&0xffffff
            if d:self.delay=d-1
            else:self.stop('fault',1)
        elif op==3:
            lim=w&4095
            if not lim:self.stop('fault',1)
            elif pins&m==v&m:self.misses=0
            else:
                self.misses+=1
                if self.misses>=lim:self.stop('fault',2);self.misses=0
                else:self.pc-=1
        elif op==4:
            if w&(1<<27):self.rx=w&65535
            else:self.tx=w&65535
        elif op in (5,11):
            mask=(w>>16)&255;p=1<<pin;duration=w&255
            if mask&p or not duration:self.stop('fault',1);return
            bit=(self.tx>>(15 if msb else 0))&1
            self.data=merge(merge(self.data,mask,w>>8),p,p if op==5 and bit else 0)
            if op==11:self.oe=merge(self.oe,p,0 if bit else p)
            self.tx=((self.tx<<1)&65535) if msb else self.tx>>1
            self.delay=duration-1
        elif op==6:
            bit=(pins>>pin)&1
            self.rx=((self.rx<<1)|bit)&65535 if msb else (self.rx>>1)|(bit<<15)
        elif op==7:self.count=w&65535
        elif op==8:
            if self.count>1:self.count-=1;self.pc=w&63
            else:self.count=0
        elif op==9:self.pc=w&63
        elif op in (10,12):
            source=pins if op==10 else self.rx
            if source&m==v&m:self.pc=w&63
        else:self.stop('fault',1)
        if op in (1,5,11) and self.state=='running' and self.oe & (~self.allowed | (self.data & self.od_only)):
            self.data,self.oe,self.tx=old_data,old_oe,old_tx
            self.stop('fault',3)

"""Transport-independent program loader for the Tiny Tapeout host.
Provide a board-specific write_ui(byte), read_uo()->byte and optional polling sleep.
This has not been exercised on a physical demo board.
"""
import time
class Host:
    def __init__(self,write_ui,read_uo,timeout=1.0):
        self.write_ui=write_ui;self.read_uo=read_uo;self.timeout=timeout;self.toggle=read_uo()&1
    def command(self,op,nibble=0):
        if not 0<=op<8 or not 0<=nibble<16:raise ValueError('invalid command')
        self.write_ui(self.toggle<<7|op<<4|nibble)
        time.sleep(0.00001)  # bundled-data setup before changing request
        self.toggle^=1;self.write_ui(self.toggle<<7|op<<4|nibble);end=time.monotonic()+self.timeout
        while True:
            s=self.read_uo()
            if s&1==self.toggle:return s
            if time.monotonic()>=end:raise TimeoutError('ACK not observed; reset before retry')
            time.sleep(0.00001)
    def address(self,a):
        if not 0<=a<64:raise ValueError('address out of range')
        self.command(0,a&15);self.command(1,a>>4)
    def load(self,words):
        words=list(words)
        if not 1<=len(words)<=64 or any(not isinstance(w,int) or not 0<=w<2**32 for w in words):raise ValueError('invalid program')
        if self.read_uo()&2:raise RuntimeError('abort active program before loading')
        self.command(6);self.address(0)
        for w in words:
            for shift in range(28,-1,-4):self.command(2,w>>shift&15)
    def contract(self,budget,allowed=255,open_drain=0):
        if not 1<=budget<=0xffffff or not 0<=allowed<=255 or not 0<=open_drain<=255:raise ValueError('invalid contract')
        if self.read_uo()&2:raise RuntimeError('contract is immutable during execution')
        word=budget<<16|allowed<<8|open_drain
        for shift in range(36,-1,-4):self.command(7,(word>>shift)&15)
    def fault_reason(self):
        if self.read_uo()&2:raise RuntimeError('stop engine before readback')
        return self.command(5,10)>>4
    def start(self,entry=0):
        self.address(entry);s=self.command(3)
        if s&8:raise RuntimeError('START rejected')
    def abort(self):self.command(4)
    def read_rx(self):
        if self.read_uo()&2:raise RuntimeError('stop engine before readback')
        return sum((self.command(5,i)>>4)<<(4*i) for i in range(4))

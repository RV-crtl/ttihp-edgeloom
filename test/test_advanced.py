"""Independent timing checks for compact programs and two new wire protocols."""
import cocotb
from test import Host
from test_bus import begin,pins,status,reason,bits

@cocotb.test()
async def led_wire(dut):
    h=Host(dut)
    await begin(h,'ws2812',(14000,1,0))
    rises=[]; falls=[]; prev=0
    for k in range(14000):
        await h.tick()
        d,o=pins(h)
        if status(h)==2:
            line=d&o&1
            if line and not prev:rises.append(k)
            if prev and not line:falls.append(k)
            prev=line
        else:break
    assert status(h)==4 and pins(h)[1]==0
    assert len(rises)==len(falls)==24
    assert rises[0]>=6000 and k-falls[-1]>=6000
    assert all(b-a==26 for a,b in zip(rises,rises[1:])),rises
    assert [b-a for a,b in zip(rises,falls)]==[14 if bit else 7 for bit in bits(0x96a53c,24)]

@cocotb.test()
async def onewire_slots(dut):
    h=Host(dut)
    for start,length in [(300,1200),(1200,4800),(600,2400),(None,0),(300,10000)]:
        await begin(h,'onewire',(40000,1,1))
        lows=[];release=None;prev=0;low_start=0
        for k in range(40000):
            d,o=pins(h)
            assert not (d&o&1)
            low=bool(o&1)
            if low and not prev:low_start=k
            if prev and not low:
                lows.append((low_start,k))
                if release is None:release=k
            prev=low
            presence=release is not None and start is not None and release+start<=k<release+start+length
            await h.tick(int(not (low or presence)))
            if status(h)!=2:break
        assert pins(h)[1]==0
        assert lows and lows[0][1]-lows[0][0]==10000,lows
        if start is None or length==10000:
            assert status(h)==8 and await reason(h)==2
            assert len(lows)==1
        else:
            assert status(h)==4,(start,length,k,await reason(h))
            assert len(lows)==9
            assert [b-a for a,b in lows[1:]]==[120 if v else 1200 for v in bits(0x33,8,False)]
            assert all(b[0]-a[0]==1400 for a,b in zip(lows[1:],lows[2:]))
            assert lows[1][0]-release>=9600

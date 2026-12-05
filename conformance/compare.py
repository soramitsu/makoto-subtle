"""Compare exhaustive byte choices and tag offsets against Rust subtle 2.6.1."""
import argparse
from pathlib import Path
import subprocess
HERE = Path(__file__).resolve().parent

def vectors():
    tag = bytes(range(16))
    for a in range(256):
        for b in range(256):
            yield bytes([a,b,b % 17,a % 17,(a^b) % 18]) + tag + tag
    for i in range(128):
        changed = bytearray(tag)
        changed[i // 8] ^= 1 << (i % 8)
        for count in range(4,17,2):
            yield bytes([i,127-i,0,0,count]) + tag + changed
    for k in (0,3,15,16,17,255):
        for m in (0,3,15,16,17,255):
            for n in (0,1,4,16,17,255):
                yield bytes([0,255,k,m,n]) + tag + tag

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kamotsu',type=Path,required=True)
    parser.add_argument('--backend',choices=['both','native','interpreter'],default='both')
    args=parser.parse_args()
    k=args.kamotsu.resolve()
    subprocess.run(['cargo','build','--locked','--release'],cwd=HERE,check=True)
    cases=list(vectors())
    expected=subprocess.check_output([HERE/'target/release/subtle-reference'],input=b''.join(cases)).splitlines()
    assert len(expected)==len(cases)
    for name in ('native','interpreter'):
        if args.backend not in ('both',name):
            continue
        if name=='native':
            subprocess.run([k,'build'],cwd=HERE,check=True)
            command=[HERE/'target/debug/subtle_vectors']
        else:
            command=[k,'run']
        for i in range(0,len(cases),240):
            group=cases[i:i+240]
            rows=subprocess.check_output(command,cwd=HERE,input=bytes([len(group)])+b''.join(group)).splitlines()
            if rows!=expected[i:i+len(group)]:
                raise ValueError(f'{name} differs from Rust in the batch at {i}')
        print(f'{name} matched Rust on {len(cases)} input records and {4*len(cases)} output bytes.',flush=True)

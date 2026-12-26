"""Release gate for the one approved preview binary (not a general WASM parser)."""
import pathlib, sys
p=pathlib.Path(sys.argv[1]); b=p.read_bytes()
def require(ok, message):
    if not ok: raise ValueError(message)
require(b.startswith(b'\x00asm\x01\x00\x00\x00'), 'Not a WebAssembly v1 module')
def leb(i):
    n=0
    for shift in range(0,35,7):
        x=b[i];i+=1;n|=(x&127)<<shift
        if x<128:return n,i
    raise ValueError('Invalid ULEB128')
i=8; found=None
while i<len(b):
    section=b[i];i+=1;n,i=leb(i);end=i+n
    require(end<=len(b), 'Truncated section')
    if section==5:
        require(found is None, 'Repeated memory section')
        count,j=leb(i);flags,j=leb(j);initial,j=leb(j);maximum,j=leb(j)
        require(count==1 and flags==1 and j==end, 'Expected one defined, nonshared wasm32 memory with maximum')
        found=(initial,maximum)
    i=end
require(found, 'No defined memory section')
initial,maximum=found
print(f'initial={initial/16:g} MiB maximum={maximum/16:g} MiB')
require(0<initial<=maximum<=2048, 'Preview memory limit exceeds 128 MiB')

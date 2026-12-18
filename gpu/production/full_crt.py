"""Reconstruct all five signed values independently from actual GPU batch output."""
import hashlib
import struct

from flint import fmpz


def combine(nodes):
    """Each node holds a positive modulus and five canonical residues."""
    while len(nodes)>1:
        pairs=[]
        for at in range(0,len(nodes)-1,2):
            m,x=nodes[at]
            n,y=nodes[at+1]
            inverse=pow(m,-1,n)
            values=[a+m*(((b-a)*inverse)%n) for a,b in zip(x,y)]
            pairs.append((m*n,values))
        if len(nodes)%2:
            pairs.append(nodes[-1])
        nodes=pairs
    return nodes[0]


def batch(primes, actual):
    return combine([(fmpz(int(p)),[fmpz(int(v)) for v in row]) for p,row in zip(primes,actual)])


def signed_field(x):
    w=((x if x>=0 else ~x).bit_length()+8)//8
    return struct.pack("<I",w)+x.to_bytes(w,"little",signed=True)


def reconstruct(batches, requested_product, hmax, column, expected):
    used,actual=combine(batches)
    if used!=requested_product or used<=fmpz(1)<<(hmax+1):
        raise ArithmeticError("actual prime product is incomplete")
    integers=[int(v-used if 2*v>used else v)*column for v in actual]
    if integers!=expected:
        raise ArithmeticError("signed whole-integer CRT mismatch")
    fields=[signed_field(x) for x in integers]
    canonical=struct.pack("<I",5)+b"".join(fields)
    value=int(used)
    return dict(full_product_sha256=hashlib.sha256(value.to_bytes((value.bit_length()+7)//8,"big")).hexdigest(),
                reconstructed_integers_sha256=hashlib.sha256(canonical).hexdigest(),
                signed_field_sha256=[hashlib.sha256(b).hexdigest() for b in fields])

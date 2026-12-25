import json, lzma, pickle, sys
R='/home/runner/work/byu-vcl/byu-vcl/vertical-lab/out/twin6/checks/acqopt591/round7/paired/'
def trace(pol, s, lab='vertical'):
    return json.load(lzma.open(f'{R}runs/{lab}_{pol}_s{s}.trace.json.xz','rt'))
def row(pol, s, lab='vertical'):
    return pickle.load(lzma.open(f'{R}runs/{lab}_{pol}_s{s}.row.pkl.xz','rb'))
def decisions(s, key='onr_cu', pol='gpbo7', lab='vertical'):
    out=[]
    with lzma.open(f'{R}decisions/{lab}_{key}_{pol}_s{s}.decisions.jsonl.xz','rt') as fh:
        for line in fh:
            out.append(json.loads(line))
    return out

"""Validate and reduce LSRB paths."""
ANGLES = {'L': -90, 'F': 0, 'R': 90, 'B': 180}

def validate_path(text):
    path = ''.join(line.strip() for line in text.splitlines() if not line.lstrip().startswith('#')).replace(' ', '')
    if not path or len(path) > 100 or any(c not in ANGLES for c in path):
        raise ValueError('Path must contain 1–100 L/F/R/B instructions.')
    return path

def optimize(path):
    out=[]; steps=[]
    for c in path:
        out.append(c)
        while len(out)>=3 and out[-2]=='B' and out[-3] in 'LFR' and out[-1] in 'LFR':
            before=''.join(out); triple=''.join(out[-3:]); angle=sum(ANGLES[x] for x in triple)%360
            replacement={0:'F',90:'R',180:'B',270:'L'}[angle]
            out[-3:]=[replacement]
            steps.append({'before':before,'rule':triple,'replacement':replacement,'after':''.join(out),'angle':angle})
    return ''.join(out),steps

def checksum(path): return sum(ord(c) for c in path) % 65536

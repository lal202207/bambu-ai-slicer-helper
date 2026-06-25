import json

path = r'C:\Users\Administrator\AppData\Roaming\BambuStudio\system\BBL\process\0.20mm Standard @BBL P2S.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

keys = sorted(data.keys())
print(f"Total params: {len(keys)}")
for k in keys:
    v = data[k]
    if isinstance(v, list):
        v = v[0]
    print(f"{k}: {v}")
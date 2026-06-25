import json, zipfile

path = r"E:\Bambu Studio\resources\calib\filament_flow\flowrate-test-pass1.3mf"
print("Exists:", __import__('os').path.exists(path))

with zipfile.ZipFile(path, 'r') as z:
    raw = z.read('Metadata/project_settings.config').decode('utf-8')
    data = json.loads(raw)
    keys = sorted(data.keys())
    print(f"Total params: {len(keys)}")
    for k in keys:
        v = data[k]
        if isinstance(v, list):
            v = v[0]
        print(f"{k}: {v}")
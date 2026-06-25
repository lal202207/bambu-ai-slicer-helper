import zipfile, os

path = r'C:\Users\Administrator\Downloads\ruler_20cm_multicolor(2).3mf'
print('Exists:', os.path.exists(path))

with zipfile.ZipFile(path, 'r') as z:
    cfg = z.read('Metadata/project_settings.config').decode('utf-8')
    print('=== project_settings.config (first 1500 chars) ===')
    print(cfg[:1500])
    print()
    print('=== model_settings.config (first 800 chars) ===')
    ms = z.read('Metadata/model_settings.config').decode('utf-8')
    print(ms[:800])
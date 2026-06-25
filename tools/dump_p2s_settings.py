import json

path = r'C:\Users\Administrator\AppData\Roaming\BambuStudio\system\BBL\process\0.20mm Standard @BBL P2S.json'
with open(path, encoding='utf-8') as f:
    data = json.load(f)

# Remove metadata keys, keep only settings
settings = {k: v for k, v in data.items()
            if k not in ('name', 'from', 'setting_id', 'inherits', 'instantiation',
                         'type', 'description', 'compatible_printers',
                         'print_extruder_id', 'print_extruder_variant')}

print(f'Total settings: {len(settings)}')
for k, v in sorted(settings.items()):
    print(f'  {k} = {v}')
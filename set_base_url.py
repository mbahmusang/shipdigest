import json, sys
url = sys.argv[1]
p = '.openminion/agents.json'
cfg = json.load(open(p))
cfg['providers']['ollama']['base_url'] = url
cfg['agents']['openminion']['model_connections']['ollama']['provider_config_overrides']['base_url'] = url
json.dump(cfg, open(p, 'w'), indent=1)
print('base_url set to', url)

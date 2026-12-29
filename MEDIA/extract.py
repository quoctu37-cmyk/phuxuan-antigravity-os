import re
import json
path = r'C:\Users\QUOC TU\.gemini\antigravity\brain\60bb6212-902d-432c-8ad4-0e5ce1ee749c\.system_generated\steps\226\content.md'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

urls = set(re.findall(r'https://api\.musicful\.ai/v1/[a-zA-Z0-9/\-]+', text))
print("Found URLs:", urls)

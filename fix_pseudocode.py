"""Replace add_para calls containing pseudocode with add_code calls."""
import re

path = r'c:\PYTHON\AmbulanceRoutingSystem\extend_pseudocode.py'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Every second add_para call after a heading is pseudocode (contains 'function' or starts with code)
# Strategy: find add_para calls whose content starts with 'function' or contains '<-'
# These are multi-line pseudocode blocks

# Pattern: add_para('''...''') where content has 'function' or '<-'  
# We use a regex to find these blocks

# Find all occurrences of add_para(''' that span multiple lines and contain pseudocode markers
pattern = r"add_para\('''(function |    //|    pq|    visited|    states|    causes|    posteriors|    assignment|    hospitals|    max_dist|    obstacle|    h_id|    expected|    best_score|    worst_score)"

count = 0
pos = 0
result = []
while pos < len(content):
    # Find next add_para(''' 
    idx = content.find("add_para('''", pos)
    if idx == -1:
        result.append(content[pos:])
        break
    
    # Check if it contains pseudocode indicators
    # Find closing '''
    close = content.find("''')", idx + 12)
    if close == -1:
        result.append(content[pos:])
        break
    
    block = content[idx+12:close]
    if 'function ' in block or '<-' in block or 'for each' in block:
        # This is pseudocode - replace add_para with add_code
        result.append(content[pos:idx])
        result.append("add_code('''")
        result.append(block)
        result.append("''')")
        pos = close + 4
        count += 1
    else:
        result.append(content[pos:close+4])
        pos = close + 4

content = ''.join(result)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print(f'Replaced {count} add_para calls with add_code')

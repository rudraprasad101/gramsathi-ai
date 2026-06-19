import os, re

pages = ['index.html', 'apply.html', 'track.html', 'admin.html']
for page in pages:
    path = os.path.join('gramsathi_frontend', page)
    content = open(path, encoding='utf-8').read()
    # Replace the inline style on offline-banner to remove display:none (handled by CSS)
    old = re.search(r'<div id="offline-banner"[^>]*>([^<]*)</div>', content)
    if old:
        inner = old.group(1)
        content = content.replace(old.group(0), f'<div id="offline-banner">{inner}</div>')
        open(path, 'w', encoding='utf-8').write(content)
        print(f'Fixed: {page}')
    else:
        print(f'No banner found in: {page}')
print('Done')

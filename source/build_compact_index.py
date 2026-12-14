from pathlib import Path
import json, html
root=Path(__file__).resolve().parent
web=root/'web'
raw=(web/'search-data.js').read_text(encoding='utf8').strip()
entries=json.loads(raw.removeprefix('const entries = ').removesuffix(';'))
links=' '.join(f'<a href="{html.escape(e["url"],quote=True)}">{html.escape(e["name"])}</a>' for e in sorted(entries,key=lambda e:e['name'].casefold()))
(web/'index.html').write_text((root/'web_index_template.html').read_text(encoding='utf8').replace('{{LINKS}}',links),encoding='utf8')

"""Make the Joyful Home app (home/) from the PV Schools app (school/).
Same code, PLACE = 'home', Joyful Home's own name, icon and logo. Run after every change to school/index.html."""
import json, pathlib, re, shutil
root = pathlib.Path(__file__).resolve().parent.parent
src, dst = root / 'school', root / 'home'
dst.mkdir(exist_ok=True)
html = (src / 'index.html').read_text()
for a, b in [("const PLACE = 'school';", "const PLACE = 'home';"), ('<title>PV Schools</title>', '<title>Joyful Home</title>'),
             ('alt="PV Schools"><span class="tag">From Nothing to Everything</span>', 'alt="Joyful Home"><span class="tag">Girls Home · బాలికల గృహం</span>')]:
    assert html.count(a) == 1, a
    html = html.replace(a, b)
(dst / 'index.html').write_text(html)
sw = (src / 'sw.js').read_text()
ver = re.search(r"pv-schools-v(\d+)", sw).group(1)
(dst / 'sw.js').write_text(sw.replace('// PV Schools', '// Joyful Home').replace(f"'pv-schools-v{ver}'", f"'joyful-home-v{ver}'").replace("'pv-schools-'", "'joyful-home-'"))
m = json.loads((src / 'manifest.json').read_text())
m.update(id='/prs-one/home/', name='Joyful Home', short_name='Joyful Home', description='Joyful Home (Girls Home) – staff app, part of PRs One')
(dst / 'manifest.json').write_text(json.dumps(m, indent=2, ensure_ascii=False) + '\n')
print('home/ made from school/ – cache joyful-home-v' + ver)

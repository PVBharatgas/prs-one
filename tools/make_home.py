"""Make the PV Girls Home app (home/) from the PV Schools app (school/).
Same code, PLACE = 'home', the Girls Home's own name, icon and logo (Prem's house picture; the name is written as text). Run after every change to school/index.html."""
import json, pathlib, re, shutil
root = pathlib.Path(__file__).resolve().parent.parent
src, dst = root / 'school', root / 'home'
dst.mkdir(exist_ok=True)
html = (src / 'index.html').read_text()
for a, b in [("const PLACE = 'school';", "const PLACE = 'home';"), ('<title>PV Schools</title>', '<title>PV Girls Home</title>'),
             ('<img class="hlogo" src="logo.webp" alt="PV Schools"><span class="tag">From Nothing to Everything</span>', '<img class="hlogo hsq" src="logo.webp" alt="PV Girls Home"><b class="hname">PV Girls Home</b><span class="tag">బాలికల గృహం</span>')]:
    assert html.count(a) == 1, a
    html = html.replace(a, b)
(dst / 'index.html').write_text(html)
sw = (src / 'sw.js').read_text()
ver = re.search(r"pv-schools-v(\d+)", sw).group(1)
(dst / 'sw.js').write_text(sw.replace('// PV Schools', '// PV Girls Home').replace(f"'pv-schools-v{ver}'", f"'pv-girls-home-v{ver}'")
                         .replace("k.startsWith('pv-schools-')", "(k.startsWith('pv-girls-home-') || k.startsWith('joyful-home-'))"))
m = json.loads((src / 'manifest.json').read_text())
m.update(id='/prs-one/home/', name='PV Girls Home', short_name='PV Girls Home', description='PV Girls Home – staff app, part of PRs One')
(dst / 'manifest.json').write_text(json.dumps(m, indent=2, ensure_ascii=False) + '\n')
print('home/ made from school/ – cache pv-girls-home-v' + ver)

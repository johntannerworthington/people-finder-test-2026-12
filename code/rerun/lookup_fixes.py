# What our own lookup fixes of December 19 did to each tool's score.
# "Before" is a record: it was read off the rankings as they stood before the fixes and is kept from this file itself.
# "Now" is read from the current rankings. A tool that answered some lookups only after its run had ended (reach.py counts those) has that part shown apart.
#   python3 code/rerun/lookup_fixes.py   (after reach.py for both searches)  -> rewrites data/rerun/lookup-fixes.csv
import csv, json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'rerun')
F = os.path.join(D, 'lookup-fixes.csv'); B = 'companies reached before our lookup fixes of December 19'
before = {(r['search'], r['tool']): r[B] for r in csv.DictReader(open(F))}
rows = []
for s in ('owners', 'sales'):
    late = json.load(open(os.path.join(D, s + '-notes.json'))).get('lookups_answered_late', {})
    for r in csv.DictReader(open(os.path.join(D, s + '-ranking.csv'))):
        b = before.get((s, r['tool']), ''); now = int(r['reached with its own working email']); g = late.get(r['tool'], {}).get('companies_gained', 0)
        rows.append([s, r['tool'], r['companies searched'], b, now, '' if b == '' else now - int(b), '' if b == '' else g, '' if b == '' else now - int(b) - g])
with open(F, 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['search', 'tool', 'companies searched', B, 'companies reached now', 'change', 'of the change, from lookups the tool answered late', 'of the change, from our lookup fixes'])
    w.writerows(rows)
print('lookup-fixes.csv', len(rows), 'rows | moved by our fixes:', {s: sum(1 for r in rows if r[0] == s and r[7] not in ('', 0)) for s in ('owners', 'sales')})

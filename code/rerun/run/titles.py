B=['Owner','Founder','President','CEO']
T={'heating and air':B+['General Manager','Operations Manager','Vice President','Managing Member','Partner'],
'dentists':B+['Dentist','DDS','DMD','Orthodontist','Principal','Partner'],
'law firms':B+['Managing Partner','Founding Partner','Managing Attorney','Shareholder','Partner','Principal'],
'property managers':B+['Broker','Managing Broker','Principal','Partner','Director of Property Management'],
'software':B+['Co-Founder','Managing Director','COO'],
'agencies':B+['Managing Director','Managing Partner','Principal','Partner'],
'manufacturing':B+['General Manager','Plant Manager','COO','VP of Operations'],
'staffing':B+['Managing Director','Managing Partner','Principal','COO'],
'finance':B+['Managing Partner','Managing Director','Principal','Partner'],
'logistics':B+['General Manager','COO','VP of Operations','Director of Operations'],
'large':B+['COO','CFO','CRO']}
# ListMiner matches broadly on purpose (decided 2026-12-17): include "President", exclude the single word "vice".
_E=['associate','assistant','product','relations','advisor']
_DEPT=['sales','marketing','finance','engineering','technology','human','information','development']  # niches that ask for a VP of Operations
EXC={n:_E+(_DEPT if n in('manufacturing','logistics') else [] if n=='heating and air' else ['vice']) for n in T}

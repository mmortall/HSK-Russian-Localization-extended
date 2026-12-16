"""Verify post catalogs against addon sources, rendered cards and archive."""
from pathlib import Path
from collections import Counter
import ast, hashlib, html, json, re, zipfile
import xml.etree.ElementTree as ET
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/post-cards'
def read(p): return p.read_text(encoding='utf-8-sig')
def load(p): return json.loads(read(p))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def cell(v):
    if v is None: return 'Исходник не найден в английском реестре'
    return html.escape(str(v).replace('\\n','\n'),quote=False).replace('|','&#124;').replace('`','&#96;').replace('\r','').replace('\n','<br>')
def row(values): return '| '+' | '.join(cell(v) for v in values)+' |'
main=read(OUT/'README.md'); translated=read(OUT/'TRANSLATIONS.md')
mainrows=Counter(main.splitlines()); transrows=Counter(translated.splitlines())
transindex={}
for line in transrows:
    if line.startswith('| '):transindex.setdefault(line.split(' | ',1)[0]+' | ',[]).append(line)
catalog=load(OUT/'catalog.json')
actual={}; top=0
for p in (ROOT/'Languages').rglob('*.xml'):
    for node in ET.parse(p).getroot():
        top+=1
        for index,value in ([(i,n.text or '') for i,n in enumerate(node)] if len(node) else [(None,node.text or '')]):
            identity=(p.relative_to(ROOT).as_posix(),node.tag,index)
            assert identity not in actual,identity
            actual[identity]=value
assert len(actual)==9705 and top==9191
assert {(e['file'],e['key'],e['index']):e['after'] for e in catalog['xml']}==actual
assert len(catalog['xml'])==len(actual)
assert all(e['type']==Path(e['file']).parent.name for e in catalog['xml'])
typed = [e for e in catalog['xml'] if e['file'] in {
    'Languages/Russian/DefInjected/SeedsPlease.SeedDef/LocalFullRussian.xml',
    'Languages/Russian/DefInjected/AlienRace.ThingDef_AlienRace/LocalFullRussian.xml'}]
assert Counter(e['type'] for e in typed)=={'SeedsPlease.SeedDef':128,'AlienRace.ThingDef_AlienRace':8}
parent_keys={e['key'] for e in catalog['xml'] if e['type']=='ThingDef'}
for e in typed:
    assert e['key'] not in parent_keys,e['key']
    assert mainrows[row((e['key'],'ThingDef',e['type']))]==1,e['key']
section=main.split('<a id="inherited-types"></a>',1)[1].split('<a id="loading"></a>',1)[0]
actual_binding_rows=[line for line in section.splitlines() if line.startswith('| ')][2:]
assert Counter(actual_binding_rows)==Counter(row((e['key'],'ThingDef',e['type'])) for e in typed)
assert Counter(e['category'] for e in catalog['xml'])=={'translation':9462,'nonCyrillic':105,'missing':93,'generated':45}
sources=load(OUT/'english-sources.json')['entries'] + load(OUT/'english-supplement.json')['entries']
generated=load(OUT/'conn-generated.json')
assert len(sources)+len(generated)==len(actual)
assert generated=={e['key']:e['before'] for e in catalog['xml'] if e['category']=='generated'}
assert Counter(k.rsplit('.',1)[1] for k in generated)=={'label':15,'description':15,'jobString':15}
assert len({k.split('.')[0] for k in generated})==15
assert {e['key'] for e in load(OUT/'english-supplement.json')['entries'] if not e['english']}=={'CONN.BerserkLabel','CONN.BerserkDesc'}
translated_sources={e['before'] for e in catalog['xml'] if e['category']=='translation'}
translated_sources.update(e['English'] for e in load(ROOT/'Compatibility/LateStrings.json') if not re.search('[А-Яа-яЁё]',e['English']))
translated_sources.update(e['Previous'] for e in load(ROOT/'Compatibility/ExistingRuleCorrections.json'))
assert len(translated_sources)==7209
assert {(e['file'],e['key'],e['index']):e['english'] for e in sources}=={(e['file'],e['key'],e['index']):e['before'] for e in catalog['xml'] if e['category']!='generated'}
for e in catalog['xml']:
    key=e['key']+(f' [li {e["index"]}]' if e['index'] is not None else '')
    matches=[line for line in transindex.get('| '+cell(key)+' | ',[]) if line.endswith(' | '+cell(e['before'])+' | '+cell(e['after'])+' |')]
    assert matches,(e['file'],key)
    assert '### '+e['file'] in translated
for name,field,prefix,cat in [('KeyedCorrections.json','Key','K','correctedKeyed'),('DefCorrections.json','Path','D','correctedDefinitions')]:
    entries=load(ROOT/'Compatibility'/name)
    assert len(entries)==len(catalog[cat])
    for i,(entry,saved) in enumerate(zip(entries,catalog[cat]),1):
        assert all(saved[k]==v for k,v in entry.items())
        assert mainrows[row((f'{prefix}{i:03}',entry[field],entry['Previous'],entry['Russian'],saved['Reason']))]==1
corrections=catalog['correctedDefinitions']
assert len({(e['Type'],e['Path']) for e in corrections})==len(corrections)
conn=[e for e in corrections if e.get('RequiredMod')=='doug.conn']
assert Counter(e['Type'] for e in conn)=={'Verse.HediffDef':97,'Verse.RecipeDef':28,'Verse.ThingDef':3,'RimWorld.StatDef':5}
assert len([e for e in catalog['correctedKeyed'] if e['Key'].startswith('CONN.')])==10
# Match labels across item, health and operations, including irregular CONN IDs.
conn_text={e['key']:e['after'] for e in catalog['xml'] if 'CONN_' in e['key']}
# These two nouns already match in CyberneticOrganism_SK and need no overlay.
conn_text.update({'CONN_hediff_PowerArms.labelNoun':'силовая рука',
                  'CONN_hediff_EnergeticLung.labelNoun':'энергетическое лёгкое'})
# Core HSK already supplies these two matching operation strings.
conn_text.update({'CONN_RemoveBerserkerChip.label':'удалить чип берсерка',
                  'CONN_RemoveBerserkerChip.description':'Удалить чип берсерка.'})
conn_text.update({e['Path']:e['Russian'] for e in conn})
assert conn_text['CONN_VirtualIdentity.stages.VI.label']=='виртуальная спутница'
for key in ('CONN.BerserkLabel','CONN.BerserkDesc'):
    assert any(e['key']==key and e['type']=='Keyed' and re.search('[а-яё]',e['after']) for e in catalog['xml']),key
# Compare with independent accusatives. Recipes can share the same grammar error.
accusatives={'CompressionJaw':'компрессионную челюсть','PowerArms':'силовую руку',
             'Dermalplating':'подкожную броню','EnergeticKidney':'энергетическую почку'}
conn_ids=[k.split('.')[0] for k in conn_text if k.startswith('CONN_Install') and k.endswith('.label')]
assert len(conn_ids)==31
for install in conn_ids:
    suffix=install[len('CONN_Install'):]
    part={'ExoskeletonArmor':'Exoskeleton','Mindtwist':'BodyPartsArtificialtwist','AutonomicViruskiller':'Autonomicviruskiller'}.get(suffix,suffix)
    hediff='CONN_hediff_'+('Autonomicviruskiller' if suffix=='AutonomicViruskiller' else suffix)
    item='CONN_'+part
    label=conn_text[item+'.label']
    for field in ['label','labelNoun','description']:
        assert conn_text[hediff+'.'+field]==conn_text[item+('.description' if field=='description' else '.label')],hediff
    acc=conn_text.get('Make_'+item+'.label','изготовить '+label).removeprefix('изготовить ')
    assert acc==accusatives.get(part,label),item
    assert conn_text[install+'.description']=='Установить '+acc+'.',install
    assert conn_text[install+'.label']=='установить '+acc,install
    removal='CONN_Remove'+{'Dermalplating':'Dermaplating','Mindtwist':'MindTwist','NeuroEnhancer':'NeuroEnchancer','FlashLight':'Flashlight','Musclewire':'MuscleWire'}.get(suffix,suffix)
    if removal+'.label' in conn_text:
        assert conn_text[removal+'.label']=='удалить '+acc,removal
        assert conn_text[removal+'.description']=='Удалить '+acc+'.',removal
        assert conn_text[removal+'.jobString']==conn_text[install+'.jobString'].replace('Установка ','Удаление '),removal
# RimWorld lowercases generated recipe text, including abbreviations and model names.
products={e['key'].split('.')[0]:e['after'] for e in catalog['xml']
          if e['type']=='ThingDef' and e['key'].startswith('CONN_') and e['key'].endswith('.label')}
assert {k for k in products if k.startswith('CONN_Mote_')}=={'CONN_Mote_MoteFlashLight','CONN_Mote_MoteFlashLightRed'}
products={k:v for k,v in products.items() if not k.startswith('CONN_Mote_')}
products['NeurotrainersClearer']=conn_text['NeurotrainersClearer.label']
assert len(products)==37
for item,label in products.items():
    use=item+'.comps.1.useLabel'
    if use in conn_text:
        assert conn_text[use]=='Использовать '+label,item
    make='Make_'+item
    if label!=label.lower():
        assert make+'.label' in conn_text,item
    if make+'.label' in conn_text:
        name=conn_text[make+'.label'].removeprefix('изготовить ')
        assert conn_text[make+'.jobString']=='Изготавливает '+name,item
        assert conn_text[make+'.description']=='Изготовить '+name,item
        assert [c for c in label if c.isupper()]==[c for c in name if c.isupper()],item
assert sum(k.endswith('.useLabel') for k in conn_text)==6
assert sum(k.startswith('CONN_Remove') and k.endswith('.label') for k in conn_text)==10
labels={e['Path']:e for e in corrections if e['Type']=='Verse.ThingDef' and e.get('RequiredMod')!='doug.conn' and e['Path'].endswith('.label')}
assert len(labels)==12
for e in labels.values():
    assert e['RequiredMod'] and re.search('[a-zA-Z]',e['Previous']) and re.search('[А-Яа-яЁё]',e['Russian']),e['Path']
bio=next(e for e in corrections if e['Path']=='BioMicrochips.description')
assert 'DNA microarrays' in bio['Previous'] and 'ДНК-микрочип' in bio['Russian'] and 'DNA' not in bio['Russian']
repairs=load(ROOT/'Compatibility/DefInjectionRepairs.json')
assert {k:len(v) for k,v in repairs.items()}=={'Inactive':3996,'ObsoleteFields':255,'Duplicates':27}
for kind,entries in repairs.items():
    for i,e in enumerate(entries,1):
        values=[f'{kind[0]}{i:04}',e['Path']]
        if kind=='Inactive':assert e['Path'].split('.')[0]==e['DefName']
        if kind=='Duplicates':values.extend([e['AppliedAlias'],e['FieldPath']])
        assert mainrows[row(values)]==1,(kind,i)
        assert f"### {e['Type']} / {e['File']}" in main
late=load(ROOT/'Compatibility/LateStrings.json')
for e in late:
    if re.search('[А-Яа-яЁё]',e['English']):
        assert cell(e['Name']+'.'+e['Path']) in main and cell(e['Russian']) in main
    else:assert transrows[row((e['Type']+' / '+e['Name']+'.'+e['Path'],e['English'],e['Russian']))]==1
rules=load(ROOT/'Compatibility/ExistingRuleCorrections.json')
for e in rules:assert transrows[row((e['Type']+' / '+e['File']+' / '+e['Path'],e['Previous'],e['Russian']))]==1
examples=load(OUT/'examples.json')
items=[e for group in examples.values() for e in group]
assert len(items)==28 and len({e['key'] for e in items})==28
for e in items:
    candidates=[(v['before'],v['after']) for v in catalog['xml'] if v['key']==e['key']]
    candidates += [(v['Previous'],v['Russian']) for group,field in [('correctedKeyed','Key'),('correctedDefinitions','Path')] for v in catalog[group] if v[field]==e['key']]
    assert (e['before'],e['after']) in candidates,e['key']
files=sorted((OUT/'png').glob('*.png')); assert len(files)==5
cards=[]
with zipfile.ZipFile(OUT/'HSK-Russian-Localization-extended-post-cards.zip') as archive:
    assert archive.testzip() is None
    assert len(archive.namelist())==5
    for p in files:
        with Image.open(p) as im:assert im.size==(3200,2400) and im.mode=='RGB'
        member=next(n for n in archive.namelist() if Path(n).name==p.name)
        assert archive.read(member)==p.read_bytes()
        cards.append({'path':p.relative_to(OUT).as_posix(),'sha256':sha(p),'width':3200,'height':2400})
assert (OUT/'README.md').stat().st_size<512*1024
assert (OUT/'TRANSLATIONS.md').stat().st_size<2_000_000
for name in ['Build-HskLocalizationCatalog.py','Render-HskPostCards.py','Test-HskPostCatalog.py']:ast.parse(read(ROOT/'tools'/name))
pdf=ROOT/'docs/localization/1.7-ru/hsk-russian-localization-1.7-dark.pdf'
assert sha(pdf)=='5ad5cd6f78500d58df9b20c37e3764604a74fbfa3ebe2ef63502f843f0284c7f'
result={'schemaVersion':2,'pdfSha256':sha(pdf),'pdfUnchanged':True,'translationLeafEntries':9705,'englishToRussianRecords':9484,'xmlTranslationRecords':9462,'russianCorrectionRecords':272,'generatedRecipeFields':45,'compatibilityRecords':4278,'uniqueCardExamples':28,'allFiveCardsReviewedAtFullSize':False,'freshGameplayTest':False,'checks':'All current XML values, correction pairs, compatibility rows, translation rows, example uniqueness, PNG dimensions, ZIP bytes and unchanged PDF verified.','archiveSha256':sha(OUT/'HSK-Russian-Localization-extended-post-cards.zip'),'cards':cards,'catalogFiles':{n:{'bytes':(OUT/n).stat().st_size,'sha256':sha(OUT/n)} for n in ['README.md','TRANSLATIONS.md','catalog.json','english-sources.json','english-supplement.json','conn-generated.json','examples.json','layout-check.json']}}
(OUT/'validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print('PASS: 9705 XML entries; 272 corrections; 4278 compatibility rules; 9484 translations; 28 unique examples; 5 native 3200x2400 PNGs; ZIP bytes; PDF unchanged.')

"""Check Quinityn translations and resolve runtime references against installed English dictionaries."""
import json,re,shutil,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
PLACEHOLDERS=re.compile(r'__\d+__')
TOKENS=re.compile(r'__\d+__|\[[^\]]+\]|\\n')

def cfg_entries(path,strict=True):
 """Parse one cfg file. strict is Quinityn's own locales; dependency dicts may repeat or be blank."""
 entries={}
 section=''
 for line in path.read_text(encoding='utf-8-sig').splitlines():
  if line.startswith('['):section=line.strip()[1:-1]
  elif '=' in line and not line.startswith(';'):
   key,value=line.split('=',1);full=section+'.'+key
   if strict:
    assert full not in entries, f'{path}: duplicate {full}'
    assert value.strip(), f'{path}: empty {full}'
   entries[full]=value
 return entries

def check_locale_files(root):
 """Every locale file must match English section keys and __N__ placeholders."""
 english=root/'locale'/'en'
 reference={path.relative_to(english).as_posix():cfg_entries(path) for path in sorted(english.rglob('*.cfg'))}
 assert reference, 'English locale is empty'
 merged={}
 for entries in reference.values():
  overlap=merged.keys()&entries.keys()
  assert not overlap, f'English keys repeated across files: {sorted(overlap)}'
  merged.update(entries)
 languages=[]
 for directory in sorted(path for path in (root/'locale').iterdir() if path.is_dir() and path.name!='en'):
  languages.append(directory.name)
  found={path.relative_to(directory).as_posix():cfg_entries(path) for path in sorted(directory.rglob('*.cfg'))}
  missing=sorted(reference.keys()-found.keys()); extra=sorted(found.keys()-reference.keys())
  assert not missing and not extra, f'{directory.name}: locale files differ from en. missing {missing} extra {extra}'
  for name,entries in found.items():
   expected=reference[name]
   if entries.keys()!=expected.keys():
    raise AssertionError(f'{directory.name}/{name}: keys differ from en: {sorted(entries.keys()^expected.keys())}')
   for key,value in entries.items():
    got=sorted(PLACEHOLDERS.findall(value)); want=sorted(PLACEHOLDERS.findall(expected[key]))
    if got!=want:
     raise AssertionError(f'{directory.name}/{name} {key}: placeholders {got} != {want}')
    got=sorted(TOKENS.findall(value)); want=sorted(TOKENS.findall(expected[key]))
    if got!=want:
     raise AssertionError(f'{directory.name}/{name} {key}: rich text or placeholders differ')
 return merged,languages

def prove_canary(root=None):
 """A removed key and a removed __N__ placeholder must fail the parity check."""
 root=root or Path(__file__).resolve().parents[1]
 with tempfile.TemporaryDirectory(prefix='quinityn-locale-') as directory:
  copy=Path(directory)
  shutil.copytree(root/'locale',copy/'locale')
  check_locale_files(copy)
  section=''
  key=None
  for line in (copy/'locale'/'en'/'quinityn.cfg').read_text(encoding='utf-8').splitlines():
   if line.startswith('['):section=line.strip()[1:-1]
   elif '=' in line and not line.startswith(';') and '__1__' in line.split('=',1)[1]:
    key=section+'.'+line.split('=',1)[0]; break
  assert key, 'English has no __1__ placeholder to use as a canary'
  section_name,bare=key.split('.',1)
  german=copy/'locale'/'de'/'quinityn.cfg'
  original=german.read_text(encoding='utf-8').splitlines()
  def edit_key(lines, edit):
   """Change only section_name.bare. The same bare key in another section stays."""
   current=''
   changed=False
   out=[]
   for line in lines:
    if line.startswith('['):current=line.strip()[1:-1]
    if not changed and current==section_name and line.startswith(bare+'='):
     changed=True
     edited=edit(line)
     if edited is not None:out.append(edited)
    else:out.append(line)
   assert changed, key
   return out
  removed=edit_key(original, lambda line: None)
  assert len(removed)==len(original)-1, key
  german.write_text('\n'.join(removed)+'\n',encoding='utf-8')
  try:check_locale_files(copy)
  except AssertionError as error:
   message=str(error)
   assert 'de/quinityn.cfg' in message and f"['{key}']" in message, message
  else:raise AssertionError('canary did not catch a removed key')
  def strip_placeholder(line):
   assert '__1__' in line
   return line.replace('__1__','',1)
  german.write_text('\n'.join(edit_key(original, strip_placeholder))+'\n',encoding='utf-8')
  try:check_locale_files(copy)
  except AssertionError as error:
   message=str(error)
   assert 'de/quinityn.cfg' in message and key in message and '__1__' in message, message
   assert 'entity-description.'+bare not in message, message
  else:raise AssertionError('canary did not catch a removed placeholder')
  print(f'PASS: locale canary rejects a missing {key} key and its __1__ placeholder')

def dictionary(mod,language):
 entries={}
 strict=mod==root
 for file in (mod/'locale'/language).glob('*.cfg'):
  found=cfg_entries(file,strict)
  if strict:
   overlap=sorted(entries.keys()&found.keys())
   assert not overlap, f'{language}: duplicate {overlap}'
  entries.update(found)
 return entries

def main(argv):
 if argv[1:2]==['--canary']:
  prove_canary(); return
 keys,languages=check_locale_files(root)
 print(f'PASS: {len(keys)} Quinityn keys match across en, {", ".join(languages)}, including placeholders and rich text')
 if len(argv)<3:return
 D=json.loads(Path(argv[1]).read_text())
 runtime=json.loads(Path(argv[2]).read_text())
 for path in argv[3:]:
  keys.update(dictionary(Path(path),'en'))

 def localized(value,owner):
  if isinstance(value,list):
   if value and isinstance(value[0],str) and re.match(r'^[a-z-]+\.',value[0]):
    assert keys.get(value[0], '').strip(), f'Missing {value[0]} in {owner}'
   for child in value:localized(child,owner)
  elif isinstance(value,dict):
   for key,child in value.items():
    if key.endswith('_key') and isinstance(child,str):assert child in keys,(owner,child)
    if isinstance(child,(list,dict)):localized(child,owner)

 fallback={'autoplace-control':'autoplace-control-names','item':'item-name','tool':'item-name','recipe':'recipe-name','tile':'tile-name',
  'assembling-machine':'entity-name','simple-entity':'entity-name','planet':'space-location-name',
  'space-connection':'space-connection-name','technology':'technology-name',
  'surface-property':'surface-property-name','item-subgroup':'item-subgroup-name',
  'recipe-category':'recipe-category-name','optimized-decorative':'decorative-name',
  'noise-expression':'noise-expression-name','tips-and-tricks-item':'tips-and-tricks-item-name',
  'tips-and-tricks-item-category':'tips-and-tricks-item-category-name'}
 checked=0
 for kind,group in D.items():
  for name,p in group.items():
   if not ('quinityn' in name):continue
   localized(p,kind+'/'+name)
   if kind in ('technology','recipe','item','tool'):
    label,description=runtime['item' if kind=='tool' else kind][name]
    localized(label,kind+'/'+name)
    if not p.get('hidden'):localized(description,kind+'/'+name)
   if kind in fallback and not p.get('localised_name'):
    assert fallback[kind]+'.'+name in keys, 'Missing implicit name: '+kind+'/'+name
   if kind=='surface-property':assert 'surface-property-unit.'+name in keys
   checked+=1
 print(f'PASS: {checked} Quinityn prototypes have resolved explicit and visible fallback English locale keys')

if __name__=='__main__':main(sys.argv)

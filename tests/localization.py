"""Check Quinityn translations and resolve runtime references against installed English dictionaries."""
import json,os,re,shutil,subprocess,sys,tempfile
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

def locale_cfgs(directory):
 """Factorio reads only the *.cfg files directly inside locale/<language>."""
 if not directory.is_dir():return []
 return sorted(path for path in directory.glob('*.cfg') if path.is_file())

def locale_paths(listed):
 """Keep locale/<language>/*.cfg. Factorio does not load nested cfg files."""
 found=[]
 for name in listed.split('\0'):
  parts=name.split('/')
  if len(parts)==3 and parts[0]=='locale' and parts[2].endswith('.cfg'):
   found.append(name)
 return found

def git_locale_paths(repo, rev=None):
 """Top-level locale cfg paths in the index, or in rev when that commit is given."""
 if rev:
  cmd=['git','-C',str(repo),'ls-tree','-r','-z','--name-only',rev,'--','locale']
 else:
  cmd=['git','-C',str(repo),'ls-files','-z','--','locale']
 return locale_paths(subprocess.check_output(cmd,text=True))

def base_revision(repo):
 """PR base when it is fetched; otherwise origin/main or main. None if this repo has no base."""
 explicit=os.environ.get('LOCALE_BASE','').strip()
 candidates=[]
 if explicit and set(explicit)!={'0'}:candidates.append(explicit)
 candidates.extend(('origin/main','main'))
 for rev in candidates:
  if subprocess.run(['git','-C',str(repo),'rev-parse','--verify','--quiet',rev+'^{commit}'],stdout=subprocess.DEVNULL).returncode==0:
   return rev
 return None

def tracked_locale_cfgs(repo=None):
 """Locale cfg paths the index or the base revision still publishes."""
 repo=repo or root
 found=set(git_locale_paths(repo))
 base=base_revision(repo)
 if base:found.update(git_locale_paths(repo,base))
 found=sorted(found)
 assert found, 'git tracks no locale cfg files'
 return found

def check_locale_files(tree, repo=None):
 """Every tracked locale file must exist and match English section keys and __N__ placeholders."""
 required={}
 for name in tracked_locale_cfgs(repo):
  lang,file=name.split('/')[1:]
  required.setdefault(lang,set()).add(file)
 assert 'en' in required, 'English locale is not tracked'
 present={}
 for lang,files in required.items():
  found=locale_cfgs(tree/'locale'/lang)
  names={path.name for path in found}
  missing=sorted(files-names)
  assert not missing, f'missing tracked locale files: {[f"locale/{lang}/{file}" for file in missing]}'
  extra=sorted(names-files)
  assert not extra, f'{lang}: untracked top-level locale files: {extra}'
  present[lang]={path.name:cfg_entries(path) for path in found if path.name in files}
 reference=present['en']
 assert reference, 'English locale is empty'
 merged={}
 for entries in reference.values():
  overlap=sorted(merged.keys()&entries.keys())
  assert not overlap, f'English keys repeated across files: {overlap}'
  merged.update(entries)
 languages=[]
 for lang in sorted(present):
  if lang=='en':continue
  languages.append(lang)
  found=present[lang]
  missing=sorted(reference.keys()-found.keys()); extra=sorted(found.keys()-reference.keys())
  assert not missing and not extra, f'{lang}: locale files differ from en. missing {missing} extra {extra}'
  for name,entries in found.items():
   expected=reference[name]
   if entries.keys()!=expected.keys():
    raise AssertionError(f'{lang}/{name}: keys differ from en: {sorted(entries.keys()^expected.keys())}')
   for key,value in entries.items():
    got=sorted(PLACEHOLDERS.findall(value)); want=sorted(PLACEHOLDERS.findall(expected[key]))
    if got!=want:
     raise AssertionError(f'{lang}/{name} {key}: placeholders {got} != {want}')
    got=sorted(TOKENS.findall(value)); want=sorted(TOKENS.findall(expected[key]))
    if got!=want:
     raise AssertionError(f'{lang}/{name} {key}: rich text or placeholders differ')
 return merged,languages

def prove_canary(root=None):
 """A removed key and a removed __N__ placeholder must fail the parity check."""
 root=root or Path(__file__).resolve().parents[1]
 with tempfile.TemporaryDirectory(prefix='quinityn-locale-') as directory:
  copy=Path(directory)
  shutil.copytree(root/'locale',copy/'locale')
  check_locale_files(copy)
  tracked=[name for name in tracked_locale_cfgs() if name.split('/')[1]!='en' and (copy/name).is_file()]
  assert tracked, 'no non-English locale file to edit'
  cfg_rel=tracked[0]
  lang,filename=cfg_rel.split('/')[1:]
  label=lang+'/'+filename
  section=''
  key=None
  for line in (copy/'locale'/'en'/filename).read_text(encoding='utf-8').splitlines():
   if line.startswith('['):section=line.strip()[1:-1]
   elif '=' in line and not line.startswith(';') and '__1__' in line.split('=',1)[1]:
    key=section+'.'+line.split('=',1)[0]; break
  assert key, 'English has no __1__ placeholder to use as a canary'
  section_name,bare=key.split('.',1)
  german=copy/cfg_rel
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
   assert label in message and f"['{key}']" in message, message
  else:raise AssertionError('canary did not catch a removed key')
  def strip_placeholder(line):
   assert '__1__' in line
   return line.replace('__1__','',1)
  german.write_text('\n'.join(edit_key(original, strip_placeholder))+'\n',encoding='utf-8')
  try:check_locale_files(copy)
  except AssertionError as error:
   message=str(error)
   assert label in message and key in message and '__1__' in message, message
   assert 'entity-description.'+bare not in message, message
  else:raise AssertionError('canary did not catch a removed placeholder')
  victim=cfg_rel
  (copy/victim).unlink()
  try:check_locale_files(copy)
  except AssertionError as error:
   assert victim in str(error), error
  else:raise AssertionError('canary did not catch a deleted locale file')
  committed=prove_committed_deletion(root/'locale')
  print(f'PASS: locale canary rejects a missing {key} key, its __1__ placeholder, deleted {victim}, and committed deletion of {committed}')

def git_canary(repo,*args):
 subprocess.check_call(['git','-C',str(repo),'-c','user.email=locale-canary@example.com','-c','user.name=Locale canary',*args])

def prove_committed_deletion(locale):
 """A cfg removed in a commit still fails when the base revision tracks it."""
 with tempfile.TemporaryDirectory(prefix='quinityn-locale-git-') as directory:
  repo=Path(directory)
  subprocess.check_call(['git','init','-q','-b','main',str(repo)])
  shutil.copytree(locale,repo/'locale')
  git_canary(repo,'add','locale')
  git_canary(repo,'commit','-q','-m','base locales')
  victim=next(name for name in git_locale_paths(repo,'main') if name.split('/')[1]!='en')
  git_canary(repo,'checkout','-q','-b','drop')
  (repo/victim).unlink()
  git_canary(repo,'add','-A')
  git_canary(repo,'commit','-q','-m','drop locale file')
  try:check_locale_files(repo,repo)
  except AssertionError as error:
   assert victim in str(error), error
  else:raise AssertionError('canary did not catch a committed locale deletion')
  return victim

def dictionary(mod,language):
 entries={}
 strict=mod==root
 for file in locale_cfgs(mod/'locale'/language):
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

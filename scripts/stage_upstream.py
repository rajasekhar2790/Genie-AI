#!/usr/bin/env python3
"""Fetch a pinned upstream snapshot into quarantine for review; NEVER execute it.

Source redistribution is not implied; review license before moving anything into active code.
"""
import argparse
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import tempfile
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parents[1]
MAX_ARCHIVE=60*1024*1024
MAX_TOTAL=200*1024*1024
MAX_FILES=6000
DOC_FILENAMES={'README.md','LICENSE','LICENSE.md','LICENSE.txt','NOTICE','NOTICE.md',
               'COPYING','pyproject.toml','package.json','SKILL.md','CHANGELOG.md'}


def approved_repository(repo_id):
    entries=json.loads((ROOT/'manifest/upstreams.json').read_text())['repositories']
    for r in entries:
        if r['id']==repo_id:return r
    raise ValueError('Unknown repository identifier')


def safe_extract_zip(z:zipfile.ZipFile, destination:Path, include_code:bool):
    items=z.infolist()
    if len(items)>MAX_FILES:raise ValueError('Archive has too many files')
    if sum(item.file_size for item in items)>MAX_TOTAL:raise ValueError('Archive exceeds expanded size limit')
    copied=[]
    for item in items:
        if item.is_dir():continue
        if stat.S_ISLNK(item.external_attr >> 16):raise ValueError('Archive contains a symlink')
        parts=PurePosixPath(item.filename).parts
        if len(parts)<2 or any(p in ('..','.') for p in parts):raise ValueError('Unsafe zip path')
        relative=PurePosixPath(*parts[1:])
        if relative.is_absolute():raise ValueError('Absolute path rejected')
        if not include_code and relative.name not in DOC_FILENAMES:continue
        if item.file_size>8*1024*1024:raise ValueError('Oversized file')
        target=destination.joinpath(*relative.parts)
        target.parent.mkdir(parents=True,exist_ok=True)
        with z.open(item) as src, target.open('wb') as dst:
            shutil.copyfileobj(src,dst,64*1024)
        copied.append(str(relative))
    return copied


def stage(repo_id:str, sha:str, include_code=False, allow_copyleft=False, allow_unmaintained=False):
    source=approved_repository(repo_id)
    if not re.fullmatch(r'[0-9a-f]{40}',sha):raise ValueError('Pin a complete 40-character Git commit SHA')
    if include_code and ('AGPL' in source['license'] or 'GPL' in source['license']) and not allow_copyleft:
        raise ValueError('Copyleft source requires an explicit license review')
    if include_code and repo_id=='vaul' and not allow_unmaintained:
        raise ValueError('Vaul is unmaintained and cannot be bulk-imported by default')
    repo=source['repo'].removeprefix('https://github.com/')
    url=f'https://api.github.com/repos/{repo}/zipball/{sha}'
    req=urllib.request.Request(url,headers={'User-Agent':'genie-stage-upstream/0.1'})
    with urllib.request.urlopen(req,timeout=30) as response:
        blob=response.read(MAX_ARCHIVE+1)
    if len(blob)>MAX_ARCHIVE:raise ValueError('Upstream archive too large')
    import io
    dest=ROOT/'.review'/repo_id/sha
    if dest.exists():raise FileExistsError('Review snapshot already exists; will not overwrite')
    with tempfile.TemporaryDirectory() as tmp:
        temporary=Path(tmp)/'snapshot'
        temporary.mkdir()
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            copied=safe_extract_zip(z,temporary,include_code)
        if not copied:raise ValueError('No review files selected')
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copytree(temporary,dest)
    manifest={'upstream':source['repo'],'sha':sha,'files':copied,
              'notice':'UNTRUSTED SOURCE: do not run; inspect licenses and diff before manual adoption'}
    (dest/'REVIEW-METADATA.json').write_text(json.dumps(manifest,indent=2)+'\n')
    return dest

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('id');p.add_argument('sha')
    p.add_argument('--include-code',action='store_true',help='Opt in to staging untrusted source files')
    p.add_argument('--allow-copyleft',action='store_true')
    p.add_argument('--allow-unmaintained',action='store_true')
    a=p.parse_args()
    print(stage(a.id,a.sha,a.include_code,a.allow_copyleft,a.allow_unmaintained))

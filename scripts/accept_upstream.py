#!/usr/bin/env python3
"""Explicitly record a *reviewed* upstream baseline in a Git-tracked manifest."""
import argparse
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]


def accept(repo_id,sha,reviewed=False):
    if not reviewed:raise ValueError('Explicit --reviewed confirmation required')
    if not re.fullmatch(r'[0-9a-f]{40}',sha):raise ValueError('Use full 40-character commit SHA')
    path=ROOT/'manifest/upstreams.json'
    data=json.loads(path.read_text())
    found=False
    for item in data['repositories']:
        if item['id']==repo_id:
            item['accepted_sha']=sha
            found=True
            break
    if not found:raise ValueError('Unknown repo')
    path.write_text(json.dumps(data,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('id');p.add_argument('sha');p.add_argument('--reviewed',action='store_true')
    args=p.parse_args();accept(args.id,args.sha,args.reviewed)
    print('Updated tracked baseline. Commit and push after review.')

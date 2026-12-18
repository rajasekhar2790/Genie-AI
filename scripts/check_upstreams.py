#!/usr/bin/env python3
"""Standalone read-only GitHub commit checker; safe for scheduled GitHub Actions.

No source code is installed, merged, or executed by this script.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'backend'))
from genie.upstreams import fetch_head


def run(fetch=fetch_head):
    sources=json.loads((ROOT/'manifest/upstreams.json').read_text())['repositories']
    results=[]
    for source in sources:
        try:
            head=fetch(source['repo'])
            baseline=source.get('accepted_sha')
            state='baseline_needed' if not baseline else 'current' if baseline==head else 'update_available'
            results.append({'id':source['id'],'url':source['repo'],'license':source['license'],
                'decision':source['decision'],'state':state,'seen_sha':head,'accepted_sha':baseline})
        except Exception as exc:
            results.append({'id':source['id'],'state':'check_failed','error':type(exc).__name__})
    return results


def markdown(results):
    lines=['# GENIE upstream update report','','| Source | Status | Remote commit | Accepted commit |','|---|---|---|---|']
    for r in results:
        lines.append(f"| {r['id']} | {r['state']} | {r.get('seen_sha','—')[:12]} | {(r.get('accepted_sha') or '—')[:12]} |")
    lines+=['','All findings are **review-only**. No automatic installs, merges, or third-party execution.']
    return '\n'.join(lines)+'\n'

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--format',choices=['markdown','json'],default='markdown')
    p.add_argument('--output',default='')
    args=p.parse_args()
    result=run()
    text=markdown(result) if args.format=='markdown' else json.dumps(result,indent=2)+'\n'
    if args.output: Path(args.output).write_text(text)
    else: print(text,end='')

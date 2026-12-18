"""Opt-in resource leases for cooperative Genie agents. No filesystem mutation."""
import re
import time
import secrets
from fastapi import HTTPException
from .db import connect, audit

RESOURCE_RE=re.compile(r'^[a-zA-Z0-9._:/-]{1,160}$')

def valid_resource(resource: str) -> bool:
    # Resource is a logical lock name, but still reject traversal-like identifiers.
    return bool(RESOURCE_RE.fullmatch(resource)) and not resource.startswith(('/', './')) and '..' not in resource.split('/')


def acquire(domain: str, resource: str, holder: str, ttl_seconds: int = 300):
    if domain not in ('personal','devops') or not valid_resource(resource):
        raise HTTPException(422,'Invalid domain or resource')
    if not (1 <= len(holder) <= 80 and holder.isprintable()) or not 30 <= ttl_seconds <= 1800:
        raise HTTPException(422,'Invalid holder or lease duration')
    now=time.time(); lease_key=secrets.token_urlsafe(32)
    with connect() as db:
        db.execute('DELETE FROM resource_leases WHERE expires_at<=?',(now,))
        try:
            db.execute('''INSERT INTO resource_leases (domain,resource,holder,lease_key,expires_at) VALUES(?,?,?,?,?)''',
                     (domain,resource,holder,lease_key,now+ttl_seconds))
        except Exception as exc:
            from sqlite3 import IntegrityError
            if not isinstance(exc, IntegrityError): raise
            raise HTTPException(409,'Resource already leased to another active agent') from exc
    audit('resource_lease_acquired',domain,'resource='+resource)
    return {'resource':resource,'domain':domain,'holder':holder,'lease_key':lease_key,'expires_at':now+ttl_seconds,
            'note':'Cooperative lease only. All writers must use this gate for protection.'}


def release(domain: str, resource: str, lease_key: str):
    if domain not in ('personal','devops') or not valid_resource(resource) or len(lease_key)>100:
        raise HTTPException(422,'Invalid release arguments')
    with connect() as db:
        result=db.execute('DELETE FROM resource_leases WHERE domain=? AND resource=? AND lease_key=?',
            (domain,resource,lease_key))
        if result.rowcount!=1: raise HTTPException(404,'Lease not found for supplied key')
    audit('resource_lease_released',domain,'resource='+resource)
    return {'released':True,'resource':resource}


def list_active(domain: str):
    if domain not in ('personal','devops'):
        raise HTTPException(422,'Invalid domain')
    with connect() as db:
        return [dict(r) for r in db.execute('''SELECT domain,resource,holder,expires_at FROM resource_leases
           WHERE domain=? AND expires_at>? ORDER BY resource''',(domain,time.time()))]

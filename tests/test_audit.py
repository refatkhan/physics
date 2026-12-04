"""Audit regressions: real HTTP requests and finite numeric boundaries."""
import http.client
import json
import threading
from functools import partial
from pathlib import Path
from http.server import ThreadingHTTPServer

import pytest
from thermocalc import handle
from serve import Dev
from api.calc import catalogue_bytes

ROOT = Path(__file__).resolve().parents[1]

@pytest.fixture(scope='module')
def http_server():
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Dev,directory=str(ROOT/'public')))
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    yield server.server_port
    server.shutdown(); server.server_close(); thread.join()

def request(port, method, path, body=None, headers=None):
    c=http.client.HTTPConnection('127.0.0.1',port,timeout=10)
    try:
        c.request(method,path,body,headers or {})
        r=c.getresponse(); return r.status,dict(r.getheaders()),r.read()
    finally:
        c.close()

@pytest.mark.parametrize('payload',[
    {'action':'convert','value':'1e308','from':'MPa','to':'Pa'},
    {'action':'solve','equation':'x=1e308','values':{'x':{'unit':'eV'}}},
    {'action':'solve','equation':'x=y','values':{'x':{'unit':'Pa'},'y':{'value':'1e308','unit':'MPa'}}},
])
def test_overflow_rejected(payload):
    result=handle(payload)
    assert not result['ok'] and 'range' in result['error']
    json.dumps(result,allow_nan=False)

def test_catalogue_cached_and_http_contract(http_server):
    assert catalogue_bytes() is catalogue_bytes()
    status,headers,data=request(http_server,'GET','/api/calc')
    assert status==200 and headers['X-Content-Type-Options']=='nosniff'
    cat=json.loads(data); assert cat['ok'] and len(cat['formulas'])==115 and len(cat['constants'])==36
    assert json.loads(catalogue_bytes())==cat

@pytest.mark.parametrize('method,path,body,headers,expected',[
    ('GET','/api/invalid',None,{},404),
    ('POST','/api/invalid','{}',{},404),
    ('POST','/api/calc','{bad',{},400),
    ('POST','/api/calc','',{},400),
    ('POST','/api/calc','',{'Content-Length':'-2'},400),
    ('POST','/api/calc','',{'Content-Length':'abc'},400),
    ('POST','/api/calc','',{'Content-Length':'20001'},413),
])
def test_bad_http_requests(http_server,method,path,body,headers,expected):
    status,_,data=request(http_server,method,path,body,headers)
    assert status==expected and json.loads(data)['ok'] is False

def test_http_solve_and_conversion(http_server):
    cases=[({'action':'solve','equation':'P*V=n*R*T','values':{'P':{'unit':'kPa'},'V':{'value':10,'unit':'L'},'n':{'value':1,'unit':'mol'},'R':{'value':8.314462618,'unit':'J/(mol·K)'},'T':{'value':300,'unit':'K'}}},249.43387854),({'action':'convert','value':100,'from':'°C','to':'°F'},212)]
    for payload,expected in cases:
        status,_,data=request(http_server,'POST','/api/calc',json.dumps(payload),{'Content-Type':'application/json'})
        r=json.loads(data); assert status==200 and r['ok'] and r['value']==pytest.approx(expected)

@pytest.mark.parametrize('asset',['/','/studio.css','/subjects.js','/studio.js','/learning.css','/learning-data.js','/learning-models.js','/learning.js'])
def test_static_assets(http_server,asset):
    status,_,data=request(http_server,'GET',asset)
    assert status==200 and len(data)>100

import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'backend'))
from fastapi.testclient import TestClient
from app.main import app

def test_endpoints():
    with TestClient(app) as c:
        assert c.get('/health').json()['ok']
        assert c.post('/path/optimize',json={'text':'LBL'}).json()['optimized']=='F'
        assert c.post('/path/optimize',json={'text':'XX'}).status_code==400
        assert 'WORKSHOP_REPLAY' in c.get('/source/v4').text
        assert c.get('/source/v2').status_code==404
        r=c.post('/maze/import',files={'file':('new.csv',b'1,1,1,1\n1,S,F,1\n1,1,1,1','text/csv')});assert r.status_code==200
        m=r.json();assert c.post('/maze/analysis',json=m).json()['components']==1

def test_no_field_connection_routes():
    with TestClient(app) as client:
        for endpoint in ('/discovery', '/maze/robot'):
            assert client.get(endpoint).status_code == 404
        for endpoint in ('/command', '/emergency', '/path/upload', '/maze/upload', '/workshop/upload'):
            assert client.post(endpoint, json={}).status_code == 404
    assert {'/bridge', '/ws'}.isdisjoint(getattr(route, 'path', None) for route in app.routes)

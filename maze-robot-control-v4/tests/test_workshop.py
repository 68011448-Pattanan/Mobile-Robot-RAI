import asyncio
import json
from pathlib import Path
import sys
import tempfile

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from app import workshop as w

LEARNED_PATH = 'LLRRLLBLFLLBRFBLLLRRLLBLLBRFRLLFLFBLLFL'
REPLAY_PATH = 'LLRRLFRRLRLFL'


def blank():
    return w.FIRMWARE.read_text(encoding='utf-8')


def completed():
    source = blank()
    first = source.index(w.BEGIN) + len(w.BEGIN)
    last = source.index(w.END)
    answer = (w.ASSETS / 'instructor/solution.cpp').read_text(encoding='utf-8')
    return source[:first] + '\n' + answer + source[last:]


def test_scaffold_and_subset():
    w.exercise(blank())
    w.exercise(completed())
    with pytest.raises(ValueError, match='scaffold'):
        w.exercise(completed().replace('baseSpeed = 30', 'baseSpeed = 99'))
    with pytest.raises(ValueError, match='workshop subset'):
        w.exercise(completed().replace("return 'L';", 'system(0);', 1))
    with pytest.raises(ValueError):
        w.exercise(completed().replace("return 'L';", '#include <fstream>', 1))


def test_native_compilation_and_simulation():
    starter = w.compile_sketch(blank())
    assert not starter['checks']['lsrb']
    assert not any(starter['checks']['motors'].values())
    assert not any(starter['checks']['pins'].values())
    assert not starter['checks']['reduction']
    correct = w.compile_sketch(completed())
    assert correct['checks']['lsrb'] and all(correct['checks']['motors'].values())
    assert all(correct['checks']['pins'].values()) and correct['checks']['reduction']
    assert correct['reductions'] == w.REDUCTIONS
    maze = json.loads((w.ASSETS / 'field.json').read_text(encoding='utf-8'))
    run = w.simulate(correct, maze)
    assert run['passed']
    assert run['raw'] == LEARNED_PATH and run['path'] == REPLAY_PATH
    assert {f['stage'] for f in run['frames']} == {'Learning', 'Replay'}
    assert any(f['state']['leftMotor'] < 0 for f in run['frames'])
    assert all(len(f['state']['sensors']) == len(f['state']['normalized']) == 5 for f in run['frames'])
    wrong_order = completed().replace("if (left) {\n    return 'L';\n  } else if (straight) {\n    return 'F';", "if (straight) {\n    return 'F';\n  } else if (left) {\n    return 'L';")
    wrong = w.compile_sketch(wrong_order)
    assert not wrong['checks']['lsrb']
    assert w.simulate(wrong, maze)['raw'] != run['raw']
    wrong_motor = completed().replace("movement == 'L') {\n    return {-speed, speed}", "movement == 'L') {\n    return {speed, -speed}")
    incorrect = w.compile_sketch(wrong_motor)
    assert not incorrect['checks']['motors']['L']
    assert not w.simulate(incorrect, maze)['passed']
    assert not w.simulate(starter, maze)['passed']
    with pytest.raises(ValueError):
        w.compile_sketch(completed().replace('return {-speed, speed};', 'return {speed*2, speed};'))
    with pytest.raises(ValueError, match='workshop_robot.ino'):
        w.compile_sketch(completed().replace("return 'L';", "return 'L'"))


@pytest.mark.parametrize('name,pin', list(w.PIN_ASSIGNMENTS.items()))
def test_each_pin_is_checked(name, pin):
    source = completed().replace(f'const int {name} = {pin};', f'const int {name} = -1;')
    profile = w.compile_sketch(source)
    assert not profile['checks']['pins'][name]
    maze = json.loads((w.ASSETS / 'field.json').read_text(encoding='utf-8'))
    run = w.simulate(profile, maze)
    assert not run['passed'] and run['frames'][0]['state']['mode'] == 'ERROR'


def test_student_reduction_controls_replay():
    maze = json.loads((w.ASSETS / 'field.json').read_text(encoding='utf-8'))
    # This course exercises the zero-angle rule.
    source = completed().replace("if (net == 0) {\n    return 'F';", "if (net == 0) {\n    return 'R';")
    wrong = w.compile_sketch(source)
    assert not wrong['checks']['reduction']
    run = w.simulate(wrong, maze)
    assert run['raw'] == LEARNED_PATH
    assert run['path'] and run['path'] != REPLAY_PATH and not run['passed']
    unfinished = completed().replace("if (net == 0) {\n    return 'F';", "if (net == 0) {\n    return '?';")
    assert not w.simulate(w.compile_sketch(unfinished), maze)['passed']


@pytest.mark.parametrize('newline,bom', [('\r\n', ''), ('\r\n', '\ufeff'), ('\r', ''), ('\n', '\ufeff')])
def test_uploaded_sketch_encoding(newline, bom):
    source = completed()
    uploaded = bom + source.replace('\n', newline)
    assert w.exercise(uploaded) == w.exercise(source)
    assert w.compile_sketch(uploaded) == w.compile_sketch(source)
    with pytest.raises(ValueError, match='scaffold'):
        w.exercise(uploaded.replace('baseSpeed = 30', 'baseSpeed = 99'))


def test_certificate_export_and_winner(monkeypatch):
    with tempfile.TemporaryDirectory() as directory:
        monkeypatch.setenv('DATA_DIR', directory)
        app = FastAPI()
        app.include_router(w.create_router())
        with TestClient(app) as client:
            assert client.post('/workshop/export', json={'certificate': 'invented'}).status_code == 409
            denied = client.post('/workshop/simulate', json={'source': completed(), 'fieldConfirmed': False}).json()
            assert not denied['passed'] and denied['certificate'] is None
            # An unused wrong rule still prevents certification, even if the
            # example field's learning and replay happen to succeed.
            wrong_rule = completed().replace("if (net == 90) {\n    return 'R';", "if (net == 90) {\n    return 'F';")
            denied = client.post('/workshop/simulate', json={'source': wrong_rule, 'fieldConfirmed': True}).json()
            assert not denied['passed'] and denied['certificate'] is None
            assert 'path reduction' in denied['reason']
            uploaded = '\ufeff' + completed().replace('\n', '\r\n')
            compiled = client.post('/workshop/compile', json={'source': uploaded})
            assert compiled.status_code == 200
            assert compiled.json()['checks']['lsrb']
            approved = client.post('/workshop/simulate', json={'source': uploaded, 'fieldConfirmed': True}).json()
            assert approved['passed']
            token = approved['certificate']
            exported = client.post('/workshop/export', json={'certificate': token}).text
            assert f'const char WORKSHOP_REPLAY[] = "{REPLAY_PATH}";' in exported
            assert '\r' not in exported and not exported.startswith('\ufeff')
            assert w.compile_sketch(exported)['checks']['lsrb']
            body = {'certificate': token, 'group': 'Group 1', 'physicalFinishConfirmed': False}
            assert client.post('/workshop/results', json=body).status_code == 400
            body['physicalFinishConfirmed'] = True
            assert client.post('/workshop/results', json=body).json()['winner'] == 'Group 1'
            assert client.post('/workshop/results', json=body).status_code == 409
            body['group'] = 'Group 2'
            rows = client.post('/workshop/results', json=body).json()
            assert rows['winner'] == 'Group 1' and rows['results'][1]['place'] == 2
            assert client.get('/workshop/results').json() == rows
            maze = client.get('/workshop/setup').json()['maze']
            assert maze['id'] == 'day2-field-v4'
            assert maze['heading'] == -90
            assert len(maze['graph']['nodes']) == len(maze['graph']['edges']) == 47
            svg = client.get('/workshop/field.svg').text
            assert 'width="1050mm" height="1433.6mm"' in svg
            assert '<rect x="1360" y="1905" width="114" height="28" fill="black"/>' in svg
            assert '<rect x="574" y="71" width="40" height="162" fill="black"/>' in svg
            cert = w.certificates[token]
            cert['mazeHash'] = 'old field'
            assert client.post('/workshop/export', json={'certificate': token}).status_code == 409
            cert['mazeHash'] = w.digest(json.loads((w.ASSETS/'field.json').read_text(encoding='utf-8')))
            cert['time'] -= 7*3600
            assert client.post('/workshop/export', json={'certificate': token}).status_code == 409

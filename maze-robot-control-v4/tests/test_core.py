import sys, pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'backend'))
import pytest
from app.core import *
@pytest.mark.parametrize('raw,expected',[('LBL','F'),('LBF','R'),('LBR','B'),('FBL','R'),('FBF','B'),('FBR','L'),('RBL','B'),('RBF','L'),('RBR','F')])
def test_rules(raw,expected): assert optimize(raw)[0]==expected
@pytest.mark.parametrize('path',['LXRF','1234','LEFT-RIGHT','L'*101,'','L\x00F'])
def test_invalid(path):
    with pytest.raises(ValueError):validate_path(path)
def test_metadata(): assert validate_path('# Saved route\nL F R B\n')=='LFRB'
def test_cascade(): assert optimize('LBLBL')[0]=='R'

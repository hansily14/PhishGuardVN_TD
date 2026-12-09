"""Test User/Admin/CSRF/session/validation bằng FastAPI TestClient + AI giả lập.

AI giả lập chỉ để kiểm thử nghiệp vụ; KHÔNG coi là kiểm thử độ chính xác mô hình.
Cần cài đủ requirements.txt (đặc biệt tldextract, fastapi, httpx, pytest).
"""
import sqlite3
import time
import pytest

pytest.importorskip('tldextract')
pytest.importorskip('fastapi')
pytest.importorskip('httpx')
from fastapi.testclient import TestClient
from phishguard.api import create_app
from phishguard.database import connection
from phishguard.security import password_hash

PASSWORD='Demo_Review_2026!'

class FakeAI:
    manifest={'text_model':'TFIDF_LR_source_binary','url_selected':'XGBoost_depth6',
              'fusion':{'alpha':1.0,'threshold':0.52},'text_threshold':0.52,
              'url_threshold':0.39}
    def analyze(self,text,urls):
        if not text.strip() and not urls:raise ValueError('Nhập nội dung hoặc URL để kiểm tra.')
        if len(urls)>20:raise ValueError('Tối đa 20 URL.')
        return {'risk_score':0.2,'risk_percent':20.0,'alert':False,'risk_level':'CHƯA PHÁT HIỆN NGUY CƠ CAO',
                'urls':[],'signals':[],'mode':'text_only_proxy'}

@pytest.fixture
def users(tmp_path):
    db_path=tmp_path/'user_test.db'
    app=create_app(db_path=db_path,engine=FakeAI())
    with connection(db_path) as db:
        db.execute('INSERT INTO users(username,password_hash,role) VALUES(?,?,?)',
                   ('adminqa',password_hash(PASSWORD),'admin'))
    user=TestClient(app)
    admin=TestClient(app)
    def login(client,name):
        r=client.post('/api/auth/login',json={'username':name,'password':PASSWORD})
        assert r.status_code==200,r.text
        return r.json()['csrf']
    created=user.post('/api/auth/register',json={'username':'normalqa','password':PASSWORD})
    assert created.status_code==201,created.text
    return user,admin,login(user,'normalqa'),login(admin,'adminqa'),db_path

def test_role_and_csrf(users):
    user,admin,csrf_a,csrf_b,_=users
    assert user.get('/api/admin/users').status_code==403
    assert user.get('/api/admin/reports').status_code==403
    assert admin.get('/api/admin/users').status_code==200
    assert user.post('/api/checks',json={'text':'Tin nhắn bình thường','urls':[]}).status_code==403
    assert user.post('/api/checks',json={'text':'Tin nhắn bình thường','urls':[]},headers={'X-CSRF-Token':csrf_a}).status_code==200

def test_invalid_body_and_ownership(users):
    user,admin,csrf_a,csrf_b,db_path=users
    h={'X-CSRF-Token':csrf_a}
    assert user.post('/api/checks',json={'text':'','urls':[]},headers=h).status_code==422
    assert user.post('/api/checks',json={'text':'abc','urls':['https://example.com']*21},headers=h).status_code==422
    assert user.post('/api/checks',json={'unexpected':'field'},headers=h).status_code==422
    r=user.post('/api/checks',json={'text':'Họp chiều mai','urls':[]},headers=h)
    assert r.status_code==200
    cid=r.json()['id']
    assert user.get(f'/api/checks/{cid}').status_code==200
    assert admin.get(f'/api/checks/{cid}').status_code==404

def test_report_duplicate_and_moderation(users):
    user,admin,csrf_a,csrf_b,_=users
    h={'X-CSRF-Token':csrf_a}
    body={'target_type':'url','target':'https://test.example/login',
          'description':'Báo cáo giả lập phục vụ thử nghiệm chức năng'}
    r=user.post('/api/reports',json=body,headers=h)
    assert r.status_code==201,r.text
    rid=r.json()['id']
    assert user.post('/api/reports',json=body,headers=h).status_code==409
    assert user.post(f'/api/admin/reports/{rid}/moderate',json={'status':'approved','note':'Đã xác minh','version':1},headers=h).status_code==403
    r=admin.post(f'/api/admin/reports/{rid}/moderate',json={'status':'approved','note':'Kiểm tra nội bộ','version':1},headers={'X-CSRF-Token':csrf_b})
    assert r.status_code==200,r.text
    lookup=user.get('/api/lookup',params={'target_type':'url','q':'https://test.example/login'})
    assert lookup.status_code==200 and lookup.json()['approved_reports']==1

def test_logout_revokes_session(users):
    user,admin,csrf_a,csrf_b,_=users
    assert user.post('/api/auth/logout',headers={'X-CSRF-Token':csrf_a}).status_code==200
    assert user.get('/api/auth/me').status_code==401
    assert user.get('/api/checks').status_code==401

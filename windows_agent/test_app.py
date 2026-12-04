
from fastapi.testclient import TestClient
import app as jarvis

def client_with_test_token(monkeypatch):
    monkeypatch.setattr(jarvis,"TOKEN","unit-test-token-that-is-long-enough")
    return TestClient(jarvis.app)

def test_health():
    c=TestClient(jarvis.app)
    assert c.get("/health").status_code==200

def test_requires_auth(monkeypatch):
    c=client_with_test_token(monkeypatch)
    r=c.post("/command",json={"command":"chrome kholo"})
    assert r.status_code==401

def test_unknown_command_is_rejected(monkeypatch):
    c=client_with_test_token(monkeypatch)
    r=c.post("/command",headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"},json={"command":"delete all files"})
    assert r.status_code==200 and r.json()["ok"] is False

def test_lock_requires_approval(monkeypatch):
    c=client_with_test_token(monkeypatch)
    r=c.post("/command",headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"},json={"command":"computer lock karo"})
    assert r.status_code==403


def test_assistant_requires_auth(monkeypatch):
    c=client_with_test_token(monkeypatch)
    r=c.post("/assistant",json={"command":"please open chrome"})
    assert r.status_code==401

def test_assistant_maps_known_command(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    # Prevent actual app launch in test environment.
    monkeypatch.setattr(jarvis, "launch", lambda args: None)
    r=c.post("/assistant",headers=headers,json={"command":"please open chrome"})
    assert r.status_code==200 and r.json()["ok"] is True

def test_assistant_llm_action_is_allowlisted(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    monkeypatch.setattr(jarvis, "_llm_intent", lambda prompt: ("rm_everything", "test"))
    r=c.post("/assistant",headers=headers,json={"command":"do something unusual"})
    assert r.status_code==200 and r.json()["ok"] is False


def test_assistant_llm_valid_action_maps_to_allowlist(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    monkeypatch.setattr(jarvis, "_llm_intent", lambda prompt: ("open_notepad", "ollama"))
    monkeypatch.setattr(jarvis, "launch", lambda args: None)
    r=c.post("/assistant",headers=headers,json={"command":"please open my text editor"})
    assert r.status_code==200 and r.json()["ok"] is True

def test_assistant_lock_requires_approval(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    r=c.post("/assistant",headers=headers,json={"command":"lock my computer"})
    assert r.status_code==403


def test_screenshot_requires_approval(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    r=c.post("/command",headers=headers,json={"command":"screenshot lo"})
    assert r.status_code==403


def test_assistant_maps_excel(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    monkeypatch.setattr(jarvis, "launch", lambda args: None)
    monkeypatch.setattr(jarvis.os, "name", "nt")
    r=c.post("/assistant",headers=headers,json={"command":"please open Excel"})
    assert r.status_code==200 and r.json()["ok"] is True


def test_assistant_maps_whatsapp(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    monkeypatch.setattr(jarvis, "launch", lambda args: None)
    monkeypatch.setattr(jarvis.os, "name", "nt")
    r=c.post("/assistant",headers=headers,json={"command":"please open WhatsApp"})
    assert r.status_code==200 and r.json()["ok"] is True


def test_approved_screenshot_is_saved(monkeypatch, tmp_path):
    import sys, types
    class FakeShot:
        def save(self, path):
            from pathlib import Path
            Path(path).write_bytes(b"fake-png")
    fake=types.SimpleNamespace(screenshot=lambda: FakeShot())
    monkeypatch.setitem(sys.modules, "pyautogui", fake)
    monkeypatch.setattr(jarvis, "BASE", tmp_path)
    monkeypatch.setitem(jarvis.CFG, "allow_screenshot", True)
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    r=c.post("/command",headers=headers,json={"command":"screenshot lo","approved":True})
    assert r.status_code==200 and r.json()["ok"] is True
    assert list((tmp_path/"captures").glob("screen_*.png"))


def test_assistant_passes_google_search_to_command(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    opened=[]
    monkeypatch.setattr(jarvis.webbrowser, "open", lambda url: opened.append(url))
    r=c.post("/assistant",headers=headers,json={"command":"google par jute bags search karo"})
    assert r.status_code==200 and r.json()["ok"] is True
    assert "jute%20bags" in opened[0]


def test_assistant_routes_text_typing_and_requires_approval(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    r=c.post("/assistant",headers=headers,json={"command":"text type karo: hello"})
    assert r.status_code==403


def test_volume_rejects_out_of_range(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    monkeypatch.setattr(jarvis.os, "name", "nt")
    r=c.post("/command",headers=headers,json={"command":"volume 150"})
    assert r.status_code==400


def test_start_menu_app_command_uses_exact_shortcut(monkeypatch, tmp_path):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    programs=tmp_path/"Microsoft"/"Windows"/"Start Menu"/"Programs"
    programs.mkdir(parents=True)
    shortcut=programs/"Demo Tool.lnk"
    shortcut.write_text("shortcut placeholder")
    monkeypatch.setattr(jarvis, "_start_menu_shortcuts", lambda: {"demo tool": shortcut})
    monkeypatch.setattr(jarvis.os,"name","nt")
    opened=[]
    monkeypatch.setattr(jarvis.os,"startfile",lambda path: opened.append(path),raising=False)
    r=c.post("/command",headers=headers,json={"command":"app kholo: demo tool"})
    assert r.status_code==200 and r.json()["ok"] is True
    assert opened==[str(shortcut)]


def test_start_menu_app_unknown_is_rejected(monkeypatch, tmp_path):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    monkeypatch.setattr(jarvis, "_start_menu_shortcuts", lambda: {})
    monkeypatch.setattr(jarvis.os,"name","nt")
    r=c.post("/command",headers=headers,json={"command":"app kholo: unknown app"})
    assert r.status_code==404


def test_apps_endpoint_requires_auth(monkeypatch):
    c=client_with_test_token(monkeypatch)
    assert c.get("/apps").status_code==401


def test_first_run_generates_private_pairing_token(monkeypatch, tmp_path):
    import json
    template={"host":"127.0.0.1","port":8765,"token":"REPLACE-ME","allow_screenshot":False}
    (tmp_path/"config.example.json").write_text(json.dumps(template))
    monkeypatch.setattr(jarvis,"BASE",tmp_path)
    monkeypatch.setattr(jarvis,"TOKEN","REPLACE-ME")
    monkeypatch.delenv("JARVIS_TOKEN",raising=False)
    cfg=jarvis.ensure_first_run_config()
    token=(tmp_path/"pairing_token.txt").read_text().strip()
    assert len(token)>=40 and cfg["token"]==token
    assert json.loads((tmp_path/"config.json").read_text())["token"]==token


def test_assistant_executes_safe_multi_step_sequence(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    opened=[]
    monkeypatch.setattr(jarvis, "launch", lambda args: opened.append(args))
    monkeypatch.setattr(jarvis.os, "name", "nt")
    response=c.post("/assistant",headers=headers,json={"command":"chrome kholo aur whatsapp web kholo"})
    assert response.status_code==200
    body=response.json()
    assert body["ok"] is True
    assert len(body["steps"])==2
    assert opened[0]==["cmd","/c","start","","chrome"]
    assert opened[1]==["cmd","/c","start","","chrome","https://web.whatsapp.com"]


def test_assistant_rejects_unknown_step_in_sequence(monkeypatch):
    c=client_with_test_token(monkeypatch)
    headers={"Authorization":"Bearer unit-test-token-that-is-long-enough"}
    opened=[]
    monkeypatch.setattr(jarvis, "launch", lambda args: opened.append(args))
    response=c.post("/assistant",headers=headers,json={"command":"chrome kholo aur saare files delete karo"})
    assert response.status_code==200
    assert response.json()["ok"] is False
    assert opened==[]

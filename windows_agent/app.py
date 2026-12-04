
import json, os, re, subprocess, logging, time, urllib.parse, webbrowser, platform, sys, secrets
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import uvicorn

BASE = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
RESOURCE_BASE = Path(getattr(sys, "_MEIPASS", BASE))
WEB_DIR = RESOURCE_BASE / "web"
cfg_file = BASE / "config.json"
if not cfg_file.exists():
    cfg_file = BASE / "config.example.json"
CFG = json.loads(cfg_file.read_text(encoding="utf-8"))
TOKEN = os.environ.get("JARVIS_TOKEN", CFG["token"])
logging.basicConfig(filename=str(BASE/"jarvis_audit.log"), level=logging.INFO,
                    format="%(asctime)s %(message)s")
app = FastAPI(title="JARVIS AI Advanced Agent", version="1.3.0")

class Request(BaseModel):
    command: str
    approved: bool = False

ALIASES = {
    "chrome kholo":"open_chrome", "chrome open karo":"open_chrome", "open chrome":"open_chrome",
    "notepad kholo":"open_notepad", "open notepad":"open_notepad",
    "calculator kholo":"open_calculator", "open calculator":"open_calculator",
    "file explorer kholo":"open_explorer", "explorer kholo":"open_explorer",
    "task manager kholo":"open_taskmgr", "task manager open karo":"open_taskmgr",
    "computer lock karo":"lock_pc", "pc lock karo":"lock_pc",
    "screenshot lo":"screenshot", "screen capture karo":"screenshot",
    "edge kholo":"open_edge", "microsoft edge kholo":"open_edge", "open edge":"open_edge",
    "excel kholo":"open_excel", "open excel":"open_excel",
    "word kholo":"open_word", "open word":"open_word",
    "whatsapp kholo":"open_whatsapp", "open whatsapp":"open_whatsapp",
    "downloads kholo":"open_downloads", "open downloads":"open_downloads",
    "settings kholo":"open_settings", "open settings":"open_settings",
}
def auth(value: Optional[str]):
    if len(TOKEN) < 24 or TOKEN.startswith("REPLACE-"):
        raise HTTPException(503, "Set a private token in config.json before use")
    if value != f"Bearer {TOKEN}":
        raise HTTPException(401, "Pairing token invalid")

def launch(args):
    subprocess.Popen(args, shell=False)

@app.get("/")
def dashboard():
    return FileResponse(WEB_DIR/"index.html")

@app.get("/health")
def health():
    return {"ok":True,"name":"JARVIS AI Advanced Agent","version":"1.3.0","platform":platform.platform()}

def _start_menu_shortcuts():
    """Return Start Menu shortcuts; launching is limited to these user-installed links."""
    roots = []
    for env_name in ("APPDATA", "PROGRAMDATA"):
        value = os.environ.get(env_name)
        if value:
            roots.append(Path(value) / "Microsoft" / "Windows" / "Start Menu" / "Programs")
    found = {}
    for root in roots:
        if root.exists():
            for shortcut in root.rglob("*.lnk"):
                found.setdefault(shortcut.stem.casefold(), shortcut)
    return found

@app.get("/apps")
def list_apps(authorization: Optional[str]=Header(default=None)):
    auth(authorization)
    if os.name != "nt":
        raise HTTPException(501, "Installed Start Menu app listing is Windows-only")
    return {"ok":True,"apps":sorted(path.stem for path in _start_menu_shortcuts().values())}

@app.post("/command")
def command(req: Request, authorization: Optional[str]=Header(default=None)):
    auth(authorization)
    raw=req.command.strip()
    low=raw.lower()
    action=ALIASES.get(low)
    result={"ok":False,"message":"Command not supported yet","supported":list(ALIASES.keys())}
    try:
        if action=="open_chrome":
            if os.name=="nt": launch(["cmd","/c","start","","chrome"])
            else: webbrowser.open("https://www.google.com")
            result={"ok":True,"message":"Chrome/browser launch requested"}
        elif action=="open_notepad":
            if os.name=="nt": launch(["notepad.exe"])
            else: launch(["gedit"])
            result={"ok":True,"message":"Text editor opened"}
        elif action=="open_calculator":
            launch(["calc.exe"] if os.name=="nt" else ["gnome-calculator"])
            result={"ok":True,"message":"Calculator opened"}
        elif action=="open_explorer":
            launch(["explorer.exe"] if os.name=="nt" else ["xdg-open",str(Path.home())])
            result={"ok":True,"message":"File manager opened"}
        elif action=="open_taskmgr":
            launch(["taskmgr.exe"] if os.name=="nt" else ["gnome-system-monitor"])
            result={"ok":True,"message":"Task manager opened"}
        elif action=="open_edge":
            if os.name=="nt": launch(["cmd","/c","start","","msedge"])
            else: webbrowser.open("https://www.microsoft.com/edge")
            result={"ok":True,"message":"Microsoft Edge launch requested"}
        elif action=="open_excel":
            if os.name!="nt": raise HTTPException(501,"Excel launch is Windows-only")
            launch(["cmd","/c","start","","excel"])
            result={"ok":True,"message":"Excel launch requested"}
        elif action=="open_word":
            if os.name!="nt": raise HTTPException(501,"Word launch is Windows-only")
            launch(["cmd","/c","start","","winword"])
            result={"ok":True,"message":"Word launch requested"}
        elif action=="open_whatsapp":
            if os.name=="nt": launch(["cmd","/c","start","","whatsapp:"])
            else: webbrowser.open("https://web.whatsapp.com")
            result={"ok":True,"message":"WhatsApp launch requested"}
        elif action=="open_downloads":
            downloads=Path.home()/"Downloads"
            if os.name=="nt": launch(["explorer.exe",str(downloads)])
            else: launch(["xdg-open",str(downloads)])
            result={"ok":True,"message":"Downloads folder opened"}
        elif action=="open_settings":
            if os.name!="nt": raise HTTPException(501,"Windows Settings shortcut is Windows-only")
            launch(["cmd","/c","start","","ms-settings:"])
            result={"ok":True,"message":"Windows Settings opened"}
        elif action=="lock_pc":
            if not req.approved: raise HTTPException(403,"Confirmation required: send approved=true")
            if os.name=="nt": launch(["rundll32.exe","user32.dll,LockWorkStation"])
            else: raise HTTPException(501,"PC lock is currently Windows-only")
            result={"ok":True,"message":"PC lock requested"}
        elif low.startswith("app kholo:"):
            if os.name != "nt": raise HTTPException(501,"Start Menu app launching is Windows-only")
            requested=raw.split(":",1)[1].strip().casefold()
            if not requested: raise HTTPException(400,"App name missing")
            shortcut=_start_menu_shortcuts().get(requested)
            if shortcut is None: raise HTTPException(404,"App not found in Windows Start Menu shortcuts")
            os.startfile(str(shortcut))
            result={"ok":True,"message":f"{shortcut.stem} launch requested"}
        elif low.startswith("google par ") and low.endswith(" search karo"):
            query=raw[11:-12].strip()
            if not query: raise HTTPException(400,"Search query missing")
            webbrowser.open("https://www.google.com/search?q="+urllib.parse.quote(query))
            result={"ok":True,"message":"Browser search opened"}
        elif re.fullmatch(r"volume\s+\d{1,3}", low):
            if os.name != "nt": raise HTTPException(501,"System volume control is Windows-only")
            value=int(low.split()[1])
            if value > 100: raise HTTPException(400,"Volume must be between 0 and 100")
            try:
                from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                from ctypes import cast, POINTER
                from comtypes import CLSCTX_ALL
                speakers=AudioUtilities.GetSpeakers()
                try:
                    volume=speakers.EndpointVolume
                except AttributeError:
                    interface=speakers.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                    volume=cast(interface, POINTER(IAudioEndpointVolume))
                volume.SetMute(1 if value == 0 else 0, None)
                if value > 0: volume.SetMasterVolumeLevelScalar(value/100.0, None)
            except Exception as exc:
                raise HTTPException(500,"Windows audio endpoint unavailable; check pycaw/audio device") from exc
            result={"ok":True,"message":f"System volume set to {value}%"}
        elif low.startswith("text type karo:"):
            if not req.approved: raise HTTPException(403,"Confirmation required: review text, then approve")
            text=raw.split(":",1)[1]
            if len(text)>1000: raise HTTPException(400,"Text limited to 1000 characters")
            import pyautogui
            pyautogui.write(text,interval=0.015)
            result={"ok":True,"message":"Approved text typed"}
        elif action=="screenshot":
            if not req.approved: raise HTTPException(403,"Confirmation required before capturing the PC screen")
            if not CFG.get("allow_screenshot",False): raise HTTPException(403,"Screenshot disabled in config")
            import pyautogui
            out=BASE/"captures"; out.mkdir(exist_ok=True)
            path=out/("screen_"+time.strftime("%Y%m%d_%H%M%S")+".png")
            pyautogui.screenshot().save(path)
            result={"ok":True,"message":f"Screenshot saved on PC: {path.name}"}
        logging.info("command=%r approved=%s result=%s",raw,req.approved,result)
        return result
    except HTTPException: raise
    except Exception as e:
        logging.exception("command failed")
        raise HTTPException(500,f"Action failed: {type(e).__name__}")

def _llm_intent(prompt: str):
    """Ask Ollama first (offline), then optional OpenAI-compatible API.
    The model may only choose from the fixed action registry; it never supplies shell commands.
    """
    import urllib.request, urllib.error
    system = (
        'You are JARVIS intent parser. Return ONLY compact JSON with one key named action, for example {"action":"open_chrome"}. '
        'Allowed actions: open_chrome, open_notepad, open_calculator, open_explorer, '
        'open_taskmgr, open_edge, open_excel, open_word, open_whatsapp, open_downloads, open_settings, lock_pc, screenshot. If unclear, return {"action":"none"}. '
        'Never invent commands or arguments.'
    )
    # Offline local model (Ollama)
    ollama = CFG.get("ollama", {})
    if ollama.get("enabled", True):
        url = ollama.get("url", "http://127.0.0.1:11434/api/chat")
        model = ollama.get("model", "qwen2.5:3b")
        try:
            payload = json.dumps({"model": model, "stream": False, "format": "json",
                                  "messages": [{"role":"system","content":system},
                                               {"role":"user","content":prompt}]}).encode()
            req = urllib.request.Request(url, data=payload, headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req, timeout=12) as response:
                data=json.loads(response.read().decode())
            msg=data.get("message",{}).get("content", "")
            parsed=json.loads(msg)
            if parsed.get("action") in {"open_chrome","open_notepad","open_calculator","open_explorer","open_taskmgr","open_edge","open_excel","open_word","open_whatsapp","open_downloads","open_settings","lock_pc","screenshot"}:
                return parsed["action"], "ollama"
        except Exception:
            pass
    # Optional OpenAI-compatible provider; API key is read only from environment.
    online = CFG.get("online_ai", {})
    api_key = os.environ.get(online.get("api_key_env", "OPENAI_API_KEY"), "")
    if online.get("enabled", False) and api_key:
        try:
            url=online.get("url", "https://api.openai.com/v1/chat/completions")
            model=online.get("model", "gpt-4o-mini")
            payload=json.dumps({"model":model,"temperature":0,
                "messages":[{"role":"system","content":system},{"role":"user","content":prompt}]}).encode()
            req=urllib.request.Request(url,data=payload,headers={"Content-Type":"application/json","Authorization":f"Bearer {api_key}"})
            with urllib.request.urlopen(req,timeout=18) as response:
                data=json.loads(response.read().decode())
            msg=data["choices"][0]["message"]["content"]
            # tolerate fenced JSON but do not accept non-registry actions
            msg=msg.strip().removeprefix("```json").removesuffix("```").strip()
            parsed=json.loads(msg)
            if parsed.get("action") in {"open_chrome","open_notepad","open_calculator","open_explorer","open_taskmgr","open_edge","open_excel","open_word","open_whatsapp","open_downloads","open_settings","lock_pc","screenshot"}:
                return parsed["action"], "online"
        except Exception:
            pass
    return None, "fallback"

ACTION_TO_COMMAND = {
    "open_chrome":"chrome kholo", "open_notepad":"notepad kholo",
    "open_calculator":"calculator kholo", "open_explorer":"file explorer kholo",
    "open_taskmgr":"task manager kholo", "open_edge":"edge kholo",
    "open_excel":"excel kholo", "open_word":"word kholo", "open_whatsapp":"whatsapp kholo",
    "open_downloads":"downloads kholo", "open_settings":"settings kholo",
    "lock_pc":"computer lock karo", "screenshot":"screenshot lo"
}

@app.get("/ai/status")
def ai_status(authorization: Optional[str]=Header(default=None)):
    auth(authorization)
    online=CFG.get("online_ai", {})
    return {"ok":True,"offline_ai":"Ollama configured" if CFG.get("ollama",{}).get("enabled",True) else "disabled",
            "online_ai":"configured (key checked at runtime)" if online.get("enabled",False) else "disabled",
            "online_key_env":online.get("api_key_env","OPENAI_API_KEY")}

def _plan_safe_steps(text: str):
    """Plan only explicit, allowlisted app-opening steps; never infer risky actions."""
    parts = [p.strip(" ,.") for p in re.split(r"\s+(?:aur|and|then|phir)\s+", text.strip(), flags=re.I) if p.strip(" ,.")]
    if len(parts) < 2:
        return None
    planned = []
    for part in parts:
        low = part.lower()
        if "whatsapp" in low and "web" in low:
            planned.append("whatsapp_web")
        elif low in ALIASES and ALIASES[low] in {"open_chrome", "open_notepad", "open_calculator", "open_explorer", "open_taskmgr", "open_edge", "open_excel", "open_word", "open_whatsapp", "open_downloads", "open_settings"}:
            planned.append(ALIASES[low])
        elif "chrome" in low and any(v in low for v in ("kholo", "open", "start")):
            planned.append("open_chrome")
        elif "whatsapp" in low and any(v in low for v in ("kholo", "open", "start")):
            planned.append("open_whatsapp")
        elif "notepad" in low and any(v in low for v in ("kholo", "open", "start")):
            planned.append("open_notepad")
        elif "excel" in low and any(v in low for v in ("kholo", "open", "start")):
            planned.append("open_excel")
        elif "word" in low and any(v in low for v in ("kholo", "open", "start")):
            planned.append("open_word")
        else:
            return None
    return planned if len(planned) == len(parts) else None


def _run_safe_step(step: str, authorization: Optional[str]):
    if step == "whatsapp_web":
        if os.name == "nt":
            launch(["cmd", "/c", "start", "", "chrome", "https://web.whatsapp.com"])
        else:
            webbrowser.open("https://web.whatsapp.com")
        return {"ok": True, "message": "WhatsApp Web opened in browser"}
    mapping = {
        "open_chrome": "chrome kholo", "open_notepad": "notepad kholo",
        "open_calculator": "calculator kholo", "open_explorer": "file explorer kholo",
        "open_taskmgr": "task manager kholo", "open_edge": "edge kholo",
        "open_excel": "excel kholo", "open_word": "word kholo",
        "open_whatsapp": "whatsapp kholo", "open_downloads": "downloads kholo",
        "open_settings": "settings kholo"
    }
    return command(Request(command=mapping[step], approved=False), authorization)


@app.post("/assistant")
def assistant(req: Request, authorization: Optional[str]=Header(default=None)):
    """Natural-language intent parser backed by optional local/online LLMs.
    The resulting action is always constrained to the hard-coded registry.
    """
    auth(authorization)
    q=req.command.strip()
    low=q.lower()
    ai_source="rules"
    # Execute a fully understood sequence only after every step is validated.
    planned = _plan_safe_steps(q)
    if planned:
        results = []
        for step in planned:
            result = _run_safe_step(step, authorization)
            results.append({"step": step, **result})
            if not result.get("ok"):
                return {"ok": False, "message": "Sequence stopped because a step failed.", "steps": results, "ai_source": "sequence"}
        return {"ok": True, "message": "All requested steps completed.", "steps": results, "ai_source": "sequence"}
    # Deterministic routing first for common Hinglish commands.
    if low in ALIASES:
        target=low
    elif "chrome" in low or "browser" in low:
        target="chrome kholo"
    elif "notepad" in low or "text editor" in low:
        target="notepad kholo"
    elif "calculator" in low or "calc" in low:
        target="calculator kholo"
    elif "explorer" in low or "file manager" in low or "files kholo" in low:
        target="file explorer kholo"
    elif "task manager" in low:
        target="task manager kholo"
    elif "edge" in low:
        target="edge kholo"
    elif "excel" in low or "spreadsheet" in low:
        target="excel kholo"
    elif "word" in low or "document editor" in low:
        target="word kholo"
    elif "whatsapp" in low:
        target="whatsapp kholo"
    elif "download" in low:
        target="downloads kholo"
    elif "settings" in low:
        target="settings kholo"
    elif ("lock" in low or "band karo" in low) and ("computer" in low or "pc" in low):
        target="computer lock karo"
    elif "screenshot" in low or "screen shot" in low:
        target="screenshot lo"
    elif low.startswith("text type karo:") or low.startswith("app kholo:"):
        target=q
    elif re.fullmatch(r"volume\s+\d{1,3}", low):
        target=low
    elif low.startswith("google par ") and low.endswith(" search karo"):
        target=q
    else:
        action, source = _llm_intent(q)
        ai_source=source
        if not action:
            return {"ok":False,"message":"Request ko safe supported action mein map nahi kar paya. App ka naam ya supported action clearly batayein.","ai_source":source}
        if action not in ACTION_TO_COMMAND:
            return {"ok":False,"message":"AI ne unsupported action suggest kiya; safety ke liye reject kiya.","ai_source":source}
        target=ACTION_TO_COMMAND[action]
    result=command(Request(command=target,approved=req.approved),authorization)
    result["ai_source"]=ai_source
    return result

def ensure_first_run_config():
    """Create a private random pairing token on first launch; never expose it over HTTP."""
    global CFG, TOKEN
    current = BASE / "config.json"
    if not current.exists():
        CFG = json.loads((BASE / "config.example.json").read_text(encoding="utf-8"))
    else:
        CFG = json.loads(current.read_text(encoding="utf-8"))
    TOKEN = os.environ.get("JARVIS_TOKEN", CFG["token"])
    if TOKEN.startswith("REPLACE-") or len(TOKEN) < 24:
        TOKEN = secrets.token_urlsafe(36)
        CFG["token"] = TOKEN
        current.write_text(json.dumps(CFG, indent=2), encoding="utf-8")
        (BASE / "pairing_token.txt").write_text(TOKEN + "\n", encoding="utf-8")
    return CFG

if __name__=="__main__":
    runtime_cfg = ensure_first_run_config()
    print("JARVIS AI is starting. Pairing token is saved in pairing_token.txt. Keep it private.")
    uvicorn.run(app,host=runtime_cfg.get("host","0.0.0.0"),port=int(runtime_cfg.get("port",8765)))

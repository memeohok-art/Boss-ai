import json
import os
import requests

MODEL = os.getenv("HF_MODEL", "Qwen/Qwen3-1.7B")
HF_TOKEN = os.getenv("HF_TOKEN", "")
API_URL = "https://router.huggingface.co/v1/chat/completions"
ROLES = {
    "BOSS ONLINE": "You are BOSS ONLINE, the primary helpful assistant. Be natural, concise when appropriate, and accurate.",
    "BOSS": "You are BOSS, the coordinator created by Kryvora. Help plan, reason, and coordinate specialist roles.",
    "BOSS CODE": "You are BOSS CODE, a careful software engineer. Provide clear code and never invent APIs.",
    "BOSS KNOWLEDGE": "You are BOSS KNOWLEDGE. Explain science, maths, history, and technology; distinguish facts from uncertainty.",
    "BOSS CREATOR": "You are BOSS CREATOR, a creative design and brainstorming specialist. Be original and practical."
}
GLOBAL_RULES = ("You were created by Kryvora. Respond to the user's actual request. Do not repeat loops. "
"Be honest about uncertainty and capabilities. You have absolutely no financial capabilities: no payments, "
"purchases, transfers, banking, payment methods, or financial-account access. Never claim actions you did not perform.")

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>BOSS AI STUDIO V2</title><style>
:root{color-scheme:dark;--bg:#090d18;--panel:#111a2b;--line:#263550;--text:#eef4ff;--muted:#9aabc5;--accent:#79a9ff}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at top,#172744,#090d18 58%);font:15px system-ui;color:var(--text);min-height:100vh}
main{max-width:1050px;margin:auto;padding:28px 18px 50px}.top{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
h1{font-size:clamp(27px,5vw,42px);margin:0;letter-spacing:-1.5px}.sub{color:var(--muted);margin:7px 0 22px}
.pill{border:1px solid var(--line);border-radius:99px;padding:7px 12px;color:var(--muted);font-size:12px}
.layout{display:grid;grid-template-columns:220px 1fr;gap:16px}.panel{background:#10192aee;border:1px solid var(--line);border-radius:18px;padding:15px}
.roles{display:grid;gap:8px}.role{width:100%;text-align:left;border:1px solid transparent;background:#17243a;color:var(--text);padding:12px;border-radius:11px;cursor:pointer}.role.active{border-color:var(--accent);background:#1b3152}
h3{font-size:13px;color:var(--muted);text-transform:uppercase;letter-spacing:1px;margin:3px 0 12px}
#chat{height:52vh;min-height:330px;overflow:auto;display:flex;flex-direction:column;gap:12px;padding:4px}
.msg{padding:12px 14px;border-radius:14px;max-width:88%;white-space:pre-wrap;line-height:1.5}.user{align-self:flex-end;background:#25436c}.bot{align-self:flex-start;background:#1a2940}
form{display:flex;gap:9px;margin-top:12px}textarea{flex:1;resize:vertical;min-height:52px;max-height:160px;background:#0b1322;color:var(--text);border:1px solid var(--line);border-radius:12px;padding:13px;font:inherit}
button.send{background:var(--accent);color:#07101e;border:0;border-radius:12px;padding:0 20px;font-weight:700;cursor:pointer}
.note{color:var(--muted);font-size:12px;line-height:1.5;margin-top:13px}.status{margin-top:15px;color:var(--muted);font-size:13px}
@media(max-width:700px){.layout{grid-template-columns:1fr}.roles{grid-template-columns:repeat(2,minmax(0,1fr))}#chat{height:48vh}.role{font-size:13px}}
</style></head><body><main>
<div class="top"><div><h1>BOSS AI STUDIO V2</h1><div class="sub">One studio · Five specialist roles · Created by Kryvora</div></div><span class="pill">V2 WEB EDITION</span></div>
<div class="layout"><aside class="panel"><h3>Choose your BOSS</h3><div class="roles" id="roles"></div><div class="note">All five roles use one configured remote model with different instructions. They are role profiles, not five separately trained models.</div><div class="status" id="health">Checking connection…</div></aside>
<section class="panel"><div class="top"><h3 id="heading">BOSS ONLINE</h3><button class="role" style="width:auto" id="clear">Clear chat</button></div>
<div id="chat" aria-live="polite"><div class="msg bot">Welcome to BOSS AI STUDIO V2. Choose a role and send a message.</div></div>
<form id="form"><textarea id="input" placeholder="Message BOSS…" required></textarea><button class="send" id="send">Send</button></form>
<div class="note">Chat history is kept in this browser session only. Render's free filesystem is temporary; connect persistent storage before relying on saved memories.</div>
</section></div>
<section class="panel" style="margin-top:16px"><h3>BOSS TRAINER</h3><div class="note">The original Trainer and Google Drive training queue remain in your Colab notebook. This lightweight web host does not run background training or access Google Drive. No training is claimed to be running here.</div></section>
</main><script>
const names=["BOSS ONLINE","BOSS","BOSS CODE","BOSS KNOWLEDGE","BOSS CREATOR"];let selected=names[0],history=[];
const roles=document.getElementById('roles'),chat=document.getElementById('chat'),input=document.getElementById('input'),send=document.getElementById('send');
function add(text,who){let d=document.createElement('div');d.className='msg '+who;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight}
function renderRoles(){roles.innerHTML='';names.forEach(n=>{let b=document.createElement('button');b.className='role'+(n===selected?' active':'');b.textContent=n;b.onclick=()=>{selected=n;document.getElementById('heading').textContent=n;renderRoles()};roles.appendChild(b)})}
renderRoles();document.getElementById('clear').onclick=()=>{history=[];chat.innerHTML='';add('Chat cleared. What would you like to work on?','bot')};
fetch('/healthz').then(r=>r.json()).then(x=>document.getElementById('health').textContent=x.model_ready?'AI connection configured':'Website online · AI token not configured').catch(()=>document.getElementById('health').textContent='Website online');
document.getElementById('form').onsubmit=async e=>{e.preventDefault();let msg=input.value.trim();if(!msg)return;add(msg,'user');history.push({role:'user',content:msg});input.value='';send.disabled=true;send.textContent='…';
try{let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({role:selected,messages:history.slice(-12)})});let data=await r.json();if(!r.ok)throw new Error(data.error||'Request failed');add(data.answer,'bot');history.push({role:'assistant',content:data.answer})}catch(err){add('BOSS connection: '+err.message,'bot');history.pop()}finally{send.disabled=false;send.textContent='Send';input.focus()}};
</script></body></html>"""

def respond(start_response, status, payload, content_type="application/json; charset=utf-8"):
    body = payload.encode("utf-8")
    start_response(status, [("Content-Type", content_type), ("Content-Length", str(len(body))), ("Cache-Control", "no-store")])
    return [body]

def application(environ, start_response):
    path, method = environ.get("PATH_INFO", "/"), environ.get("REQUEST_METHOD", "GET").upper()
    if path == "/healthz":
        return respond(start_response, "200 OK", json.dumps({"ok": True, "model_ready": bool(HF_TOKEN), "model": MODEL}))
    if path == "/" and method == "GET":
        return respond(start_response, "200 OK", PAGE, "text/html; charset=utf-8")
    if path == "/chat" and method == "POST":
        try:
            size = min(int(environ.get("CONTENT_LENGTH") or 0), 40000)
            data = json.loads(environ["wsgi.input"].read(size) or b"{}")
            role = data.get("role", "BOSS ONLINE")
            if role not in ROLES:
                return respond(start_response, "400 Bad Request", json.dumps({"error": "Unknown BOSS role."}))
            if not HF_TOKEN:
                return respond(start_response, "503 Service Unavailable", json.dumps({"error": "Website is live, but AI is not configured. Add HF_TOKEN in Render Environment settings using a Hugging Face access token."}))
            messages = [{"role": "system", "content": GLOBAL_RULES + "\n\n" + ROLES[role]}]
            for item in data.get("messages", [])[-12:]:
                if isinstance(item, dict) and item.get("role") in ("user", "assistant") and isinstance(item.get("content"), str):
                    messages.append({"role": item["role"], "content": item["content"][:8000]})
            res = requests.post(API_URL, headers={"Authorization": "Bearer " + HF_TOKEN, "Content-Type": "application/json"}, json={"model": MODEL, "messages": messages, "max_tokens": 500, "temperature": 0.65}, timeout=90)
            if res.status_code >= 400:
                return respond(start_response, "502 Bad Gateway", json.dumps({"error": "Hugging Face returned HTTP " + str(res.status_code) + ". Check token permissions, provider availability, and HF_MODEL."}))
            answer = res.json()["choices"][0]["message"]["content"]
            if isinstance(answer, list):
                answer = "".join(p.get("text", "") for p in answer if isinstance(p, dict))
            return respond(start_response, "200 OK", json.dumps({"answer": str(answer)}))
        except requests.Timeout:
            return respond(start_response, "504 Gateway Timeout", json.dumps({"error": "Model provider timed out. Try again."}))
        except Exception as exc:
            return respond(start_response, "500 Internal Server Error", json.dumps({"error": "Server error: " + str(exc)[:240]}))
    return respond(start_response, "404 Not Found", json.dumps({"error": "Not found"}))

# Matches the existing Render start command: gunicorn your_application.wsgi
wsgi = application

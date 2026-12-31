"""Reel animado do @futebolpi (1080x1920, 30 fps), no visual do kit.
Uso: python3 -I reel_anim.py KIT_DIR roteiro.json saida.mp4
KIT_DIR: a pasta do kit (com gerar.py, bebas.txt, textura.jpg, torcida.jpg, logo.png e escudos).
Escudo ("escudo", "time1", "time2", itens[].escudo e escudo2): nome do kit (altos, atletico, flamengo, fluminense,
oeirense, piaui, river, teresina, parnahyba, 4dejulho, picos, comercial, corisabba, caicara), ou nome de um PNG
na pasta escudos/ deste repositorio (ex.: "vitoria" -> escudos/vitoria.png), ou caminho de um PNG.
Sem arquivo, sai um selo circular com o "nome" (e "uf") informados: nunca desenhe um escudo falso.
Roteiro (JSON):
{"cor":"azul|vinho|verde|vermelho|preto","topo":"CAMPEONATO PIAUIENSE 2027","rodape":"PIAUIENSE 2027",
 "slides":[
  {"tipo":"abertura","sobre":"texto pequeno","escudo":"river","titulo":"Linha 1","titulo2":"Linha 2 amarela"},
  {"tipo":"jogo","selo":"A estreia","time1":"oeirense","time2":"river","titulo":"Oeirense x River","quando":"Sáb 09/01 · 15h45","onde":"Gerson Campos · Oeiras"},
  {"tipo":"resultado","selo":"Fim de jogo","time1":"a","time2":"b","g1":2,"g2":1,"titulo":"...","info":"..."},
  {"tipo":"lista","sobre":"...","titulo":"Na sequência","itens":[{"data":"Qua\n06/01","escudo":"vitoria","nome":"Vitória","uf":"BA","texto":"x Vitória"},{"data":"Dom\n10/01","escudo":"flamengo","escudo2":"altos","info":"16h"}],"info":"rodapé do slide"},
  {"tipo":"texto","selo":"...","titulo":"...","titulo2":"...","info":"..."},
  {"tipo":"cta","escudo":"river","titulo":"Pergunta linha 1","titulo2":"linha 2","botao":"Comente!"}]}
Item com escudo2 (jogo entre dois clubes): mostra os dois escudos e o "info" em destaque: info curto, ate ~8 caracteres (ex.: "16h"); o estadio vai no "info" do slide.
Cada slide dura ~3,2 s (o ultimo fica ate o fim). Use 4 a 6 slides. Titulos curtos; *palavra* sai amarela.
Nunca invente placar, data ou horario: so o que a fonte traz."""
import sys, os, json, base64, subprocess, shutil, importlib.util, html, re, cv2
from playwright.sync_api import sync_playwright
K, J, OUT = sys.argv[1:4]
R = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('gerar', K + '/gerar.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
d = json.load(open(J)); g.H = 1920
P, _ = g.plate(g.PAL[d.get('cor', 'azul')])
BG = 'data:image/jpeg;base64,' + base64.b64encode(cv2.imencode('.jpg', P, [1, 92])[1].tobytes()).decode()
DARK = {'azul': '#00085C', 'vinho': '#4a0016', 'verde': '#00381e', 'vermelho': '#5c0008', 'preto': '#111'}[d.get('cor', 'azul')]
def f(p): return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
def T(s): return re.sub(r'\*(.+?)\*', r'<span class="y">\1</span>', html.escape(str(s))).replace('\n', '<br>')
def path(k):
    for p in (f'{K}/{k}.png', f'{R}/escudos/{k}.png', k):
        if k and os.path.isfile(p) and p.endswith('.png'): return p
def esc(k, nome='', uf='', st='', cor=DARK):
    p = path(k)
    if p: return f'<img class="cr" src="{f(p)}" style="{st}">'
    nome = nome or g.NOME.get(k, k or '?')
    return f'<div class="cr ph" style="--c:{cor};{st}"><b>{html.escape(nome)}</b><i>{html.escape(uf)}</i></div>'
def nm(k, it=None): return (it or {}).get('nome') or g.NOME.get(k, k)
def letters(s, t0, dt=.04, cls=''):
    out, i = '', 0
    for part in re.split(r'(\*.+?\*)', str(s)):
        y = part.startswith('*') and part.endswith('*'); part = part.strip('*') if y else part
        for ch in part:
            out += '<br>' if ch == '\n' else f'<span class="L{" y" if y else ""}" style="animation-delay:{t0+i*dt:.2f}s">{"&nbsp;" if ch==" " else html.escape(ch)}</span>'; i += 1
    return out
S = d['slides']; SL = 3.2; DUR = SL * len(S) + 0.6
body = ''
for n, s in enumerate(S):
    t = n * SL + 0.05; last = n == len(S) - 1; k = s['tipo']
    o = f'<div class="s" style="animation:{"showlast" if last else "show"} {(DUR-t) if last else SL}s {t:.2f}s both">'
    if s.get('selo'): o += f'<div class="a" style="left:0;width:1080px;top:320px;display:flex;justify-content:center;animation:pop .5s {t+.1:.2f}s both"><div class="selo">{T(s["selo"])}</div></div>'
    if k in ('abertura', 'cta'):
        if s.get('sobre'): o += f'<div class="c so a" style="top:330px;animation:up .5s {t+.1:.2f}s both">{T(s["sobre"])}</div>'
        o += f'<div class="a" style="left:240px;top:430px;width:600px;height:540px;animation:zoom .9s {t+.2:.2f}s both">{esc(s.get("escudo"), s.get("nome",""), s.get("uf",""), "position:static;width:600px;height:540px;--fs:150px")}</div>'
        o += f'<div class="c B fit" data-h="200" style="top:1020px;font-size:200px"><span>{letters(s.get("titulo",""), t+.6)}</span></div>'
        if s.get('titulo2'): o += f'<div class="c B y fit" data-h="200" style="top:1220px;font-size:200px"><span>{letters(s["titulo2"], t+1.0)}</span></div>'
        if s.get('botao'): o += f'<div class="c a" style="top:1450px;animation:up .5s {t+1.5:.2f}s both"><span class="selo" style="display:inline-block;font-size:64px">{T(s["botao"])}</span></div>'
    elif k in ('jogo', 'resultado'):
        o += f'<div class="a" style="left:70px;top:480px;width:420px;height:420px;animation:inl .6s {t+.25:.2f}s both">{esc(s["time1"], s.get("nome1",""), s.get("uf1",""), "position:static;width:420px;height:420px;--fs:110px")}</div>'
        o += f'<div class="B a" style="left:490px;top:610px;width:100px;text-align:center;font-size:140px;animation:pop .4s {t+.6:.2f}s both">X</div>'
        o += f'<div class="a" style="left:600px;top:480px;width:420px;height:420px;animation:inr .6s {t+.25:.2f}s both">{esc(s["time2"], s.get("nome2",""), s.get("uf2",""), "position:static;width:420px;height:420px;--fs:110px")}</div>'
        o += f'<div class="c B fit" data-h="160" style="top:960px;font-size:150px"><span>{letters(s.get("titulo", (s.get("nome1") or nm(s["time1"]))+" x "+(s.get("nome2") or nm(s["time2"]))), t+.7, .03)}</span></div>'
        if k == 'resultado': o += f'<div class="pl a" style="animation:wipe .6s {t+1.2:.2f}s both"><i>{int(s["g1"])}</i><i>{int(s["g2"])}</i></div>'
        elif s.get('quando'): o += f'<div class="box a fit" data-h="190" style="left:120px;top:1140px;width:840px;height:150px;font-size:110px;line-height:165px;animation:wipe .6s {t+1.2:.2f}s both"><span>{T(s["quando"])}</span></div>'
        if s.get('onde') or s.get('info'): o += f'<div class="c a" style="top:1340px;font-weight:700;font-size:40px;animation:up .5s {t+1.6:.2f}s both">{T(s.get("onde") or s.get("info"))}</div>'
    elif k == 'lista':
        if s.get('sobre'): o += f'<div class="c so a" style="top:330px;animation:up .5s {t+.1:.2f}s both">{T(s["sobre"])}</div>'
        o += f'<div class="c B fit" data-h="200" style="top:390px;font-size:190px"><span>{letters(s["titulo"], t+.2)}</span></div>'
        it = s['itens'][:5]; h = min(190, 760 // len(it))
        for i, x in enumerate(it):
            y = 640 + i * h
            dat = f'<span class="B" style="font-size:{int(h*.4)}px;width:{int(h*.95)}px;flex:none;color:{DARK}">{T(x["data"])}</span>' if x.get('data') else ''
            o += f'<div class="chip a" style="top:{y}px;height:{h-24}px;animation:inr .5s {t+.6+i*.25:.2f}s both">{dat}{esc(x.get("escudo"), x.get("nome",""), x.get("uf",""), f"position:static;width:{h-50}px;height:{h-50}px;--fs:{int(h*.22)}px;border-width:6px")}{('<span class="B" style="font-size:'+str(int(h*.3))+'px">x</span>'+esc(x["escudo2"], x.get("nome2",""), x.get("uf2",""), f"position:static;width:{h-50}px;height:{h-50}px;--fs:{int(h*.22)}px;border-width:6px")) if x.get("escudo2") else ""}<span class="B" style="font-size:{int(h*(.4 if x.get("escudo2") else .5))}px">{T(x.get("texto") or (x.get("info","") if x.get("escudo2") else nm(x.get("escudo"), x)))}</span><small>{T("" if (x.get("escudo2") and not x.get("texto")) else (x.get("uf","") if not x.get("data") else x.get("info","")))}</small></div>'
        if s.get('info'): o += f'<div class="c a" style="top:{640+len(it)*h+30}px;font-weight:700;font-size:38px;line-height:1.4;animation:up .5s {t+.8+len(it)*.25:.2f}s both">{T(s["info"])}</div>'
    elif k == 'texto':
        o += f'<div class="c B fit" data-h="420" style="top:560px;font-size:200px;line-height:1"><span>{letters(s["titulo"], t+.3)}</span></div>'
        if s.get('titulo2'): o += f'<div class="c B y fit" data-h="200" style="top:1000px;font-size:200px"><span>{letters(s["titulo2"], t+.8)}</span></div>'
        if s.get('info'): o += f'<div class="c a" style="top:1250px;font-weight:700;font-size:40px;line-height:1.4;animation:up .5s {t+1.3:.2f}s both">{T(s["info"])}</div>'
    body += o + '</div>'
FONT = 'data:font/otf;base64,' + open(K + '/bebas.txt').read(); LOGO = f(K + '/logo.png')
CAMP = f'<img src="{f(K+"/campeonato.png")}" style="left:920px;top:1622px;width:110px;height:106px;object-fit:contain">' if d.get('campeonato', True) else ''
HTML = f'''<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:B;src:url({FONT})}}*{{box-sizing:border-box;margin:0}}
#q{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Montserrat,Arial,sans-serif;color:#fff;background:#000}}
#q>*,.s>*{{position:absolute}}.B{{font-family:B;text-transform:uppercase;line-height:.92}}.y{{color:#FFF200}}
.s{{left:0;top:0;width:1080px;height:1920px;opacity:0}}
@keyframes show{{0%{{opacity:0;transform:translateX(80px)}}8%{{opacity:1;transform:none}}92%{{opacity:1;transform:none}}100%{{opacity:0;transform:translateX(-80px)}}}}
@keyframes showlast{{0%{{opacity:0;transform:translateX(80px)}}10%{{opacity:1;transform:none}}100%{{opacity:1;transform:none}}}}
@keyframes pop{{0%{{opacity:0;transform:translateY(60px) scale(.6)}}60%{{opacity:1;transform:translateY(-8px) scale(1.06)}}100%{{opacity:1;transform:none}}}}
@keyframes zoom{{0%{{opacity:0;transform:scale(.3) rotate(-12deg)}}65%{{opacity:1;transform:scale(1.08) rotate(2deg)}}100%{{opacity:1;transform:none}}}}
@keyframes inl{{0%{{opacity:0;transform:translateX(-420px)}}100%{{opacity:1;transform:none}}}}
@keyframes inr{{0%{{opacity:0;transform:translateX(420px)}}100%{{opacity:1;transform:none}}}}
@keyframes up{{0%{{opacity:0;transform:translateY(50px)}}100%{{opacity:1;transform:none}}}}
@keyframes wipe{{0%{{opacity:1;clip-path:inset(0 100% 0 0)}}100%{{opacity:1;clip-path:inset(0 0 0 0)}}}}
@keyframes drift{{0%{{transform:scale(1)}}100%{{transform:scale(1.08)}}}}
#bgz{{left:0;top:0;width:1080px;height:1920px;background:url({BG}) center/cover;animation:drift {DUR}s linear both}}
.L{{display:inline-block;opacity:0;animation:pop .45s cubic-bezier(.2,.9,.3,1.3) both}}
.a{{opacity:0;animation-timing-function:cubic-bezier(.2,.8,.2,1)}}
.fit{{white-space:nowrap}}.fit>span{{display:inline-block}}
.cr{{object-fit:contain;filter:drop-shadow(0 14px 26px rgba(0,0,0,.5))}}
.ph{{border-radius:50%;background:#fff;border:16px solid var(--c);display:flex;flex-direction:column;align-items:center;justify-content:center;color:var(--c);box-shadow:0 14px 30px rgba(0,0,0,.45);text-align:center}}
.ph b{{font-family:B;font-weight:400;font-size:var(--fs,80px);line-height:.9;text-transform:uppercase}}.ph i{{font-style:normal;font-weight:800;font-size:calc(var(--fs,80px)*.38)}}
.c{{left:0;width:1080px;text-align:center}}.so{{font-weight:700;font-size:34px;letter-spacing:12px;text-transform:uppercase}}
.selo{{background:#FFF200;color:#111;font-family:B;font-size:72px;padding:14px 30px 4px;transform:rotate(-2deg);text-transform:uppercase}}
.box{{background:#fff;color:{DARK};border-radius:0 28px 0 28px;font-family:B;text-align:center;text-transform:uppercase}}
.pl{{left:300px;top:1140px;width:480px;display:flex;gap:40px;justify-content:center}}.pl i{{width:200px;height:180px;background:#DCDC00;color:{DARK};font-style:normal;font-weight:800;font-size:140px;line-height:180px;text-align:center}}
.chip{{left:70px;width:940px;overflow:hidden;background:#fff;border-left:18px solid #1BB690;display:flex;align-items:center;gap:26px;padding:0 30px;color:{DARK}}}
.chip .B{{padding-top:8px;white-space:nowrap}}.chip small{{font-weight:700;font-size:28px;color:#555;margin-left:auto;text-align:right}}
#foot{{left:0;top:1600px;width:1080px;height:150px;background:#1B1B1F}}
#foot:before{{content:"";position:absolute;left:0;top:0;width:1080px;height:10px;background:#01DB7D}}
#foot:after{{content:"";position:absolute;left:0;top:0;width:170px;height:18px;background:#DCDC00}}
</style><div id=q><div id=bgz></div>
<img src="{LOGO}" style="left:60px;top:150px;width:190px;height:88px;object-fit:contain">
<div class="so" style="right:60px;top:180px;font-size:24px;letter-spacing:6px">{T(d.get("topo","CAMPEONATO PIAUIENSE 2027"))}</div>
{body}
<div id="foot"></div><img src="{LOGO}" style="left:60px;top:1630px;width:240px;height:100px;object-fit:contain">
<div class="B" style="left:320px;top:1640px;width:580px;text-align:center;font-size:62px;white-space:nowrap">{T(d.get("rodape","@FUTEBOLPI"))}</div>
<div style="left:320px;top:1708px;width:580px;text-align:center;font-weight:700;font-size:26px;color:#FFF200">@FUTEBOLPI</div>{CAMP}
</div>'''
FPS = 30; tmp = OUT + '.frames'; shutil.rmtree(tmp, True); os.makedirs(tmp)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.set_content(HTML); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(400)
    pg.evaluate('document.getAnimations().forEach(a=>{a.pause();a.currentTime=99999})')
    pg.evaluate('''()=>document.querySelectorAll('.fit').forEach(e=>{const s=e.firstElementChild,w=e.clientWidth-40,H=+e.dataset.h;let f=parseFloat(getComputedStyle(e).fontSize);while(f>30&&(s.offsetWidth>w||s.offsetHeight>H*1.05)){f-=2;e.style.fontSize=f+'px'}})''')
    for i in range(int(DUR * FPS)):
        pg.evaluate(f'document.getAnimations().forEach(a=>a.currentTime={i*1000/FPS})')
        pg.locator('#q').screenshot(path=f'{tmp}/{i:04d}.jpg', type='jpeg', quality=92)
    b.close()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{tmp}/%04d.jpg', '-f', 'lavfi', '-t', f'{DUR:.2f}', '-i', 'anullsrc=r=44100:cl=stereo',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', OUT], check=True)
shutil.rmtree(tmp, True); print('ok', OUT, f'{DUR:.1f}s')

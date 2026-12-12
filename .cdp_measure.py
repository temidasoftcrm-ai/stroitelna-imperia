import base64, json, os, socket, struct, time, urllib.request

SAVE = '/home/dimiter/Downloads/stroitelna-imperia-plovdiv-den7408.json'
PORT = 9222

def ws_connect(url):
    host = '127.0.0.1'; port = PORT; path = url.split('127.0.0.1:9222', 1)[1]
    s = socket.create_connection((host, port), timeout=10)
    key = base64.b64encode(os.urandom(16)).decode()
    s.sendall((f'GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n').encode())
    data = b''
    while b'\r\n\r\n' not in data: data += s.recv(4096)
    if b'101' not in data.split(b'\r\n', 1)[0]: raise RuntimeError(data[:300])
    return s

def send(s, msg):
    b = json.dumps(msg).encode(); mask = os.urandom(4); n = len(b)
    head = bytes([0x81, 0x80 | (n if n < 126 else 126 if n < 65536 else 127)])
    if n >= 126: head += struct.pack('!H', n) if n < 65536 else struct.pack('!Q', n)
    s.sendall(head + mask + bytes(x ^ mask[i & 3] for i, x in enumerate(b)))

def recv(s):
    while True:
        h = s.recv(2)
        if not h: raise RuntimeError('CDP disconnected')
        n = h[1] & 127
        if n == 126: n = struct.unpack('!H', s.recv(2))[0]
        elif n == 127: n = struct.unpack('!Q', s.recv(8))[0]
        mask = s.recv(4) if h[1] & 128 else None
        b = b''
        while len(b) < n: b += s.recv(n - len(b))
        if mask: b = bytes(x ^ mask[i & 3] for i, x in enumerate(b))
        if h[0] & 15 == 8: continue
        if h[0] & 15 == 1: return json.loads(b)

class CDP:
    def __init__(self, s): self.s=s; self.i=0
    def call(self, method, params=None):
        self.i += 1; i=self.i; send(self.s, {'id':i,'method':method,'params':params or {}})
        while True:
            m=recv(self.s)
            if m.get('id') == i:
                if 'error' in m: raise RuntimeError(m['error'])
                return m.get('result', {})
    def js(self, expression, await_p=False):
        r=self.call('Runtime.evaluate', {'expression':expression,'returnByValue':True,'awaitPromise':await_p})
        if r.get('exceptionDetails'): raise RuntimeError(r['exceptionDetails'])
        return r.get('result',{}).get('value')

def wait_js(c, expr, timeout=120):
    end=time.time()+timeout
    last=0
    while time.time()<end:
        try:
            x=c.js(expr)
            if x: return x
        except Exception: pass
        if int(time.time())//10 != last:
            last=int(time.time())//10
            try: print('WAIT',c.js('({url:location.href,title:document.title,rs:document.readyState,load:!!document.querySelector("#loading"),txt:document.querySelector("#ldTxt")?.textContent,err:document.querySelector("#errorLog")?.textContent})'),flush=True)
            except Exception as e: print('WAITERR',str(e)[:160],flush=True)
        time.sleep(.5)
    raise TimeoutError(expr)

def main():
    targets=json.load(urllib.request.urlopen(f'http://127.0.0.1:{PORT}/json/list'))
    target=next(x for x in targets if x.get('type')=='page' and x.get('url')=='about:blank')
    c=CDP(ws_connect(target['webSocketDebuggerUrl']))
    c.call('Page.enable'); c.call('Runtime.enable')
    c.call('Page.navigate', {'url':'http://127.0.0.1:8765/?profile=1'})
    wait_js(c, 'location.origin === "http://127.0.0.1:8765" && document.readyState === "complete"')
    raw=open(SAVE, encoding='utf-8').read()
    # Първо зареждаме save-а в стандартния слот и отваряме същия текущ град.
    c.js('localStorage.setItem("stroi-save-v1", ' + json.dumps(raw, ensure_ascii=False) + '); sessionStorage.setItem("stroiEnter","1"); location.reload();')
    wait_js(c, 'window.__benchReady && window.__benchReady()', 180)
    c.js('window.__benchInstall()')
    print('READY', flush=True)
    setup = r'''(() => {
      const stats = {}, dayStats = {}, days = [], frameMs = [], longTasks = [];
      let inDay = false, frameLast = performance.now(), alive = true;
      const add = (bag,n,ms) => { const x=bag[n]||(bag[n]={n:0,sum:0,max:0,samples:[]}); x.n++;x.sum+=ms;x.max=Math.max(x.max,ms);if(x.samples.length<12000)x.samples.push(ms); };
      const wrap=(n,f,bag=stats,filter=()=>true)=>function(...a){const t=performance.now();try{return f.apply(this,a)}finally{if(filter()){const ms=performance.now()-t;add(bag,n,ms)}}};
      const dayFns=['rbuildTick','garAutoTick','saleTip','hwQueueTick','contTick','garArrive','dayWeatherAndEvents','estateDay','autoLines','seaAutoShips','tenderAutoFix','autoTick','gridCheck','holdingCheck'];
      for(const n of dayFns){try{window[n]=wrap(n,window[n],dayStats,()=>inDay)}catch{}}
      for(const path of ['cityPanel.dailyTick','supply.dailyTick','resorts.dailyTick','mines.dailyTick','oil.dailyTick','group.check','group.dailyTick','corp.dailyTick','mw.dailyTick','hotels.dailyTick','bank.dailyTick','tenders.dailyTick','orient.dailyTick','route66.dailyTick','mega.dailyTick','silk.dailyTick','econ.dailyTick','network','hwTrucks.day','save','renderPanel']){
        try{const i=path.lastIndexOf('.'),obj=i<0?window:eval(path.slice(0,i)),key=i<0?path:path.slice(i+1);obj[key]=wrap(path,obj[key],dayStats,()=>inDay)}catch(e){}
      }
      endOfDay=wrap('endOfDay',endOfDay,stats,()=>{inDay=false;return true});
      const oldEnd=endOfDay; endOfDay=function(...a){inDay=true;const t=performance.now();try{return oldEnd.apply(this,a)}finally{inDay=false;days.push({day:S.day,ms:performance.now()-t,t:performance.now()})}};
      const oldRender=renderer.render.bind(renderer); renderer.render=wrap('renderer.render',function(...a){const z=oldRender(...a);const i=renderer.info;stats.draw={calls:i.render.calls,triangles:i.render.triangles,geometries:i.memory.geometries,textures:i.memory.textures};return z});
      const visible={meshes:0,castsShadow:0,lights:0};scene.traverse(o=>{if(o.visible&&o.isMesh){visible.meshes++;if(o.castShadow)visible.castsShadow++}if(o.isLight)visible.lights++});
      try{new PerformanceObserver(l=>longTasks.push(...l.getEntries().map(x=>({start:x.startTime,duration:x.duration})))).observe({type:'longtask',buffered:true})}catch{}
      const raf=()=>{if(!alive)return;const t=performance.now();frameMs.push(t-frameLast);frameLast=t;requestAnimationFrame(raf)};requestAnimationFrame(raf);
      window.__bench={setSpeed,stop(){alive=false},dump(){const finish=b=>Object.fromEntries(Object.entries(b).map(([k,x])=>{const a=[...x.samples].sort((p,q)=>p-q);return[k,{n:x.n,mean:+(x.sum/x.n).toFixed(3),p95:+(a[Math.floor(a.length*.95)]||0).toFixed(3),max:+x.max.toFixed(3)}]}));const sorted=[...frameMs].sort((a,b)=>a-b);return{day:S.day,cities:Object.keys(S.cities||{}).length,built:(S.built||[]).length+Object.values(S.cities||{}).reduce((n,c)=>n+(c.built||[]).length,0),frames:frameMs.length,frameMean:+(frameMs.reduce((a,b)=>a+b,0)/frameMs.length).toFixed(3),frameP95:+(sorted[Math.floor(sorted.length*.95)]||0).toFixed(3),frameMax:+Math.max(...frameMs).toFixed(3),days,dayStats:finish(dayStats),totals:finish(stats),longTasks:longTasks.length,longTaskMax:+Math.max(0,...longTasks.map(x=>x.duration)).toFixed(3),visible,gpu:stats.draw,heap:performance.memory?.usedJSHeapSize||0,cam:[camera.position.x,camera.position.y,camera.position.z,controls.target.x,controls.target.y,controls.target.z]}}};
    })()'''
    for speed in (1,4):
        if speed != 1:
            old_origin=c.js('performance.timeOrigin')
            c.js('localStorage.setItem("stroi-save-v1", ' + json.dumps(raw, ensure_ascii=False) + '); sessionStorage.setItem("stroiEnter","1"); setTimeout(()=>location.reload(),30)')
            wait_js(c, f'performance.timeOrigin !== {old_origin} && window.__benchReady && window.__benchReady()', 180)
            c.js('window.__benchInstall()')
        c.js(f'__bench.setSpeed({speed})')
        time.sleep(62)
        print(json.dumps({'speed':speed,'result':c.js('__bench.stop();__bench.dump()')},ensure_ascii=False),flush=True)

if __name__=='__main__': main()

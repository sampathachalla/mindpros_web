import sys,time,subprocess,os,mimetypes
from playwright.sync_api import sync_playwright
mode=sys.argv[1]
ROOT=os.path.dirname(os.path.abspath(__file__))
def route(r):
    u=r.request.url
    if 'three.module.js' in u: p=ROOT+'/node_modules/three/build/three.module.js'
    elif 'three.core' in u: p=ROOT+'/node_modules/three/build/three.core.js'
    elif u.startswith('http://lcg/'):
        n=u[11:].split('#')[0] or 'index.html'; p=ROOT+'/'+n
    else: return r.abort()
    if not os.path.exists(p): return r.fulfill(status=404)
    r.fulfill(path=p,content_type={'js':'text/javascript','html':'text/html'}[p.rsplit('.',1)[1]])
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    w,h=(1920,1080) if len(sys.argv)<5 or mode=='film' else map(int,sys.argv[4].split('x'))
    pg=b.new_page(viewport={'width':w,'height':h})
    pg.on('console',lambda m:print('C',m.text[:600]) if m.type in('error',) else None);pg.on('pageerror',lambda e:print('E',e))
    pg.route('**/*',route)
    if mode=='live':
        pg.goto('http://lcg/index.html');pg.wait_for_timeout(4000)
        for f in sys.argv[2].split(','):
            pg.evaluate("f=>scrollTo(0,(f-1.1)/86.9*(document.querySelector('#track').offsetHeight-innerHeight))",float(f));pg.wait_for_timeout(5000);pg.screenshot(path=f'{sys.argv[3]}_{f}.png')
        pg.click('#play');pg.wait_for_timeout(3000);print(pg.inner_text('#play'),pg.evaluate('[document.documentElement.scrollWidth,innerWidth,scrollY]'));b.close();raise SystemExit
    pg.goto('http://lcg/index.html#film');pg.wait_for_function('window.ready',timeout=60000)
    if mode=='test':
        for t in sys.argv[2].split(','):
            s=time.time();pg.evaluate('t=>{show(t)}',float(t));pg.screenshot(path=f'{sys.argv[3]}_{t}.jpg',type='jpeg',quality=90);print(t,round(time.time()-s,2))
    else:
        a,z,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];tmp=out.replace('.mp4','.tmp.mp4')
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-vf','scale=in_range=full:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
        for f in range(a,z):
            pg.evaluate('t=>{show(t)}',f/30);ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
            if f%60==0: print(f,flush=True)
        ff.stdin.close()
        if ff.wait()==0: os.rename(tmp,out);print('done')
    b.close()

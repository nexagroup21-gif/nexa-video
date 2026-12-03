# NEXA 3D ofis filmi – 4K parça render (GitHub Actions). Kullanım: python3 render.py <emlak|web> <parca> <parca_sayisi>
import sys,subprocess,os,time
from playwright.sync_api import sync_playwright
f,part,parts=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
  pg=b.new_page(viewport={'width':1920,'height':1080},device_scale_factor=int(os.environ.get('SCALE','2')));errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  L=os.environ.get('L','tr');pg.goto(f'http://localhost:8811/ofis3d.html?f={f}&l={L}&k=4k');pg.wait_for_function('window.ready===true',timeout=120000);pg.evaluate('document.fonts.ready');pg.wait_for_timeout(800)
  fps=30;n=int(pg.evaluate('DUR')*fps);a=n*part//parts;e=n*(part+1)//parts;out=f'{f}_{L}_{part:02d}.mp4'
  ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(fps),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','20','-preset','veryfast','-pix_fmt','yuv420p','-r',str(fps),'-f','mp4','tmp.mp4'],stdin=subprocess.PIPE)
  t0=time.time()
  for k in range(a,e):
    pg.evaluate(f'render({k/fps})');ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
    if (k-a)%30==0:print(k,a,e,round(time.time()-t0),flush=True)
  ff.stdin.close();assert ff.wait()==0;os.replace('tmp.mp4',out);print('ok',out,errs[:3]);b.close()

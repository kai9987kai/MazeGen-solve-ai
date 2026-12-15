from pathlib import Path
from playwright.sync_api import sync_playwright
import json, shutil
p=Path(__file__).with_name('MazeForgeStudio.html')
with sync_playwright() as pw:
    browser=pw.chromium.launch(**({'executable_path':shutil.which('chromium')} if shutil.which('chromium') else {}),args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(p.read_text());page.wait_for_function('window.MazeForge')
    report=page.evaluate('''()=>{const {Maze,solveMaze,serialize,deserialize,algorithms}=MazeForge;let cases=0,paths=0,roundtrips=0;const assert=(v,s)=>{if(!v)throw Error(s)};for(const alg of algorithms)for(const [w,h] of [[4,4],[4,15],[15,4],[17,19],[40,40]])for(const seed of ['a','b','repro']){let m=new Maze(w,h,seed,alg,'weighted');for(const _ of m.generate()){}let a=m.analyse();assert(m.count===m.n&&a.connected&&a.edges===m.n-1&&a.cycles===0,alg+' tree');let m2=new Maze(w,h,seed,alg,'weighted');for(const _ of m2.generate()){}assert(String(m.walls)===String(m2.walls),'determinism');for(const _ of m.braid(100)){}m.placeEnds('far');a=m.analyse();assert(a.connected&&a.cycles>=0,'braid');const bfs=solveMaze(m,'bfs'),astar=solveMaze(m,'astar'),dij=solveMaze(m,'dijkstra'),dfs=solveMaze(m,'dfs');assert(astar.cost===dij.cost,'weighted optimality');assert(bfs.path.length<=dfs.path.length,'BFS optimality');for(const r of [bfs,astar,dij,dfs]){assert(r.path[0]===m.start&&r.path.at(-1)===m.end,'endpoints');for(let k=1;k<r.path.length;k++)assert(m.neighbors(r.path[k-1],true).includes(r.path[k]),'illegal move');paths++}const copy=deserialize(JSON.parse(JSON.stringify(serialize(m))));assert(String(copy.walls)===String(m.walls)&&String(copy.cost)===String(m.cost),'round trip');roundtrips++;cases++}let bad=new Maze(4,4,'bad');for(const _ of bad.generate()){}let data=serialize(bad);data.walls[0]^=1;let rejected=false;try{deserialize(data)}catch{rejected=true}assert(rejected,'invalid import accepted');return {cases,paths,roundtrips,invalidImportRejected:rejected}}''')
    print('ENGINE',json.dumps(report))
    page.locator('#togglePause').click();assert page.evaluate('MazeForge.getState().paused')
    page.locator('#step').click();assert page.evaluate('MazeForge.getState().paused')
    page.locator('#finish').click();page.wait_for_function("MazeForge.getState().state==='complete'")
    snapshot=page.evaluate('MazeForge.snapshot()');assert page.evaluate('MazeForge.getState().metrics.connected')
    page.locator('#play').click();page.locator('#hint').click();page.locator('#canvas').focus()
    path=page.evaluate('MazeForge.getState().path');w=snapshot['width'];keys={1:'ArrowRight',-1:'ArrowLeft',w:'ArrowDown',-w:'ArrowUp'}
    for a,b in zip(path,path[1:]):page.keyboard.press(keys[b-a])
    assert 'Escaped' in page.locator('#playStats').inner_text();page.keyboard.press('Escape')
    # edit a closed internal wall and undo; verify exact restoration
    i,d=page.evaluate('''()=>{const o=MazeForge.snapshot(),w=o.width;for(let i=0;i<o.walls.length;i++)if(i%w<w-1&&(o.walls[i]&2))return [i,1]}''')
    page.locator('#edit').click();box=page.locator('#canvas').bounding_box();s=min((int(box['width']+2)-24)/w,(int(box['height']+2)-24)/snapshot['height']);x=(int(box['width']+2)-w*s)/2+(i%w+.95)*s;y=(int(box['height']+2)-snapshot['height']*s)/2+(i//w+.5)*s
    page.mouse.click(box['x']+x,box['y']+y);assert page.evaluate('MazeForge.getState().metrics.cycles')==1
    page.locator('#undo').click();assert page.evaluate('MazeForge.snapshot().walls')==snapshot['walls'];page.locator('#edit').click()
    page.locator('#finish').click();page.wait_for_function("MazeForge.getState().state==='complete'")
    for control,ext in [('saveBtn','png'),('viewportPNG','png'),('svg','svg'),('json','json')]:
        with page.expect_download() as dl:page.locator('#'+control).click()
        f=dl.value;assert f.suggested_filename.endswith('.'+ext);f.save_as('/tmp/maze-test.'+ext)
    page.locator('#file').set_input_files('/tmp/maze-test.json');page.wait_for_function("document.querySelector('#notice').textContent.includes('imported')")
    assert page.evaluate('MazeForge.snapshot().walls')==snapshot['walls']
    page.locator('#finish').click();page.wait_for_function("MazeForge.getState().state==='complete'")
    page.locator('#theme').select_option('paper');page.locator('#layer').select_option('distance');page.locator('#zoom').fill('180');page.locator('#fit').click()
    page.locator('#benchmark').click();page.wait_for_function("!document.querySelector('#benchmark').disabled")
    assert 'Eller' in page.locator('#comparison').inner_text()
    page.locator('#theme').select_option('neon');page.locator('#layer').select_option('normal');page.screenshot(path='/tmp/maze-desktop.png',full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(150);assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert page.evaluate('MazeForge.snapshot().walls')==snapshot['walls'];page.screenshot(path='/tmp/maze-mobile.png',full_page=True)
    assert not errors,errors
    print('BROWSER PASS: pause, step, finish, play, hint, edit, undo, PNG/SVG/JSON downloads, import, theme, heatmap, zoom, comparison, responsive resize; no page errors.')
    browser.close()

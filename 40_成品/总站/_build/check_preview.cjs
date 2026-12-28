// Run with Node and Playwright from the site root. Optional --preview PATH. No external requests.
const {chromium}=require("playwright");
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const dbName="rednoteops.goods.shortlist",legacyKey=dbName+".v1";
const accessIds=async({dbName,ids})=>{
  const db=await new Promise((resolve,reject)=>{
    const request=indexedDB.open(dbName);
    request.onsuccess=()=>resolve(request.result);
    request.onerror=()=>reject(request.error);
    request.onupgradeneeded=()=>request.transaction.abort();
  });
  try{
    return await new Promise((resolve,reject)=>{
      const tx=db.transaction("selection",ids?"readwrite":"readonly");
      const store=tx.objectStore("selection");
      const request=ids?store.put(ids,"ids"):store.get("ids");
      tx.oncomplete=()=>resolve(request.result);
      tx.onabort=()=>reject(tx.error);
    });
  }finally{db.close();}
};
(async()=>{
  const browser=await chromium.launch({channel:"chrome",headless:true});
  try{
    const context=await browser.newContext({viewport:{width:1280,height:830}});
    const withoutLocks=process.argv.includes("--without-locks");
    const withoutIdb=process.argv.includes("--without-idb");
    await context.addInitScript(({withoutLocks,dbName})=>{
      if(withoutLocks)Object.defineProperty(navigator,"locks",{value:undefined});
      const original=IDBDatabase.prototype.transaction;
      window.countCandidateWrites=0;
      IDBDatabase.prototype.transaction=function(names,mode,...rest){
        if(this.name===dbName&&mode==="readwrite")window.countCandidateWrites++;
        return original.call(this,names,mode,...rest);
      };
    },{withoutLocks,dbName});
    const page=await context.newPage();
    page.setDefaultTimeout(4500);
    const persisted=(p=page)=>p.evaluate(accessIds,{dbName});
    const waitForCandidates=async(p,n)=>{
      for(let i=0;i<90;i++){
        if((await persisted(p))?.length===n)return;
        await new Promise(resolve=>setTimeout(resolve,50));
      }
      assert.equal((await persisted(p))?.length,n);
    };
    const errors=[], localWrites=[];
    page.on("pageerror",e=>errors.push(e.name));
    const live=process.argv.includes("--local-studio");
    await page.context().route(/^https?:/,r=>{
      const request=r.request(),url=new URL(request.url());
      const local=url.origin==="http://127.0.0.1:8799";
      if(local&&request.method()!=="GET"){
        localWrites.push(request.method()+" "+url.pathname);
        return r.abort();
      }
      if(live&&local)return r.continue();
      if(local&&url.pathname==="/studio")
        return r.fulfill({status:200,body:"test",contentType:"text/html"});
      return r.abort();
    });
    const previewArg=process.argv.indexOf("--preview");
    const preview=previewArg<0?path.resolve(__dirname,"../preview.html"):path.resolve(process.argv[previewArg+1]);
    await page.goto(pathToFileURL(preview).href);
    const pw=fs.readFileSync(path.resolve(__dirname,"../../../10_规范/站点密码.txt"),"utf8").trim();
    const unlock=async()=>{await page.fill("#gpw",pw);await page.click("#gbtn");};
    const checkChapter=async(hash,id)=>{
      const anchor=decodeURIComponent(hash.slice(hash.lastIndexOf("#")+1));
      await page.waitForFunction(({hash,anchor,id})=>{
        const target=document.getElementById(anchor);
        const active=document.querySelector('#drawer [aria-current="page"]');
        if(location.hash!==hash||active?.dataset.id!==id||document.activeElement!==target||!target)return false;
        const top=target.getBoundingClientRect().top;
        return top>=document.querySelector("header.top").getBoundingClientRect().bottom&&top<innerHeight;
      },{hash,anchor,id});
    };
    await unlock();
    await page.click('#drawer [data-id="b/doc2"]');
    const manualLinks=page.locator('#view article a[href^="#/b/doc2#"]');
    await manualLinks.first().waitFor();
    assert.equal(await manualLinks.count(),9);
    const firstChapter=await manualLinks.first().getAttribute("href");
    const secondChapter=await manualLinks.nth(1).getAttribute("href");
    await manualLinks.first().click();
    await checkChapter(firstChapter,"b/doc2");
    await manualLinks.nth(1).click();
    await checkChapter(secondChapter,"b/doc2");
    await page.goBack();
    await checkChapter(firstChapter,"b/doc2");
    await page.goForward();
    await checkChapter(secondChapter,"b/doc2");
    await page.reload();
    await unlock();
    await checkChapter(secondChapter,"b/doc2");
    for(let i=2;i<9;i++){
      const link=manualLinks.nth(i);
      const hash=await link.getAttribute("href");
      await link.click();
      await checkChapter(hash,"b/doc2");
    }
    await page.click('#drawer [data-id="b/spec"]');
    const specLinks=page.locator('#view .toc a[href^="#/b/spec#"]');
    await specLinks.first().waitFor();
    assert.equal(await specLinks.count(),5);
    for(let i=0;i<5;i++){
      const link=specLinks.nth(i);
      const hash=await link.getAttribute("href");
      await link.click();
      await checkChapter(hash,"b/spec");
    }
    await page.evaluate(()=>history.replaceState(history.state,"","#h-p00"));
    await page.reload();
    await unlock();
    await checkChapter("#/b/spec#h-p00","b/spec");
    await page.click(".brand");
    console.log("Manual and specification chapter links, back and forward, refresh and legacy link OK");
    // DOC-005（市场拆解手册）：章节目录可点、正文口径在位（2026-12-28 新增手册）
    {
      const previewUrl=pathToFileURL(preview).href;
      const maybeUnlock=async()=>{
        if(await page.locator("#gpw").isVisible().catch(()=>false)) return unlock();
        await page.waitForTimeout(400);
        if(await page.locator("#gpw").isVisible().catch(()=>false)) return unlock();
      };
      await page.goto(previewUrl+"#/b/doc5");
      await page.waitForTimeout(400);
      await maybeUnlock();
      await page.waitForSelector("#view article.md", {timeout:8000});
      const doc5=await page.evaluate(()=>{
        const art=document.querySelector("#view article.md");
        const t=art?.innerText||"";
        return {chars:t.length,
                h1:(art?.querySelector("h1")?.textContent||"").trim(),
                h2:art?art.querySelectorAll("h2").length:0,
                hasStat:t.includes("30,869"),
                hasSource:t.includes("飞书原档")};
      });
      assert.ok(doc5.chars>8000,`DOC-005 正文偏短：${doc5.chars}`);
      assert.ok(doc5.h1.includes("市场拆解"),`DOC-005 H1 异常：${doc5.h1}`);
      assert.ok(doc5.h2>=8,`DOC-005 章节数偏少：${doc5.h2}`);
      assert.ok(doc5.hasStat,"DOC-005 缺 30,869 实证口径");
      assert.ok(doc5.hasSource,"DOC-005 缺同步来源说明");
      console.log("DOC-005 manual page OK, chars",doc5.chars,"h2",doc5.h2);
      await page.goto(previewUrl);
      await page.waitForTimeout(400);
      await maybeUnlock();
    }
    // 「规范与脚本」页的自检块（2026-12-28 批次 18）：工具清单与自检现状表必须在页上
    {
      const previewUrl=pathToFileURL(preview).href;
      const maybeUnlock=async()=>{
        if(await page.locator("#gpw").isVisible().catch(()=>false)) return unlock();
        await page.waitForTimeout(400);
        if(await page.locator("#gpw").isVisible().catch(()=>false)) return unlock();
      };
      await page.goto(previewUrl+"#/b/spec");
      await page.waitForTimeout(400);
      await maybeUnlock();
      await page.waitForSelector("#view article.md", {timeout:8000});
      const spec=await page.evaluate(()=>{
        // 「规范与脚本」页 = article.md（四份规范正文）+ 两张插在 section 尾部的大表，
        // 所以取文本要取整个 #view，只取 article.md 会漏掉表格（实测 2,213 字符 vs 30,677）
        const view=document.querySelector("#view");
        const t=view?.innerText||"";
        const rows=view?view.querySelectorAll("table.md tbody tr").length:0;
        const h2=Array.from(view?view.querySelectorAll("h2"):[]).map(x=>(x.textContent||"").trim());
        return {chars:t.length,rows,h2,
                selfCheck:t.includes("自检现状"),
                checkAll:t.includes("check_all.py"),
                calCheck:t.includes("check_calendar_consistency.py"),
                ledger:t.includes("判定台账.csv"),
                topicGate:t.includes("check_topic_gate.py"),
                batch:t.includes("--batch"),
                limits:t.includes("内容真实性要抽检")};
      });
      assert.ok(spec.chars>20000,`规范页正文偏短：${spec.chars}`);
      assert.ok(spec.selfCheck,"规范页缺「自检现状」块");
      assert.ok(spec.checkAll,"规范页缺 check_all.py");
      assert.ok(spec.calCheck,"规范页缺 check_calendar_consistency.py");
      assert.ok(spec.ledger,"规范页缺 判定台账.csv");
      assert.ok(spec.topicGate,"规范页缺 check_topic_gate.py");
      assert.ok(spec.batch,"规范页缺批量过闸门（--batch）复跑命令");
      assert.ok(spec.limits,"规范页缺「判不了的三项」说明");
      assert.ok(spec.h2.some(h=>h.includes("自检现状")),"规范页 h2 缺 自检现状");
      assert.ok(spec.rows>=30,`规范页表格行偏少：${spec.rows}`);
      console.log("Spec page self-check OK, chars",spec.chars,"rows",spec.rows);
      await page.goto(previewUrl);
      await page.waitForTimeout(400);
      await maybeUnlock();
    }
    // 对标库页：真实对标池数据渲染（2026-12-28 批次）
    {
      const previewUrl=pathToFileURL(preview).href;
      const maybeUnlock=async()=>{
        if(await page.locator("#gpw").isVisible().catch(()=>false)) return unlock();
        await page.waitForTimeout(400);
        if(await page.locator("#gpw").isVisible().catch(()=>false)) return unlock();
      };
      await page.goto(previewUrl+"#/b/duibiao");
      await page.waitForTimeout(400);
      await maybeUnlock();
      await page.waitForSelector("#view .fig", {timeout:8000});
      const db=await page.evaluate(()=>{
        const view=document.querySelector("#view");
        const t=view?.innerText||"";
        const figs=view?view.querySelectorAll(".fig").length:0;
        const caps=Array.from(view?.querySelectorAll(".fig figcaption")||[]).map(f=>f.textContent.replace(/\s+/g," ").trim());
        const rows=view?view.querySelectorAll("table.md tbody tr").length:0;
        return {chars:t.length,figs,rows,caps,
                hasSupply:t.includes("供给档"),
                hasOutput:t.includes("单件产出"),
                hasManual:t.includes("人工待补"),
                hasSource:t.includes("duibiao.json"),
                noPlace:!t.includes("占位")&&!t.includes("待入库")};
      });
      assert.ok(db.chars>1500,`对标库正文偏短：${db.chars}`);
      assert.ok(db.figs>=2,`对标库图数偏少：${db.figs}`);
      assert.ok(db.rows>=100,`对标库明细表行数偏少：${db.rows}`);
      assert.ok(db.hasSupply,"对标库缺「供给档」");
      assert.ok(db.hasOutput,"对标库缺「单件产出」");
      assert.ok(db.hasManual,"对标库缺「人工待补」说明");
      assert.ok(db.hasSource,"对标库缺数据源路径 duibiao.json");
      assert.ok(db.noPlace,"对标库残留「占位」/「待入库」字样");
      for(const c of db.caps){
        assert.ok(/口径[：:]/.test(c),`图注缺口径：${c.slice(0,60)}`);
        assert.ok(c.includes("duibiao.json"),`图注缺数据源路径：${c.slice(0,60)}`);
        assert.ok(c.includes("D 类"),`图注缺判据出处：${c.slice(0,60)}`);
      }
      console.log("Duibiao page OK, chars",db.chars,"figs",db.figs,"rows",db.rows);
      await page.goto(previewUrl);
      await page.waitForTimeout(400);
      await maybeUnlock();
      await page.waitForSelector("#view .ecard", {timeout:8000});
      await page.waitForTimeout(300);
      const home=await page.evaluate(()=>{
        const links=Array.from(document.querySelectorAll('#view a[href]'));
        const card=links.find(a=>(a.innerText||'').includes('对标库'));
        const t=card?(card.innerText||''):'';
        return {card:!!card,text:t.slice(0,120),
                noPlace:!!card&&!t.includes('占位')&&!t.includes('待入库')};
      });
      assert.ok(home.card,"首页缺对标库卡片");
      assert.ok(home.noPlace,`对标库卡片仍写「占位」/「待入库」：${home.text}`);
      console.log("Home duibiao card OK, no placeholder text");
    }
    await page.click(".shelves a");
    await page.waitForSelector("#gbody tr");
    const chosen=page.locator("#gbody tr").first();
    const chosenTitle=await chosen.locator("td").first().evaluate(td=>td.firstChild.textContent);
    const firstId=await chosen.locator(".gactions").getAttribute("data-key");
    if(withoutIdb){
      await page.evaluate(({legacyKey,firstId})=>localStorage.setItem(legacyKey,JSON.stringify([firstId])),{legacyKey,firstId});
      await context.addInitScript(()=>Object.defineProperty(window,"indexedDB",{value:undefined}));
      await page.reload();
      await unlock();
      await page.waitForSelector('.gmark[disabled][aria-pressed="true"]');
      assert.match(await page.innerText("#gtip"),/候选存储不可用/);
      await page.click("#gshort");
      assert.equal(await page.locator(".transfer").count(),1);
      assert.equal(await page.locator(".gcopy").isEnabled(),true);
      assert.deepEqual(errors,[]);
      console.log("Unavailable storage leaves legacy selection unchanged and copy available");
      return;
    }
    await chosen.locator(".gmark").click();
    await waitForCandidates(page,1);
    await chosen.locator('.gmark[aria-pressed="true"]').waitFor();
    assert.match(await page.innerText("#gtip"),/候选保存在当前浏览器/);
    const stored=await persisted();
    assert.equal(stored.length,1);
    assert.match(stored[0],/^(pid|row):/);
    await page.reload();
    await page.fill("#gpw",pw);
    await page.click("#gbtn");
    await page.waitForSelector("#gbody tr");
    await page.click("#gshort");
    assert.equal(await page.locator("#gbody tr").count(),1);
    assert.equal(await page.locator("#gbody tr td").first().evaluate(td=>td.firstChild.textContent),chosenTitle);
    const pick=page.locator(".transfer").first();
    const uri=new URL(await pick.getAttribute("href"));
    const [tab]=await Promise.all([page.context().waitForEvent("page"),pick.click()]);
    await tab.waitForLoadState();
    assert(uri.origin==="http://127.0.0.1:8799"&&uri.pathname==="/studio"&&uri.hash.startsWith("#pick="));
    const payload=JSON.parse(decodeURIComponent(uri.hash.slice(6)));
    assert(payload.name.length>0&&payload.name.length<=60&&payload.source.length<=1200);
    const goods=JSON.parse(fs.readFileSync(path.resolve(__dirname,"../../../30_数据/选品数据/llf_goods_all.json"),"utf8"));
    const snapshot=payload.source.match(/选品库快照 (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)，第 (\d+) 条/);
    assert(snapshot,"Handoff must include the snapshot version and original row number");
    const sourceRow=goods[Number(snapshot[2])-1];
    assert.equal(sourceRow[0],chosenTitle);
    assert(payload.source.includes("来源商品编号："+sourceRow[10]));
    assert(payload.source.includes("已售："+(sourceRow[9]==="approximate"?"约 ":"")+Number(sourceRow[4])));
    if(live){
      await tab.waitForSelector('dialog[open] [name="source"]',{timeout:4000});
      assert((await tab.inputValue('[name="source"]'))===payload.source);
      assert((await tab.inputValue('[name="name"]'))===payload.name);
      assert(new URL(tab.url()).hash==="");
      console.log("Real local studio form pre-filled OK, no write");
    }else assert(uri.href===tab.url());
    await tab.close();
    await page.evaluate(()=>Object.defineProperty(navigator,"clipboard",{value:{writeText:()=>Promise.reject(Error())}}));
    await page.locator(".gcopy").first().click();
    assert((await page.inputValue(".gactions textarea"))===payload.source);
    await page.click("#gshort");
    const missing=goods.find(row=>row[4]==null && row[0].trim() && goods.filter(other=>other[0]===row[0]).length===1);
    assert(missing,"The real preview fixture should include a row with missing sales");
    await page.fill("#gq",missing[0]);
    const unknown=page.locator("#gbody tr").filter({has:page.locator('[data-label="已售"].gunknown')}).first();
    assert.equal(await unknown.locator('[data-label="已售"]').innerText(),"未知");
    const missingUri=new URL(await unknown.locator(".transfer").getAttribute("href"));
    const missingPayload=JSON.parse(decodeURIComponent(missingUri.hash.slice(6)));
    assert(missingPayload.source.includes("来源商品编号："+missing[10]));
    assert(missingPayload.source.includes("已售：未知"));
    await page.fill("#gmin","0");
    assert.equal(await page.locator("#gbody .gunknown").count(),0);
    await page.fill("#gq","");
    await page.fill("#gmin","100");
    await page.fill("#gmax","10000");
    const rows=await page.locator("#gbody tr").evaluateAll(nodes=>nodes.map(n=>Array.from(n.cells,c=>Number(c.textContent.replace(/^约\s*/,"").replaceAll(",",""))).slice(4)));
    assert(rows.length>0 && rows.every(([sold,fans])=>sold>=100&&fans<=10000));
    await page.click(".brand");
    await page.click(".shelves a");
    await page.waitForSelector("#gbody .gmark");
    assert.equal(await page.inputValue("#gmin"),"100");
    await page.fill("#gq","No-match-1ff33b22");
    assert.equal(await page.innerText("#ginfo"),"0 条结果");
    await page.click("#greset");
    await page.fill("#gmin","0");
    await page.selectOption("#gs","3");
    await page.click("#gnext");
    assert.match(await page.innerText("#ginfo"),/第 2 /);
    const allPage=await page.innerText("#ginfo");
    const second=page.locator("#gbody tr").filter({has:page.locator('.gmark[aria-pressed="false"]')}).first();
    const secondPick=await second.locator(".transfer").getAttribute("href");
    const secondId=await second.locator(".gactions").getAttribute("data-key");
    await second.locator(".gmark").click();
    await waitForCandidates(page,2);
    await page.locator(`[data-key=${JSON.stringify(secondId)}] .gmark[aria-pressed="true"]`).waitFor();
    await page.click("#gshort");
    assert.equal(await page.locator(".gtools").isVisible(),false);
    assert.match(await page.innerText("#gtip"),/显示全部候选/);
    assert.match(await page.innerText("#gstat"),/已加入 2 个候选/);
    assert.deepEqual(await page.locator(".transfer").evaluateAll(links=>links.map(a=>a.href)),[uri.href,secondPick]);
    await page.selectOption("#gshortsort","5");
    await page.click("#gshort");
    assert.equal(await page.inputValue("#gs"),"3");
    assert.equal(await page.inputValue("#gmin"),"0");
    assert.equal(await page.innerText("#ginfo"),allPage);
    await page.fill("#gq","No-match-1ff33b22");
    assert.equal(await page.innerText("#ginfo"),"0 条结果");
    await page.click("#gshort");
    assert.equal(await page.locator(".transfer").count(),2);
    assert.equal(await page.inputValue("#gshortsort"),"5");
    const remove=page.locator("#gbody tr").filter({has:page.locator('.transfer').filter({visible:true})})
      .filter({has:page.locator(".transfer").and(page.locator(`[href=${JSON.stringify(secondPick)}]`))}).locator(".gmark");
    await remove.click();
    await waitForCandidates(page,1);
    await remove.waitFor({state:"detached"});
    assert.equal(await page.locator(".transfer").count(),1);
    assert.equal(await page.locator(".transfer").first().getAttribute("href"),uri.href);
    assert.equal(await page.evaluate(()=>document.activeElement.textContent),"移出候选");
    await page.click("#gshort");
    assert.equal(await page.inputValue("#gq"),"No-match-1ff33b22");
    assert.equal(await page.innerText("#ginfo"),"0 条结果");
    await page.click("#greset");await page.click("#gnext");
    await page.setViewportSize({width:375,height:812});
    const checkWidth=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await checkWidth();
    assert(await page.evaluate(()=>document.querySelector(".gtable").scrollWidth<=innerWidth));
    await page.locator(".gactions").last().scrollIntoViewIfNeeded();
    await page.click("#go-up");await page.waitForFunction(()=>scrollY===0);
    await page.click("#lookup");await page.fill("#finder input","手册");
    const entries=page.locator("#finder section button");
    console.log("manual results",await entries.count());
    assert((await entries.count())>10);
    await entries.last().click();
    await page.waitForFunction(()=>location.hash.startsWith("#/b/doc"));
    await checkWidth();
    await page.click(".brand");await checkWidth();
    const unavailable=["row:"+snapshot[1]+":0","pid:missing-from-snapshot-test"];
    const legacyChoice=[stored[0],...unavailable];
    await page.evaluate(accessIds,{dbName,ids:legacyChoice});
    await page.reload();
    await page.fill("#gpw",pw);
    await page.click("#gbtn");
    await page.click(".shelves a");
    await page.waitForSelector("#gbody .gmark");
    assert.deepEqual(await persisted(),legacyChoice,"Opening a new snapshot must preserve saved candidate identifiers");
    assert.match(await page.innerText("#gtip"),/有 2 个候选在当前快照中无法定位/);
    assert.equal(await page.locator("#gshortclear").isVisible(),false);
    await page.click("#gshort");
    assert.equal(await page.locator(".transfer").count(),1);
    assert.equal(await page.locator(".transfer").first().getAttribute("href"),uri.href);
    await page.locator(".gmark").click();
    await waitForCandidates(page,2);
    await page.getByText("当前快照中没有可显示的候选", {exact:false}).waitFor();
    assert.equal(await page.locator(".transfer").count(),0);
    assert.match(await page.innerText("#gbody"),/当前快照中没有可显示的候选/);
    assert.deepEqual(await persisted(),unavailable,"Removing a visible candidate must preserve unresolved identifiers");
    assert.equal(await page.evaluate(()=>document.activeElement.id),"gshort");
    await page.click("#gshort");
    await page.locator(".transfer").and(page.locator(`[href=${JSON.stringify(uri.href)}]`))
      .locator("..").locator(".gmark").click();
    await waitForCandidates(page,3);
    await page.waitForFunction(()=>document.querySelector("#gshort").textContent.endsWith("（1）"));
    await page.click("#gshort");
    page.once("dialog",dialog=>dialog.dismiss());
    await page.click("#gshortclear");
    assert.deepEqual(await persisted(),[...unavailable,stored[0]]);
    page.once("dialog",dialog=>dialog.accept());
    await page.click("#gshortclear");
    await waitForCandidates(page,1);
    await page.locator("#gshortclear").waitFor({state:"hidden"});
    assert.deepEqual(await persisted(),[stored[0]],"Cleanup must preserve candidates visible in this snapshot");
    assert.equal(await page.locator(".transfer").first().getAttribute("href"),uri.href);
    assert.equal(await page.locator("#gshortclear").isVisible(),false);
    assert.equal(await page.evaluate(()=>document.activeElement.id),"gshort");
    const another=await page.context().newPage();
    another.on("pageerror",e=>errors.push(e.name));
    await another.goto(pathToFileURL(preview).href);
    await another.fill("#gpw",pw);
    await another.click("#gbtn");
    await another.click(".shelves a");
    await another.waitForSelector("#gbody .gmark");
    await page.click("#gshort");
    const secondMark="#gbody tr:nth-child(2) .gmark";
    await another.locator("#gq").focus();
    await page.locator(secondMark).click();
    await another.waitForSelector(secondMark+'[aria-pressed="true"]');
    assert.equal(await another.evaluate(()=>document.activeElement.id),"gq");
    await another.locator("#gbody tr").nth(2).locator(".gmark").click();
    await waitForCandidates(page,3);
    const combined=await persisted();
    assert.equal(combined.length,3,"Adding candidates from two tabs must preserve both selections");
    assert.equal(combined[0],stored[0]);
    await page.click("#gshort");
    const original=page.locator(".gactions").filter({has:page.locator(`[href=${JSON.stringify(uri.href)}]`)});
    await page.evaluate(()=>Object.defineProperty(navigator,"clipboard",{value:{writeText:()=>Promise.reject(Error())}}));
    await original.locator(".gcopy").click();
    await original.locator("textarea").focus();
    const summary=await original.locator("textarea").inputValue();
    await another.locator(secondMark).click();
    await another.waitForSelector(secondMark+'[aria-pressed="false"]');
    await page.waitForFunction(()=>document.querySelectorAll(".transfer").length===2);
    assert.equal(await original.locator("textarea").inputValue(),summary);
    assert.equal(await original.locator("textarea").evaluate(el=>document.activeElement===el),true);
    await another.locator(".gactions").filter({has:another.locator(`[href=${JSON.stringify(uri.href)}]`)}).locator(".gmark").click();
    await page.waitForFunction(()=>document.querySelectorAll(".transfer").length===1);
    assert.equal(await page.evaluate(()=>document.activeElement.id),"gshort");
    // Hold a readwrite transaction until both tabs have requested their own writes.
    await page.click("#gshort");
    const firstMark="#gbody tr:first-child .gmark";
    const beforeRace=await persisted();
    const firstKey=await page.locator(firstMark).evaluate(btn=>btn.closest(".gactions").dataset.key);
    const secondKey=await another.locator(secondMark).evaluate(btn=>btn.closest(".gactions").dataset.key);
    assert.equal(beforeRace.length,1,"The two queued changes must start with only one saved candidate");
    assert.equal(new Set([...beforeRace,firstKey,secondKey]).size,3,"The two tabs must add distinct unsaved candidates");
    assert.equal(await page.locator(firstMark).getAttribute("aria-pressed"),"false");
    assert.equal(await another.locator(secondMark).getAttribute("aria-pressed"),"false");
    const counters=await Promise.all([page,another].map(tab=>tab.evaluate(()=>window.countCandidateWrites)));
    await page.evaluate(dbName=>new Promise((resolve,reject)=>{
      const request=indexedDB.open(dbName);
      request.onerror=()=>reject(request.error);
      request.onsuccess=()=>{
        const db=request.result,tx=db.transaction("selection","readwrite"),store=tx.objectStore("selection");
        tx.oncomplete=()=>db.close();
        tx.onabort=()=>{db.close();reject(tx.error);};
        const timeout=performance.now()+7000;
        let released=false,ready=false;
        window.releaseTestTransaction=()=>{released=true;};
        function read(){
          store.get("ids").onsuccess=()=>{
            if(!ready){ready=true;resolve();}
            if(!released&&performance.now()<timeout)read();
          };
        }
        read();
      };
    }),dbName);
    try{
      await Promise.all([page.locator(firstMark).click(),another.locator(secondMark).click()]);
      await Promise.all([page,another].map((tab,index)=>tab.waitForFunction(
        count=>window.countCandidateWrites>count,countFor(index))));
    }finally{
      await page.evaluate(()=>window.releaseTestTransaction());
    }
    function countFor(index){return counters[index]+(index===0?1:0);}
    await waitForCandidates(page,3);
    const beforeReload=await persisted();
    assert.deepEqual(new Set(beforeReload),new Set([...beforeRace,firstKey,secondKey]));
    await another.close();
    await page.reload();
    await page.fill("#gpw",pw);
    await page.click("#gbtn");
    await page.waitForSelector("#gbody .gmark");
    await page.click("#gshort");
    assert.equal(await page.locator(".transfer").count(),3);
    assert.deepEqual(await persisted(),beforeReload);
    await checkWidth();
    // A fresh browser gets the previous saved list exactly once, even after removals.
    const migrationContext=await browser.newContext();
    try{
      await migrationContext.route(/^https?:/,route=>route.abort());
      const legacy=await migrationContext.newPage();
      legacy.setDefaultTimeout(5000);
      await legacy.goto(pathToFileURL(preview).href);
      await legacy.evaluate(({legacyKey,legacyChoice})=>{
        localStorage.setItem(legacyKey,JSON.stringify(legacyChoice));
      },{legacyKey,legacyChoice});
      await legacy.fill("#gpw",pw);
      await legacy.click("#gbtn");
      await legacy.click(".shelves a");
      await legacy.getByText(/有 2 个候选在当前快照中无法定位/).waitFor();
      assert.deepEqual(await persisted(legacy),legacyChoice);
      await legacy.click("#gshort");
      legacy.once("dialog",dialog=>dialog.accept());
      await legacy.click("#gshortclear");
      await legacy.locator("#gshortclear").waitFor({state:"hidden"});
      await legacy.locator(".gmark").click();
      await waitForCandidates(legacy,0);
      assert.deepEqual(await legacy.evaluate(key=>JSON.parse(localStorage.getItem(key)),legacyKey),legacyChoice);
      await legacy.reload();
      await legacy.fill("#gpw",pw);
      await legacy.click("#gbtn");
      await legacy.click("#gshort");
      await legacy.getByText(/还没有候选/).waitFor();
      assert.equal(await legacy.locator(".transfer").count(),0);
      assert.deepEqual(await persisted(legacy),[]);
    }finally{await migrationContext.close();}
    assert.deepEqual(localWrites,[]);
    assert.deepEqual(errors,[]);
    console.log("Local handoff, independent shortlist, cross-tab selections, preserved unresolved candidates and confirmed cleanup, restored catalog filters and page, snapshot provenance, sales accuracy, copy fallback, chapter search, mobile width OK");
  }finally{await browser.close()}
})().catch(e=>{console.error(e.name,e.message.split("\n")[0],e.stack.split("\n").filter(s=>s.includes("check_preview.cjs")));process.exitCode=1});

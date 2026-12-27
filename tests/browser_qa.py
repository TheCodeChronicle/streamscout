import json, os, re, unittest
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE=os.getenv("STREAMSCOUT_URL","http://127.0.0.1:8765")
class BrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p=sync_playwright().start()
        cls.browser=getattr(cls.p,os.getenv("BROWSER","chromium")).launch()
    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.p.stop()
    def setUp(self):
        self.context=self.browser.new_context(viewport={"width":390,"height":844})
        self.page=self.context.new_page()
        self.errors=[]
        self.page.on("pageerror",lambda err:self.errors.append(str(err)))
        # External artwork services are not required for deterministic UI testing.
        self.context.route("**/*",lambda route:route.continue_() if route.request.url.startswith(BASE+"/") else route.abort())
        self.page.goto(BASE+"/",wait_until="domcontentloaded")
        self.page.locator("#cnt").wait_for()
    def tearDown(self):
        self.context.close()
        self.assertEqual(self.errors,[])
    def test_database_and_search(self):
        data=json.loads(Path("releases.json").read_text())
        self.assertEqual(self.page.evaluate("BASE.titles.length"),len(data["titles"]))
        self.page.locator("#t-tbd").click()
        self.page.locator("#q").fill("zzzz-no-such-release-zzzz")
        self.assertEqual(self.page.locator("#list .card").count(),0)
        self.page.locator("#clr").click()
        self.assertGreater(self.page.locator("#list .card").count(),0)
    def test_language_theme_and_filter(self):
        self.page.locator("#lang45").click()
        self.assertEqual(self.page.locator("html").get_attribute("lang"),"es")
        self.assertEqual(self.page.locator("#t-cal").inner_text(),"Calendario de estrenos")
        self.page.locator("#ft").select_option("Movie")
        self.page.locator("#theme45").click()
        self.assertEqual(self.page.locator("html").get_attribute("data-theme"),"light")
        self.page.reload(wait_until="domcontentloaded")
        self.assertEqual(self.page.locator("html").get_attribute("lang"),"es")
        self.assertEqual(self.page.locator("html").get_attribute("data-theme"),"light")
        self.page.locator("#lang45").click()
        self.assertEqual(self.page.locator("#t-cal").inner_text(),"Release Calendar")
    def test_calculator(self):
        self.page.locator("#budgetToggle41").click()
        self.page.locator("#budgetAdd41").click()
        self.page.locator("#budgetRows41 input[type=number]").first.fill("10")
        self.page.locator("#budgetAdd41").click()
        self.page.locator("#budgetRows41 input[type=number]").nth(1).fill("60")
        self.page.locator("#budgetRows41 select").nth(1).select_option("year")
        self.assertEqual(self.page.locator("#budgetMonth41").inner_text(),"$15.00")
        self.assertEqual(self.page.locator("#budgetYear41").inner_text(),"$180.00")
        self.page.locator("#budgetAlt41").fill("12")
        self.assertIn("$36.00",self.page.locator("#budgetDiff41").inner_text())
    def test_watchlist(self):
        self.page.locator("#t-tbd").click()
        self.page.locator("#list .hd").first.click()
        self.page.locator("#list .card.open [data-w]").click()
        self.page.locator("#t-wl").click()
        self.assertEqual(self.page.locator("#list .card").count(),1)
    def test_premiere_policy_and_cache(self):
        self.assertIn("First releases only",self.page.locator(".premierePolicy").inner_text())
        result=self.page.evaluate("""() => {
          const first=BASE.titles[0];
          const old={...first,id:'test-cross-platform',s:first.s==='Netflix'?'Hulu':'Netflix',d:'2029-01-01'};
          const licensed={...first,id:'test-licensed',t:'Old catalog title',kind:'Licensed'};
          localStorage.setItem(STORE,JSON.stringify({...BASE,titles:[old,licensed,...BASE.titles]}));
          const redirect=Object.keys(BASE.premiereRedirects||{})[0];
          localStorage.setItem('ss_wl',JSON.stringify({[redirect]:1}));
          return {id:first.id,target:BASE.premiereRedirects[redirect]};
        }""")
        self.page.reload(wait_until="domcontentloaded")
        self.assertTrue(self.page.evaluate("id => DB.titles.some(x=>x.id===id)",result["id"]))
        self.assertFalse(self.page.evaluate("DB.titles.some(x=>x.id==='test-cross-platform'||x.kind==='Licensed')"))
        self.assertTrue(self.page.evaluate("id => wl[id]===1",result["target"]))
    def test_forgiving_search_and_evidence_badge(self):
        r=self.page.evaluate("""()=>{const x={t:'Pokémon Neuromancer',syn:'',s:'Apple TV',genre:'',d:'2027-01-22',cast:['Example Actor']};
          const e={scope:'first-us-streaming',originalService:'Apple TV',originalDate:'2027-01-22',verifiedOn:'2026-01-01',sourceName:'n',sourceUrl:'https://example.com/a'};
          return [searchHit(x,'pokemon'),searchHit(x,'neuromancre'),searchHit(x,'neuromancer pokemon'),searchHit(x,'example actor'),searchHit(x,'zzzzzz'),premiereVerified(x),premiereVerified({...x,premiereEvidence:e}),premiereVerified({...x,d:'2027-02-01',premiereEvidence:e})]}""")
        self.assertEqual(r,[True,True,True,True,False,False,True,False])
    def test_evidence_survives_stale_cache(self):
        result=self.page.evaluate("""()=>{const row=BASE.titles.find(x=>premiereVerified(x));const c=JSON.parse(JSON.stringify(BASE));c.titles.forEach(x=>delete x.premiereEvidence);localStorage.setItem(STORE,JSON.stringify(c));return row.id}""")
        self.page.reload(wait_until="domcontentloaded")
        self.assertTrue(self.page.evaluate("id=>premiereVerified(DB.titles.find(x=>x.id===id))",result))
    def test_premium_artwork_placeholder(self):
        result=self.page.evaluate("""()=>{const x={id:'test-art',t:'A long example title for responsive artwork',s:'Disney+',genre:'Animation',type:'Series'};const holder=document.createElement('div');holder.innerHTML=poster(x);return [holder.querySelector('.art46 b').textContent,holder.querySelector('.artPending46').textContent,!!holder.querySelector('svg'),holder.querySelector('.art46').dataset.long]}""")
        self.assertEqual(result,["A long example title for responsive artwork","Official artwork pending",True,"true"])
        self.page.locator("#lang45").click()
        self.assertIn("Arte oficial pendiente",self.page.evaluate("fallbackArt46({t:'Example',s:'Netflix',type:'Series'})"))
    def test_premiere_evidence_filter(self):
        result=self.page.evaluate("""()=>{const e=document.getElementById('evidence47');e.value='recorded';const yes=list();e.value='missing';const no=list();e.value='';const all=list();return [yes.every(premiereVerified),no.every(x=>!premiereVerified(x)),yes.length+no.length===all.length]}""")
        self.assertEqual(result,[True,True,True])
        self.page.locator("#evidence47").select_option("recorded")
        self.page.locator("#clr").click()
        self.assertEqual(self.page.locator("#evidence47").input_value(),"")
    def test_mobile_and_desktop_width(self):
        for width in (320,390,768,1440):
            self.page.set_viewport_size({"width":width,"height":844})
            self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"),width+2)
if __name__=="__main__": unittest.main()

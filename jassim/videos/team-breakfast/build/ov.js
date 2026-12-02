const {chromium}=require('playwright');
const S=[
 ['ov1','<div class="hook"><b>المدير</b> طلب ريوق…<br>وهذا اللي صار 😂</div>'],
 ['ov2','<div class="sub"><div class="nm">بوخلف</div><div class="tx">لحظة! محد يمد إيده…<br>قبل لا أدقق على البلاليط</div></div>'],
 ['ov3','<div class="sub"><div class="nm">الزتني</div><div class="tx">استنوا! أبي أكتب كابشن<br>للصحن أول</div></div>'],
 ['ov4','<div class="sub"><div class="nm">خوخه</div><div class="tx">ثواني… أصور الكرك<br>سلو موشن</div></div>'],
 ['ov5','<div class="sub"><div class="nm">أحمد</div><div class="tx">يا جماعة… ريوق خلّص!<br>أنا أكل كله</div></div>'],
 ['ov6','<div class="end">فريق <b>JLab</b>…<br>كل واحد مبدع بطريقته 😂</div>']];
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/ov.html');await p.evaluate(()=>document.fonts.ready);
for(const [n,h] of S){await p.evaluate(h=>document.getElementById('c').innerHTML=h,h);await p.waitForTimeout(200);
await p.screenshot({path:__dirname+'/'+n+'.png',omitBackground:true});}await b.close()})();

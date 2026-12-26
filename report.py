from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
c=Canvas('memo.pdf',pagesize=(600,800))
c.setTitle('Tomato Boost | CFO decision memo')
navy='#123938';red='#bb412a';green='#147469';grey='#486361'
def text(x,y,s,n=11,b=False,color=navy):
 c.setFillColor(color);c.setFont('Helvetica-Bold' if b else 'Helvetica',n);c.drawString(x,800-y,s)
def box(x,y,w,h,color):
 c.setFillColor(color);c.rect(x,800-y-h,w,h,stroke=0,fill=1)
def para(y,s):
 for l in simpleSplit(s,'Helvetica',11.5,500):
  text(46,y,l,11.5);y+=16
def page(i,t):
 text(46,44,'TOMATO   /   BOOST     +     CFO MEMO',10,True,red);text(438,44,'06 APR - 04 OCT 2026',10,True)
 box(46,60,508,1,grey);text(46,102,t,25,True)
 box(46,750,508,1,grey);text(46,773,'Source   /   Tomato Ads v1     |     Delivered item value, INR     |     IST',9,False,grey);text(518,773,f'0{i} / 02',9,True)
page(1,'Retire the 3x sales promise')
para(132,'For each INR 1 spent during the early rollout, Boost received credit for INR 3.00 of sales. We estimate just INR 0.48 of additional citywide sales. The data still allow for zero lift.')
box(46,180,508,155,'#edf4ef')
for j,(k,v) in enumerate([('Full period attribution',3.124),('Early attribution',3.004),('Early incremental',.484)]):
 y=212+j*42;text(59,y,k,11,True);box(251,y-11,v*73,13,green if j<2 else red);text(492,y,f'{v:.2f}x',12,True)
box(251,195,1,110,navy);box(208,290,157,1,navy)
for x in [208,365]:box(x,285,1,11,navy)
text(58,323,'Line shows the approximate 95% interval for incremental ROAS, -0.59x to 1.56x.',10)
text(46,368,'Why the numbers differ',16,True)
para(392,'Over six months, 411 advertisers paid INR 7.77m. Last-click attribution links INR 24.29m to Boost, including customers who may already have intended to order. It can count sales shifted away from competitors. The rollout captures the net effect across restaurants.')
text(46,470,'What the rollout can tell us',16,True)
para(494,'Compare the change in four June launch cities with five cities still waiting for July 27. Across eight weeks after June 1, estimated lift was 1,891 orders (95% interval -995 to 4,778) and INR 0.92m of GMV on INR 1.91m spend. Attribution counted 10,236 orders. The gap cannot identify which individual orders would have happened anyway.')
para(576,'Pre-launch orders averaged 3,206 versus 3,182 per city-week. A placebo split halfway through the pre-period yielded +210 orders (interval -1,520 to 1,939). Just nine cities and possible local shocks limit precision. This estimates launch effects, not individual seller returns.')
box(46,646,508,85,'#ffede4');text(58,667,'Decision   /   Freeze broad bid increases',12,True,red)
for j,s in enumerate(['Test lower CPC caps in randomized geographic holdouts. Separate new and repeat','buyers. Expand only where incremental contribution after variable costs covers spend.','Check competitor losses and total orders before claiming a return to restaurants.']):text(58,685+j*15,s,10.8)
c.showPage()
page(2,'Trace the Kolkata loss to checkout')
para(132,'In week 21 (24-30 August), Kolkata lost INR 396,176 of GMV, down 20.9%. National GMV rose 0.67%, masking the local incident. Investigate the Android UPI flow first.')
for i,row in enumerate([['Kolkata','Week 20','Week 21','GMV effect'],['Sessions','19,664','19,382','-27,176'],['Orders / session','17.01%','13.95%','-335,507'],['Order value','566.69','554.31','-33,493'],['GMV','1,895,020','1,498,844','-396,176']]):
 y=178+32*i
 if i%2==0:box(46,y,508,32,'#edf4ef')
 for x,v in zip([58,220,328,438],row):text(x,y+21,v,11,i in [0,4],red if i==2 else navy)
text(46,357,'Sequential substitution in table order. Conversion accounts for 85% of the drop.',10,False,grey)
text(46,400,'A sharp split within Android',16,True)
for j,(label,p,count) in enumerate([('UPI on 7.4.0',.64468,'606 / 940'),('UPI on other versions',.01544,'9 / 583'),('Other methods on 7.4.0',12/434,'12 / 434')]):
 y=432+j*26;text(46,y,label);box(192,y-10,310*p,11,red if not j else green);text(412,y,f'{p:.1%}',11,True);text(488,y,count,10)
para(515,'Using the other Android UPI failure rate implies 591 excess failures. If 96% of recovered payments delivered, at the failed baskets’ mean INR 589, about 568 orders and INR 334k could have been saved. That is 84% of the decline, before retries or substitution.')
text(46,588,'Verify before assigning blame',16,True)
para(612,'Rain rose from 91 to 241 mm. It may explain some traffic loss, but the failure spike is specific to one payment and version. Version adoption and user mix may differ. GMV recovered to INR 1.84m in week 22. Logs are needed to separate an app defect from gateway routing.')
box(46,675,508,56,'#ffede4');text(58,695,'Payments team   /   Compare gateway codes and retry IDs for 24-29 August.',11,True,red)
text(58,715,'Canary a fix. Alert by version and method, and review failed-click credits with Finance.',10.8)
c.save()

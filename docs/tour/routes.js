/* Curated transport and tour references, checked 2026-12-10. No live availability. */
(function(root){
const ORDER=['jotr','deva','zion','brca','care','arch','cany','blca','meve','chcu','monument','antelope','horseshoe','grca','pefo','sedona'];
const TOURS=[
{id:'zion-bryce',name:'锡安与布莱斯 · 两日一夜',operator:'Incredible Adventures',kind:'shared',days:2,hub:'拉斯维加斯往返',covers:['zion','brca'],url:'https://incadventures.com/tour/bryce-zion-overnight-tour-2-days/',note:'适合把两个公园放在同一趟短途里。通常返回拉斯维加斯；不能默认中途离团前往圆顶礁。'},
{id:'max2',name:'锡安、大峡谷与羚羊谷 · 两日团',operator:'MaxTour',kind:'shared',days:2,hub:'拉斯维加斯往返',covers:['zion','grca','antelope','horseshoe'],url:'https://www.maxtour.co/tours/2-day-grand-canyon-antelope-canyon-tour/',note:'含一晚住宿；锡安是短停，大峡谷为南缘。羚羊谷票及非居民公园费等是否另收，按订单核对。'},
{id:'max3',name:'经典峡谷环线 · 三日团',operator:'MaxTour',kind:'shared',days:3,hub:'拉斯维加斯往返',covers:['zion','brca','monument','grca','antelope','horseshoe'],url:'https://www.maxtour.co/tours/',note:'覆盖景点多，连续乘车时间较长。纪念碑谷车游、羚羊谷票等是否另付，核对所选产品。'},
{id:'grand12',name:'Grand Circle Experience · 十二日小团',operator:'Southwest Adventure Tours',kind:'shared',days:12,hub:'拉斯维加斯往返',covers:['zion','brca','care','arch','cany','meve','monument','grca','antelope','horseshoe'],url:'https://www.southwestadventuretours.com/tours/grand-circle-experience-tours-grand-canyon-national-park/',note:'包含酒店和团车。大峡谷产品页写北缘，必须让运营商确认出发日实际安排；不含Chaco、死亡谷或约书亚树。'},
{id:'death',name:'死亡谷 · 一日接送团',operator:'Bindlestiff Tours',kind:'shared',days:1,hub:'拉斯维加斯往返',covers:['deva'],url:'https://bindlestifftours.com/tours/death-valley-tours-day/',note:'官网目前列周日、周三、周五发团，指定范围酒店接送。高温或道路限制时停靠点可能调整。'},
{id:'joshua',name:'约书亚树 · Hummer观景团',operator:'Adventure Hummer',kind:'shared',days:1,hub:'棕榈泉固定集合点往返',covers:['jotr'],url:'https://adventurehummer.com/faqs/',note:'公共团有棕榈泉市区集合点，不默认到每家酒店接客。具体入园票包含范围须核对。'},
{id:'redjeep',name:'约书亚树 · 私人徒步观景团',operator:'Red Jeep Tours',kind:'private',days:1,hub:'大棕榈泉地区接送',covers:['jotr'],url:'https://www.red-jeep.com/joshua-tree/joshua-tree-national-park-tour/',note:'官网列约6小时，提供大棕榈泉地区接送，可按团队情况调整步行。'},
{id:'arches',name:'拱门国家公园 · 上午观景团',operator:'Moab Adventure Center',kind:'shared',days:.5,hub:'Moab往返',covers:['arch'],url:'https://www.moabadventurecenter.com/tours/arches-national-park-tour-morning-adventure',note:'可申请酒店接送。以观景和短步行为主，不默认徒步到精致拱门脚下。'},
{id:'canyonlands',name:'天空之岛与死马点 · 私人一日团',operator:'Sand & Stars Touring',kind:'private',days:1,hub:'Moab酒店接送',covers:['cany'],url:'https://sandandstars.com/tours/isky.html',note:'6或8小时选项，覆盖Mesa Arch、Grand View Point等；不是峡谷地全部分区。'},
{id:'mesa',name:'Mesa Verde Discovery Tour',operator:'Mild to Wild',kind:'shared',days:1,hub:'Durango接送选项需确认',covers:['meve'],url:'https://mild2wildrafting.com/adventures/mesa-verde-tours/mesa-verde-discovery-tour',note:'完整日产品含Cliff Palace导览预约的选项；注意有些产品在Mancos集合。住宅导览季节性运营。'},
{id:'chaco',name:'Chaco文化遗址 · 专业导览',operator:'Journey Into the Past Tours',kind:'custom',days:1,hub:'Farmington / Bloomfield接送待确认',covers:['chcu'],url:'https://farmingtonnm.org/listings/journey-into-the-past-tours',note:'旅游局说明含交通和午餐，可定制。当前北侧道路受损，需确认南侧进园路线及接送地址。'},
{id:'monument',name:'纪念碑谷 · 纳瓦霍向导车游',operator:'部落公园获准运营商',kind:'custom',days:.5,hub:'游客中心或附近指定集合点',covers:['monument'],url:'https://navajonationparks.org/guided-tour-operators/monument-valley-tour-operators/',note:'谷内约2-3小时产品很多，通常不含拉斯维加斯、Farmington或Page远程接送。是否拼团依运营商。'},
{id:'antelope',name:'上羚羊谷 · 获准向导游览',operator:'Navajo Tours',kind:'shared',days:.5,hub:'Page附近指定集合点',covers:['antelope'],url:'https://navajotours.com/tour-packages/',note:'上谷与下谷是不同产品。确认集合位置、预约时区和Page市内接送；不要把入谷导览当成城际交通。'},
{id:'petrified',name:'石化林 · 私人一日探访',operator:'Dynamic Journey Tours',kind:'private',days:1,hub:'Sedona / Flagstaff接送',covers:['pefo'],url:'https://www.dynamicjourneytours.com/service-page/petrified-forest-adventure/',note:'目前为私人团，可在Flagstaff沿途接送；确认最终返回地址及总时长。'},
{id:'sedona',name:'塞多纳 · 免费步道接驳',operator:'Sedona Shuttle',kind:'transit',days:1,hub:'塞多纳指定Park & Ride',covers:['sedona'],url:'https://sedonashuttle.com/how-to-ride/',note:'这是公共接驳，不是导览团。仅覆盖指定步道，运营日、末班和城内衔接需核对。'}
];
const UTAH='https://www.southwestadventuretours.com/custom-tours/';
const LEG={
'jotr|deva':{title:'棕榈泉至拉斯维加斯',text:'预留1个交通日，按日期比较PSP至LAS机票及中转；死亡谷另参加拉斯维加斯往返团。不假设存在直飞。',kind:'flight',url:'https://bindlestifftours.com/tours/death-valley-tours-day/',label:'死亡谷接送团'},
'deva|zion':{title:'拉斯维加斯至Springdale',text:'死亡谷团返回拉斯维加斯后，再参加锡安接送团或预订商业接送。若继续去布莱斯、圆顶礁，建议整段定制。',kind:'custom',url:UTAH,label:'定制公园转场'},
'zion|brca':{title:'锡安至布莱斯',text:'两园可参加拉斯维加斯往返两日团；若下一站继续向东，须另约司机并确认异地结束，不默认允许中途离团。',kind:'custom',url:TOURS[0].url,label:'查看两园团'},
'brca|care':{title:'布莱斯至Torrey／圆顶礁',text:'建议司机沿12号景观公路送至Torrey，并包含沿途观景；未核实可直接衔接景点的固定公共班车。',kind:'custom',url:UTAH,label:'询价定制接送'},
'care|arch':{title:'Torrey至Moab',text:'上午游圆顶礁，下午安排车辆送Moab。到Moab后可分别参加拱门、峡谷地当地团。',kind:'custom',url:UTAH,label:'询价跨公园线路'},
'care|cany':{title:'Torrey至Moab',text:'预约司机送至Moab；峡谷地天空之岛从Moab参加含酒店接送的导览。',kind:'custom',url:UTAH,label:'定制接送'},
'arch|cany':{title:'同住Moab，不必搬酒店',text:'分两天参加当地团，均返回Moab。园区之间没有可直接串游的常规观光公交。',kind:'tour',url:'https://sandandstars.com/tours/isky.html',label:'天空之岛当地团'},
'cany|blca':{title:'Moab经Grand Junction至Montrose',text:'预约Moab Express至Grand Junction，再衔接Bustang Outrider到Montrose。机场与市区站点不同，必须留转乘时间；黑峡谷另约往返车辆。',kind:'transit',url:'https://moabexpress.com/grand-junction-airport-shuttle/',label:'Moab城际接送'},
'arch|blca':{title:'Moab至Montrose',text:'Moab Express接送至Grand Junction，再搭Bustang Outrider到Montrose；黑峡谷游览另约车辆。班次接不上时增加一晚。',kind:'transit',url:'https://ridebustang.com/routes/durango-grand-junction/',label:'Bustang官方线路'},
'blca|meve':{title:'Montrose至Durango',text:'搭Bustang Outrider南行，预留完整交通日；抵达Durango后另参加梅萨维德一日团。巴士不进入公园。',kind:'transit',url:'https://ridebustang.com/routes/durango-grand-junction/',label:'Bustang班次与站点'},
'meve|chcu':{title:'Durango至Farmington／Bloomfield',text:'按日期核对城际交通；没有合适班次时预约私人接送。Chaco导览需单独确认接送地点，不假设每天有机场或酒店接驳。',kind:'custom',url:'https://farmingtonnm.org/listings/journey-into-the-past-tours',label:'Chaco含交通导览'},
'chcu|monument':{title:'Farmington至纪念碑谷',text:'需要预约跨城车辆或整段定制团；抵达后另参加纳瓦霍向导车游。建议附近住一晚。',kind:'custom',url:UTAH,label:'询价多日定制'},
'monument|antelope':{title:'纪念碑谷至Page',text:'预约私人接送至Page，羚羊谷另按预约时间跟获准向导入谷。纪念碑谷谷内车游不包含这段转场。',kind:'custom',url:'https://navajotours.com/tour-packages/',label:'上羚羊谷导览'},
'monument|horseshoe':{title:'纪念碑谷至Page',text:'预约私人接送，入住Page后再安排马蹄湾；不要在US89路边临时上下车。',kind:'custom',url:'https://horseshoebend.co/',label:'马蹄湾官方交通规则'},
'antelope|horseshoe':{title:'同住Page，可安排同一天',text:'预订含两处接送的组合团，或分别安排市内车辆；确认羚羊谷预约时区，马蹄湾需步行往返约2.4公里。',kind:'tour',url:'https://horseshoebend.co/',label:'停车与开放时间'},
'horseshoe|grca':{title:'Page至大峡谷南缘',text:'预约单程司机／定制团，可按道路情况从Desert View方向游览。优先在南缘住一晚，再用园内巴士和步道游览。',kind:'custom',url:UTAH,label:'询价单程观景转场'},
'antelope|grca':{title:'Page至大峡谷南缘',text:'预约单程接送或参加明确包含南缘的多日团。到达后园内接驳不等于Page往返接驳。',kind:'custom',url:TOURS[1].url,label:'比较拉斯维加斯往返团'},
'grca|pefo':{title:'大峡谷南缘经Flagstaff至石化林',text:'先预约Groome南缘至Flagstaff接驳，在Flagstaff住宿；第二天参加石化林私人一日团并返回。',kind:'transit',url:'https://groometransportation.com/grand-canyon/',label:'南缘至Flagstaff接驳'},
'pefo|sedona':{title:'Flagstaff至Sedona',text:'石化林团返回Flagstaff后，另预约私人接送至Sedona。Groome自2026年10月1日起停开这段服务，不能按旧班次衔接。',kind:'custom',url:'https://groometransportation.com/flagstaff-faq/',label:'Groome停运说明'},
'grca|sedona':{title:'大峡谷南缘至Sedona',text:'可先搭Groome至Flagstaff，再预约私人接送到Sedona；或询价南缘至Sedona直送。Flagstaff至Sedona的原Groome班车已停。',kind:'custom',url:'https://groometransportation.com/flagstaff-faq/',label:'核对接驳变化'},
'cany|meve':{title:'Moab至Durango／Cortez',text:'可询价Moab至Durango的季节性商业接送，再参加梅萨维德当地团；不是随到随走的公交。',kind:'custom',url:'https://hermosatours.net/moab-shuttles.html',label:'询价Moab至Durango接送'}
};
function sortStops(parks){return [...parks].sort((a,b)=>ORDER.indexOf(a.code)-ORDER.indexOf(b.code))}
function legFor(a,b){const key=a.code+'|'+b.code;if(LEG[key])return {...LEG[key]};if(a.hub===b.hub)return {title:'同一住宿基地：'+a.hub,text:'可住同一家酒店，分日参加含往返接送的当地团；具体集合点和行李要求以订单为准。',kind:'tour',url:a.official,label:'查看景点官方交通'};if(a.group==='utah'&&b.group==='utah')return {title:a.short+'至'+b.short,text:'建议预约含司机的犹他公园单程线路。所选点之间可能经过其他公园，但不默认包含游览或门票。',kind:'custom',url:UTAH,label:'询价犹他公园转场'};return {title:a.hub+' 至 '+b.hub,text:'这两个基地之间尚未核实可直接衔接的固定班车。按日期比较门户机场航班或预约私人接送；请先落实这段交通，再订不可退酒店。',kind:'custom',url:UTAH,label:'询价定制衔接'}}
function matches(parks,sharedOnly=false){let ids=new Set(parks.map(p=>p.code));return TOURS.map(t=>({...t,matched:t.covers.filter(x=>ids.has(x)),extras:t.covers.filter(x=>!ids.has(x))})).filter(t=>t.matched.length&&(!sharedOnly||t.kind==='shared'||t.kind==='transit')).sort((a,b)=>b.matched.length-a.matched.length||a.extras.length-b.extras.length||a.days-b.days)}
function estimate(parks){if(!parks.length)return {min:0,max:0};let all=matches(parks).find(t=>t.matched.length===parks.length&&t.kind==='shared');let local=parks.reduce((n,p)=>n+p.days,0);if(all&&all.days<=3)return {min:all.days,max:all.days+1,shortTour:all};if(parks.length===16)return {min:28,max:30};if(parks.length===1)return {min:Math.max(1,Math.ceil(local)),max:Math.max(2,Math.ceil(local)+1)};let stops=sortStops(parks),changes=stops.slice(1).filter((p,i)=>p.hub!==stops[i].hub).length;let min=Math.ceil(local+changes*.6+1);return {min,max:min+2}}
root.Trip={ORDER,TOURS,sortStops,legFor,matches,estimate};if(typeof module!=='undefined')module.exports=root.Trip;
})(typeof window==='undefined'?globalThis:window);

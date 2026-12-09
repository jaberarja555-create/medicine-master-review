/* Topic video lectures. Included inside the app IIFE in place of the old page-audio player. */
var VIDEO_TOPIC_MAP=Object.create(null),VIDEO_BY_TOPIC=Object.create(null),VIDEO_LECTURES=[];
var VIDEO_QUERY='',VIDEO_DIALOG=null,VIDEO_CURRENT=null,VIDEO_FOCUS=null;
var VIDEO_POS=stj('vpos')||{},VIDEO_SPEED=+(st('vspeed')||1);
if(typeof VIDEO_POS!=='object'||Array.isArray(VIDEO_POS))VIDEO_POS={};
if([.75,1,1.25,1.5,1.75,2].indexOf(VIDEO_SPEED)<0)VIDEO_SPEED=1;
(TOPICS||[]).forEach(function(t){if(t&&t.id&&t.p)VIDEO_TOPIC_MAP[t.id]=t});

function srrVideoText(ar,en){return typeof tr==='function'?tr(ar,en):(st('lang')==='en'?en:ar)}
function srrVideoURL(value,poster){
  if(typeof value!=='string'||!value.trim()||value.length>4096)return '';
  var source=value.trim();
  if(/[\u0000-\u001f\u007f\\]/.test(source)||/^\/\//.test(source))return '';
  if(/^https:\/\//i.test(source)){
    try{var url=new URL(source);if(url.protocol!=='https:'||url.username||url.password)return '';return url.href}catch(e){return ''}
  }
  if(/^[a-z][a-z\d+.-]*:/i.test(source)||source.charAt(0)==='/')return '';
  var path=source.split(/[?#]/)[0];
  try{path=decodeURIComponent(path)}catch(e){return ''}
  if(/[\\:\u0000-\u001f\u007f]/.test(path)||path.split('/').indexOf('..')>=0)return '';
  path=path.replace(/^\.\//,'');
  if(!(poster?/^(img|video)\//:/^video\//).test(path))return '';
  return source;
}
(Array.isArray(META.videos)?META.videos:[]).forEach(function(row){
  if(!row||typeof row.topic!=='string'||!VIDEO_TOPIC_MAP[row.topic])return;
  var source=srrVideoURL(row.src,false);if(!source)return;
  var topic=VIDEO_TOPIC_MAP[row.topic],published=typeof row.publishedAt==='string'?Date.parse(row.publishedAt):0;
  var item={topic:topic.id,src:source,title:typeof row.title==='string'&&row.title.trim()?row.title.trim():topic.title,
    poster:srrVideoURL(row.poster,true),duration:Number.isFinite(+row.duration)&&+row.duration>0?+row.duration:0,
    publishedAt:Number.isFinite(published)?published:0};
  var previous=VIDEO_BY_TOPIC[item.topic];
  if(!previous||item.publishedAt>previous.publishedAt)VIDEO_BY_TOPIC[item.topic]=item;
});
Object.keys(VIDEO_BY_TOPIC).forEach(function(id){VIDEO_LECTURES.push(VIDEO_BY_TOPIC[id])});
VIDEO_LECTURES.sort(function(a,b){return b.publishedAt-a.publishedAt||VIDEO_TOPIC_MAP[a.topic].p-VIDEO_TOPIC_MAP[b.topic].p});

function srrVideoPoster(topic,record){return record&&record.poster?record.poster:'img/'+(topic.ch===19?'drcover.jpg':'chcover_'+topic.ch+'.jpg')}
function srrVideoIcon(name){
  var path=name==='soon'?'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>':
    name==='close'?'<path d="M6 6l12 12M18 6L6 18"/>':
    '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M10 8l6 4-6 4z"/>';
  return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+path+'</svg>';
}
function srrVideoDuration(seconds){var m=Math.floor(seconds/60),s=Math.floor(seconds%60);return m+':'+('0'+s).slice(-2)}
function srrVideoCanPlay(topic){return !LOCKED||!!FREE[topic.id]}
function srrVideoTopicLabel(topic){return srrVideoText('الموضوع ','Topic ')+topic.no}
function srrVideoCard(topic){
  var record=VIDEO_BY_TOPIC[topic.id],available=!!record,allowed=srrVideoCanPlay(topic),soon=srrVideoText('قريبًا','Coming soon');
  var status=!available?soon:!allowed?srrVideoText('للمشتركين','Subscribers only'):srrVideoText('محاضرة فيديو','Video lecture');
  return '<article class="srr-video-card'+(available?'':' is-coming')+'" data-video-topic="'+esc(topic.id)+'">'+
    '<button type="button" class="srr-video-poster" data-lecture-topic="'+esc(topic.id)+'" aria-label="'+esc((available?srrVideoText('فتح محاضرة ','Open lecture: '):srrVideoText('حالة محاضرة ','Lecture status: '))+topic.title)+'">'+
    '<img src="'+esc(srrVideoPoster(topic,record))+'" alt="" loading="lazy"><span class="srr-video-badge">'+srrVideoIcon(available?'video':'soon')+status+'</span></button>'+
    '<div class="srr-video-card-body"><small>'+esc(srrVideoTopicLabel(topic))+'</small><b dir="ltr" data-topic-title="1">'+esc(record?record.title:topic.title)+'</b>'+
    '<p>'+esc(available?(record.duration?srrVideoDuration(record.duration)+' · ':'')+srrVideoText('شرح كامل للموضوع','A complete topic lecture'):srrVideoText('ستُضاف محاضرة هذا الموضوع بعد رفع الفيديو.','This topic lecture will appear after its video is uploaded.'))+'</p>'+
    '<button type="button" class="srr-video-open"'+(available?' data-lecture-topic="'+esc(topic.id)+'"':' disabled')+'>'+srrVideoIcon(available?'video':'soon')+esc(available?(allowed?srrVideoText('مشاهدة المحاضرة','Watch lecture'):srrVideoText('فتح خيارات الاشتراك','View subscription')):soon)+'</button></div></article>';
}
function srrRenderLectureList(){
  var host=$('lectureTopicList');if(!host)return;
  var query=VIDEO_QUERY.trim().toLowerCase(),count=0;
  var content=(META.contents||[]).map(function(ch){
    var topics=(ch.topics||[]).map(function(t){return VIDEO_TOPIC_MAP[t.id]}).filter(function(t){return t&&(!query||(t.title+' '+t.no+' '+(t.sub||'')).toLowerCase().indexOf(query)>=0)});
    if(!topics.length)return '';count+=topics.length;
    return '<section class="srr-video-section"><h3><span>'+esc(srrVideoText('الفصل ','Chapter ')+ch.no)+'</span> <b dir="ltr" data-topic-title="1">'+esc(ch.title)+'</b></h3><div class="srr-video-grid">'+topics.map(srrVideoCard).join('')+'</div></section>';
  }).join('');
  host.innerHTML=count?content:'<div class="srr-empty"><b>'+esc(srrVideoText('لا توجد محاضرات مطابقة','No matching lectures'))+'</b><p>'+esc(srrVideoText('جرّب اسم موضوع آخر.','Try another topic name.'))+'</p></div>';
}
function renderLect(){
  $('lcWrap').innerHTML='<div class="srr-video-catalogue"><header class="srr-page-head"><span class="srr-eyebrow">Topic video lectures</span><h2>Lectures</h2><p>'+esc(srrVideoText('محاضرة فيديو مستقلة لكل موضوع، تُرفع تباعًا.','A recorded video lecture for each topic, added as recordings are uploaded.'))+'</p></header>'+
    '<div class="srr-video-summary"><span class="srr-status">'+esc(VIDEO_LECTURES.length?srrVideoText(VIDEO_LECTURES.length+' محاضرة متاحة',VIDEO_LECTURES.length+' lectures available'):srrVideoText('المحاضرات قريبًا','Lectures coming soon'))+'</span><p>'+esc(srrVideoText('اختر موضوعًا لمشاهدة المحاضرة أو معرفة حالتها.','Choose a topic to watch its lecture or view its availability.'))+'</p></div>'+
    '<label class="srr-searchfield">'+srrIcon('search')+'<input type="search" id="lectureSearch" value="'+esc(VIDEO_QUERY)+'" placeholder="'+esc(srrVideoText('ابحث عن محاضرة أو موضوع…','Find a lecture or topic…'))+'" aria-label="'+esc(srrVideoText('البحث في المحاضرات','Search lectures'))+'"></label><div id="lectureTopicList"></div></div>';
  srrRenderLectureList();
}
function srrRenderRecentLectures(){
  var host=$('recentLecturesList');if(!host||!Array.isArray(VIDEO_LECTURES))return;
  var previews=[],seen=Object.create(null),topics=(TOPICS||[]).filter(function(t){return t&&t.p});
  [1,4,6].forEach(function(ch){var t=topics.filter(function(topic){return topic.ch===ch})[0];if(t){previews.push(t);seen[t.id]=true}});
  topics.forEach(function(t){if(previews.length<3&&!seen[t.id]){previews.push(t);seen[t.id]=true}});
  var rows=VIDEO_LECTURES.length?VIDEO_LECTURES.slice(0,3).map(function(r){return {topic:VIDEO_TOPIC_MAP[r.topic],record:r}}):previews.map(function(t){return {topic:t,record:null}});
  host.innerHTML=rows.map(function(row){var t=row.topic,r=row.record,status=r?(r.duration?srrVideoDuration(r.duration)+' · ':'')+srrVideoText('محاضرة فيديو','Video lecture'):srrVideoText('قريبًا · محاضرة فيديو','Coming soon · Video lecture');
    return '<button type="button" class="srr-recent-lecture'+(r?'':' is-coming')+'" data-lecture-topic="'+esc(t.id)+'"><img src="'+esc(srrVideoPoster(t,r))+'" alt="" loading="lazy"><span class="srr-recent-info"><b dir="ltr" data-topic-title="1">'+esc(r?r.title:t.title)+'</b><small>'+esc(status)+'</small></span><span class="srr-recent-play">'+srrVideoIcon(r?'video':'soon')+'</span></button>';
  }).join('')||'<p class="srr-empty">'+esc(srrVideoText('تُضاف المحاضرات قريبًا.','Lectures will be added soon.'))+'</p>';
}
function srrSaveVideoPosition(){
  if(!VIDEO_CURRENT||!VIDEO_CURRENT.video)return;
  var video=VIDEO_CURRENT.video,time=video.currentTime;
  if(!Number.isFinite(time)||time<0)return;
  if(video.ended||Number.isFinite(video.duration)&&time>=video.duration-3)time=0;
  VIDEO_POS[VIDEO_CURRENT.topic.id]={time:Math.round(time),src:VIDEO_CURRENT.record.src,u:Date.now()};stj('vpos',VIDEO_POS);
}
function srrPauseLectureVideo(){if(VIDEO_CURRENT&&VIDEO_CURRENT.video){srrSaveVideoPosition();VIDEO_CURRENT.video.pause()}}
function srrCloseLectureVideo(){
  srrPauseLectureVideo();
  if(VIDEO_CURRENT&&VIDEO_CURRENT.video){VIDEO_CURRENT.video.removeAttribute('src');VIDEO_CURRENT.video.load()}
  VIDEO_CURRENT=null;
  if(VIDEO_DIALOG){VIDEO_DIALOG.hidden=true;VIDEO_DIALOG.innerHTML=''}
  if(VIDEO_FOCUS&&VIDEO_FOCUS.isConnected&&VIDEO_FOCUS.offsetParent!==null)VIDEO_FOCUS.focus();VIDEO_FOCUS=null;
}
function srrEnsureVideoDialog(){
  if(VIDEO_DIALOG)return VIDEO_DIALOG;
  VIDEO_DIALOG=document.createElement('div');VIDEO_DIALOG.id='lectureVideoDialog';VIDEO_DIALOG.className='srr-video-dialog';
  VIDEO_DIALOG.hidden=true;VIDEO_DIALOG.setAttribute('role','dialog');VIDEO_DIALOG.setAttribute('aria-modal','true');VIDEO_DIALOG.setAttribute('aria-labelledby','lectureVideoTitle');
  document.body.appendChild(VIDEO_DIALOG);
  VIDEO_DIALOG.addEventListener('click',function(event){if(event.target===VIDEO_DIALOG||event.target.closest('[data-video-close]'))srrCloseLectureVideo();
    var book=event.target.closest('[data-video-book]');if(book){var number=+book.dataset.videoBook;srrCloseLectureVideo();if(number>0)goPage(number-1)}});
  VIDEO_DIALOG.addEventListener('keydown',function(event){
    if(event.key==='Escape'){event.preventDefault();event.stopPropagation();srrCloseLectureVideo();return}
    if(event.key!=='Tab')return;
    var controls=Array.prototype.slice.call(VIDEO_DIALOG.querySelectorAll('button:not([disabled]),select,video[controls],[tabindex="0"]')).filter(function(el){return el.offsetParent!==null});
    if(!controls.length)return;var first=controls[0],last=controls[controls.length-1];
    if(event.shiftKey&&document.activeElement===first){event.preventDefault();last.focus()}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus()}
  });
  return VIDEO_DIALOG;
}
function srrVideoAction(id){
  var topic=VIDEO_TOPIC_MAP[id];if(!topic){show('lectures');return}
  var record=VIDEO_BY_TOPIC[id];
  if(record&&!srrVideoCanPlay(topic)){openSub();return}
  srrCloseLectureVideo();VIDEO_FOCUS=document.activeElement;
  var dialog=srrEnsureVideoDialog(),lang=st('lang')==='en'?'en':'ar';dialog.lang=lang;dialog.dir=lang==='ar'?'rtl':'ltr';
  dialog.innerHTML='<section class="srr-video-panel"><header class="srr-video-header"><div><span class="srr-eyebrow">Topic lecture</span><h2 id="lectureVideoTitle" dir="ltr">'+esc(record?record.title:topic.title)+'</h2><small>'+esc(srrVideoTopicLabel(topic))+'</small></div><button type="button" class="srr-video-close" id="lectureVideoClose" data-video-close aria-label="'+esc(srrVideoText('إغلاق','Close'))+'">'+srrVideoIcon('close')+'</button></header>'+
    '<div class="srr-video-body">'+(record?'<video class="srr-topic-video" id="topicLectureVideo" controls playsinline preload="metadata" poster="'+esc(srrVideoPoster(topic,record))+'" src="'+esc(record.src)+'"></video>':
      '<div class="srr-video-placeholder"><img src="'+esc(srrVideoPoster(topic,null))+'" alt=""><span class="srr-video-coming">'+srrVideoIcon('soon')+'<b>'+esc(srrVideoText('قريبًا','Coming soon'))+'</b></span></div>')+
    '<p class="srr-video-status" id="lectureVideoStatus" role="status">'+esc(record?srrVideoText('اضغط تشغيل لبدء المحاضرة. يُحفظ مكان توقفك على هذا الجهاز.','Press play to start the lecture. Your place is saved on this device.'):srrVideoText('لم يُرفع فيديو هذا الموضوع بعد. ستظهر المحاضرة هنا عند إضافتها.','This topic video has not been uploaded yet. Its lecture will appear here when it is added.'))+'</p></div>'+
    '<footer class="srr-video-footer"><button type="button" class="chip" data-video-book="'+topic.p+'">'+srrIcon('book')+esc(srrVideoText('افتح الموضوع في الكتاب','Open topic in the book'))+'</button>'+
    (record?'<label>'+esc(srrVideoText('السرعة','Speed'))+'<select id="lectureVideoSpeed" aria-label="'+esc(srrVideoText('سرعة المحاضرة','Lecture playback speed'))+'">'+[.75,1,1.25,1.5,1.75,2].map(function(n){return '<option value="'+n+'"'+(n===VIDEO_SPEED?' selected':'')+'>'+n+'×</option>'}).join('')+'</select></label>':'')+
    '<button type="button" class="chip" data-video-close>'+esc(srrVideoText('إغلاق','Close'))+'</button></footer></section>';
  dialog.hidden=false;VIDEO_CURRENT={topic:topic,record:record,video:record?$('topicLectureVideo'):null};
  if(record){var video=VIDEO_CURRENT.video,lastSave=0;
    video.playbackRate=VIDEO_SPEED;
    function isCurrent(){return VIDEO_CURRENT&&VIDEO_CURRENT.video===video}
    function saveCurrent(){if(isCurrent())srrSaveVideoPosition()}
    video.addEventListener('loadedmetadata',function(){if(!isCurrent())return;var saved=VIDEO_POS[id];if(saved&&saved.src===record.src&&Number.isFinite(+saved.time)&&+saved.time>0&&Number.isFinite(video.duration)&&+saved.time<video.duration-3)video.currentTime=+saved.time;video.playbackRate=VIDEO_SPEED});
    video.addEventListener('timeupdate',function(){if(isCurrent()&&Date.now()-lastSave>5000){lastSave=Date.now();srrSaveVideoPosition()}});
    video.addEventListener('pause',saveCurrent);video.addEventListener('ended',saveCurrent);
    video.addEventListener('error',function(){if(!isCurrent())return;var status=$('lectureVideoStatus');if(status)status.textContent=srrVideoText('تعذّر تحميل الفيديو. تأكد من اتصالك وحاول فتح المحاضرة مرة أخرى.','The video could not be loaded. Check your connection and open the lecture again.')});
    $('lectureVideoSpeed').addEventListener('change',function(){var speed=+this.value;if([.75,1,1.25,1.5,1.75,2].indexOf(speed)<0)return;VIDEO_SPEED=speed;st('vspeed',speed);video.playbackRate=speed});
  }
  $('lectureVideoClose').focus();
}
function updLis(c){var button=$('lisBtn');if(!button||!VIDEO_TOPIC_MAP||!VIDEO_BY_TOPIC)return;var topic=VIDEO_TOPIC_MAP[(PAGES[c]||{}).topic],record=topic&&VIDEO_BY_TOPIC[topic.id];
  button.classList.toggle('soon',!record);button.classList.remove('on');button.title=record?srrVideoText('افتح محاضرة هذا الموضوع','Open this topic’s video lecture'):srrVideoText('محاضرة هذا الموضوع قريبًا','This topic lecture is coming soon');
  if($('lisLbl'))$('lisLbl').textContent='Lecture';
}
/* Shared annotation tips used by the existing reader tools. */
var SRR_READER_TIP_TIMER=null;
function railTip(message){var tip=$('lisTip');if(!tip){tip=document.createElement('div');tip.id='lisTip';tip.className='listip';$('reader').appendChild(tip)}
  tip.textContent=message;tip.classList.add('on');clearTimeout(SRR_READER_TIP_TIMER);SRR_READER_TIP_TIMER=setTimeout(function(){tip.classList.remove('on')},2600)}
$('lisBtn').onclick=function(){var topic=(PAGES[currentPage()]||{}).topic;if(!$('reader').hidden&&VIDEO_TOPIC_MAP[topic])srrVideoAction(topic);else show('lectures')};
$('lcWrap').addEventListener('input',function(event){if(event.target.id==='lectureSearch'){VIDEO_QUERY=event.target.value;srrRenderLectureList()}});
document.addEventListener('click',function(event){var target=event.target.closest('[data-lecture-topic]');if(!target)return;event.preventDefault();srrVideoAction(target.dataset.lectureTopic)});
window.addEventListener('pagehide',srrPauseLectureVideo);
if($('player'))$('player').hidden=true;
if($('lectSub'))$('lectSub').textContent=VIDEO_LECTURES.length?srrVideoText(VIDEO_LECTURES.length+' محاضرة فيديو',VIDEO_LECTURES.length+' topic videos'):srrVideoText('محاضرات فيديو · قريبًا','Topic video lectures · coming soon');

/* These no-op adapters preserve startup compatibility while the old audio-only
   dashboard/download labels are removed. They never clear existing audio data. */
var AU=[];
function haveBytes(){return 0}
function cacheList(){return Promise.resolve()}
function mb(bytes){return (bytes/1e6).toFixed(1)+' MB'}

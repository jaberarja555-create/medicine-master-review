/* Topic video lectures. Included inside the app IIFE in place of the old page-audio player. */
var VIDEO_TOPIC_MAP=Object.create(null),VIDEO_BY_TOPIC=Object.create(null),VIDEO_LECTURES=[];
var VIDEO_QUERY='',VIDEO_DIALOG=null,VIDEO_CURRENT=null,VIDEO_FOCUS=null;
var VIDEO_POS=stj('vpos')||{},VIDEO_SPEED=+(st('vspeed')||1);
if(typeof VIDEO_POS!=='object'||Array.isArray(VIDEO_POS))VIDEO_POS={};
if([.75,1,1.25,1.5,1.75,2].indexOf(VIDEO_SPEED)<0)VIDEO_SPEED=1;
(TOPICS||[]).forEach(function(t){if(t&&t.id&&t.p)VIDEO_TOPIC_MAP[t.id]=t});

function mrrVideoText(ar,en){return typeof tr==='function'?tr(ar,en):(st('lang')==='en'?en:ar)}
function mrrVideoURL(value,poster){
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
  var source=mrrVideoURL(row.src,false);if(!source)return;
  var topic=VIDEO_TOPIC_MAP[row.topic],published=typeof row.publishedAt==='string'?Date.parse(row.publishedAt):0;
  var item={topic:topic.id,src:source,title:typeof row.title==='string'&&row.title.trim()?row.title.trim():topic.title,
    poster:mrrVideoURL(row.poster,true),duration:Number.isFinite(+row.duration)&&+row.duration>0?+row.duration:0,
    publishedAt:Number.isFinite(published)?published:0};
  var previous=VIDEO_BY_TOPIC[item.topic];
  if(!previous||item.publishedAt>previous.publishedAt)VIDEO_BY_TOPIC[item.topic]=item;
});
Object.keys(VIDEO_BY_TOPIC).forEach(function(id){VIDEO_LECTURES.push(VIDEO_BY_TOPIC[id])});
VIDEO_LECTURES.sort(function(a,b){return b.publishedAt-a.publishedAt||VIDEO_TOPIC_MAP[a.topic].p-VIDEO_TOPIC_MAP[b.topic].p});

function mrrVideoPoster(topic,record){return record&&record.poster?record.poster:'img/'+(topic.ch===19?'drcover.jpg':'chcover_'+topic.ch+'.jpg')}
function mrrVideoIcon(name){
  var path=name==='soon'?'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>':
    name==='close'?'<path d="M6 6l12 12M18 6L6 18"/>':
    '<rect x="3" y="4" width="18" height="16" rx="3"/><path d="M10 8l6 4-6 4z"/>';
  return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+path+'</svg>';
}
function mrrVideoDuration(seconds){var m=Math.floor(seconds/60),s=Math.floor(seconds%60);return m+':'+('0'+s).slice(-2)}
function mrrVideoCanPlay(topic){return !LOCKED||!!FREE[topic.id]}
function mrrVideoTopicLabel(topic){return mrrVideoText('الموضوع ','Topic ')+topic.no}
function mrrVideoCard(topic){
  var record=VIDEO_BY_TOPIC[topic.id],available=!!record,allowed=mrrVideoCanPlay(topic),soon=mrrVideoText('قريبًا','Coming soon');
  var status=!available?soon:!allowed?mrrVideoText('للمشتركين','Subscribers only'):mrrVideoText('محاضرة فيديو','Video lecture');
  return '<article class="mrr-video-card'+(available?'':' is-coming')+'" data-video-topic="'+esc(topic.id)+'">'+
    '<button type="button" class="mrr-video-poster" data-lecture-topic="'+esc(topic.id)+'" aria-label="'+esc((available?mrrVideoText('فتح محاضرة ','Open lecture: '):mrrVideoText('حالة محاضرة ','Lecture status: '))+topic.title)+'">'+
    '<img src="'+esc(mrrVideoPoster(topic,record))+'" alt="" loading="lazy"><span class="mrr-video-badge">'+mrrVideoIcon(available?'video':'soon')+status+'</span></button>'+
    '<div class="mrr-video-card-body"><small>'+esc(mrrVideoTopicLabel(topic))+'</small><b dir="ltr" data-topic-title="1">'+esc(record?record.title:topic.title)+'</b>'+
    '<p>'+esc(available?(record.duration?mrrVideoDuration(record.duration)+' · ':'')+mrrVideoText('شرح كامل للموضوع','A complete topic lecture'):mrrVideoText('ستُضاف محاضرة هذا الموضوع بعد رفع الفيديو.','This topic lecture will appear after its video is uploaded.'))+'</p>'+
    '<button type="button" class="mrr-video-open"'+(available?' data-lecture-topic="'+esc(topic.id)+'"':' disabled')+'>'+mrrVideoIcon(available?'video':'soon')+esc(available?(allowed?mrrVideoText('مشاهدة المحاضرة','Watch lecture'):mrrVideoText('فتح خيارات الاشتراك','View subscription')):soon)+'</button></div></article>';
}
function mrrRenderLectureList(){
  var host=$('lectureTopicList');if(!host)return;
  var query=VIDEO_QUERY.trim().toLowerCase(),count=0;
  var content=(META.contents||[]).map(function(ch){
    var topics=(ch.topics||[]).map(function(t){return VIDEO_TOPIC_MAP[t.id]}).filter(function(t){return t&&(!query||(t.title+' '+t.no+' '+(t.sub||'')).toLowerCase().indexOf(query)>=0)});
    if(!topics.length)return '';count+=topics.length;
    return '<section class="mrr-video-section"><h3><span>'+esc(mrrVideoText('الفصل ','Chapter ')+ch.no)+'</span> <b dir="ltr" data-topic-title="1">'+esc(ch.title)+'</b></h3><div class="mrr-video-grid">'+topics.map(mrrVideoCard).join('')+'</div></section>';
  }).join('');
  host.innerHTML=count?content:'<div class="mrr-empty"><b>'+esc(mrrVideoText('لا توجد محاضرات مطابقة','No matching lectures'))+'</b><p>'+esc(mrrVideoText('جرّب اسم موضوع آخر.','Try another topic name.'))+'</p></div>';
}
function renderLect(){
  $('lcWrap').innerHTML='<div class="mrr-video-catalogue"><header class="mrr-page-head"><span class="mrr-eyebrow">Topic video lectures</span><h2>Lectures</h2><p>'+esc(mrrVideoText('محاضرة فيديو مستقلة لكل موضوع، تُرفع تباعًا.','A recorded video lecture for each topic, added as recordings are uploaded.'))+'</p></header>'+
    '<div class="mrr-video-summary"><span class="mrr-status">'+esc(VIDEO_LECTURES.length?mrrVideoText(VIDEO_LECTURES.length+' محاضرة متاحة',VIDEO_LECTURES.length+' lectures available'):mrrVideoText('المحاضرات قريبًا','Lectures coming soon'))+'</span><p>'+esc(mrrVideoText('اختر موضوعًا لمشاهدة المحاضرة أو معرفة حالتها.','Choose a topic to watch its lecture or view its availability.'))+'</p></div>'+
    '<label class="mrr-searchfield">'+mrrIcon('search')+'<input type="search" id="lectureSearch" value="'+esc(VIDEO_QUERY)+'" placeholder="'+esc(mrrVideoText('ابحث عن محاضرة أو موضوع…','Find a lecture or topic…'))+'" aria-label="'+esc(mrrVideoText('البحث في المحاضرات','Search lectures'))+'"></label><div id="lectureTopicList"></div></div>';
  mrrRenderLectureList();
}
function mrrRenderRecentLectures(){
  var host=$('recentLecturesList');if(!host||!Array.isArray(VIDEO_LECTURES))return;
  var previews=[],seen=Object.create(null),topics=(TOPICS||[]).filter(function(t){return t&&t.p});
  [1,4,6].forEach(function(ch){var t=topics.filter(function(topic){return topic.ch===ch})[0];if(t){previews.push(t);seen[t.id]=true}});
  topics.forEach(function(t){if(previews.length<3&&!seen[t.id]){previews.push(t);seen[t.id]=true}});
  var rows=VIDEO_LECTURES.length?VIDEO_LECTURES.slice(0,3).map(function(r){return {topic:VIDEO_TOPIC_MAP[r.topic],record:r}}):previews.map(function(t){return {topic:t,record:null}});
  host.innerHTML=rows.map(function(row){var t=row.topic,r=row.record,status=r?(r.duration?mrrVideoDuration(r.duration)+' · ':'')+mrrVideoText('محاضرة فيديو','Video lecture'):mrrVideoText('قريبًا · محاضرة فيديو','Coming soon · Video lecture');
    return '<button type="button" class="mrr-recent-lecture'+(r?'':' is-coming')+'" data-lecture-topic="'+esc(t.id)+'"><img src="'+esc(mrrVideoPoster(t,r))+'" alt="" loading="lazy"><span class="mrr-recent-info"><b dir="ltr" data-topic-title="1">'+esc(r?r.title:t.title)+'</b><small>'+esc(status)+'</small></span><span class="mrr-recent-play">'+mrrVideoIcon(r?'video':'soon')+'</span></button>';
  }).join('')||'<p class="mrr-empty">'+esc(mrrVideoText('تُضاف المحاضرات قريبًا.','Lectures will be added soon.'))+'</p>';
}
function mrrSaveVideoPosition(){
  if(!VIDEO_CURRENT||!VIDEO_CURRENT.video)return;
  var video=VIDEO_CURRENT.video,time=video.currentTime;
  if(!Number.isFinite(time)||time<0)return;
  if(video.ended||Number.isFinite(video.duration)&&time>=video.duration-3)time=0;
  VIDEO_POS[VIDEO_CURRENT.topic.id]={time:Math.round(time),src:VIDEO_CURRENT.record.src,u:Date.now()};stj('vpos',VIDEO_POS);
}
function mrrPauseLectureVideo(){if(VIDEO_CURRENT&&VIDEO_CURRENT.video){mrrSaveVideoPosition();VIDEO_CURRENT.video.pause()}}
function mrrCloseLectureVideo(){
  mrrPauseLectureVideo();
  if(VIDEO_CURRENT&&VIDEO_CURRENT.video){VIDEO_CURRENT.video.removeAttribute('src');VIDEO_CURRENT.video.load()}
  VIDEO_CURRENT=null;
  if(VIDEO_DIALOG){VIDEO_DIALOG.hidden=true;VIDEO_DIALOG.innerHTML=''}
  if(VIDEO_FOCUS&&VIDEO_FOCUS.isConnected&&VIDEO_FOCUS.offsetParent!==null)VIDEO_FOCUS.focus();VIDEO_FOCUS=null;
}
function mrrEnsureVideoDialog(){
  if(VIDEO_DIALOG)return VIDEO_DIALOG;
  VIDEO_DIALOG=document.createElement('div');VIDEO_DIALOG.id='lectureVideoDialog';VIDEO_DIALOG.className='mrr-video-dialog';
  VIDEO_DIALOG.hidden=true;VIDEO_DIALOG.setAttribute('role','dialog');VIDEO_DIALOG.setAttribute('aria-modal','true');VIDEO_DIALOG.setAttribute('aria-labelledby','lectureVideoTitle');
  document.body.appendChild(VIDEO_DIALOG);
  VIDEO_DIALOG.addEventListener('click',function(event){if(event.target===VIDEO_DIALOG||event.target.closest('[data-video-close]'))mrrCloseLectureVideo();
    var book=event.target.closest('[data-video-book]');if(book){var number=+book.dataset.videoBook;mrrCloseLectureVideo();if(number>0)goPage(number-1)}});
  VIDEO_DIALOG.addEventListener('keydown',function(event){
    if(event.key==='Escape'){event.preventDefault();event.stopPropagation();mrrCloseLectureVideo();return}
    if(event.key!=='Tab')return;
    var controls=Array.prototype.slice.call(VIDEO_DIALOG.querySelectorAll('button:not([disabled]),select,video[controls],[tabindex="0"]')).filter(function(el){return el.offsetParent!==null});
    if(!controls.length)return;var first=controls[0],last=controls[controls.length-1];
    if(event.shiftKey&&document.activeElement===first){event.preventDefault();last.focus()}else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first.focus()}
  });
  return VIDEO_DIALOG;
}
function mrrVideoAction(id){
  var topic=VIDEO_TOPIC_MAP[id];if(!topic){show('lectures');return}
  var record=VIDEO_BY_TOPIC[id];
  if(record&&!mrrVideoCanPlay(topic)){openSub();return}
  mrrCloseLectureVideo();VIDEO_FOCUS=document.activeElement;
  var dialog=mrrEnsureVideoDialog(),lang=st('lang')==='en'?'en':'ar';dialog.lang=lang;dialog.dir=lang==='ar'?'rtl':'ltr';
  dialog.innerHTML='<section class="mrr-video-panel"><header class="mrr-video-header"><div><span class="mrr-eyebrow">Topic lecture</span><h2 id="lectureVideoTitle" dir="ltr">'+esc(record?record.title:topic.title)+'</h2><small>'+esc(mrrVideoTopicLabel(topic))+'</small></div><button type="button" class="mrr-video-close" id="lectureVideoClose" data-video-close aria-label="'+esc(mrrVideoText('إغلاق','Close'))+'">'+mrrVideoIcon('close')+'</button></header>'+
    '<div class="mrr-video-body">'+(record?'<video class="mrr-topic-video" id="topicLectureVideo" controls playsinline preload="metadata" poster="'+esc(mrrVideoPoster(topic,record))+'" src="'+esc(record.src)+'"></video>':
      '<div class="mrr-video-placeholder"><img src="'+esc(mrrVideoPoster(topic,null))+'" alt=""><span class="mrr-video-coming">'+mrrVideoIcon('soon')+'<b>'+esc(mrrVideoText('قريبًا','Coming soon'))+'</b></span></div>')+
    '<p class="mrr-video-status" id="lectureVideoStatus" role="status">'+esc(record?mrrVideoText('اضغط تشغيل لبدء المحاضرة. يُحفظ مكان توقفك على هذا الجهاز.','Press play to start the lecture. Your place is saved on this device.'):mrrVideoText('لم يُرفع فيديو هذا الموضوع بعد. ستظهر المحاضرة هنا عند إضافتها.','This topic video has not been uploaded yet. Its lecture will appear here when it is added.'))+'</p></div>'+
    '<footer class="mrr-video-footer"><button type="button" class="chip" data-video-book="'+topic.p+'">'+mrrIcon('book')+esc(mrrVideoText('افتح الموضوع في الكتاب','Open topic in the book'))+'</button>'+
    (record?'<label>'+esc(mrrVideoText('السرعة','Speed'))+'<select id="lectureVideoSpeed" aria-label="'+esc(mrrVideoText('سرعة المحاضرة','Lecture playback speed'))+'">'+[.75,1,1.25,1.5,1.75,2].map(function(n){return '<option value="'+n+'"'+(n===VIDEO_SPEED?' selected':'')+'>'+n+'×</option>'}).join('')+'</select></label>':'')+
    '<button type="button" class="chip" data-video-close>'+esc(mrrVideoText('إغلاق','Close'))+'</button></footer></section>';
  dialog.hidden=false;VIDEO_CURRENT={topic:topic,record:record,video:record?$('topicLectureVideo'):null};
  if(record){var video=VIDEO_CURRENT.video,lastSave=0;
    video.playbackRate=VIDEO_SPEED;
    function isCurrent(){return VIDEO_CURRENT&&VIDEO_CURRENT.video===video}
    function saveCurrent(){if(isCurrent())mrrSaveVideoPosition()}
    video.addEventListener('loadedmetadata',function(){if(!isCurrent())return;var saved=VIDEO_POS[id];if(saved&&saved.src===record.src&&Number.isFinite(+saved.time)&&+saved.time>0&&Number.isFinite(video.duration)&&+saved.time<video.duration-3)video.currentTime=+saved.time;video.playbackRate=VIDEO_SPEED});
    video.addEventListener('timeupdate',function(){if(isCurrent()&&Date.now()-lastSave>5000){lastSave=Date.now();mrrSaveVideoPosition()}});
    video.addEventListener('pause',saveCurrent);video.addEventListener('ended',saveCurrent);
    video.addEventListener('error',function(){if(!isCurrent())return;var status=$('lectureVideoStatus');if(status)status.textContent=mrrVideoText('تعذّر تحميل الفيديو. تأكد من اتصالك وحاول فتح المحاضرة مرة أخرى.','The video could not be loaded. Check your connection and open the lecture again.')});
    $('lectureVideoSpeed').addEventListener('change',function(){var speed=+this.value;if([.75,1,1.25,1.5,1.75,2].indexOf(speed)<0)return;VIDEO_SPEED=speed;st('vspeed',speed);video.playbackRate=speed});
  }
  $('lectureVideoClose').focus();
}
function updLis(c){var button=$('lisBtn');if(!button||!VIDEO_TOPIC_MAP||!VIDEO_BY_TOPIC)return;var topic=VIDEO_TOPIC_MAP[(PAGES[c]||{}).topic],record=topic&&VIDEO_BY_TOPIC[topic.id];
  button.classList.toggle('soon',!record);button.classList.remove('on');button.title=record?mrrVideoText('افتح محاضرة هذا الموضوع','Open this topic’s video lecture'):mrrVideoText('محاضرة هذا الموضوع قريبًا','This topic lecture is coming soon');
  if($('lisLbl'))$('lisLbl').textContent='Lecture';
}
/* Shared annotation tips used by the existing reader tools. */
var SRR_READER_TIP_TIMER=null;
function railTip(message){var tip=$('lisTip');if(!tip){tip=document.createElement('div');tip.id='lisTip';tip.className='listip';$('reader').appendChild(tip)}
  tip.textContent=message;tip.classList.add('on');clearTimeout(SRR_READER_TIP_TIMER);SRR_READER_TIP_TIMER=setTimeout(function(){tip.classList.remove('on')},2600)}
$('lisBtn').onclick=function(){var topic=(PAGES[currentPage()]||{}).topic;if(!$('reader').hidden&&VIDEO_TOPIC_MAP[topic])mrrVideoAction(topic);else show('lectures')};
$('lcWrap').addEventListener('input',function(event){if(event.target.id==='lectureSearch'){VIDEO_QUERY=event.target.value;mrrRenderLectureList()}});
document.addEventListener('click',function(event){var target=event.target.closest('[data-lecture-topic]');if(!target)return;event.preventDefault();mrrVideoAction(target.dataset.lectureTopic)});
window.addEventListener('pagehide',mrrPauseLectureVideo);
if($('player'))$('player').hidden=true;
if($('lectSub'))$('lectSub').textContent=VIDEO_LECTURES.length?mrrVideoText(VIDEO_LECTURES.length+' محاضرة فيديو',VIDEO_LECTURES.length+' topic videos'):mrrVideoText('محاضرات فيديو · قريبًا','Topic video lectures · coming soon');

/* These no-op adapters preserve startup compatibility while the old audio-only
   dashboard/download labels are removed. They never clear existing audio data. */
var AU=[];
function haveBytes(){return 0}
function cacheList(){return Promise.resolve()}
function mb(bytes){return (bytes/1e6).toFixed(1)+' MB'}

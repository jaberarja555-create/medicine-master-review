/* Device-local interface language. Injected inside the app closure after st/stj/esc.
   Medical book text, questions, answers, annotations and student names are never translated. */
var UI_LANG=st('lang')==='en'?'en':'ar';
var SRR_LANGUAGE_READY=false,SRR_LANGUAGE_BUSY=false,SRR_LANGUAGE_FRAME=0,SRR_LANGUAGE_OBSERVER=null;
var SRR_LANGUAGE_TEXT=new WeakMap(),SRR_LANGUAGE_ATTRS=new WeakMap(),SRR_LANGUAGE_PENDING=new Set();
function tr(ar,en){return UI_LANG==='en'?en:ar}
function mrrLanguageLabel(){return UI_LANG==='en'?'English':'العربية'}
var SRR_UI_PAIRS=[
  ['Start reading','ابدأ القراءة'],['Continue studying','تابع المذاكرة'],['Continue reading','تابع القراءة'],
  ['Your medicine textbook','كتاب الباطنية'],['Your textbook','كتابك'],['Open the book','افتح الكتاب'],['Open your textbook','افتح كتابك'],
  ['Welcome back','مرحبًا بعودتك'],['Welcome back,','مرحبًا بعودتك،'],['Good morning,','صباح الخير،'],['Good afternoon,','مرحبًا بك،'],['Good evening,','مساء الخير،'],
  ['Continue your medicine learning.','واصل مذاكرتك للباطنية.'],['One topic closer to your goals.','كل موضوع يقرّبك من هدفك.'],
  ['Browse the textbook','تصفّح الكتاب'],['Build your recall','ثبّت معلوماتك'],['Clinical & exam-focused review','مراجعة سريرية مركّزة للامتحانات'],
  ['Clinical & exam focused','مراجعة سريرية للامتحانات'],['Clinical. Concise.','سريري ومختصر.'],['Made for your next exam.','جاهز لامتحانك القادم.'],
  ['View details','عرض التفاصيل'],['All chapters','كل الفصول'],['By section','حسب الجزء'],['In progress','قيد المذاكرة'],['All sections','كل الأجزاء'],
  ['Section','الجزء'],['Reading progress','تقدّم القراءة'],['Open book cover','افتح غلاف الكتاب'],['Chapter cover','غلاف الفصل'],['Start this chapter','ابدأ هذا الفصل'],
  ['Open the textbook','افتح الكتاب'],['No matching chapters','لا توجد فصول مطابقة'],['Show all chapters','عرض كل الفصول'],
  ['Try another word or clear the filters.','جرّب كلمة أخرى أو ألغِ التصفية.'],
  ['Mark pages Done or Mastered in the reader to track your progress.','علّم الصفحات «قرأتها» أو «أتقنتها» داخل الكتاب لمتابعة تقدّمك.'],
  ['One place for your textbook, recall and clinical revision.','كل أدوات التعلّم والحفظ والمراجعة السريرية في مكان واحد.'],
  ['Your study tools','أدوات مذاكرتك'],['Daily review','مراجعة اليوم'],['Today’s cards are done','أكملت كروت اليوم'],['Start','ابدأ'],['Review','راجع'],
  ['Exam recap cards for every topic','كروت مراجعة للامتحان لكل موضوع'],['Exam recap cards','كروت مراجعة الامتحان'],
  ['Uses, doses, side effects & cautions','الاستخدامات والجرعات والآثار الجانبية والتنبيهات'],['Doses & cautions','الجرعات والتنبيهات'],
  ['History, examination & practical stations','أخذ التاريخ المرضي والفحص والمحطات العملية'],['Clinical examination','الفحص السريري'],
  ['Notes & highlights','الملاحظات والتظليل'],['Select text while reading','حدّد الكلام داخل الكتاب'],['Continue learning','واصل التعلّم'],
  ['Your study progress','تقدّم مذاكرتك'],['Your saved reading, recall and question-bank results.','تقدّمك المحفوظ في القراءة والكروت وبنك الأسئلة.'],
  ['Reading progress follows the pages you mark Done or Mastered. Your personal note pages do not change textbook completion.','تقدّم القراءة يعتمد على الصفحات التي تعلّمها «قرأتها» أو «أتقنتها». صفحات ملاحظاتك لا تغيّر نسبة إكمال الكتاب.'],
  ['Pages read','الصفحات المقروءة'],['Mastered pages','الصفحات المتقنة'],['Known flashcards','الكروت المحفوظة'],['Questions used','الأسئلة المحلولة'],
  ['Reading','القراءة'],['Read','مقروء'],['Questions','الأسئلة'],['Question accuracy','دقّة الإجابات'],['Open QBank','افتح بنك الأسئلة'],
  ['Open today’s cards','افتح كروت اليوم'],['By chapter','حسب الفصل'],['Your study','مذاكرتك'],['Your app','تطبيقك'],
  ['Everything that supports your study.','الإعدادات والخدمات التي تحتاجها لمذاكرتك.'],['Preferences','التفضيلات'],['Access & help','الاشتراك والمساعدة'],
  ['Reading, flashcards and questions','القراءة والكروت والأسئلة'],['Appearance','المظهر'],['Reading preferences','إعدادات القراءة'],
  ['Page look, zoom and stylus','لون الصفحة والتكبير والقلم الإلكتروني'],['How to use the app','طريقة استعمال التطبيق'],
  ['Arabic instructions and reader tools','شرح التطبيق وأدوات القراءة'],['Help & book information','المساعدة ومعلومات الكتاب'],
  ['Contact, authors, reviewers and references','التواصل والمؤلفون والمراجعون والمراجع'],['Your study is saved on this device.','مذاكرتك محفوظة على هذا الجهاز.'],
  ['App appearance','مظهر التطبيق'],['Choose the look of Home, Chapters, Study and More.','اختَر مظهر واجهة التطبيق.'],
  ['Book pages','صفحات الكتاب'],['The book keeps its own paper colour.','لون ورق الكتاب مستقل عن لون التطبيق.'],['Flashcards & QBank','الكروت وبنك الأسئلة'],
  ['Day','نهار'],['Eye comfort','حماية العين'],['Night','ليل'],['Blue day','أزرق نهاري'],['Blue night','أزرق ليلي'],
  ['Blue theme · Day','المظهر الأزرق · نهار'],['Blue theme · Night','المظهر الأزرق · ليل'],['Page size','حجم الصفحة'],
  ['Keep your place while choosing how the book fits your screen. Pinch or use the reader’s zoom tool for other sizes.','اختَر حجم الصفحة المناسب من غير ما تفقد مكانك. استخدم إصبعين أو أداة التكبير للأحجام الأخرى.'],
  ['Normal','عادي'],['Fit width','ملء العرض'],['Whole page','الصفحة كاملة'],['Stylus mode','وضع القلم الإلكتروني'],
  ['When enabled, the stylus draws while your fingers scroll. Palm rejection stays enabled with the existing drawing tools.','عند تشغيله، القلم الإلكتروني يرسم والأصابع تقلّب الصفحات، مع تجاهل لمس كف اليد.'],
  ['Finger & stylus','الإصبع والقلم'],['Stylus draws','القلم فقط يرسم'],['Your book','كتابك'],['Offline & downloads','بدون إنترنت والتنزيلات'],
  ['Checking saved book content…','جارٍ فحص النسخة المحفوظة…'],['Book text is saved for offline reading','نص الكتاب محفوظ للقراءة بدون إنترنت'],
  ['Open the book online to save an offline copy','افتح الكتاب بالإنترنت لحفظ نسخة على الجهاز'],
  ['Offline availability could not be checked on this browser','تعذّر فحص النسخة المحفوظة في هذا المتصفح'],
  ['Install on your home screen','أضف التطبيق للشاشة الرئيسية'],
  ['Use your browser’s Install app or Add to Home Screen command. On iPhone or iPad, open Share in Safari and choose Add to Home Screen.','من قائمة المتصفح اختَر تثبيت التطبيق أو الإضافة للشاشة الرئيسية. في iPhone وiPad افتح المشاركة في Safari ثم الإضافة للشاشة الرئيسية.'],
  ['Start here','ابدأ من هنا'],['Inside the reader','داخل الكتاب'],['About the authors','عن المؤلفين'],['About this edition','عن هذه الطبعة'],
  ['Reviewers','المراجعون'],['References','المراجع'],['Contact the authors','تواصل مع المؤلفين'],['Open WhatsApp','افتح واتساب'],['Subscription help','مساعدة الاشتراك'],
  ['Close','إغلاق'],['Cancel','إلغاء'],['Save','حفظ'],['Edit','تعديل'],['Delete','حذف'],['Remove','إزالة'],['Reset','إعادة ضبط'],
  ['Are you sure?','هل أنت متأكد؟'],['Back','رجوع'],['Go','اذهب'],['Search','ابحث'],['Search the book','ابحث في الكتاب'],
  ['Find a chapter or topic…','ابحث عن فصل أو موضوع…'],['Find a chapter or topic','ابحث عن فصل أو موضوع'],
  ['Search chapters, topics, or keywords…','ابحث عن فصل أو موضوع أو كلمة…'],['Chapter filters','تصفية الفصول'],
  ['Today','اليوم'],['All topics','كل المواضيع'],['Tap the card to see the answer','اضغط على الكرت لرؤية الإجابة'],['Answer','الإجابة'],
  ['Again','مرة أخرى'],['Knew it','عرفتها'],['Today’s cards are done','أكملت كروت اليوم'],["Today's cards are done",'أكملت كروت اليوم'],
  ['Study all topics','ذاكر كل المواضيع'],['Deck finished','أكملت المجموعة'],['Study all cards again','راجع كل الكروت مرة أخرى'],
  ['Reset progress for this deck','صفّر تقدّم هذه المجموعة'],['Create a test','أنشئ امتحانًا'],['Mode','النظام'],['Tutor','تعلّم'],['Timed','مؤقّت'],
  ['see the answer after each question','الشرح بعد كل سؤال'],['like the exam · 1 min 15 s each','زي الامتحان · دقيقة و١٥ ثانية للسؤال'],
  ['Correct','صحيح'],['Incorrect','غير صحيح'],['Not answered','لم تُجب'],['Used','محلول'],['Unused','غير محلول'],['Marked','معلّم'],['All','الكل'],
  ['all chapters','كل الفصول'],['clear','إلغاء الاختيار'],['select all','اختيار الكل'],['selected','محدّد'],['Number of questions','عدد الأسئلة'],
  ['Start test','ابدأ الامتحان'],['No questions match','لا توجد أسئلة مطابقة'],['Previous tests','الامتحانات السابقة'],['Tap to review','اضغط للمراجعة'],
  ['Reset all question-bank progress','صفّر تقدّم بنك الأسئلة'],['Submit answer','أكّد الإجابة'],['‹ Previous','السابق ›'],['Next ›','‹ التالي'],
  ['Results ›','‹ النتائج'],['Finish test','إنهاء الامتحان'],['End test','إنهاء الامتحان'],['Finish','إنهاء'],['By topic','حسب الموضوع'],
  ['Back to the question bank','الرجوع لبنك الأسئلة'],['Mark question','علّم السؤال'],['All questions','كل الأسئلة'],
  ['Clear all answers, marks and previous tests?','هل تريد مسح كل الإجابات والعلامات والامتحانات السابقة؟'],
  ['No notes yet. In the reader, select text and tap','لا توجد ملاحظات بعد. حدّد الكلام داخل الكتاب واضغط'],['to write one.','لكتابة ملاحظة.'],
  ['No highlights yet. In the reader, select text and tap a colour.','لا يوجد تظليل بعد. حدّد الكلام داخل الكتاب واختَر لونًا.'],
  ['Notes','ملاحظات'],['Highlights','التظليل'],['Note','ملاحظة'],['Highlight','تظليل'],['Underline','خط'],['Pen','قلم'],['Text','نص'],
  ['Hide','إخفاء'],['Show tools','إظهار الأدوات'],['Undo','تراجع'],['Redo','إعادة'],['Page','صفحة'],['Zoom','الحجم'],
  ['Not read','لم أقرأها'],['Read','قرأتها'],['Done','قرأتها'],['Mastered','أتقنتها'],['Size','الحجم'],['Colour','اللون'],['colour','اللون'],
  ['Line','خط مستقيم'],['Underline','تسطير'],['Arrow','سهم'],['Image','صورة'],['Eraser','ممحاة'],['Marker','ماركر'],['Move','تحريك'],['Crop','قص'],
  ['Original','الأصل'],['Lock','تثبيت'],['Unlock','تحرير'],['Highlight colour','لون التظليل'],['Full','كامل'],['Lower half','نص سفلي'],
  ['Underline text','خط تحت الكلام'],['Text box','مربّع النص'],['Marker colour','لون الماركر'],['Page size','حجم الصفحة'],
  ['Notes pen on · tap to turn off','قلم الملاحظات شغّال · اضغط لإيقافو'],['Turn on notes pen','شغّل قلم الملاحظات'],
  ['Show all notes and highlights','عرض كل الملاحظات والتظليل'],['Highlighter on · tap to turn off','التظليل السريع شغّال · اضغط لإيقافو'],
  ['Turn on highlighter','شغّل التظليل السريع'],['🖍 Free marker: highlight anything, including handwriting','🖍 ماركر حر: ظلّل أي حاجة، حتى كتابة القلم'],
  ['Underline on · tap to turn off','الخط السريع شغّال · اضغط لإيقافو'],['Turn on underline','شغّل الخط السريع'],
  ['Text tool on · tap to turn off','النص شغّال · اضغط لإيقافو'],['Turn on text tool','شغّل النص'],
  ['Click anywhere on the page to type. Select existing text to move, edit or delete it.','اضغط أي مكان في الصفحة واكتب. اضغط على نص مكتوب واسحبو لأي مكان، أو عدّلو أو امسحو.'],
  ['Select text with the mouse to add a note immediately.','حدّد أي كلام بالماوس ويفتح ليك مربّع الملاحظة طوالي.'],
  ['Swipe along a line or long-press a word to add a note immediately.','اسحب صباعك بالعرض على السطر، أو اضغط مطوّل على كلمة، ويفتح مربّع الملاحظة طوالي.'],
  ['Select text with the mouse to highlight immediately.','حدّد أي كلام بالماوس ويتظلّل طوالي.'],
  ['Swipe along a line or long-press a word to highlight. Swipe vertically to scroll.','اسحب صباعك بالعرض على السطر، أو اضغط مطوّل على كلمة، ويتظلّل طوالي. السحب لفوق وتحت بيقلّب الصفحات عادي.'],
  ['Highlighter is off: select text, then choose a colour.','التظليل السريع مقفول: لمّا تحدّد كلام بيظهر شريط الألوان وتختار.'],
  ['Select a word or sentence with the mouse to underline immediately.','حدّد أي كلمة أو جملة بالماوس ويتخط تحتها طوالي.'],
  ['Swipe along a line or long-press a word to underline.','اسحب صباعك بالعرض على السطر، أو اضغط مطوّل على كلمة، ويتخط تحتها طوالي.'],
  ['Notes pen is off','قلم الملاحظات مقفول'],['Pen is off','القلم مقفول'],['Text tool is off','النص مقفول'],['Free marker is off','الماركر الحر مقفول'],
  ['Tap the new text position','اضغط المكان الجديد للنص'],['Tap where you want the text','اضغط مكان النص'],['Close pen','اقفل القلم'],['Close text tool','اقفل النص'],
  ['Day','نهار'],['White pages','صفحات بيضاء'],['Warm paper for longer reading','لون دافي ومريح للقراية الطويلة'],['Night','ليلي'],['Dark pages','صفحات غامقة'],
  ['Screen colour','لون الشاشة'],['Page colour','لون الصفحات'],['Light background','خلفية فاتحة'],['Warm, eye-friendly background','لون دافئ مريح للعين'],['Dark background','خلفية غامقة'],
  ['Fill screen width (normal)','ملء عرض الشاشة (عادي)'],['Fill screen width','ملء عرض الشاشة'],['Whole page in view','الصفحة كاملة في الشاشة'],['Normal size','الحجم العادي'],
  ['Smaller','أصغر'],['Larger','أكبر'],['Go to page','الذهاب لصفحة'],['Page number','رقم الصفحة'],['Language','اللغة'],
  ['Coming soon','قريبًا'],['Video coming soon','الفيديو قريبًا'],['Videos coming soon','الفيديوهات قريبًا'],['Topic lecture','محاضرة الموضوع'],
  ['Play video','شغّل الفيديو'],['Resume video','تابع الفيديو'],['Open topic','افتح الموضوع'],['Watch','شاهد'],['Available','متاح'],['No video uploaded yet','لم تُرفع محاضرة هذا الموضوع بعد']
];
var SRR_UI_EN_TO_AR=Object.create(null),SRR_UI_AR_TO_EN=Object.create(null);
SRR_UI_PAIRS.forEach(function(p){if(SRR_UI_EN_TO_AR[p[0]]===undefined)SRR_UI_EN_TO_AR[p[0]]=p[1];if(SRR_UI_AR_TO_EN[p[1]]===undefined)SRR_UI_AR_TO_EN[p[1]]=p[0]});
var SRR_UI_ENGLISH_TITLES=/^(?:Home|Chapters|QBank|Question bank|Question Bank|Study|More|Lectures|Flashcards|Rapid review|Rapid Review|Surgical drugs|Surgical Drugs|Drugs|Clinical & OSCE|OSCE|My notes|My Notes|Medicine Master Review|Book chapters|Book Chapters|Study progress|Study Progress|Recent Lectures|Recent lectures|Upcoming Lectures|Upcoming lectures|Language)$/;
function mrrTranslateUiText(value){
  if(!value||!value.trim())return value;
  var leading=(value.match(/^\s*/)||[''])[0],trailing=(value.match(/\s*$/)||[''])[0],text=value.trim().replace(/\s+/g,' '),translated;
  if(SRR_UI_ENGLISH_TITLES.test(text))return value;
  translated=UI_LANG==='ar'?SRR_UI_EN_TO_AR[text]:SRR_UI_AR_TO_EN[text];
  if(translated===undefined){
    if(UI_LANG==='ar'){
      var pairs=[
        [/^(Highlight|Underline|Pen|Text|Notes) ✓$/,function(m){return (SRR_UI_EN_TO_AR[m[1]]||m[1])+' ✓'}],
        [/^(\d+) new cards for today$/,function(m){return m[1]+' كروت جديدة لليوم'}],
        [/^(\d+) cards for today$/,function(m){return m[1]+' كروت لليوم'}],
        [/^(\d+) of (\d+) done · keep going$/,function(m){return 'أكملت '+m[1]+' من '+m[2]+' · واصل'}],
        [/^Done for today ✓$/,function(){return 'أكملت اليوم ✓'}],
        [/^(\d+) left$/,function(m){return 'باقي '+m[1]}],
        [/^Known (\d+) \/ (\d+)$/,function(m){return 'محفوظ '+m[1]+' / '+m[2]}],
        [/^Done (\d+) \/ (\d+)$/,function(m){return 'مكتمل '+m[1]+' / '+m[2]}],
        [/^Today (\d+) \/ (\d+)$/,function(m){return 'اليوم '+m[1]+' / '+m[2]}],
        [/^(\d+) \/ (\d+) known$/,function(m){return m[1]+' / '+m[2]+' محفوظ'}],
        [/^(\d+) \/ (\d+) cards$/,function(m){return m[1]+' / '+m[2]+' كرت'}],
        [/^All of chapter (\d+)$/,function(m){return 'كل الفصل '+m[1]}],
        [/^Chapter (\d+)$/,function(m){return 'الفصل '+m[1]}],
        [/^(\d+) cards$/,function(m){return m[1]+' كرت'}],
        [/^(\d+) questions$/,function(m){return m[1]+' سؤال'}],
        [/^(\d+) available$/,function(m){return m[1]+' متاح'}],
        [/^(\d+) selected ·$/,function(m){return m[1]+' محدّد ·'}],
        [/^All (\d+)$/,function(m){return 'الكل '+m[1]}],
        [/^(\d+) questions · (Timed|Tutor)$/,function(m){return m[1]+' سؤال · '+(m[2]==='Timed'?'مؤقّت':'تعلّم')}],
        [/^(Correct|Incorrect|Not answered) · answer ([A-E])$/,function(m){return SRR_UI_EN_TO_AR[m[1]]+' · الإجابة '+m[2]}],
        [/^Read in the book · p (\d+) ›$/,function(m){return 'اقرأ في الكتاب · ص '+m[1]+' ‹'}],
        [/^(\d+) of (\d+) correct$/,function(m){return m[1]+' من '+m[2]+' صحيح'}],
        [/^(\d+)-day streak$/,function(m){return 'سلسلة '+m[1]+' أيام'}],
        [/^(\d+) mastered pages$/,function(m){return m[1]+' صفحة متقنة'}],
        [/^(\d+) notes · (\d+) highlights$/,function(m){return m[1]+' ملاحظات · '+m[2]+' تظليل'}],
        [/^Search the book:\s*(.+)$/,function(m){return 'ابحث في الكتاب: '+m[1]}],
        [/^Page (\d+) · (.+)$/,function(m){return 'صفحة '+m[1]+' · '+m[2]}],
        [/^Open in the book · page (\d+)$/,function(m){return 'افتح في الكتاب · صفحة '+m[1]}],
        [/^(\d+)\/(\d+) pages read(?: · (\d+) mastered)?$/,function(m){return m[1]+'/'+m[2]+' صفحات مقروءة'+(m[3]?' · '+m[3]+' متقنة':'')}],
        [/^Not started · (\d+) pages?$/,function(m){return 'لم تبدأ · '+m[1]+' صفحة'}],
        [/^marker size (\d+)$/,function(m){return 'حجم الماركر '+m[1]}],
        [/^Reading progress: (\d+)%$/,function(m){return 'تقدّم القراءة: '+m[1]+'%'}]
      ];
      for(var i=0;i<pairs.length;i++){var match=text.match(pairs[i][0]);if(match){translated=pairs[i][1](match);break}}
    }else{
      var status=text.match(/^(تظليل|خط|قلم|نص|ملاحظات) ✓$/);
      if(status)translated=(SRR_UI_AR_TO_EN[status[1]]||status[1])+' ✓';
    }
  }
  return translated===undefined?value:leading+translated+trailing;
}
var SRR_UI_PROTECTED='.bk,#bookPages,script,style,svg,canvas,textarea,[contenteditable="true"],[data-no-ui-translate],#homeName,#homeChapterName,.mrr-profile-card h3,.mrr-profile-name,.fc .tx,.fc .face.q .k,.qbq,.qbo,.qbe p,.qbtop,.qbprev .l,.hli,.gtip,.mrr-ch-title h3,.mrr-ch-title p,.mrr-explore-card b,.mrr-continue-learning b,.tdl,.tdhd .tdt,#results .ri b,#results .ri span span,[data-topic-title]';
var SRR_UI_ROOTS='#app>.bar,#sideNav,#tabs,#home,#chaptersWrap,#studyWrap,#moreWrap,#progressWrap,#installWrap,#cards>.wrap,#search>.wrap,#qbank>.wrap,#lectures>.wrap,#readerNav,#rbar,#penFly,#hlbar,.inkbar,.bmmenu,#sheet .in,#nbox,#welc,#opening,#lisTip,#lectureVideoDialog';
function mrrUiProtected(element){
  if(!element||element.nodeType!==1)return true;
  if(element.closest(SRR_UI_PROTECTED))return true;
  if(element.closest('#subtitle')&&document.getElementById('reader')&&!document.getElementById('reader').hidden)return true;
  if(!element.closest('.mrr-ch-cover')&&element.matches('.mrr-ch-topic>span>b,.mrr-ch-topic>span>small'))return true;
  return false;
}
function mrrUiEligible(element){return element&&element.nodeType===1&&!mrrUiProtected(element)&&!!element.closest(SRR_UI_ROOTS)}
function mrrTranslateUiNode(node){
  var parent=node.parentElement;if(!parent||mrrUiProtected(parent))return;
  var state=SRR_LANGUAGE_TEXT.get(node),value=node.nodeValue;
  if(!state||value!==state.output)state={source:value,output:value};
  var next=mrrTranslateUiText(state.source);state.output=next;SRR_LANGUAGE_TEXT.set(node,state);
  if(value!==next)node.nodeValue=next;
}
function mrrTranslateUiAttributes(element){
  if(mrrUiProtected(element))return;
  var state=SRR_LANGUAGE_ATTRS.get(element)||{};
  ['placeholder','aria-label','title'].forEach(function(attribute){
    if(!element.hasAttribute(attribute))return;
    var value=element.getAttribute(attribute),item=state[attribute];
    if(!item||value!==item.output)item={source:value,output:value};
    var next=mrrTranslateUiText(item.source);item.output=next;state[attribute]=item;
    if(value!==next)element.setAttribute(attribute,next);
  });
  SRR_LANGUAGE_ATTRS.set(element,state);
}
var SRR_DIRECTIONS_FRAME=0;
function mrrUiDirections(){
  var app=document.getElementById('app');if(!app)return;
  app.lang=UI_LANG;app.classList.toggle('mrr-ar',UI_LANG==='ar');
  var direction=UI_LANG==='ar'?'rtl':'ltr';
  [].forEach.call(document.querySelectorAll('#penFly,#hlbar,.inkbar,.bmmenu,#sheet .in,#nbox,.mrr-setting-group,.mrr-utility-card,.mrr-profile-card,.mrr-choice-grid'),function(element){element.lang=UI_LANG;element.dir=direction});
  // Stable physical toolbar order; the labels use the selected device language.
  var rail=document.getElementById('rbar');if(rail){rail.lang=UI_LANG;rail.dir='ltr'}
  [].forEach.call(document.querySelectorAll('.mrr-page-head h2,#tabs button,#sideNav .mrr-side-brand,.mrr-ch-title h3,.mrr-explore-card b,.mrr-tool-card h3,.hm-ti h2,.hm-t>b'),function(element){element.lang='en';element.dir='ltr'});
  [].forEach.call(document.querySelectorAll('.mrr-profile-card h3,#homeName,[data-topic-title]'),function(element){element.dir='auto'});
}
function mrrApplyLanguage(rootNode){
  if(typeof document==='undefined'||SRR_LANGUAGE_BUSY)return;
  SRR_LANGUAGE_BUSY=true;
  if(SRR_LANGUAGE_OBSERVER)SRR_LANGUAGE_OBSERVER.disconnect();
  try{
    var roots=[];
    if(rootNode&&rootNode.nodeType===3){if(mrrUiEligible(rootNode.parentElement))mrrTranslateUiNode(rootNode);return}
    if(rootNode&&rootNode.nodeType===1&&mrrUiEligible(rootNode))roots=[rootNode];
    else if(rootNode&&rootNode.nodeType===1&&!mrrUiProtected(rootNode))roots=[].slice.call(rootNode.querySelectorAll(SRR_UI_ROOTS));
    else if(!rootNode||rootNode===document||rootNode===document.body)roots=[].slice.call(document.querySelectorAll(SRR_UI_ROOTS));
    roots.forEach(function(element){
      if(mrrUiProtected(element))return;
      mrrTranslateUiAttributes(element);
      [].forEach.call(element.querySelectorAll('[placeholder],[aria-label],[title]'),mrrTranslateUiAttributes);
      // Explicit translations belong on a text-only label, keeping SVG icons intact.
      [].forEach.call(element.querySelectorAll('[data-i18n-ar][data-i18n-en]'),function(label){if(!mrrUiProtected(label)&&!label.children.length)label.textContent=UI_LANG==='ar'?label.dataset.i18nAr:label.dataset.i18nEn});
      var walker=document.createTreeWalker(element,NodeFilter.SHOW_TEXT),nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
      nodes.forEach(mrrTranslateUiNode);
    });
    /* Speed (12 Nov 2026): the direction pass reads the whole document, so a change inside one panel only asks for it once per frame */
    if(!rootNode||rootNode===document||rootNode===document.body)mrrUiDirections();
    else if(!SRR_DIRECTIONS_FRAME)SRR_DIRECTIONS_FRAME=requestAnimationFrame(function(){SRR_DIRECTIONS_FRAME=0;mrrUiDirections()});
  }finally{
    SRR_LANGUAGE_BUSY=false;
    if(SRR_LANGUAGE_OBSERVER&&SRR_LANGUAGE_READY)SRR_LANGUAGE_OBSERVER.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['placeholder','aria-label','title']});
  }
}
function mrrOpenLanguage(){
  if(typeof openSheet!=='function')return;
  openSheet('Language','<section class="mrr-utility-card mrr-language-panel"><h4>'+tr('لغة هذا الجهاز','Language on this device')+'</h4><p>'+tr('اختَر لغة الأزرار والشرح. عناوين الأقسام الرئيسية ومحتوى الكتاب الطبي تظل بالإنجليزية.','Choose the language of controls and guidance. Main section titles and the medical book stay in English.')+'</p><div class="mrr-choice-grid">'+
    '<button type="button" class="mrr-choice'+(UI_LANG==='ar'?' on':'')+'" data-ui-lang="ar" aria-pressed="'+(UI_LANG==='ar')+'"><b lang="ar" dir="rtl">العربية</b><small>'+tr('اللغة الافتراضية','Default language')+'</small></button>'+
    '<button type="button" class="mrr-choice'+(UI_LANG==='en'?' on':'')+'" data-ui-lang="en" aria-pressed="'+(UI_LANG==='en')+'"><b lang="en" dir="ltr">English</b><small>'+tr('واجهة إنجليزية','English interface')+'</small></button></div><p>'+tr('الاختيار محفوظ على هذا الجهاز ولا يغيّر ملاحظاتك أو تقدّمك.','This choice is saved on this device and does not change your notes or progress.')+'</p></section>');
  mrrApplyLanguage(document.getElementById('sheet'));
}
function setUiLanguage(language){
  if(language!=='ar'&&language!=='en')return;
  var languageOpen=!!document.querySelector('#sheetBody .mrr-language-panel');
  UI_LANG=language;st('lang',language);
  if(typeof mrrRefreshLocalizedUI==='function')mrrRefreshLocalizedUI();
  else if(typeof SRR_READY!=='undefined'&&SRR_READY&&typeof mrrUpdateActiveViews==='function')mrrUpdateActiveViews();
  if(languageOpen)mrrOpenLanguage();
  mrrApplyLanguage();
  if(languageOpen){var selected=document.querySelector('#sheetBody [data-ui-lang="'+language+'"]');if(selected)try{selected.focus({preventScroll:true})}catch(e){selected.focus()}}
}
function initUiLanguage(){
  if(SRR_LANGUAGE_READY){mrrApplyLanguage();return}
  SRR_LANGUAGE_READY=true;st('lang',UI_LANG);mrrApplyLanguage();
  document.addEventListener('click',function(event){var choice=event.target.closest('[data-ui-lang]');if(!choice)return;event.preventDefault();try{localStorage.setItem('smr-langown','1')}catch(e){}setUiLanguage(choice.dataset.uiLang)});
  /* inside the Student Master Review platform the book follows the platform language unless the student chose one here (owner, 11 Nov 2026) */
  window.__smrLang=function(l){if((l==='ar'||l==='en')&&l!==UI_LANG)setUiLanguage(l)};
  if(typeof MutationObserver!=='undefined'){
    SRR_LANGUAGE_OBSERVER=new MutationObserver(function(records){
      if(SRR_LANGUAGE_BUSY)return;
      records.forEach(function(record){
        var target=record.target.nodeType===3?record.target.parentElement:record.target;
        if(!target||(target.closest&&target.closest('#pages')))return;   // book pages are never translated: skip their changes at once
        if(mrrUiEligible(target))SRR_LANGUAGE_PENDING.add(target);
        if(record.addedNodes)[].forEach.call(record.addedNodes,function(node){
          if(node.nodeType!==1||mrrUiProtected(node))return;
          if(mrrUiEligible(node))SRR_LANGUAGE_PENDING.add(node);
          else [].forEach.call(node.querySelectorAll(SRR_UI_ROOTS),function(element){if(mrrUiEligible(element))SRR_LANGUAGE_PENDING.add(element)});
        });
      });
      if(!SRR_LANGUAGE_PENDING.size||SRR_LANGUAGE_FRAME)return;
      SRR_LANGUAGE_FRAME=requestAnimationFrame(function(){SRR_LANGUAGE_FRAME=0;var roots=Array.from(SRR_LANGUAGE_PENDING);SRR_LANGUAGE_PENDING.clear();roots.forEach(mrrApplyLanguage)});
    });
    SRR_LANGUAGE_OBSERVER.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['placeholder','aria-label','title']});
  }
}

# أدوات الفريق

## سكربتات
- `gemini_flash.sh`: يرسل نص لـ Gemini Flash للشغل الخفيف (كابشنات، ترجمة، نصوص قصيرة).
- `remove_bg.sh`: يشيل خلفية صورة أو مجلد صور بأداة rembg (مجاني، على الجهاز، بدون مفتاح). الموديل الفايز والافتراضي `birefnet-hrsod` (أنظف حواف في تجربة ٢٩ نوفمبر ٢٠٢٦)، وتقدر تعطيه اسم موديل ثاني كخيار ثالث، و`--clean` ينظف الحواف بعد التفريغ. ممنوع `bria-rmbg` (تجاري مدفوع). أول مرة يثبت نفسه في `~/.cache/rembg-venv`. مثال: `tools/remove_bg.sh صورة.jpg طلع.png birefnet-hrsod --clean`
- `clean_edges.py`: ينظف حواف صورة مفرغة: يشيل لون الخلفية (مثل الخشب) من الحافة، ياكل ١–٢ بكسل، وينعم الشفافية. يحتاج numpy وPillow بس. مثال: `python3 tools/clean_edges.py طلع.png نظيف.png --erode 2`
- `ai_letter.py`: يولد حرف ثري دي مصنوع من أداة (نحاسي أو أي خامة) بالذكاء الاصطناعي على الجهاز، مجاني بلا مفتاح ولا كريدت (SDXL-Turbo + ControlNet Scribble). ~١٢ ثانية للصورة. طريقة التثبيت والاستخدام في أول الملف. مثال: `~/.cache/sd-venv/bin/python tools/ai_letter.py A "a copper camera tripod with a camera on top" طلع/`
- `transcribe.py`: يفرغ كلام فيديو أو صوت بالعربي مع توقيت لكل جملة (Gemini Flash مجاني، ويرجع لـ flash-lite إذا خلص حد الأول)، و`--expect` يقارن بالنص المتوقع ويطلع الفروقات ونسبة التطابق. مثال: `python3 tools/transcribe.py clip.mp4 --expect "النص"`
- `qa_check.py`: فحص آلي لفيديو قبل التسليم (ffmpeg بس، مجاني): المقاس وfps والمدة والصوت ومستواه (LUFS والذروة) والصمت الطويل والشاشة السودا والفريم الجامد، ويسوي contact sheet لقطة كل ثانية. `--transcribe` يفرغ الكلام بعد، و`--size 1080x1350` للبوست. مثال: `python3 tools/qa_check.py فيديو.mp4 --transcribe`
- `logo_animator/`: موشن لوقو لأي زبون بأمر واحد (مجاني، Chromium + ffmpeg + صوت مولد بالكود): ٩ ستايلات، مقاس 1080×1080 و1080×1920، -14 LUFS. مثال: `python3 tools/logo_animator/animate.py --logo لوقو.png --style shine --color "#FF7A1A" --out out.mp4` أو `--all --out مجلد/`. الشرح في `tools/logo_animator/README.md`.
- `transitions.py`: يلصق كليبات ورا بعض بانتقالات جاهزة (ffmpeg بس، مجاني): whip وzoom وglitch وlightleak وflash وأشكال (دائرة، قطري، شرايح)، وأي انتقال من ٥٨ انتقال في xfade. `--sfx` يحط مؤثر صوتي مناسب على كل انتقال أوتوماتيك. مثال: `python3 tools/transitions.py a.mp4 b.mp4 c.mp4 -o out.mp4 --type whip,glitch --sfx`
- `sfx_gen.py`: مولّد مؤثرات صوتية بالكود (ملكنا، بلا حقوق، بدون نت): whoosh وriser وimpact وpop وclick وglitch وsparkle وchime وding وswipe. مثال: `python3 tools/sfx_gen.py --all مجلد/` أو `python3 tools/sfx_gen.py whoosh طلع.wav`. عينات جاهزة في `jassim/jlab/tools-scout/sfx/`.
- `voice_edge.py`: فويس أوفر مجاني بأصوات Edge، فيها صوت **بحريني** (ar-BH-LailaNeural وar-BH-AliNeural) وكويتي وإماراتي وقطري، مع سرعة ونبرة وملف كابشن `--srt`. بدون مفتاح، بس خدمة مايكروسوفت مو رسمية للاستخدام التجاري (احتياط لـGemini TTS). مثال: `~/.cache/tts-venv/bin/python tools/voice_edge.py "النص" طلع.mp3 --rate=-6% --srt`
- `voice_chatterbox.py`: فويس أوفر على الجهاز بموديل Chatterbox (MIT، تجاري مسموح): عربي، تحكم بالحماس `--emo`، واستنساخ صوت من مقطع ٥–١٠ ثواني `--ref` (بإذن صاحب الصوت بس). ~٣٠–٦٠ ثانية للجملة. مثال: `~/.cache/chatterbox-venv/bin/python tools/voice_chatterbox.py "النص" طلع.wav --ref مرجع.wav --emo 0.6`
- `voice_audar.py`: فويس خليجي واستنساخ صوت بموديل Audar-TTS (تجاري مسموح). **ما يشتغل للحين:** الكودك حقه (neucodec) يبي حساب Hugging Face مجاني وتوكن، وهذا يحتاج موافقة جاسم.
- `ideas.sh`: بروبمتات جاهزة للزتني على Gemini Flash (مجاني بدل Claude): hooks وreels وcaptions وcalendar وscript. مثال: `tools/ideas.sh reels "موشن لوقو للمحلات" "ترند: قبل وبعد"`
- `tracker.py`: لوحة طلبات بسيطة (CSV + صفحة `jassim/jlab/tracker/board.md` تنقرا من الآيفون): add وmove وnote وlist، وتعلّم المتأخر. مثال: `python3 tools/tracker.py add "موشن لوقو" --client "مخبز" --due 2026-12-05`
- `apify_trends.py`: يجيب أعلى الريلز من انستا وتيك توك لأي هاشتاق أو كلمات (مثل «مطاعم البحرين») عن طريق Apify، ويطلع ملف md فيه الرابط والمشاهدات والتفاعل والهوك للزتني وسمير. الخطة المجانية ٥ دولار رصيد بالشهر، والسكربت يحط سقف نتايج عشان ما يصرف. **ما يشتغل للحين:** يبي توكن Apify (متغير `APIFY_TOKEN` أو البروكسي) وفتح `api.apify.com`، وهذا يبي موافقة جاسم. `--dry-run` يجرب بدون نت. مثال: `python3 tools/apify_trends.py "مطاعم البحرين" "مشاريع منزلية" --limit 30`
- `talking_still.py`: يخلي صورة ثابتة **تتكلم** على صوت (مجاني، على الجهاز، بلا نت ولا مفتاح): الفك ينزل والفم ينفتح على قد علو الصوت، وهزة راس ونفَس خفيف. مو ذكاء اصطناعي، بس ينفع للقطات الكوميدي القصيرة (بشر أو قطاوة). ~١٥ ثانية لكل ٤ ثواني. `--preview` يوريك مكان الفم قبل. مثال: `python3 tools/talking_still.py صورة.jpg صوت.wav طلع.mp4 --mouth 408,323 --mouth-w 30`
- `product_photo.py`: يوحّد صور منتجات المتجر بأمر واحد (مجاني، على الجهاز): يشيل الخلفية (birefnet-hrsod عن طريق `remove_bg.sh`)، يحط القطعة في النص على خلفية كريمي #FFF9F2 مع ظل ناعم، ويطلع WebP وJPG. يقبل مجلد كامل، و`--sheet` يسوي صورة مراجعة. صور الآيفون HEIC تنقرا إذا شغلته بـ `~/.cache/rembg-venv/bin/python`. ~٤٠ ثانية للصورة. مثال: `python3 tools/product_photo.py صور/ -o طلع/ --sheet`
- `web_images.py`: يضغط صور الموقع (بنرات، أقسام) لـ WebP خفيف ويصغرها ويشيل بيانات الصورة (مثل موقع GPS من الآيفون)، و`--avif` نسخة أخف بعد. Pillow بس، مجاني. مثال: `python3 tools/web_images.py بنر.png -o طلع/ --max 1600`
- `site_check.sh`: يفحص سرعة أي صفحة وSEO وسهولة الاستخدام بأداة Lighthouse من جوجل (مجانية، على الجهاز بكروم، بلا مفتاح)، ويطلع الدرجات وأهم المشاكل بالعربي + تقرير HTML. الافتراضي موبايل، و`--desktop` للكمبيوتر. مثال: `tools/site_check.sh https://rozahut.com طلع/`
- `liquid_check.mjs`: يفحص سكشن Liquid قبل لا نرفعه على Zoho Commerce (أخطاء الصياغة، السكيما، الإعدادات الناقصة، ألوان برا الهوية، صور بلا alt)، و`--render بيانات.json --png` يطلع معاينة موبايل. يوفر محاولات وكريدت Claude. مكتبة liquidjs المجانية (تنثبت مع `site_check.sh`). مثال: `node tools/liquid_check.mjs بنر.liquid --render بيانات.json --png معاينة.png`
- `captions_local.py`: كابشن **كلمة بكلمة** بالعربي على الجهاز (faster-whisper، MIT، مجاني بلا مفتاح ولا حد يومي): يطلع srt عادي وsrt كلمة كلمة وJSON جاهز لـRemotion وHyperFrames. ~١١ ثانية لمقطع ١٦ ثانية. يحتاج مراجعة إملاء خفيفة. مثال: `~/.cache/editkit-venv/bin/python tools/captions_local.py فيديو.mp4`
- `auto_cut.sh`: يقص السكتات والوقفات من فيديو أو صوت أوتوماتيك (auto-editor، مفتوح المصدر، مجاني)، أو يطلع تايملاين لبريمير وريزولف. مثال: `tools/auto_cut.sh خام.mp4 طلع.mp4 0.2s`
- `fonts_ar.sh`: ينزل ٢٠ خط عربي مجاني (رخصة OFL، تجاري مسموح) من Google Fonts في `jassim/jlab/fonts/` مع الرخص، ويطلع صورة معاينة `_preview.png` فيها كل خط ووين ينفع (عرس، روضات، رمضان، محلات). بلا مفتاح. مثال: `tools/fonts_ar.sh` أو `tools/fonts_ar.sh مجلد/ "نص المعاينة"`
- `qr_brand.py`: باركود QR بألوان الزبون ونقاط دائرية ولوقو في النص (لوكيشن القاعة في الدعوات، واتساب برسالة جاهزة، واي فاي للمحل)، ويفحص بنفسه إنه ينقرا كبير وصغير قبل لا يسلمه، ويطلع PNG وSVG للطباعة. مجاني (segno وzxing-cpp). التثبيت في أول الملف. مثال: `~/.cache/qr-venv/bin/python tools/qr_brand.py --wa 973XXXXXXXX --msg "أبي أطلب" طلع.png --logo لوقو.png --dots`
- `print_ready.py`: يحول التصميم لـPDF جاهز للمطبعة: مقاس بالملي (a3 لين a6، كرت شخصي، 4x6...)، هامش قص ٣ ملي، علامات قص، 300 DPI، ويحذر إذا الدقة واطية. `--cmyk` تحويل بسيط. Pillow بس، مجاني. مثال: `python3 tools/print_ready.py دعوة.png --size a5 -o دعوة.pdf`
- `qa_checklist.md`: قائمة التدقيق الثابتة (عام، كوخ روزا، جاسم الشخصي) اللي يمشي عليها بوخلف قبل لا يطلع أي شغل.

## مساعدات اللوقو (`jassim/logo/helpers/`)
- `check_small.py`: ياخذ لوقو PNG ويطلع صورة وحدة فيها نسخ ١٢٨ و٦٤ و٤٠ بكسل على خلفية فاتحة وغامقة، عشان نشوف الاسم ينقرا صغير ولا. `--circle` يقصه دائري مثل البروفايل. مثال: `python3 jassim/logo/helpers/check_small.py لوقو.png --circle`
- `copper.svg`: تدرجات نحاسي معدني جاهزة (مصقول، مفرّش، قبة لامعة، حافة) وفلتر ظل وفلتر ثري دي خفيف، تنسخون الـ defs في أي SVG. المعاينة في `copper_preview.png`.
- `icons/`: أيقونات مجانية بالرخصة التجارية (Lucide وTabler وPhosphor وIconoir وMDI) مرتبة حسب حروف JASSIM ALMUHANNA، والرخص في `icons/LICENSES/`، والمعاينة في `icons/_preview.png`.

## خدمات مجانية
- **Pollinations:** النصوص مجانية. الصور المجانية **صورة وحدة كل ٤٥ ثانية** (وموديلها المجاني صار `sana` بس مو flux، وعليه علامة مائية، وجودته ضعيفة للحروف: جربناه ٢٩ نوفمبر ٢٠٢٦، استخدموا `ai_letter.py` بداله) لكل جهاز، وأكثر من جذي يبي مفتاح أو رصيد مدفوع (جربناه ٢٩ نوفمبر ٢٠٢٦).

## Skills (موجودة في `.claude/skills/`)
- `lemo-opuscar`: أفلام وريلز قصيرة بـ٩٩ ستايل.
- `design-taste-frontend` (Taste Skill): يعطي ذوق احترافي لتصميم المواقع وصفحات الهبوط، نستخدمه لما نسوي أو نعدل موقع أو صفحة. يحتاج Node 22 وكروم (موجودين).
- `hyperframes` (+ `hyperframes-cli` و `hyperframes-registry`): فيديو بالكود (HTML يتحول فيديو)، نستخدمه للريلز والموشن جرافيك والكابشنات. يحمّل برنامجه من npm أول مرة، ومجاني.
- `last30days`: يبحث وش الترند والكلام عن أي موضوع آخر ٣٠ يوم (Reddit، يوتيوب، X...)، نستخدمه قبل نكتب أفكار محتوى. يشتغل مجاني بمصادر محدودة، والمفاتيح اختيارية.
- `seo` (+ `seo-audit` و `seo-page` و `seo-technical` و `seo-local` وغيرها): يفحص المواقع ويعطي تقرير SEO، نستخدمه لصفحة الروابط أو أي موقع. سكربتاته تحتاج تثبيت مكتبات Python أول، وبدونها يفحص بالبحث والقراءة.
- `social` و `ad-creative` و `copywriting` و `offers` و `marketing-psychology` (من marketingskills، مجاني MIT): كتابة بوستات وهوكات وإعلانات ميتا وتيك توك وتصميم العروض. معدلة: تكتب بالبحريني، وممنوع تخترع أسعار أو عروض.
- `canvas-design` (من Anthropic، مجاني): يصمم بوستر أو بوست ثابت PNG أو PDF بذوق فني، ومعاه خطوط جاهزة.
- `theme-factory` (من Anthropic، مجاني): ١٠ ثيمات ألوان وخطوط جاهزة، أو يسوي ثيم جديد ويطبقه على أي شغل.
- `remotion-*` (١٤ سكل من Remotion، أهمها `remotion-best-practices`): فيديو وموشن بالكود (React)، احتياط لـHyperFrames للأنيميشن المعقد. مجاني للأفراد والشركات لين ٣ موظفين. يحتاج `npm install` أول مرة، وسكل الخرايط (`remotion-maps`) يبي مفتاح MapTiler فلا نستخدمه.
- `video-shotcraft` (Apache 2.0، مجاني): ١٢٥ كرت لقطات موشن جاهزة (افتتاح، انتقالات، خطوط، كاميرا) وقالب Remotion لإعلانات المنتجات، ومعاه ٥ موسيقى Mixkit مجانية. نسخة مقصوصة: شلنا أداة النشر، وأصوات Freesound تبي مفتاح. يحتاج `npm install` في القالب.
- `motion-design` (من LottieFiles، MIT، مجاني): قواعد التوقيت والحركة والانسيابية، نقراه قبل أي أنيميشن عشان تطلع الحركة ناعمة واحترافية.
- `frontend-design` (من Anthropic، مجاني): ذوق تصميم واجهات ومواقع بعيد عن الشكل المكرر، مكمّل لـ`design-taste-frontend`.

- `hf_moda.py`: حركة شفايف **بالذكاء الاصطناعي** من صورة وجه + صوت (MoDA على Hugging Face، مجاني بحساب جاسم والمفتاح محفوظ). أحسن بوايد من `talking_still.py` للبشر. مثال: `python3 tools/hf_moda.py وجه.jpg صوت.wav طلع.mp4 Happiness`. بعدها نرجع الوجه لمكانه في المشهد بحواف ناعمة (شوف `jassim/videos/team-breakfast/talk/`).

- **مهارات GSAP الرسمية** (`.claude/skills/gsap-*`، رخصة MIT، من github.com/greensock/gsap-skills، انضافت 2026-12-03): تعلّم Claude يكتب حركة ناعمة واحترافية (timelines، easing، scroll). كل إضافات GSAP صارت مجانية حتى للتجاري. تنفع مع HyperFrames وتصاميم HTML.

- **تثبيت أوتوماتيكي (٦ ديسمبر ٢٠٢٦):** بيئة الجلسات فيها أمر تثبيت يركّب `~/.cache/editkit-venv` (faster-whisper + auto-editor) بروحه في كل جلسة جديدة، عشان `captions_local.py` و`auto_cut.sh` يكونون جاهزين دايماً.

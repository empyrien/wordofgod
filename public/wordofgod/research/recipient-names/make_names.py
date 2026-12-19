"""Write names.json: romanised names in the catalogue's recipient field and their Arabic spelling."""
import json
MEN = """muhammad محمد|ali علي|husayn حسين|hasan حسن|rida رضا|ahmad احمد|mihdi مهدي|mahdi مهدي|akbar اكبر|baqir باقر|javad جواد|jawad جواد
ibrahim ابراهيم|nabil نبيل|kazim كاظم|sadiq صادق|taqi تقي|samandar سمندر|amin امين|karim كريم|mustafa مصطفي|ismail اسمعيل|ismayn اسمعيل|ismain اسمعيل
haydar حيدر|mahmud محمود|rahim رحيم|dhabih ذبيح|varqa ورقا|jafar جعفر|jamal جمال|asdaq اصدق|yusuf يوسف|yusif يوسف|musa موسي|abbas عباس|ashraf اشرف
hashim هاشم|khalil خليل|qasim قاسم|sulayman سليمن|hadi هادي|yahya يحيي|naqi نقي|asghar اصغر|andalib عندليب|salman سلمان|muhsin محسن|habib حبيب|jalal جلال
azim عظيم|rasul رسول|majid مجيد|nasir نصير|rajab رجب|asad اسد|hamid حميد|askar عسكر|samad صمد|baqi باقي|ghani غني|aziz عزيز|rafi رفيع|murtida مرتضي|tahir طاهر
shafi شفيع|badi بديع|salih صالح|jalil جليل|hudhud هدهد|ahad احد|vahid وحيد|kamal كمال|munir منير|davud داود|iskandar اسكندر|mumin مومن|faraj فرج|shahid شهيد
murad مراد|manuchihr منوچهر|khudadad خداداد|hidayat هدايت|dhakir ذاكر|jabbar جبار|ghaffar غفار|quddus قدوس|qanbar قنبر|farhad فرهاد|yaqub يعقوب|kalim كليم
radi راضي|bashir بشير|masud مسعود|nawruz نوروز|maqsud مقصود|naim نعيم|basir بصير|isa عيسي|masih مسيح|yunis يونس|rustam رستم|ishaq اسحق|safar صفر|ghafur غفور
shaban شعبان|sharif شريف|uthman عثمان|jamshid جمشيد|bahram بهرام|sabir صابر|iqbal اقبال|anis انيس|ayyub ايوب|hakim حكيم|fadil فاضل|afnan افنان|nazir ناظر
sultan سلطان|zaman زمان|sattar ستار|malik مالك|adil عادل|rashid رشيد|safdar صفدر|dayyan ديان|hamzih حمزه|ghulam غلام|fath فتح|nasr نصر|himmat همت|mahbub محبوب
asadullah اسدالله|nasrullah نصرالله|habibullah حبيبالله|farajullah فرجالله|fadlullah فضلالله|azizullah عزيزالله|ataullah عطاالله|lutfullah لطفالله|shukrullah شكرالله
nurullah نورالله|fathullah فتحالله|inayatullah عنايتالله|nimatullah نعمتالله|rahmatullah رحمتالله|diyaullah ضياالله|faydullah فيضالله|amanullah امانالله
hubbullah حبالله|tarazullah طرازالله|khayrullah خيرالله|ruhullah روحالله|badiullah بديعالله|yadullah يدالله|izzatullah عزتالله|valiyullah وليالله|barakatullah بركتالله
sayfullah سيفالله|khadimullah خادمالله|abdullah عبدالله|ismullah اسمالله|abutalib ابوطالب|abu_talib ابوطالب|abul_hasan ابوالحسن|abul_qasim ابوالقاسم|abulqasim ابوالقاسم
abul_fadl ابوالفضل|abul_husayn ابوالحسين|abul_maali ابوالمعالي|zaynul_muqarrabin زينالمقربين|zaynul_abidin زينالعابدين|kamalid_din كمالالدين|kamalud_din كمالالدين
majdid_din مجدالدين|majdud_din مجدالدين|nurud_din نورالدين|tajud_din تاجالدين|bahaud_din بهاالدين|sayfud_din سيفالدين|abdul_husayn عبدالحسين|abdul_karim عبدالكريم
abdur_rahim عبدالرحيم|abdul_rahim عبدالرحيم|abdul_baha عبدالبها|abdul_hamid عبدالحميد|abdul_baqi عبدالباقي|abdul_ghani عبدالغني|abdul_ali عبدالعلي|abdul_vahhab عبدالوهاب
abdul_vahab عبدالوهاب|abdul_ahad عبدالاحد|abdus_samad عبدالصمد|abdul_samad عبدالصمد|abdul_majid عبدالمجيد|abdur_razzaq عبدالرزاق|abdul_razzaq عبدالرزاق
abdur_rahman عبدالرحمن|abdul_muhammad عبدالمحمد|abdul_javad عبدالجواد|abdul_mihdi عبدالمهدي|abdur_rasul عبدالرسول|abdul_rasul عبدالرسول|abdul_khaliq عبدالخالق
abdul_azim عبدالعظيم|abdulazim عبدالعظيم|abdur_rauf عبدالرووف|abdul_jalil عبدالجليل|abdul_ghafur عبدالغفور|abdul_ghaffar عبدالغفار|abdul_mutallib عبدالمطلب
abdus_sattar عبدالستار|abdul_aziz عبدالعزيز|abdul_vahid عبدالواحد|abdul_mumin عبدالمومن|abdul_qadir عبدالقادر"""
WOMEN = """fatimih فاطمه|khadijih خديجه|sakinih سكينه|zahra زهرا|maryam مريم|gawhar گوهر|hajar هاجر|havva حوا|masumih معصومه|rubabih ربابه|shirin شيرين|nargis نرگس
tuba طوبي|ruqiyyih رقيه|mardiyyih مرضيه|shamsiyyih شمسيه|tahirih طاهره|radiyih راضيه|bahiyyih بهيه|kulthum كلثوم|bilqays بلقيس|shahrbanu شهربانو|hamidih حميده
habibih حبيبه|safiyyih صفيه|aminih امينه|sharifih شريفه|hakimih حكيمه|sughra صغري|jamaliyyih جماليه|izziyyih عزيه|ahdiyyih عهديه|samadiyyih صمديه|alaviyyih علويه
hubbiyyih حبيه|amatullah امهالله|khavar خاور|thamarih ثمره|varaqih ورقه"""
def table(s):
    return {k.replace("_", " "): v for k, v in (x.split() for x in s.replace("\n", "|").split("|") if x)}
json.dump({"men": table(MEN), "women": table(WOMEN)}, open("names.json", "w"), ensure_ascii=False, indent=1)

"""Fixed source filters. No target words are emitted by the survey."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import sys
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"partial-inventory"))
from inventory import normalize, paragraphs, records, SNAPSHOT, link

# Group visible words and a few inflections by an image or doctrinal subject.
def lexicon(s):
    d = {}
    for row in normalize_rows(s):
        for w in row.split():
            d.setdefault(w, row.split()[0])
    return d


def normalize_rows(s):
    return [normalize(r) for r in s.strip().splitlines() if r.strip()]


IMAGE = lexicon("""
شمس شموس
قمر اقمار بدر هلال
نجم نجوم كوكب كواكب انجم
فجر صباح صبح سحر اسحار
ليل ليالي نهار
ضوء نور انوار ضياء شعاع اشعة سراج مصباح مصابيح مشكاة مشكوة
ظلمة ظلمات ظلام
سماء سموات سماوات افق افاق
تراب طين غبار ارض ارضين
جبل جبال طور صخر حجر احجار
بحر بحار ابحر محيط يم امواج موج لجج
نهر انهار كوثر ماء مياه ينبوع ينابيع سلسبيل جداول
مطر امطار غيث سحاب غمام غمائم سحائب قطرات قطرة
ريح رياح نسيم نسائم ارياح هبوب عاصفة
نار نيران شعلة لهيب قبس جمر
شجر شجرة اشجار سدرة اغصان غصن ورق اوراق افنان اصلها فرعها
ثمر ثمار اثمار فاكهة فواكه
ورد وردة ازهار زهر زهرة ريحان سنبل
بستان بساتين حدائق حديقة روضة رياض
طير طيور حمام حمامة ورقاء بلبل عنقاء جناح اجنحة
اسد اسود ذئب ذئاب غنم ابل خيل
لؤلؤ لؤلؤة لالي در درر جواهر جوهر ياقوت ذهب فضة
وجه وجوه عين عيون بصر ابصار اذن اذان يد ايادي ايدي كف اقدام
باب ابواب مفتاح مفاتيح بيت بيوت قصر قصور بنيان ركن اركان
صراط طريق طرق سبيل سبل
عرش عروش كرسي كراسي
ثوب اثواب قميص رداء حجاب حجب ستر استار
مراة مرايا زجاج زجاجة
سفينة سفن فلك شاطئ ساحل
قلم اقلام لوح الواح صحف صحيفة مداد قرطاس سطر سطور
كاس كؤوس خمر رحيق شراب
لسان السنة شفة شفاه فم
نخلة نخل زرع سنابل حبّة بذر
طعام خبز مائدة موائد
وجه عنان زمام ازمة
باب دار ديار مقر مسكن
نهر المياه
طير حمامتي
شجر شجرات اشجارها
كاس كؤس خمرة خمر
نار نيرانها ناره نارك نارها
بحر بحره بحرك بحرها
سماء سمائك سماءك سمائه
""")
TOPIC = lexicon("""
توحيد توحيدك توحيده وحدة وحدانية احدية فردانية واحد احد تفريد تجريد
الوهية ربوبية معبود عبودية عبادة عبادتك عبد عباد عبيد
نبوة انبياء نبي رسول رسل مرسلين رسالة رسالات وحي رسالته
ولاية اولياء ولي امامة امام ائمة
ظهور ظهوره ظهورك مظاهر مظهر تجلي تجليات لقاء لقائك لقائه
كتاب كتب قران فرقان بيان توراة انجيل تنزيل ايات اية وحي
خلق خلقك خلقه ايجاد ابداع فطرة موجودات تكوين مشية ارادة امره امرك
علم علمك علمه علوم معرفة عرفان حكمة حقائق حقيقة عرفانك معرفتك يقين
اسم اسماء اسمائك اسمائه صفات صفة صفاتك صفاته
دين اديان ايمان مؤمنين امنوا هداية هدي كفر كافرين شرك مشركين
حب محبة محبتك حبك حبه احباء عشق وداد
رحمة رحمتك رحمته فضل فضلك جود عفو مغفرة غفران ذنوب
تقديس تنزيه قدس طهارة طهر تقديسك
صلاة صلوة صلوات دعاء دعائك ذكر ذكرك ذكره تسبيح حمد ثناء سجود
قيامة بعث حشر نشور رجوع موت حياة حيوة احياء جنة جنات حساب جزاء
روح ارواح نفس نفوس قلوب قلب فؤاد افئدة
ملكوت جبروت لاهوت ناسوت غيب شهادة ازل ابد بقاء فناء
عدل عدالة انصاف ظلم ظالمين مظلوم
قدر تقدير قضاء
قرب قربك لقاءك جوار جوارك مقعد
حب محبتي محبتك محبتك حبي
ملك ملكك سلطان سلطانه قدرة قدرتك
دين نصرة نصر نصره
رحمة مغفرة غفران اغفر استغفار
نبوة نداء صوت دعوة
صلاة ذكره ذكرك ذكر
الوهية عبدك عبادك دعاءك دعائي
""")
PRIOR = set((HERE/"prior.txt").read_text().split())
PARTICLES = set(normalize("""الذي التي الذين اللذين اللاتي اللواتي الي الا الان انما انا انها انه بان هذا هذه هؤلاء هولاء ذلك اولئك كذلك كما كان كانوا يكون يكونون كنت كنتم ليس لست كلهم هذا تلك الذي عند عنده عندك علي لهم منه عليه عليكم اليه اليك بما انتم نحن بها فيه وما قال قل فان قد هذا ذلك فيما اذا انك انت انهم لكل حين قبل بعد سوف بين ولو اول ثم تحت فوق حتي حيث بما لكل وما هو هي كان ولكن بلي غير لما اولئك الا اذ""").split())


def marked(word,lex):
    for pref in ("", "و", "ف", "ب", "ك", "ل", "وب", "فل"):
        if not word.startswith(pref):
            continue
        part = word[len(pref):]
        for z in (part, part.removeprefix("ال")):
            if z in lex:
                return lex[z]
    return None


def labels(words, lex):
    return sorted({k for w in words if (k := marked(w,lex))})


def screen(t):
    return len(t) >= 3 and t not in PARTICLES and not set("پچژگ").intersection(t)


def definite(t):
    return len(t) >= 4 and t.startswith("ال") and screen(t)


def candidates(words):
    # First complete triple of definite forms in an explicit coordination.
    for i,w in enumerate(words[:-2]):
        if not definite(w):
            continue
        if i and words[i-1]=="و" and i>1 and definite(words[i-2]):
            continue
        ids = [i]
        j = i+1
        while j < len(words) and len(ids) < 4:
            if words[j]=="و" and j+1<len(words) and definite(words[j+1]):
                ids.append(j+1)
                j+=2
            elif words[j].startswith("وال") and definite(words[j][1:]):
                ids.append(j)
                j+=1
            else:
                break
        if len(ids)==3 and len({words[l].removeprefix("و") for l in ids})==3:
            yield ids


def auto_rows(lines):
    for p,words in enumerate(lines,1):
        for idx in candidates(words):
            earlier = [t for line in lines[max(0,p-2):p-1] for t in line] + words[:idx[0]]
            prior = earlier[-120:]
            if len(prior)<10 or not labels(prior[-60:], IMAGE) or not labels(prior, TOPIC):
                continue
            if any(w in prior[-60:] for w in ("است","اين","اينکه","را","در","شده","بود","انچه","فرمود","از","بر","كرد","ميشود","استند")):
                continue
            yield p,[i+1 for i in idx]
            return


def held(pin):
    return pin not in PRIOR and int(sha256(("img-v1/"+pin).encode()).hexdigest()[0],16)<8


if __name__=="__main__":
    counts=Counter()
    for pin,m,b in records(Path(sys.argv[1])):
        if held(pin):
            counts[pin[:2]+"_screened"]+=1
            if list(auto_rows([normalize(p).split() for p in paragraphs(b)])):
                counts[pin[:2]+"_eligible"]+=1
    print(counts)

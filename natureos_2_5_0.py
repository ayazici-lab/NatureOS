import csv
import io
import os
import re
import unicodedata

import streamlit as st

NATUREOS_VERSION = "2.5.0"
CONTACT_EMAIL = "natureos.ayaz@gmail.com"

st.set_page_config(
    page_title=f"NatureOS {NATUREOS_VERSION}",
    page_icon="🌿",
    layout="wide"
)

# NATUREOS_MODE = "research" only adds the paper evaluation page.
research_mode = os.environ.get("NATUREOS_MODE") == "research"
st.markdown("""
    <style>
    [data-testid="stMainBlockContainer"] { max-width: 1050px; padding-top: 3rem; }
    .natureos-hero {
        background: linear-gradient(115deg, #102e26, #205344);
        border: 1px solid #397463; border-radius: 22px;
        padding: clamp(22px, 5vw, 52px); margin: 0.4rem 0 1.5rem;
        color: #f3faf6; font-family: "Inter", system-ui, sans-serif;
    }
    .natureos-hero h1 {
        color: #f3faf6; font-family: inherit;
        font-size: clamp(2.3rem, 8vw, 4.4rem);
        letter-spacing: -0.045em; line-height: 1.1; margin: 0 0 .6rem; padding: 0;
    }
    .natureos-hero p { color: #daf0e6; max-width: 58ch; margin: 0 0 .75rem; }
    .natureos-hero .natureos-author { color: #f3faf6; margin: 1rem 0 0; font-size: .9rem; }
    [data-testid="stBaseButton-primary"] {
        background: #176148; border-color: #176148; color: #fff; border-radius: 10px;
    }
    [data-testid="stBaseButton-primary"]:hover { background: #104c38; border-color: #104c38; color: #fff; }
    .natureos-footer { border-top: 1px solid #739286; padding-top: 1rem; margin-top: 2rem; font-size: .875rem; }
    </style>
""", unsafe_allow_html=True)

english = st.radio(
    "Dil / Language", ("Türkçe", "English"), horizontal=True, key="language"
) == "English"

intro = (
    "A nature-inspired innovation engine. Describe a design or business problem and "
    "explore how biological mechanisms can inform a solution."
    if english else
    "Doğadan ilham alan inovasyon motoru. Bir tasarım ya da işletme problemini yazın, "
    "biyolojik mekanizmaların nasıl çözüm sunabileceğini keşfedin."
)
st.markdown(
    f'<section class="natureos-hero"><h1>NatureOS</h1><p>{intro}</p>'
    '<p class="natureos-author">Ayşe Meriç Yazıcı</p></section>',
    unsafe_allow_html=True,
)

# Biyolojik bilgi tabanı
biological_database = [
    {
        "keywords": ["enerji", "havalandırma", "ısı"],
        "organism": "Termit yuvaları",
        "mechanism": "Pasif havalandırma ve sıcaklık düzenleme",
        "solution": "Enerji tasarruflu bina havalandırma sistemi",
        "explanation": (
            "Bazı termit yuvalarındaki hava akışı ve "
            "ısı düzenleme mekanizmaları, "
            "düşük enerjili bina tasarımlarına ilham verebilir."
        )
    },
    {
        "keywords": ["su", "nem", "kuraklık"],
        "organism": "Namib çöl böceği",
        "mechanism": "Yüzey özellikleriyle nem toplama",
        "solution": "Atmosferik su toplama yüzeyi",
        "explanation": (
            "Çöl böceklerinin yüzey yapıları, "
            "havadaki nemin toplanmasına yönelik "
            "malzeme tasarımlarına ilham verebilir."
        )
    },
    {
        "keywords": ["dayanıklılık", "malzeme", "hafif"],
        "organism": "Örümcek ipeği",
        "mechanism": "Hafif ve dayanıklı lif yapısı",
        "solution": "Biyomimetik kompozit malzeme",
        "explanation": (
            "Örümcek ipeğinin mekanik özellikleri, "
            "hafif ve dayanıklı malzeme geliştirme "
            "çalışmalarına örnek olabilir."
        )
    },
    {
        "keywords": ["soğutma", "sıcaklık", "serinletme"],
        "organism": "Termit yuvaları",
        "mechanism": "Pasif ısı yönetimi",
        "solution": "Biyomimetik pasif soğutma sistemi",
        "explanation": (
            "Doğal hava akışı ve ısı transferi "
            "ilkeleri kullanılarak soğutma "
            "ihtiyacı azaltılabilir."
        )
    },
    {
        "keywords": ["yapışma", "yapıştırıcı", "tutunma"],
        "organism": "Geko kertenkelesi",
        "mechanism": "Mikroskobik yüzey etkileşimleri",
        "solution": "Tekrar kullanılabilir kuru yapışkan yüzey",
        "explanation": (
            "Gekoların ayak yapıları, "
            "kimyasal yapıştırıcı gerektirmeyen "
            "yüzey teknolojilerine ilham verir."
        )
    },
    {
        "keywords": ["temizlik", "kir", "yüzey"],
        "organism": "Lotus yaprağı",
        "mechanism": "Süperhidrofobik yüzey yapısı",
        "solution": "Kendini temizleyen kaplama",
        "explanation": (
            "Lotus yaprağının yüzey yapısı, "
            "su damlacıklarının kirleri uzaklaştırdığı "
            "kaplamalara ilham verebilir."
        )
    },
    {
        "keywords": ["uçuş", "kanat", "aerodinamik"],
        "organism": "Kuş kanatları",
        "mechanism": "Aerodinamik kaldırma ve akış kontrolü",
        "solution": "Verimli kanat geometrisi",
        "explanation": (
            "Kuşların kanat geometrileri, "
            "hava araçlarında aerodinamik "
            "verimlilik çalışmalarına ilham verebilir."
        )
    },
    
    {
        "keywords": [
            "sürtünme",
            "akış",
            "direnç",
            "gemi",
            "hidrodinamik"
        ],
        "organism": "Köpekbalığı derisi",
        "mechanism": (
            "Mikroskobik yüzey olukları ve "
            "akışkan-yüzey etkileşimleri"
        ),
        "solution": (
            "Akış direncini azaltmaya yönelik "
            "biyomimetik yüzey kaplaması"
        ),
        "explanation": (
            "Köpekbalığı derisindeki bazı "
            "mikroskobik yapılar, uygun akış "
            "koşullarında sürtünme direncinin "
            "azaltılmasına ilham verebilir."
        )
    },
    
    {
        "keywords": [
            "nem",
            "kozalak",
            "cephe",
            "havalandırma",
            "açılma",
            "kapanma"
        ],
        "organism": "Çam kozalağı",
        "mechanism": "Kozalak pullarının nem değişimine bağlı higromorfik hareketi",
        "solution": "Neme duyarlı, pasif hareket eden biyomimetik yapı elemanları",
        "explanation": "Çam kozalağı pullarındaki farklı doku katmanları nem değişimlerine farklı tepkiler verir. Bu özellik, dış enerji gerektirmeden şekil değiştirebilen yapı ve malzeme tasarımlarına ilham verebilir."
    },

    {
        "keywords": [
            "kanat",
            "türbin",
            "pervane",
            "kaldırma",
            "aerodinamik",
            "verimlilik"
        ],
        "organism": "Kambur balina",
        "mechanism": (
            "Göğüs yüzgeçlerinin ön kenarındaki "
            "tüberküllerin akış davranışını etkilemesi"
        ),
        "solution": (
            "Kanat, pervane ve türbin tasarımlarında "
            "biyomimetik ön kenar geometrileri"
        ),
        "explanation": (
            "Kambur balinanın göğüs yüzgeçlerindeki "
            "çıkıntılar, belirli koşullarda akış "
            "ayrılmasını geciktirebilir ve kaldırma "
            "performansını etkileyebilir. Bu özellik "
            "aerodinamik tasarımlara ilham verebilir."
        )
    },

    {
        "keywords": [
            "gürültü",
            "ses",
            "sessiz",
            "fan",
            "pervane",
            "titreşim"
        ],
        "organism": "Baykuş kanadı",
        "mechanism": (
            "Kanat tüylerinin kenar ve yüzey "
            "yapılarının aerodinamik sesi azaltması"
        ),
        "solution": (
            "Fan, pervane ve türbinlerde "
            "biyomimetik gürültü azaltma tasarımları"
        ),
        "explanation": (
            "Baykuşların kanat tüylerindeki "
            "taraksı ön kenarlar, saçaklı arka "
            "kenarlar ve yüzey özellikleri "
            "hava akışından kaynaklanan sesin "
            "azaltılmasına katkıda bulunabilir. "
            "Bu mekanizmalar sessiz çalışan "
            "aerodinamik sistemlere ilham verir."
        )
    },

    {
        "keywords": [
            "sis",
            "damla",
            "yoğuşma",
            "su",
            "toplama",
            "kuraklık"
        ],
        "organism": "Kaktüs dikenleri",
        "mechanism": (
            "Diken geometrisi ve yüzey özellikleriyle "
            "su damlacıklarının toplanması ve taşınması"
        ),
        "solution": (
            "Sis ve havadaki nemden su toplamaya "
            "yönelik biyomimetik yüzey sistemleri"
        ),
        "explanation": (
            "Bazı kaktüs türlerinde dikenlerin "
            "konik geometrisi ve yüzey özellikleri, "
            "sis damlacıklarının yakalanmasını "
            "ve yönlendirilmesini destekleyebilir. "
            "Bu mekanizma, düşük enerji gerektiren "
            "su toplama tasarımlarına ilham verebilir."
        )
    },

    {
        "keywords": [
            "renk",
            "pigment",
            "optik",
            "ışık",
            "yansıma",
            "sensör"
        ],
        "organism": "Morpho kelebeği",
        "mechanism": (
            "Kanat pullarındaki mikroskobik "
            "yapıların ışıkla etkileşerek "
            "yapısal renk oluşturması"
        ),
        "solution": (
            "Yapısal renkli biyomimetik kaplamalar, "
            "optik sensörler ve güvenlik etiketleri"
        ),
        "explanation": (
            "Morpho kelebeğinin kanat pullarındaki "
            "mikroskobik yapılar ışığın yansımasını "
            "ve girişimini etkiler. Bu özellik, "
            "bazı uygulamalarda pigment kullanımını "
            "azaltabilecek yapısal renk sistemlerine "
            "ve optik teknolojilere ilham verebilir."
        )
    },

    {
        "keywords": [
            "yapışma",
            "yapıştırıcı",
            "su",
            "ıslak",
            "tutunma",
            "biyomalzeme"
        ],
        "organism": "Deniz midyesi",
        "mechanism": (
            "Byssus lifleri ve özel proteinler "
            "aracılığıyla ıslak yüzeylere tutunma"
        ),
        "solution": (
            "Su altında kullanılabilen biyomimetik "
            "yapıştırıcılar ve biyouyumlu kaplamalar"
        ),
        "explanation": (
            "Deniz midyelerinin tutunma sistemlerinde "
            "özel proteinler ve kimyasal etkileşimler "
            "rol oynar. Bu mekanizmalar, ıslak "
            "ortamlarda çalışabilen yapıştırıcıların "
            "ve biyomalzemelerin geliştirilmesine "
            "ilham verebilir."
        )
    },

    {
        "keywords": [
            "darbe",
            "çatlak",
            "kırılma",
            "kompozit",
            "dayanıklılık",
            "koruma"
        ],
        "organism": "Abalon deniz kabuğu",
        "mechanism": (
            "Sedef tabakasındaki sert mineral "
            "levhacıkların ve organik katmanların "
            "çok katmanlı düzeni"
        ),
        "solution": (
            "Darbeye ve çatlak ilerlemesine karşı "
            "dayanıklı biyomimetik kompozit malzemeler"
        ),
        "explanation": (
            "Abalon kabuğunun sedef tabakasındaki "
            "mineral levhacıklar ve organik ara "
            "katmanlar, çatlakların ilerlemesini "
            "zorlaştırabilir ve enerjinin dağıtılmasına "
            "katkıda bulunabilir. Bu yapı, dayanıklı "
            "kompozit tasarımlarına ilham verebilir."
        )
    },

    {
        "keywords": [
            "lojistik",
            "rota",
            "optimizasyon",
            "dağıtım",
            "tedarik",
            "taşıma"
        ],
        "organism": "Karınca kolonileri",
        "mechanism": (
            "Feromon izleri ve yerel etkileşimlerle "
            "kolektif rota seçimi ve kaynak arama"
        ),
        "solution": (
            "Karınca kolonisi optimizasyonundan "
            "ilham alan lojistik ve dağıtım "
            "rotası planlama sistemleri"
        ),
        "explanation": (
            "Karıncalar, feromon izleri ve çevresel "
            "geri bildirimler aracılığıyla "
            "alternatif yollar arasında kolektif "
            "seçimler yapabilir. Bu davranış, "
            "karınca kolonisi optimizasyonu "
            "algoritmalarına ilham vermiştir. "
            "Bu algoritmalar lojistik, rota "
            "planlama ve kaynak tahsisi "
            "problemlerinde kullanılabilir."
        )
    },

    {
        "keywords": [
            "karar",
            "ekip",
            "koordinasyon",
            "kolektif",
            "uzlaşma",
            "organizasyon"
        ],
        "organism": "Bal arısı kolonileri",
        "mechanism": (
            "Keşifçi arıların bilgi paylaşımı "
            "ve kolektif değerlendirme yoluyla "
            "yuva yeri seçimi"
        ),
        "solution": (
            "Kolektif zekadan ilham alan "
            "dağıtık karar destek ve "
            "ekip koordinasyon sistemleri"
        ),
        "explanation": (
            "Bal arıları yeni yuva ararken "
            "keşifçi bireyler alternatif yerleri "
            "değerlendirir ve sallanma dansıyla "
            "bilgi paylaşır. Koloni, bu etkileşimler "
            "sonucunda ortak bir seçime ulaşabilir. "
            "Bu mekanizma, organizasyonlarda "
            "dağıtık karar alma ve kolektif "
            "değerlendirme sistemlerine "
            "ilham verebilir."
        )
    },

    {
        "keywords": [
            "ağ",
            "dayanıklılık",
            "esneklik",
            "kaynak",
            "bağlantı",
            "kriz"
        ],
        "organism": "Mantar miselyum ağları",
        "mechanism": (
            "Dallanıp birleşebilen hif ağları "
            "aracılığıyla kaynaklara erişim "
            "ve çevresel koşullara uyum"
        ),
        "solution": (
            "Esnek organizasyon ağları, "
            "alternatif bağlantılar ve "
            "dayanıklı kaynak paylaşım sistemleri"
        ),
        "explanation": (
            "Mantar miselyumu, çevresine yayılan "
            "hiflerden oluşan bir ağdır. "
            "Bu ağın dallanma ve bağlantı "
            "özellikleri, kaynaklara erişim "
            "ve değişen koşullara uyum "
            "açısından incelenebilir. "
            "Bu özellikler işletmelerde "
            "esnek organizasyon yapıları "
            "ve dayanıklı tedarik ağlarının "
            "tasarımına ilham verebilir."
        )
    },

    {
        "keywords": [
            "işbölümü",
            "görev",
            "örgütlenme",
            "koordinasyon",
            "süreç",
            "organizasyon"
        ],
        "organism": "Termit kolonileri",
        "mechanism": (
            "Yerel etkileşimler ve stigmerji "
            "aracılığıyla kolektif görev "
            "koordinasyonu"
        ),
        "solution": (
            "Merkezi olmayan görev dağılımı, "
            "uyarlanabilir iş akışları ve "
            "öz örgütlenmeye dayalı "
            "organizasyon tasarımları"
        ),
        "explanation": (
            "Termit kolonilerinde bireyler, "
            "çevresel ipuçları ve birbirlerinin "
            "faaliyetlerinin bıraktığı izler "
            "üzerinden davranışlarını "
            "koordine edebilir. Stigmerji "
            "olarak bilinen bu mekanizma, "
            "işletmelerde merkezi olmayan "
            "görev koordinasyonu ve esnek "
            "süreç tasarımlarına ilham verebilir."
        )
    },

    {
        "keywords": [
            "çeviklik",
            "uyum",
            "koordinasyon",
            "hareket",
            "dinamik",
            "ekip"
        ],
        "organism": "Balık sürüleri",
        "mechanism": (
            "Yerel etkileşimler, hizalanma ve "
            "mesafe koruma yoluyla "
            "kolektif hareket"
        ),
        "solution": (
            "Çevik ekip koordinasyonu, "
            "dağıtık karar alma ve "
            "çok etmenli sistem tasarımları"
        ),
        "explanation": (
            "Balık sürülerinde bireyler "
            "yakın çevrelerindeki diğer "
            "balıkların hareketlerine tepki "
            "vererek yön ve hızlarını "
            "uyarlayabilir. Bu yerel "
            "etkileşimlerden kolektif "
            "hareket örüntüleri ortaya çıkar. "
            "Bu mekanizma, organizasyonlarda "
            "çevik ekip koordinasyonuna ve "
            "çok etmenli yapay zeka "
            "sistemlerine ilham verebilir."
        )
    },

    {
        "keywords": [
            "özerklik",
            "dağıtık",
            "zekâ",
            "karar",
            "adaptasyon",
            "robotik"
        ],
        "organism": "Ahtapot",
        "mechanism": (
            "Merkezi sinir sistemiyle etkileşim "
            "içinde çalışan dağıtık sinir ağları "
            "ve yerel motor kontrol"
        ),
        "solution": (
            "Dağıtık yapay zeka sistemleri, "
            "özerk ekip yapıları ve "
            "adaptif robotik kontrol"
        ),
        "explanation": (
            "Ahtapotların sinir sistemindeki "
            "nöronların önemli bir bölümü "
            "kollarında bulunur. Kollar, "
            "merkezi beyinle bağlantılı olarak "
            "yerel duyusal ve motor işlemleri "
            "gerçekleştirebilir. Bu özellik, "
            "dağıtık kontrol mimarilerine, "
            "özerk ekip koordinasyonuna ve "
            "adaptif problem çözme "
            "sistemlerine ilham verebilir."
        )
    },

    {
        "keywords": [
            "ekosistem",
            "kaynak",
            "sürdürülebilirlik",
            "çevre",
            "su",
            "dayanıklılık"
        ],
        "organism": "Kunduzlar",
        "mechanism": (
            "Baraj inşası yoluyla su akışının "
            "ve yerel habitat koşullarının "
            "değiştirilmesi"
        ),
        "solution": (
            "Ekosistem temelli kaynak yönetimi, "
            "sürdürülebilir altyapı ve "
            "çevresel dayanıklılık stratejileri"
        ),
        "explanation": (
            "Kunduzlar akarsular üzerinde "
            "barajlar oluşturarak suyun "
            "hareketini ve çevresel koşulları "
            "değiştirebilir. Bu faaliyetler "
            "bazı bölgelerde sulak alanların "
            "oluşmasına ve habitat "
            "çeşitliliğine katkı sağlayabilir. "
            "Bu mekanizma, işletmelerde "
            "ekosistem temelli stratejilere "
            "ve sürdürülebilir kaynak "
            "yönetimine ilham verebilir."
        )
    },

    {
        "keywords": [
            "çeşitlilik",
            "risk",
            "dayanıklılık",
            "strateji",
            "tedarik",
            "esneklik"
        ],
        "organism": "Orman ekosistemleri",
        "mechanism": (
            "Tür ve işlev çeşitliliği ile "
            "ekolojik etkileşimlerin "
            "ekosistem süreçlerini desteklemesi"
        ),
        "solution": (
            "Stratejik çeşitlendirme, "
            "alternatif tedarik ağları ve "
            "organizasyonel dayanıklılık tasarımları"
        ),
        "explanation": (
            "Orman ekosistemlerinde farklı "
            "türler ve işlevsel gruplar "
            "birlikte bulunur. Belirli koşullarda "
            "işlevsel çeşitlilik, ekosistemin "
            "bazı değişimlere karşı "
            "dayanıklılığını destekleyebilir. "
            "Bu özellik, işletmelerde "
            "risk dağıtımı, tedarikçi "
            "çeşitlendirmesi ve esnek "
            "strateji geliştirme süreçlerine "
            "ilham verebilir."
        )
    },

    {
        "keywords": [
            "işbirliği",
            "ekip",
            "koordinasyon",
            "verimlilik",
            "rotasyon",
            "enerji"
        ],
        "organism": "Göçmen kuşların V uçuş düzeni",
        "mechanism": (
            "V şeklindeki uçuş düzeninde "
            "aerodinamik etkileşimlerden "
            "yararlanılması"
        ),
        "solution": (
            "Ekip iş birliği, görev rotasyonu "
            "ve koordineli kaynak kullanımı "
            "için biyomimetik organizasyon tasarımları"
        ),
        "explanation": (
            "Bazı göçmen kuşlar V şeklinde "
            "uçarak diğer kuşların oluşturduğu "
            "hava akımlarından yararlanabilir. "
            "Bu düzen belirli koşullarda "
            "enerji maliyetini azaltabilir. "
            "Mekanizma, işletmelerde ekip "
            "koordinasyonu, ortak kaynak "
            "kullanımı ve operasyonel "
            "verimlilik tasarımlarına "
            "ilham verebilir."
        )
    },

    {
        "keywords": [
            "lojistik",
            "rota",
            "optimizasyon",
            "tedarik",
            "dağıtım",
            "ulaşım"
        ],
        "organism": "Physarum polycephalum",
        "mechanism": (
            "Besin kaynakları arasında "
            "dallanabilen ve çevresel "
            "koşullara göre yeniden "
            "düzenlenebilen ağ oluşumu"
        ),
        "solution": (
            "Biyomimetik rota optimizasyonu, "
            "lojistik ağ tasarımı ve "
            "uyarlanabilir dağıtım sistemleri"
        ),
        "explanation": (
            "Physarum polycephalum, besin "
            "kaynaklarına ulaşırken tüp "
            "benzeri bağlantılardan oluşan "
            "ağlar geliştirebilir. "
            "Bu bağlantılar kullanım ve "
            "çevresel koşullara bağlı olarak "
            "yeniden düzenlenebilir. "
            "Bu mekanizmadan esinlenen "
            "hesaplama yaklaşımları, "
            "lojistik ağların ve dağıtım "
            "rotalarının tasarımında "
            "değerlendirilebilir."
        )
    },

    {
        "keywords": [
            "kaynak",
            "büyüme",
            "adaptasyon",
            "fırsat",
            "strateji",
            "yatırım"
        ],
        "organism": "Ağaç kök sistemleri",
        "mechanism": (
            "Su ve besin maddelerinin "
            "dağılımına duyarlı kök büyümesi "
            "ve dallanma düzeninin değişmesi"
        ),
        "solution": (
            "Adaptif kaynak tahsisi, "
            "stratejik büyüme planlaması "
            "ve fırsat odaklı yatırım "
            "önceliklendirmesi"
        ),
        "explanation": (
            "Ağaç kökleri topraktaki su "
            "ve besin maddelerinin "
            "dağılımına tepki vererek "
            "büyüme ve dallanma "
            "örüntülerini değiştirebilir. "
            "Bu mekanizma, işletmelerde "
            "kaynakların değişen fırsatlara "
            "göre yönlendirilmesine, "
            "stratejik yatırım kararlarına "
            "ve adaptif büyüme "
            "yaklaşımlarına ilham verebilir."
        )
    },


]


biological_database.extend([{'organism': 'Deniz hıyarının değişken sertlikteki dokusu',
  'keywords': ['ürünü eziyor',
               'ürün eziliyor',
               'cam parçalar kırılıyor',
               'tutucu gevşek kalıyor',
               'hassas parçayı kavrama'],
  'mechanism': 'Bağ dokusunun mekanik sertliğini geri dönüşümlü olarak değiştirmesi.',
  'solution': 'Parçayı sararken esneyen ve taşıma sırasında sertleşen bir robot tutucu tasarımı.',
  'explanation': 'Deniz hıyarının bağ dokusu, sinir sistemi kontrolünde mekanik özelliklerini '
                 'değiştirebilir.',
  'pilot_test': 'Aynı parça ve taşıma hızında sabit sertlikteki tutucuyla değişken sertlikli '
                'prototipi karşılaştırın. Ezilme ve düşme oranlarını ölçün.'},
 {'organism': 'Erodium tohumunun kendini toprağa yerleştirmesi',
  'keywords': ['tohumlar yüzeyde kalıyor',
               'tohumlar toprağa girmiyor',
               'tohumlar rüzgârla dağılıyor',
               'tohumlar rüzgarla dağılıyor',
               'havadan ekim'],
  'mechanism': 'Nem değişimiyle hareket eden tohum uzantısının tohumu toprağa doğru ilerletmesi.',
  'solution': 'Nem değişimiyle çalışan, kendini toprağa yerleştirebilen bir tohum taşıyıcısı.',
  'explanation': "Erodium'un tohum uzantısından esinlenen bir çalışmada kendini toprağa "
                 'yerleştirebilen ahşap bir taşıyıcı geliştirildi.',
  'pilot_test': 'Aynı toprak ve nem döngüsünde çıplak tohum ile taşıyıcılı tohumu karşılaştırın. '
                'Yerleşme oranını ve derinliğini ölçün.'},
 {'organism': 'Hagfish’in suyla temas edince açılan lifleri',
  'keywords': ['tanktan sızıntı',
               'su gidere ulaşıyor',
               'su kaçağı yayılıyor',
               'sızıntı yayılıyor',
               'su döküntüsünü sınırlama'],
  'mechanism': 'Deniz suyuna salınan sıkı lif demetlerinin hızla açılarak müsinle birlikte ağ '
               'oluşturması.',
  'solution': 'Suya temas ettiğinde açılan ve akışı yavaşlatmayı amaçlayan lifli bariyer '
              'prototipi.',
  'explanation': 'Hagfish’in savunma salgısındaki lif demetleri ve müsin, deniz suyunda hızla '
                 'açılıp lifli bir yapı oluşturur.',
  'pilot_test': 'Tezgâh ölçeğinde temiz suyla deneyin. Bariyerin açılma süresini ve sabit sürede '
                'bariyeri geçen su hacmini ölçün.'}])


# NATUREOS 2.1 - PROBLEM KATEGORILERI

scientific_evidence = {
    "Physarum polycephalum": {
        "authors": "Tero et al.",
        "year": 2010,
        "journal": "Science",
        "title": (
            "Rules for biologically inspired "
            "adaptive network design"
        ),
        "doi": "10.1126/science.1177894",
        "biological_evidence": True,
        "technical_validation": True,
        "business_validation": False,
        "note": (
            "Biyolojik ag olusumu ve "
            "matematiksel ag modeli "
            "arastirilmistir. Isletme "
            "uygulamasi bu kaynakla "
            "dogrulanmamistir."
        )
    },
    "Ağaç kök sistemleri": {
        "authors": "Hodge",
        "year": 2004,
        "journal": "New Phytologist",
        "title": (
            "The plastic plant: root responses "
            "to heterogeneous supplies "
            "of nutrients"
        ),
        "doi": (
            "10.1111/j.1469-8137."
            "2004.01015.x"
        ),
        "biological_evidence": True,
        "technical_validation": False,
        "business_validation": False,
        "note": (
            "Koklerin besin dagilimina "
            "verdigi tepkiler literaturde "
            "incelenmistir. Isletme "
            "uygulamasi bir tasarim "
            "onerisidir."
        )
    },

    "Karınca kolonileri": {
        "authors": "Dorigo, Maniezzo & Colorni",
        "year": 1996,
        "journal": (
            "IEEE Transactions on Systems, "
            "Man, and Cybernetics, Part B"
        ),
        "title": (
            "Ant System: Optimization by a "
            "Colony of Cooperating Agents"
        ),
        "doi": "10.1109/3477.484436",
        "biological_evidence": True,
        "technical_validation": True,
        "business_validation": False,
        "note": (
            "Karinca kolonilerinden esinlenen "
            "Ant System optimizasyon algoritmasi "
            "bilimsel olarak tanitilmistir. "
            "Bu makale belirli bir isletmede "
            "uygulama basarisini dogrulamaz."
        )
    }
}

scientific_evidence.update({'Deniz hıyarının değişken sertlikteki dokusu': {'title': 'Mutable Collagenous Tissue: A Concept '
                                                          'Generator for Biomimetic Materials and '
                                                          'Devices',
                                                 'authors': 'Candia Carnevali ve ark.',
                                                 'year': 2024,
                                                 'journal': 'Marine Drugs',
                                                 'doi': '10.3390/md22010037',
                                                 'biological_evidence': True,
                                                 'technical_validation': False,
                                                 'business_validation': False,
                                                 'note': 'Derleme biyolojik mekanizmayı ve '
                                                         'biyomimetik çalışmaları ele alır. Bu '
                                                         'karttaki robot tutucu ayrı bir tasarım '
                                                         'önerisidir.'},
 'Erodium tohumunun kendini toprağa yerleştirmesi': {'title': 'Autonomous self-burying seed '
                                                              'carriers for aerial seeding',
                                                     'authors': 'Luo ve ark.',
                                                     'year': 2023,
                                                     'journal': 'Nature',
                                                     'doi': '10.1038/s41586-022-05656-3',
                                                     'biological_evidence': True,
                                                     'technical_validation': True,
                                                     'business_validation': False,
                                                     'note': 'Araştırma bir tohum taşıyıcı '
                                                             'prototipini inceler. İşletme '
                                                             'koşullarındaki performans ayrıca '
                                                             'değerlendirilmeli.'},
 'Hagfish’in suyla temas edince açılan lifleri': {'title': 'Deployment of hagfish slime thread '
                                                           'skeins requires the transmission of '
                                                           'mixing forces via mucin strands',
                                                  'authors': 'Winegard ve Fudge',
                                                  'year': 2010,
                                                  'journal': 'Journal of Experimental Biology',
                                                  'doi': '10.1242/jeb.038075',
                                                  'biological_evidence': True,
                                                  'technical_validation': False,
                                                  'business_validation': False,
                                                  'note': 'Çalışma liflerin biyolojik açılma '
                                                          'mekanizmasını inceler. Sızıntı bariyeri '
                                                          'test edilecek bir tasarım önerisidir.'}})


# Kaynaklı biyolojik mekanizmalar ve işletme senaryoları.
model_catalog = [
    {
        "organism": 'Peygamberdevesi karidesinin darbe sopası',
        "category": 'Malzeme ve Darbe Dayanımı',
        "keywords": [
            'darbe uçları çatlıyor',
            'tekrarlı darbede kırılıyor',
            'darbe altında katmanlar ayrılıyor',
        ],
        "mechanism": 'Darbe bölgesinin altındaki spiral lif katmanları çatlakların ilerlediği yolu değiştirir.',
        "solution": 'Aşınan darbe uçları için farklı açılarda istiflenen lifli katmanlardan bir prototip.',
        "pilot_test": 'Aynı kütlede iki numuneye tekrarlı darbe uygulayıp ilk çatlağa kadar çevrim sayısını ölçün.',
        "source_title": 'The stomatopod dactyl club: a formidable damage-tolerant biological hammer',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/22679090/',
        "technical_validation": False,
    },
    {
        "organism": 'Derin deniz cam süngerinin çapraz kafesi',
        "category": 'Hafif Yapılar ve Yapısal Tasarım',
        "keywords": [
            'kafes yapı burkuluyor',
            'hafif taşıyıcı eziliyor',
            'çapraz destek tasarlamak',
        ],
        "mechanism": 'Euplectella süngerinin kare iskelet hücreleri çift diyagonal desteklerle takviye edilir.',
        "solution": 'Aynı malzeme miktarında çift diyagonalli hafif taşıyıcı kafes.',
        "pilot_test": 'Aynı kütlede düz ve çift diyagonalli kafesleri sıkıştırıp burkulma yükünü karşılaştırın.',
        "source_title": 'Mechanically robust lattices inspired by deep-sea glass sponges',
        "source_url": 'https://www.nature.com/articles/s41563-020-0798-1',
        "technical_validation": True,
    },
    {
        "organism": 'Deniz tarağının kristal aynaları',
        "category": 'Optik ve Görüntüleme',
        "keywords": [
            'kamera karanlıkta zorlanıyor',
            'minyatür optik tasarlıyoruz',
            'mercek yerine ayna',
        ],
        "mechanism": 'Deniz tarağı gözünde katmanlı guanin kristallerinden oluşan ayna ışığı retinaya yansıtır.',
        "solution": 'Sığ bir sensör gövdesi için çok katmanlı yansıtıcı optik düzenek.',
        "pilot_test": 'Aynı gövde derinliğinde görüntü parlaklığını ve görüş alanındaki çözünürlüğü ölçün.',
        "source_title": 'The image-forming mirror in the eye of the scallop',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/29191905/',
        "technical_validation": False,
    },
    {
        "organism": 'Bombardıman böceğinin darbeli püskürtmesi',
        "category": 'Akış ve Dozaj',
        "keywords": [
            'nozul tek seferde fazla püskürtüyor',
            'sıvıyı darbeli vermek',
            'aralıklı mikro dozlama',
        ],
        "mechanism": 'Savunma odasındaki basınç değişimi giriş vanasının kapanıp açılmasını sağlayarak darbeli püskürtme oluşturur.',
        "solution": 'Kimyasal reaksiyon kullanmadan basınç geri beslemesiyle aralıklı doz veren bir vana.',
        "pilot_test": 'Su ile sabit basınçta deneme yapın. Doz başına hacmi ve çevrimler arası sapmayı ölçün.',
        "source_title": 'Mechanistic origins of bombardier beetle explosion-induced defensive spray pulsation',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/25931557/',
        "technical_validation": False,
    },
    {
        "organism": 'Su yüzeyi böceğinin bölünmüş gözleri',
        "category": 'Optik ve Görüntüleme',
        "keywords": [
            'kamera suyun altını ve üstünü',
            'su seviyesinin iki tarafı',
            'su üstü ve su altı görüntüsü',
        ],
        "mechanism": 'Gyrinidae böceklerinin bölünmüş gözleri suyun altını ve üstünü aynı anda izlemeye olanak verir.',
        "solution": 'Bir su seviyesi hattının iki tarafını izleyen ayrı optik pencereli kamera muhafazası.',
        "pilot_test": 'Dalgalı su yüzeyinde eşzamanlı görünür alanı ve okunabilen hedef sayısını karşılaştırın.',
        "source_title": 'Whirligig Beetle',
        "source_url": 'https://australian.museum/learn/animals/insects/whirligig-beetle/',
        "technical_validation": False,
    },
    {
        "organism": 'Salvinia eğreltisinin hava tutan tüyleri',
        "category": 'Islak Yüzeyler ve Akış',
        "keywords": [
            'sualtında hava tabakası',
            'hava filmi kayboluyor',
            'hava tabakasını korumak',
        ],
        "mechanism": 'Su itici tüylerin su seven uçları hava-su ara yüzünün sabitlenmesine katkıda bulunur.',
        "solution": 'Su altında hava filmi tutmayı amaçlayan uçları farklı ıslanabilirlikte bir yüzey.',
        "pilot_test": 'Şeffaf su tankında hava tabakasının kalma süresini ve basınç değişimine tepkisini ölçün.',
        "source_title": 'The Salvinia Paradox: Superhydrophobic Surfaces with Hydrophilic Pins for Air Retention Under Water',
        "source_url": 'https://doi.org/10.1002/adma.200904411',
        "technical_validation": False,
    },
    {
        "organism": 'Venüs sinekkapanının temas sayacı',
        "category": 'Sensörler ve Otomasyon',
        "keywords": [
            'tek dokunuşta yanlış tetikleniyor',
            'yanlış alarm veriyor',
            'iki temasla çalışsın',
        ],
        "mechanism": 'Dionaea muscipula kapanı, tetik tüylerinden gelen elektriksel olayların sayısına göre farklı tepkiler üretir.',
        "solution": 'Tek seferlik parazitleri süzen, belirli aralıkta birden fazla sinyal bekleyen bir sensör mantığı.',
        "pilot_test": 'Kayıtlı sensör verisiyle yanlış alarm ve kaçırılan gerçek olay oranlarını birlikte ölçün.',
        "source_title": 'The Venus Flytrap Dionaea muscipula Counts Prey-Induced Action Potentials to Induce Sodium Uptake',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/26804557/',
        "technical_validation": False,
    },
    {
        "organism": 'Buz çiçeğinin suyla açılan kapsülü',
        "category": 'Tarım ve Pasif Mekanizmalar',
        "keywords": [
            'yağmurda kapak açılsın',
            'ıslanınca açılan kapak',
            'suyla kendiliğinden açılması',
        ],
        "mechanism": 'Tohum kapsülündeki şişebilen doku ıslandığında katlanmış yapının açılmasını sağlar.',
        "solution": 'Elektrik gerektirmeyen ve suyla açılan bir numune toplama kapağı.',
        "pilot_test": 'Tekrarlı ıslanma ve kuruma çevrimlerinde açılma açısını ve açılma süresini ölçün.',
        "source_title": 'Origami-like unfolding of hydro-actuated ice plant seed capsules',
        "source_url": 'https://www.nature.com/articles/ncomms1336',
        "technical_validation": False,
    },
    {
        "organism": 'Akçaağaç tohumunun dönerek inişi',
        "category": 'Hafif Yapılar ve Aerodinamik',
        "keywords": [
            'küçük sensörü havadan bırakmak',
            'paket düşüşte çok hızlanıyor',
            'pasif iniş düzeneği',
        ],
        "mechanism": 'Dönerek düşen kanatlı tohumun ön kenarındaki girdap kaldırma kuvvetine katkı sağlar.',
        "solution": 'Hafif sensör paketi için tek kanatlı, pasif dönen bir iniş taşıyıcısı.',
        "pilot_test": 'Kapalı düzende aynı kütledeki paketlerin iniş hızını ve yatay sapmasını ölçün.',
        "source_title": 'Leading-edge vortices elevate lift of autorotating plant seeds',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/19520959/',
        "technical_validation": False,
    },
    {
        "organism": 'Lif kabağının gözenekli iskeleti',
        "category": 'Ambalaj ve Darbe Dayanımı',
        "keywords": [
            'kargoda ürün darbe alıyor',
            'ambalaj dolgusu çöküyor',
            'hafif darbe emici dolgu',
        ],
        "mechanism": 'Lif kabağının üç boyutlu lif ağı basınç altında şekil değiştirerek enerji yutar.',
        "solution": 'Aynı kütledeki standart dolguya karşı gözenekli lif ağı biçiminde ambalaj içliği.',
        "pilot_test": 'Standart bir düşürme deneyinde ürünün gördüğü tepe ivmeyi ve dolgunun kalıcı ezilmesini ölçün.',
        "source_title": 'Mechanical properties of luffa sponge',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/23032434/',
        "technical_validation": False,
    },
    {
        "organism": 'Aristolochia sarmaşığının kendini onaran gövdesi',
        "category": 'Malzeme ve Yüzey Tasarımı',
        "keywords": [
            'kaplamada mikro çatlak oluşuyor',
            'ince yüzey çatlağı büyüyor',
            'çatlakları erken kapatmak',
        ],
        "mechanism": 'Gövde dokuları, büyüme gerilmeleriyle açılan lezyonlara aşamalı bir onarım tepkisi verir.',
        "solution": 'Yüzey çizildiğinde boşluğa şişerek dolması amaçlanan alt katmanlı kaplama.',
        "pilot_test": 'Aynı genişlikte çizikler açıp kapanma süresini ve geçirgenlik değişimini ölçün.',
        "source_title": 'Morphological aspects of self-repair of lesions caused by internal growth stresses in stems of Aristolochia macrophylla and Aristolochia ringens',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/20236971/',
        "technical_validation": False,
    },
    {
        "organism": 'Çöl yosununun su toplayan kıl uçları',
        "category": 'Su Hasadı ve Yüzey Tasarımı',
        "keywords": [
            'sisten su toplamak',
            'sis damlaları yüzeye tutunmuyor',
            'nemli havadan damla toplamak',
        ],
        "mechanism": 'Syntrichia caninervis yosununun kıl uçlarındaki farklı ölçeklerde oluklar suyun toplanmasına katkı sağlar.',
        "solution": 'Düz lifler yerine farklı ölçeklerde olukları olan bir sis toplama ağı.',
        "pilot_test": 'Aynı sis akışında birim alan ve saatte toplanan su hacmini karşılaştırın.',
        "source_title": 'How desert moss drinks from air',
        "source_url": 'https://www.nature.com/articles/534155d',
        "technical_validation": False,
    },
    {
        "organism": 'Selaginella’nın kurudukça kıvrılan gövdesi',
        "category": 'Tarım ve Pasif Mekanizmalar',
        "keywords": [
            'kuruyunca yüzey kapansın',
            'kuraklıkta pasif koruma',
            'nem düşünce gölgeleme',
        ],
        "mechanism": 'Selaginella lepidophylla kuruma sırasında gövdelerini içe kıvırır. Araştırma bu davranışın ışık kaynaklı hasarı sınırlamadaki rolünü inceler.',
        "solution": 'Kuruma sırasında hassas yüzeyi örten higromorfik bir kapak.',
        "pilot_test": 'Nem döngüsünde kaplanan alanı ve korunan yüzeye düşen ışığı ölçün.',
        "source_title": 'Reduced photoinhibition with stem curling in the resurrection plant Selaginella lepidophylla',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/28312632/',
        "technical_validation": False,
    },
    {
        "organism": 'Mürekkep balığının değişken ışıkta kamuflajı',
        "category": 'Optik ve Yüzey Tasarımı',
        "keywords": [
            'ışık değişince desen kayboluyor',
            'değişken ışıkta yüzey deseni',
            'arka plan kontrastı değişiyor',
        ],
        "mechanism": 'Mürekkep balığı dinamik aydınlatmada vücut desenini değiştirerek görünür sınırlarını kesintiye uğratabilir.',
        "solution": 'Arka plan ışığına göre kontrast desenini değiştiren düşük çözünürlüklü yüzey paneli.',
        "pilot_test": 'Farklı ışık koşullarında nesne sınırlarının algılanma oranını ölçün.',
        "source_title": 'Cuttlefish adopt disruptive camouflage under dynamic lighting',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/38959882/',
        "technical_validation": False,
    },
    {
        "organism": 'Karahindibanın gözenekli paraşütü',
        "category": 'Hafif Yapılar ve Aerodinamik',
        "keywords": [
            'gözenekli paraşüt tasarımı',
            'sensör havada daha uzun kalsın',
            'düşüşü hafif liflerle yavaşlatmak',
        ],
        "mechanism": 'Karahindibanın geçirgen lif halkası üzerinde ayrık bir girdap oluşur ve bu akış düzeni havada kalmasına katkı sağlar.',
        "solution": 'Hafif işaretleyici için katı disk yerine açık lif halkalı frenleyici.',
        "pilot_test": 'Aynı kütlede geçirgen ve katı modellerin düşüş hızını ve salınımını ölçün.',
        "source_title": 'A separated vortex ring underlies the flight of the dandelion',
        "source_url": 'https://www.nature.com/articles/s41586-018-0604-2',
        "technical_validation": False,
    },
    {
        "organism": 'Sahra gümüş karıncasının üçgen tüyleri',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'güneşte kutu aşırı ısınıyor',
            'pasif soğutma yüzeyi',
            'açık alandaki sensör ısınıyor',
        ],
        "mechanism": 'Üçgen kesitli tüyler gelen güneş ışığının yansımasına ve orta kızılötesi ısıl yayımın artmasına katkı sağlar.',
        "solution": 'Yüksek güneş yansıtıcılığı ve ısıl yayım hedefleyen bir dış muhafaza yüzeyi.',
        "pilot_test": 'Aynı güneş altında eş geometrili kutuların iç sıcaklığını ve soğuma hızını kaydedin.',
        "source_title": 'Keeping cool: Enhanced optical reflection and radiative heat dissipation in Saharan silver ants',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/26089358/',
        "technical_validation": False,
    },
    {
        "organism": 'Nepenthes’in ıslandığında kayganlaşan kenarı',
        "category": 'Islak Yüzeyler ve Akış',
        "keywords": [
            'damlalar oluğa yönelmiyor',
            'ıslak yüzeyde kontrollü kayma',
            'sıvıyı tek yöne yönlendirmek',
        ],
        "mechanism": 'Bazı Nepenthes türlerinin tuzak ağzı ıslandığında ince su filmi böceklerin tutunmasını azaltır.',
        "solution": 'Islanınca damlaları belirli bir çıkışa taşıyan mikro oluklu yüzey.',
        "pilot_test": 'Oluklu ve düz yüzeyde damlanın ilerleme yönünü ve yüzeyde kalan sıvıyı ölçün.',
        "source_title": 'Form follows function: morphological diversification and alternative trapping strategies in carnivorous Nepenthes pitcher plants',
        "source_url": 'https://doi.org/10.1111/j.1420-9101.2011.02406.x',
        "technical_validation": False,
    },
    {
        "organism": 'Yabani buğdayın nemle hareket eden kılçıkları',
        "category": 'Tarım ve Pasif Mekanizmalar',
        "keywords": [
            'parça nem değiştikçe ilerlesin',
            'motorsuz küçük hareket',
            'nemle çalışan tek yönlü mekanizma',
        ],
        "mechanism": 'Kılçıklar nem döngüsünde açılıp kapanır. Yönlü yüzey çıkıntıları tohum biriminin hareketini yönlendirir.',
        "solution": 'Nem çevrimlerinden yararlanan tek yönlü küçük parça ilerletici.',
        "pilot_test": 'Kontrollü nem çevriminde çevrim başına hareketi ve geri kayma miktarını ölçün.',
        "source_title": 'The role of wheat awns in the seed dispersal unit',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/17495170/',
        "technical_validation": False,
    },
    {
        "organism": 'Orman kurbağasının donma sırasında glikoz kullanımı',
        "category": 'Soğuk Zincir ve Biyomalzemeler',
        "keywords": [
            'hücreler donarken zarar görüyor',
            'dondurulan hücre canlılığı düşüyor',
            'donma çözülmede hücre kaybı',
        ],
        "mechanism": 'Rana sylvatica dokularında glikoz düzeyi, deneysel olarak donma toleransıyla ilişkilendirilmiştir.',
        "solution": 'Araştırma ölçeğinde koruyucu formülasyon seçimi için ozmotik stres ve donma hasarını birlikte izleme.',
        "pilot_test": 'Yetkili laboratuvarda uygun bir model sistemde farklı formülasyonlarla çözülme sonrası canlılığı karşılaştırın.',
        "source_title": 'Glucose concentration regulates freeze tolerance in the wood frog Rana sylvatica',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/8409827/',
        "technical_validation": False,
    },
    {
        "organism": 'Halkalı örümcek ağının sesi algılaması',
        "category": 'Sensörler ve Otomasyon',
        "keywords": [
            'makineden gelen arıza sesi',
            'geniş alanda zayıf titreşim',
            'arıza sesini erken duymak',
        ],
        "mechanism": 'Halkalı ağ, havadaki sesle titreşerek örümceğin algılayabileceği mekanik sinyal üretir.',
        "solution": 'Gergin lifli bir yüzeyin küçük titreşim algılayıcılarına bağlandığı arıza izleme prototipi.',
        "pilot_test": 'Bilinen arıza sesleri ve arka plan gürültüsünde algılama eşiğini ölçün.',
        "source_title": 'Outsourced hearing in an orb-weaving spider that uses its web as an auditory sensor',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9169088/',
        "technical_validation": False,
    },
    {
        "organism": 'Lithops’un saydam yaprak pencereleri',
        "category": 'Optik ve Görüntüleme',
        "keywords": [
            'rafın alt katına ışık ulaşmıyor',
            'iç bölgeye gün ışığı taşımak',
            'bitki rafında gölgelenme',
        ],
        "mechanism": 'Lithops yaprağındaki epidermal pencereler ışığın yaprak içine girdiği optik bölgeler oluşturur.',
        "solution": 'Yoğun yetiştirme raflarında ışığı karanlık iç bölgelere taşıyan saydam giriş yüzeyleri.',
        "pilot_test": 'Aynı ışık kaynağı altında farklı derinliklerdeki ışık dağılımını karşılaştırın.',
        "source_title": 'The influence of epidermal windows on the light environment within the leaves of six succulents',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/18436541/',
        "technical_validation": False,
    },
    {
        "organism": 'Tabanca karidesinin çöken kabarcığı',
        "category": 'Akış ve Yüzey Temizliği',
        "keywords": [
            'girintideki yüzeyi temassız temizlemek',
            'su jeti darbeleri ölçmek',
            'dar boşluktaki kalıntıyı çıkarmak',
        ],
        "mechanism": 'Hızlı kıskaç hareketi su jeti oluşturur. Jetin oluşturduğu kavitasyon kabarcığı çökerken basınç darbesi meydana gelir.',
        "solution": 'Kapalı test düzeneğinde yerel su jeti darbeleriyle temassız yüzey temizliği deneyi.',
        "pilot_test": 'Numunede kalan tortuyu ve yüzey hasarını farklı jet ayarlarında birlikte ölçün.',
        "source_title": 'How snapping shrimp snap: through cavitating bubbles',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/11000111/',
        "technical_validation": False,
    },
    {
        "organism": 'Kıyı istiridyesi örtüsünün dalgaları sönümlemesi',
        "category": 'Kıyı ve Su Yönetimi',
        "keywords": [
            'küçük dalgalar kıyıyı aşındırıyor',
            'liman içinde dalga azaltmak',
            'yapay resif modülü tasarlamak',
        ],
        "mechanism": 'Laboratuvar çalışması, yapay resif toplarındaki istiridye örtüsü yoğunluğunun dalga sönümlemesiyle ilişkisini inceler.',
        "solution": 'Dalga kanalında gözenekli resif modülleri ve farklı yüzey örtüsü oranlarını karşılaştıran ön tasarım.',
        "pilot_test": 'Aynı giriş dalgasında modül arkasındaki dalga yüksekliğini ve su geçişini ölçün.',
        "source_title": 'Wave attenuation by artificial reef balls with varying oyster coverage density for coastal protection',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/S0029801826014617',
        "technical_validation": True,
    },
    {
        "organism": 'Chiton’un manyetit içeren kazıyıcı dişleri',
        "category": 'Malzeme ve Aşınma Dayanımı',
        "keywords": [
            'kazıyıcı uç çabuk aşınıyor',
            'aşındırıcı yüzeyde uç ömrü',
            'sert uçla esnek gövde',
        ],
        "mechanism": 'Chiton’un radula dişlerinde mineralize manyetit bulunur. Dişin yapısında mineral dağılımı ve kristallerin özellikleri incelenmiştir.',
        "solution": 'Yerel sert parçacıklarla güçlendirilen, değiştirilebilir kazıma ucu.',
        "pilot_test": 'Aynı yükte kazıma çevrimleri boyunca kütle kaybını ve uç geometrisinin değişimini ölçün.',
        "source_title": 'Magnetic and structural properties of magnetite in radular teeth of chiton Acanthochiton rubrolinestus',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/21365666/',
        "technical_validation": False,
    },
]

# Kaynak bağlantılı 148 yeni model ve örnek işletme ifadeleri.
model_catalog.extend([
    {
        "organism": 'Denizkestanesi dikeninin gözenekli iskeleti',
        "category": 'Hafif Yapılar',
        "keywords": [
            'gözenekli çubuk yükte çöküyor',
            'hafif silindirik destek kırılıyor',
            'ince kolonun içini boşaltmak',
        ],
        "mechanism": 'Dikendeki mineral iskelet üç boyutlu gözenekli bir ağ oluşturur.',
        "solution": 'Gözenekleri bölgesel olarak değişen hafif silindirik destek.',
        "pilot_test": 'Eş kütlede basma yükünü ve kırılma biçimini ölçün.',
        "source_title": 'Echinoderm stereom gradient structures enable mechanoelectrical perception',
        "source_url": 'https://doi.org/10.1038/s41586-026-10164-9',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Pomelo kabuğunun katmanlı köpüğü',
        "category": 'Ambalaj ve Darbe',
        "keywords": [
            'ağır meyve düşerken hasarlanıyor',
            'kalın ambalaj geri sekiyor',
            'katmanlı köpük darbe testi',
        ],
        "mechanism": 'Kalın kabuk farklı yapıdaki katmanlarıyla darbe enerjisini yayar.',
        "solution": 'Sert dış deri ve dereceli gözenekli iç dolgudan ambalaj.',
        "pilot_test": 'Düşürme testinde tepe ivme ve kalıcı deformasyonu karşılaştırın.',
        "source_title": 'Pomelo-inspired shear-stiffening/porous bilayer composites with structural tunability for synergistic impact resistance and thermal management',
        "source_url": 'https://www.sciencedirect.com/science/article/abs/pii/S1359836826005822',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Macadamia kabuğunun çatlak yönlendirmesi',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'kuruyemiş kırıcı muhafazası çatlıyor',
            'sert kabukta çatlak sapması',
            'kabuk paneli ezilmeden çatlıyor',
        ],
        "mechanism": 'Kabuğun farklı yönlenmiş hücreleri çatlağın izlediği yolu etkiler.',
        "solution": 'Yönlenmesi değişen lifli koruyucu kabuk.',
        "pilot_test": 'Çentikli numunede çatlak ilerleme enerjisini ölçün.',
        "source_title": 'Mechanical behavior of macadamia nutshells',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/S2452321620303206',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Hindistan cevizi lifli kabuğunun çekme ağı',
        "category": 'Ambalaj ve Darbe',
        "keywords": [
            'koruyucu kabuk düşüşte dağılıyor',
            'lifli ambalaj bütünlüğünü yitiriyor',
            'düşmede kabuk parçalanmasını azaltmak',
        ],
        "mechanism": 'Dış kabuğun lifleri darbe altında yük taşır ve şekil değiştirir.',
        "solution": 'Darbe sırasında parçaları tutan lifli dış sargı.',
        "pilot_test": 'Düşürme sonrası kopan parça sayısını ve tepe ivmeyi ölçün.',
        "source_title": 'Fruit Biology of Coconut (Cocos nucifera L.)',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9738799/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Deniz salyangozu Strombus kabuğunun çapraz lamelleri',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'sert kabuk keskin çatlıyor',
            'lamelli seramikte kırılma',
            'gevrek parçada çatlak yayılıyor',
        ],
        "mechanism": 'Çapraz lameller çatlakları saptıran çok düzeyli bir düzen oluşturur.',
        "solution": 'Yönleri dönüşümlü seramik benzeri katman yapısı.',
        "pilot_test": 'Aynı kalınlıkta kırılma işi ve çatlak yolunu karşılaştırın.',
        "source_title": 'Structural basis for the fracture toughness of the shell of the conch Strombus gigas',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/10890440/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Pangolinin üst üste binen pulları',
        "category": 'Koruyucu Tasarım',
        "keywords": [
            'esnek kılıf kesilmeye dayanmıyor',
            'hareketli koruyucu eklem açık kalıyor',
            'zırh plakaları bükülmeyi engelliyor',
        ],
        "mechanism": 'Üst üste binen keratin pullar esnek bir gövde üzerinde örtüşür.',
        "solution": 'Birbirini örten küçük koruyucu plakalardan mafsallı kılıf.',
        "pilot_test": 'Bükülme açıklığı ile delinme direncini birlikte ölçün.',
        "source_title": 'Pangolin armor: Overlapping, structure, and mechanical properties of the keratinous scales',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/S174270611630246X',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Armadillonun hareketli zırh bantları',
        "category": 'Koruyucu Tasarım',
        "keywords": [
            'koruma bandı eğilirken boşluk bırakıyor',
            'eklem kalkanı çok rijit',
            'zırh parçaları hareketle ayrılıyor',
        ],
        "mechanism": 'Sert kemiksi plakalar gövdenin hareketli bantlarında esnek bağlantılarla birleşir.',
        "solution": 'Birbirine bağlı sert modüllerden hareketli koruyucu bant.',
        "pilot_test": 'Belirli bükülme açısında açık alanı ve temas yükünü ölçün.',
        "source_title": 'Armadillo armor: mechanical testing and micro-structural evaluation',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/21565719/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Timsah derisinin kemiksi plakaları',
        "category": 'Koruyucu Tasarım',
        "keywords": [
            'koruyucu yüzey noktasal darbede çöküyor',
            'darbe panelinde sert ada tasarımı',
            'esnek yüzeye sert parçalar koymak',
        ],
        "mechanism": 'Derideki kemiksi plakalar yumuşak dokularla birleşerek bölgesel koruma sağlar.',
        "solution": 'Esnek taşıyıcıya gömülü sert koruma adaları.',
        "pilot_test": 'Eş kütlede noktasal darbe sonrası çökme derinliğini ölçün.',
        "source_title": 'Alligator osteoderms: Mechanical behavior and hierarchical structure',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/S0928493113006371',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kirpinin içi boş dikenleri',
        "category": 'Ambalaj ve Darbe',
        "keywords": [
            'ince darbe kolonu ani kırılıyor',
            'koruma tamponu kontrollü ezilmiyor',
            'içi boş darbe emici çıkıntı',
        ],
        "mechanism": 'Dikenlerin kabuk ve iç bölmelerden oluşan yapısı bükülme davranışını etkiler.',
        "solution": 'İç bölmeli ince borulardan kontrollü ezilen tampon.',
        "pilot_test": 'Basma eğrisinden yutulan enerjiyi ve tepe kuvvetini hesaplayın.',
        "source_title": 'Dynamic impact testing of hedgehog spines using a dual-arm crash pendulum',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/S175161611630039X',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Afrika oklu kirpisinin diken iç yapısı',
        "category": 'Hafif Yapılar',
        "keywords": [
            'hafif boru ovalleşip çöküyor',
            'boru iç dolgusu fazla ağır',
            'ince tüp eğilmede eziliyor',
        ],
        "mechanism": 'Dikenin hafif iç çekirdeği dış duvarı destekleyen bir kompozit oluşturur.',
        "solution": 'Düşük yoğunluklu çekirdekli ince duvarlı boru.',
        "pilot_test": 'Üç nokta eğmede kütle başına dayanımı karşılaştırın.',
        "source_title": 'Axial compression of a hollow cylinder filled with foam: a study of porcupine quills',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/22982420/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Bal peteğinin altıgen hücreleri',
        "category": 'Hafif Yapılar',
        "keywords": [
            'geniş panelin içi çok ağır',
            'panel çekirdeği basmada çöküyor',
            'sandviç panel hücre geometrisi',
        ],
        "mechanism": 'Arı peteği ortak duvarlı hücrelerden oluşur.',
        "solution": 'Eş kütlede farklı hücre boyutlarına sahip sandviç panel çekirdeği.',
        "pilot_test": 'Basma ve eğilme testinde kütle başına rijitliği ölçün.',
        "source_title": 'The mechanics of honeycombs',
        "source_url": 'https://www.cambridge.org/core/books/abs/cellular-solids/the-mechanics-of-honeycombs/FC24E44367416B6D277BA28D3678E301',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yusufçuk kanadının oluklu kesiti',
        "category": 'Hafif Yapılar',
        "keywords": [
            'ince levha yük altında sarkıyor',
            'kanat kabuğu rijitliğini artırmak',
            'düz film eğilmede çok esnek',
        ],
        "mechanism": 'Kanat damarları ve oluklu kesit ince kanadın bükülme davranışını belirler.',
        "solution": 'Aynı kütlede oluklu ve düz ince levha karşılaştırması.',
        "pilot_test": 'Üç nokta eğmede yük ve sehim eğrisini çıkarın.',
        "source_title": 'How do dragonfly wings work? A brief guide to functional roles of wing structural components',
        "source_url": 'https://www.tandfonline.com/doi/full/10.1080/13887890.2019.1677515',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Victoria nilüferinin damarlı yaprağı',
        "category": 'Hafif Yapılar',
        "keywords": [
            'geniş tabla ortadan sarkıyor',
            'yüzer tabla yükü dağıtamıyor',
            'ince tablada radyal kaburga',
        ],
        "mechanism": 'Yaprağın altındaki kalın radyal damarlar daha ince bağlantılarla ağ oluşturur.',
        "solution": 'Radyal ve halkasal kaburgalarla güçlendirilmiş geniş tabla.',
        "pilot_test": 'Aynı kütlede farklı yük noktalarındaki sehimi ölçün.',
        "source_title": 'Gigantic floating leaves occupy a large surface area at an economical material cost',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/35138898/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Atkuyruğu gövdesinin silisli yüzeyi',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'hafif gövdede mineral takviye',
            'ince kabuk sertliğini artırmak',
            'yüzey mineral parçacıkla güçlensin',
        ],
        "mechanism": 'Atkuyruğu dokularında silis belirli yüzey ve hücre bölgelerinde birikir.',
        "solution": 'Yüksek yüzey sertliği için yerel mineral birikimli ince kabuk.',
        "pilot_test": 'Mineral katkılı ve katkısız örneklerde yüzey sertliğini ölçün.',
        "source_title": 'Ultrastructural features of the internodes’ surface in horsetail (Equisetum arvense L.)',
        "source_url": 'https://www.phytomorphology.com/abstract/ultrastructural-features-of-the-internodes-surface-in-horsetail-equisetum-arvense-l-3997.html',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Bambu boğumunun iç diyaframı',
        "category": 'Hafif Yapılar',
        "keywords": [
            'içi boş profil birleşimde eziliyor',
            'boru boyunca destek aralığı',
            'yerel göçmeyi iç halkayla önlemek',
        ],
        "mechanism": 'Bambu boğumunda iç diyafram ve değişen lif yapısı bulunur.',
        "solution": 'Aralıklı iç diyaframları olan boru prototipi.',
        "pilot_test": 'Aynı kütlede yerel ezilme yükünü ve hasar yerini karşılaştırın.',
        "source_title": 'A comprehensive evaluation of the effects of bamboo nodes on the mechanical properties of bamboo culms',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/S0141029623013901',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Ağaçkakan dilinin uzun hiyoid desteği',
        "category": 'Hafif Yapılar',
        "keywords": [
            'dar gövdede uzun esnek bağlantı saklamak',
            'esnek şeridi kavisli yoldan geçirmek',
            'uzun uzantı küçük gövdeye sığmıyor',
        ],
        "mechanism": 'Uzun hiyoid yapı kafatasının etrafını dolaşır ve dilin uzanmasına katkı verir.',
        "solution": 'Esnek aktarma şeridini gövde çevresinden yönlendiren düzenek.',
        "pilot_test": 'Aynı gövde hacminde uzanma mesafesini ve sürtünmeyi ölçün.',
        "source_title": 'Structural analysis of the tongue and hyoid apparatus in a woodpecker',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC5063634/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Tukan gagasının hafif sandviç yapısı',
        "category": 'Hafif Yapılar',
        "keywords": [
            'uzun uzantı ağırlığı artırıyor',
            'hafif dış kabuk rijit kalmalı',
            'ince kabuk ve köpük çekirdek',
        ],
        "mechanism": 'Gaganın keratin dış kabuğu hafif hücresel bir iç yapıyı çevreler.',
        "solution": 'İnce kabuklu ve düşük yoğunluklu çekirdekli uzun muhafaza.',
        "pilot_test": 'Eş kütlede eğilme rijitliği ve hasar başlangıcını ölçün.',
        "source_title": 'The toucan beak: Structure and mechanical response',
        "source_url": 'https://doi.org/10.1016/j.msec.2005.08.025',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Boynuzgaga gagasının lifli kompoziti',
        "category": 'Hafif Yapılar',
        "keywords": [
            'kavisli hafif koruma kapağı',
            'ince kavisli kabuk çatlıyor',
            'gözenekli çekirdekle kavisli panel',
        ],
        "mechanism": 'Boynuzgaga gagasında keratin kabuk ve hafif iç yapı birlikte çalışır.',
        "solution": 'İç geometrisi kademeli kavisli muhafaza.',
        "pilot_test": 'Basma ve eğme testinde tepe yük ve kütleyi karşılaştırın.',
        "source_title": 'Structure and mechanical behavior of bird beaks',
        "source_url": 'https://escholarship.org/uc/item/7064f0k0',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Gergedan böceğinin kavisli boynuzu',
        "category": 'Hafif Yapılar',
        "keywords": [
            'kavisli tutucu yana doğru esniyor',
            'kanca kesiti yük yönüne göre değişsin',
            'uzun kol torsiyonla eğiliyor',
        ],
        "mechanism": 'Boynuz geometrisi ve kesiti türün dövüşte uyguladığı yük türüyle ilişkilidir.',
        "solution": 'Yük yönüne göre kesiti ayarlanmış kavisli tutucu kol.',
        "pilot_test": 'Eş kütlede eğilme ve burulma rijitliğini ölçün.',
        "source_title": 'Variation in cross‐sectional horn shape within and among rhinoceros beetle species',
        "source_url": 'https://wordpress.clarku.edu/mcculloughlab/wp-content/uploads/sites/739/2023/09/McCullough-et-al.-2015-cross-sectional-horn-shape.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Bighorn koyununun katmanlı boynuzu',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'darbe emici katman ayrılıyor',
            'kavisli tampon tekrarlı yükte çatlıyor',
            'keratin benzeri darbe plakası',
        ],
        "mechanism": 'Boynuzun yönlü keratin tabakaları ve tübülleri enerji yutma davranışını etkiler.',
        "solution": 'Yönlü tabakalardan kavisli enerji emici panel.',
        "pilot_test": 'Tekrarlı darbe sonrası emilen enerji ve kalıcı şekil değişimini ölçün.',
        "source_title": 'Microstructure and mechanical properties of different keratinous horns',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6030630/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Narval dişinin dışa açık tübülleri',
        "category": 'Sensörler',
        "keywords": [
            'sensör malzeme gözeneklerinden su ölçsün',
            'sert yüzeyde tuzluluk algılama',
            'koruyucu uç içinden sıvı algılama',
        ],
        "mechanism": 'Dişin dışa açılan kanalcıkları çevredeki sıvıyla temasa olanak verir.',
        "solution": 'Gözenekli koruma katmanından geçen sıvıyla çalışan uç sensörü.',
        "pilot_test": 'Kontrollü çözeltide tepki süresini ve ölçüm sapmasını belirleyin.',
        "source_title": 'Sensory ability in the narwhal tooth organ system',
        "source_url": 'https://doi.org/10.1002/ar.22886',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Denizanasının şeffaf mezogleası',
        "category": 'Optik ve Malzeme',
        "keywords": [
            'yumuşak saydam panel bulanıklaşıyor',
            'esnek jel ışığı geçirsin',
            'şeffaf hidrojel mekanik destek',
        ],
        "mechanism": 'Mezoglea su açısından zengin, saydam ve mekanik destek sağlayan bir dokudur.',
        "solution": 'Optik pencere için lifle güçlendirilmiş saydam hidrojel örneği.',
        "pilot_test": 'Işık geçirgenliğini ve çevrimsel sıkıştırma davranışını ölçün.',
        "source_title": 'What are jellyfish made of?',
        "source_url": 'https://oceanservice.noaa.gov/facts/jellyfish.html',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Çekirge kanadı damarlarının çatlak durdurması',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'ince zar yırtığı hızla büyüyor',
            'membran çentiği boyunca yırtılma',
            'damarlı film yırtık kontrolü',
        ],
        "mechanism": 'Çekirgenin arka kanadındaki damarlar, ince zar boyunca ilerleyen çatlakların önünde engel oluşturabilir.',
        "solution": 'Zar içinde çatlak yolunu kesen ince takviye hatları.',
        "pilot_test": 'Standart çentikte yırtık uzunluğu ve kopma enerjisini ölçün.',
        "source_title": 'Veins Improve Fracture Toughness of Insect Wings',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3425546/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yengeç kıskaç kabuğunun dereceli sertliği',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'tutucu yüzeyi sert içi tok olsun',
            'sert uç bağlantıdan kopuyor',
            'kıskaç yüzeyi aşınıyor',
        ],
        "mechanism": 'Kıskaç kutikulasında mineral ve yapı dağılımı sertliğin konuma göre değişmesine katkı verir.',
        "solution": 'Sert temas yüzeyinden daha tok gövdeye kademeli geçiş.',
        "pilot_test": 'Sertlik profili ve bağlantı çevresindeki çatlak sayısını ölçün.',
        "source_title": 'Tissue structure and mechanical properties of the exoskeleton of the huge claws of the mud crab, Scylla serrata',
        "source_url": 'https://link.springer.com/article/10.1007/s10853-022-08083-x',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Istakoz kabuğunun helisel lifleri',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'kompozit panel delaminasyon yapıyor',
            'tabaka açısını değiştirip çatlağı yönlendirmek',
            'lifli kalkan katman kaybı',
        ],
        "mechanism": 'Kutikula, açıları tabakalar arasında dönen lif düzeni içerir.',
        "solution": 'Darbe plakası için kademeli döndürülmüş tabakalar.',
        "pilot_test": 'Darbe sonrası tabakalar arası ayrılma alanını ölçün.',
        "source_title": 'Mechanical and structural gradients in the exoskeleton of the lobster Homarus americanus',
        "source_url": 'https://doi.org/10.1016/j.actamat.2005.05.027',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kuş yumurtası kabuğunun eğriliği',
        "category": 'Hafif Yapılar',
        "keywords": [
            'ince kubbe basınç altında kırılıyor',
            'oval kabuk yük dağılımı',
            'ince oval muhafaza tasarlamak',
        ],
        "mechanism": 'Eğri mineral kabuğun yük taşıması geometriye ve yük yönüne bağlıdır.',
        "solution": 'Farklı eğriliklere sahip ince koruma kabuğu.',
        "pilot_test": 'Aynı kütlede farklı yönlerden basma yükünü karşılaştırın.',
        "source_title": "Nature's technical ceramic: the avian eggshell",
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/28123095/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Mürekkep balığı kemiğinin odacıkları',
        "category": 'Hafif Yapılar',
        "keywords": [
            'hafif çekirdek aniden parçalanıyor',
            'basma altında ardışık çökme',
            'odacıklı çekirdek tasarımı',
        ],
        "mechanism": 'Sepia iç kabuğundaki odalar ve duvarlar düşük yoğunlukta yük taşır.',
        "solution": 'Kademeli çöken odacıklı panel çekirdeği.',
        "pilot_test": 'Basma deneyinde çökme sırasını ve emilen enerjiyi ölçün.',
        "source_title": 'Mechanical design of the highly porous cuttlebone: A bioceramic hard buoyancy tank for cuttlefish',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/32913055/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Nautilus kabuğunun bölmeli spiral yapısı',
        "category": 'Akışkanlık ve Yüzdürme',
        "keywords": [
            'yüzer cihazın hacmi bölmelere ayrılsın',
            'yüzer platform tek bölme delinince batıyor',
            'bölmeli hacimde kaldırma kontrolü',
        ],
        "mechanism": 'Bölmeli kabuk ve sifunkul, odacıkların sıvı içeriğini düzenleyerek yüzdürmeye katkı sağlar.',
        "solution": 'Bağımsız odacıklı yüzdürme prototipi.',
        "pilot_test": 'Tek odacık su aldığında kalan yüzdürme kuvvetini ölçün.',
        "source_title": 'What is a nautilus?',
        "source_url": 'https://oceanservice.noaa.gov/facts/nautilus.html?dom=prime&src=syn',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Gümüş kanatlı Argyrophorus kelebeğinin optik pulları',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'metalik boya olmadan parlak yüzey',
            'geniş bant parlak kaplama',
            'parlak etiket pigmentsiz olsun',
        ],
        "mechanism": 'Argyrophorus argenteus kanat pullarının optik yapısı geniş dalga boyu aralığında gümüşümsü yansıma üretir.',
        "solution": 'Metal pigment kullanmadan ince katmanlı yansıtıcı işaret.',
        "pilot_test": 'Dalga boyu ve açıya göre yansıma dağılımını ölçün.',
        "source_title": 'Optical costs and benefits of disorder in biological photonic crystals',
        "source_url": 'https://pubs.rsc.org/en/content/articlehtml/2020/fd/d0fd00101e',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Güve gözünün yansıma azaltan çıkıntıları',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'ekran camı güneşte yansıyor',
            'optik pencere parlıyor',
            'yansıma azaltan nano doku',
        ],
        "mechanism": 'Dalga boyundan küçük düzenli çıkıntılar kırılma indisi geçişini kademelendirir.',
        "solution": 'Optik kapak üzerinde küçük çıkıntılı yansıma azaltıcı doku.',
        "pilot_test": 'Görünür aralıkta açıya bağlı yansımayı karşılaştırın.',
        "source_title": 'Optical Modelling and Phylogenetic Analysis Provide Clues to the Likely Function of Corneal Nipple Arrays in Butterflies and Moths',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6780202/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Cicada kanadının nanodokusu',
        "category": 'Yüzey Hijyeni',
        "keywords": [
            'yüzeyde bakteri tutunuyor',
            'kimyasal içermeyen bakteri yüzeyi',
            'temas yüzeyi mikro doku denemesi',
        ],
        "mechanism": 'Bazı ağustosböceği kanatlarındaki nano çıkıntılar belirli bakterilerin hücre zarfını etkiler.',
        "solution": 'Laboratuvar değerlendirmesi için nano dokulu numune.',
        "pilot_test": 'Yetkili laboratuvarda aynı bakteri türünde canlı yüzey yükünü ölçün.',
        "source_title": 'Natural Bactericidal Surfaces: Mechanical Rupture of Pseudomonas aeruginosa Cells by Cicada Wings',
        "source_url": 'https://onlinelibrary.wiley.com/doi/full/10.1002/smll.201200528',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Zıplayan örümcek pullarının gökkuşağı deseni',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'açıyla değişen güvenlik etiketi',
            'renkli holografik kontrol işareti',
            'çok küçük renk kodu üretmek',
        ],
        "mechanism": 'Maratus örümceklerinin bazı pullarında kırınım oluşturan nanogeometri bulunur.',
        "solution": 'Farklı bakış açılarında belirgin desen veren optik etiket.',
        "pilot_test": 'Açıya bağlı renk ayrımını ve okuma hata oranını ölçün.',
        "source_title": 'Rainbow peacock spiders inspire miniature super-iridescent optics',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/29273708/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Bukalemunun ayarlanabilir kristal aralığı',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'gerilince renk değiştiren şerit',
            'mekanik durum renk ile görünsün',
            'renk göstergesi boya kullanmasın',
        ],
        "mechanism": 'İridoforlardaki guanin kristallerinin aralık değişimi yansıyan rengi kaydırır.',
        "solution": 'Deformasyona tepki veren yapısal renkli durum göstergesi.',
        "pilot_test": 'Bilinen gerinimlerde renk kaymasını ve histerezisi ölçün.',
        "source_title": 'Photonic crystals cause active colour change in chameleons',
        "source_url": 'https://www.nature.com/articles/ncomms7368',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Altın kaplumbağa böceğinin nem kontrollü rengi',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'paketin içine nem girince renk değişsin',
            'nem değişimi optik uyarı',
            'suya bağlı yapısal renk',
        ],
        "mechanism": 'Böceğin katmanlı optik yapısındaki sıvı durumu yansımayı değiştirir.',
        "solution": 'Nemle değişen renkli pasif gösterge katmanı.',
        "pilot_test": 'Nem döngüsünde renk farkı ve geri dönüş süresini ölçün.',
        "source_title": 'Switchable reflector in the Panamanian Tortoise Beetle Charidotella egregia (Chrysomelidae: Cassidinae)',
        "source_url": 'https://repository.si.edu/items/f348b3e2-faac-4ec3-8e88-1b9962e3e0e1',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Pollia meyvesinin selüloz kaynaklı rengi',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'pigmentsiz mavi ürün etiketi',
            'renk kimyasalsız elde edilsin',
            'selülozla parlak yüzey',
        ],
        "mechanism": 'Selüloz liflerinin helisel düzeni seçili dalga boylarını yansıtır.',
        "solution": 'Selüloz bazlı yapısal renkli işaret veya kaplama.',
        "pilot_test": 'Açıya bağlı spektrumu ve yaşlandırma sonrası renk değişimini ölçün.',
        "source_title": 'Pointillist structural color in Pollia fruit',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/23019355/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Begonya yaprağının fotonik kloroplastları',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'zayıf ışıkta optik katman tasarlamak',
            'fotonik yansımayı biyolojik katmanla ayarlamak',
            'ince katmanda seçici ışık kullanımı',
        ],
        "mechanism": 'Bazı Begonia türlerinde düzenli iç membran katmanları optik özelliklere katkı verir.',
        "solution": 'Düşük ışık koşulunda belirli dalga boyunu yöneten katman prototipi.',
        "pilot_test": 'Katmanlı ve kontrol örneğinde spektral geçirgenliği ölçün.',
        "source_title": 'Photonic multilayer structure of Begonia chloroplasts enhances photosynthetic efficiency',
        "source_url": 'https://www.nature.com/articles/nplants2016162',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Diatom kabuğunun gözenekli silika düzeni',
        "category": 'Optik ve Filtrasyon',
        "keywords": [
            'saydam mikro gözenekli panel',
            'ışık ve parçacık seçen ince tabaka',
            'silika gözenek boyutu tasarımı',
        ],
        "mechanism": 'Diatomların silika kabuğunda düzenli gözenekler bulunur.',
        "solution": 'Işık geçiren mikro gözenekli ayırıcı numunesi.',
        "pilot_test": 'Geçirgenlik spektrumunu ve farklı boyutlardaki parçacık geçişini ölçün.',
        "source_title": 'Diatoms in Focus: Chemically Doped Biosilica for Customized Nanomaterials',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11639631/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Ağaç kurbağasının kanallı ayak pedleri',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'ıslak camı tutucu kayıyor',
            'ıslak yüzeyde yumuşak kavrama',
            'cam kavramada su filmi',
        ],
        "mechanism": 'Pedin mikrokanalları sıvı ve temas alanının düzenlenmesine katkı verir.',
        "solution": 'Mikrokanallı yumuşak tutucu pedi.',
        "pilot_test": 'Islak camda kayma başlangıcı kuvvetini ölçün.',
        "source_title": 'Wet but not slippery: Boundary friction in tree frog adhesive toe pads',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/16971337/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Vatozun dalgalanan göğüs yüzgeci',
        "category": 'Su Altı Robotik',
        "keywords": [
            'sualtı robotu pervanesiz ilerlesin',
            'geniş yüzgeçle sessiz manevra',
            'robot yüzgeç dalga hareketi',
        ],
        "mechanism": 'Bazı vatozlarda göğüs yüzgeci boyunca ilerleyen dalgalar itki üretir.',
        "solution": 'Esnek kenarlı dalgalanan yüzgeç düzeneği.',
        "pilot_test": 'Eş giriş gücünde itkiyi ve dönüş yarıçapını ölçün.',
        "source_title": 'Function of the tail in myliobatid rays: role in controlling body stability',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12585887/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Remora balığının tutunma diski',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'hareketli ıslak yüzeye vantuz tutmuyor',
            'ıslak pürüzlü yüzeye geçici bağlantı',
            'akışta tutunan disk',
        ],
        "mechanism": 'Diskteki dönebilen lameller basınç ve sürtünmeyle tutunmaya katkı verir.',
        "solution": 'Lamelli ve çıkarılabilir ıslak yüzey bağlantısı.',
        "pilot_test": 'Farklı pürüzlülükte kayma ve ayırma yükünü ölçün.',
        "source_title": 'Mechanical underwater adhesive devices for soft substrates',
        "source_url": 'https://www.nature.com/articles/s41586-025-09304-4',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Deniz yıldızının tüp ayak yapışkanı',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'sualtında kalıcı yapıştırıcı kullanmadan tutunmak',
            'ıslak zemine geçici yapışma',
            'geçici yapışkan su içinde çözülsün',
        ],
        "mechanism": 'Tüp ayaklar geçici bağlanma ve ayrılmayı salgılarla yönetir.',
        "solution": 'Ayrı bağlama ve salma aşamaları olan ıslak tutucu.',
        "pilot_test": 'Tekrarlı çevrimlerde tutunma kuvvetini ve kalıntıyı ölçün.',
        "source_title": 'Characterisation of the carbohydrate fraction of the temporary adhesive secreted by the tube feet of the sea star Asterias rubens',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/20886254/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Deniz atının kare kesitli kuyruğu',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'robot kuyruğu ezilince kavrayamıyor',
            'kare segmentli robot tutucu',
            'esnek kol basmada şekli korusun',
        ],
        "mechanism": 'Kare kesitli kemik plakalar kavrama ve sıkışma sırasında hareket edebilir.',
        "solution": 'Kare halkalı ve mafsallı esnek tutucu.',
        "pilot_test": 'Kavrama torkunu ve sıkıştırma sonrası toparlanmayı ölçün.',
        "source_title": 'Seahorses benefit from square tails',
        "source_url": 'https://www.nature.com/articles/523131e',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yılan pullarının yönlü sürtünmesi',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'sürünerek ilerleyen robot geri kayıyor',
            'yönlü sürtünme ile taşıma',
            'zeminde tek yönlü tutuş',
        ],
        "mechanism": 'Karın pulları zeminde yönlere göre farklı sürtünme oluşturabilir.',
        "solution": 'İleri kayıp geri tutan taban dokusu.',
        "pilot_test": 'Her iki yönde sürtünme katsayısını ve ilerleme verimini ölçün.',
        "source_title": 'The mechanics of slithering locomotion',
        "source_url": 'https://hu.gatech.edu/Publications/Hu09.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Ağaçta yaşayan yılanların kavrayan gövdesi',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'ince direğe sarılan robot aşağı kayıyor',
            'silindire çevresel kavrama',
            'robot kol direği sıkı tutsun',
        ],
        "mechanism": 'Dala sarılan yılan, gövde boyunca çevresel sıkma kuvveti uygular.',
        "solution": 'Birden fazla segmenti olan sarılabilir dikey tutucu.',
        "pilot_test": 'Farklı çaplarda kayma eşiğini ve enerji tüketimini ölçün.',
        "source_title": 'Arboreal snake locomotion 3871',
        "source_url": 'https://blogs.uakron.edu/astleylab/wp-content/uploads/sites/1471/2018/10/Astley-Jayne-2007-arboreal-concertina-locomotion.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Dağ keçisinin iki parçalı toynağı',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'engebeli kayada robot ayağı kayıyor',
            'bölünebilen robot tabanı',
            'kayaya uyumlu tırmanma pedi',
        ],
        "mechanism": 'Çift tırnak ve temas pedleri ayağın farklı yüzeylere uyumuna katkı verir.',
        "solution": 'Bağımsız esneyen çift parçalı robot ayağı.',
        "pilot_test": 'Kontrollü eğimlerde kayma açısını ve temas alanını ölçün.',
        "source_title": 'biomimetics',
        "source_url": 'https://mdpi-res.com/d_attachment/biomimetics/biomimetics-08-00008/article_deploy/biomimetics-08-00008.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Deve ayağının yükü yayan pedi',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'tekerlek kuma batıyor',
            'yumuşak zeminde taban basıncı',
            'robot ayağı yük altında genişlesin',
        ],
        "mechanism": 'Geniş yastıklı ayak yükü daha büyük temas alanına yayar.',
        "solution": 'Yük altında genişleyebilen yumuşak taban.',
        "pilot_test": 'Kum yatağında batma derinliğini ve zemin basıncını ölçün.',
        "source_title": 'Biomechanical insights into the role of foot pads during locomotion in camelid species',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC7051995/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Fil hortumunun kas hidrostatı',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'kırılgan ürünü sararak almak',
            'eklemsiz robot kolu uzatmak',
            'yumuşak kol aynı anda eğilip uzasın',
        ],
        "mechanism": 'Karşılıklı kas düzeni sabit hacme yakın dokuda uzama ve eğilmeyi mümkün kılar.',
        "solution": 'Uzayıp çevresine sarılabilen aktüatör prototipi.',
        "pilot_test": 'Kavrama kuvveti ile uzanma mesafesini karşılaştırın.',
        "source_title": 'Maximum trunk tip force assessment related to trunk position and prehensile ’fingers’ implication in African savannah elephants',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11093316/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Koalanın karşılıklı tutuşlu pençesi',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'kalın dalı iki yandan kavramak',
            'düzensiz silindirde karşılıklı parmak',
            'kavrama parmakları farklı açılarda kapansın',
        ],
        "mechanism": 'Ön ayaktaki karşılıklı parmak grupları dalı iki yönden çevreler.',
        "solution": 'Farklı açılarda kapanan iki parmak grubu.',
        "pilot_test": 'Üç silindir çapında taşıma sırasında kaymayı ölçün.',
        "source_title": 'Koala forepaw anatomy',
        "source_url": 'https://museum-publications.australian.museum/media/dd/Uploads/Documents/38145/ANH_vXX_04%2Blowres.57202ab.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Ağaçkakanın kavrayan çift yönlü parmakları',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'dikey direğe sabitlenen ayak',
            'iki yönden pençe kavraması',
            'robot ayağı dik yüzeyde tutunsun',
        ],
        "mechanism": 'Parmakların karşılıklı düzeni dik gövdeye tutunmaya katkı sağlar.',
        "solution": 'Karşılıklı kancalı dik yüzey tutucusu.',
        "pilot_test": 'Farklı direk çaplarında maksimum kayma yükünü ölçün.',
        "source_title": 'Woodpeckers: Zygodactyl foot',
        "source_url": 'https://fwra.org/wp-content/uploads/2023/11/Woodpeckers-Natures-Woodworkers.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yalıçapkınının sivrilen gagası',
        "category": 'Akış ve Gürültü',
        "keywords": [
            'tren tünele girince basınç dalgası',
            'hızlı tren tünelde gürültü',
            'burun geometrisiyle giriş dalgası',
        ],
        "mechanism": 'Dar ve sivrilen gaga, dalış sırasında suya giriş geometrisini belirler.',
        "solution": 'Tünel giriş basıncını azaltmak için farklı sivrilikte taşıt burunları.',
        "pilot_test": 'Aynı hız ve kesitte basınç gradyanını karşılaştırın.',
        "source_title": 'The Beak That Inspired a Bullet Train — Biological Strategy — AskNature',
        "source_url": 'https://asknature.org/strategy/beak-provides-streamlining/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yelkenbalığının açılır sırt yüzgeci',
        "category": 'Su Altı Robotik',
        "keywords": [
            'seyirde robot yüzgeci gövdeye kapansın',
            'sualtı aracı manevrada yüzgeç açsın',
            'gerektiğinde büyüyen dümen',
        ],
        "mechanism": 'Büyük sırt yüzgeci açılıp kapanabilir.',
        "solution": 'Seyir ve manevra için açılabilir yardımcı yüzgeç.',
        "pilot_test": 'Açık ve kapalı durumda dönüş yarıçapı ile sürüklemeyi ölçün.',
        "source_title": 'How sailfish use their bills to capture schooling prey',
        "source_url": 'https://doi.org/10.1098/rspb.2014.0444',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Orkinosun ince kuyruk sapı ve orak yüzgeci',
        "category": 'Su Altı Robotik',
        "keywords": [
            'sualtı robotu sabit hızda çok enerji harcıyor',
            'orak kuyrukla uzun seyir',
            'kuyruk sapı sürükleme deneyi',
        ],
        "mechanism": 'İnce kuyruk sapı salınımlı orak yüzgece bağlanır.',
        "solution": 'Uzun süreli seyir için salınımlı orak kuyruk prototipi.',
        "pilot_test": 'Belirli hızda birim mesafe başına enerjiyi ölçün.',
        "source_title": 'The tuna keel is a mechanosensory structure',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11771206/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Mavi yüzgeçli orkinosun hidrolik yüzgeç kontrolü',
        "category": 'Su Altı Robotik',
        "keywords": [
            'sualtı aracında hidrolik yüzgeç ayarı',
            'hız değişince yüzgeç açısı ayarlansın',
            'düşük basınçla sualtı kanadı hareketi',
        ],
        "mechanism": 'Yüzgeç çevresindeki sıvı basıncı yüzgecin biçimi ve konumunu değiştirebilir.',
        "solution": 'Yumuşak hidrolik bölmeli değişken yüzgeç.',
        "pilot_test": 'Basınca göre yüzgeç açısı ve manevra süresini ölçün.',
        "source_title": 'Hydraulic control of tuna fins: A role for the lymphatic system in vertebrate locomotion',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC5833934/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Uçan balığın geniş göğüs yüzgeçleri',
        "category": 'Hafif Yapılar ve Aerodinamik',
        "keywords": [
            'su üstünden sıçrayan sensör süzülsün',
            'su çıkışında açılan kanat',
            'suya yakın süzülme düzeneği',
        ],
        "mechanism": 'Geniş göğüs yüzgeçleri havada süzülmeye olanak verir.',
        "solution": 'Sudan çıkış sonrası açılan hafif kanat.',
        "pilot_test": 'Kapalı testte süzülme mesafesini ve iniş sapmasını ölçün.',
        "source_title": 'Impact of the pectoral fin geometry on the gliding performance of flying fish robot',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/S266737972600046X',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Bayağı mürekkep balığının yan yüzgeç dalgası',
        "category": 'Su Altı Robotik',
        "keywords": [
            'sualtı kamerası yerinde sabit duramıyor',
            'düşük hızda hassas sualtı hareketi',
            'yan yüzgeçle konum koruma',
        ],
        "mechanism": 'Gövde kenarındaki yüzgeçlerin dalgalanması yavaş yüzüşte gövde duruşunun korunmasına katkı verebilir.',
        "solution": 'Karşılıklı dalgalı yan yüzgeçlerle konum düzeltme.',
        "pilot_test": 'Sabit akıntıda konum hatası ve güç tüketimini ölçün.',
        "source_title": 'The Swimming of Cuttlefish',
        "source_url": 'https://www.nature.com/articles/125893a0',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'İğne balığının yüzeyde sıçraması',
        "category": 'Akış ve Hareket',
        "keywords": [
            'su yüzeyinden aralıklı sıçrama',
            'su hava geçişi robot engeli',
            'robot gövdesi yüzeyden hızla çıkacak',
        ],
        "mechanism": 'İğne balıkları, yüzeyden çıkıp havaya sıçrayabilir.',
        "solution": 'Kısa süreli yüzey geçişi için dar ve hafif gövde prototipi.',
        "pilot_test": 'Yüzeyden çıkış açısını ve sıçrama mesafesini ölçün.',
        "source_title": 'FAO species identification sheets: Belonidae',
        "source_url": 'https://www.fao.org/4/ad468e/ad468eBD.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Su yürüyen böceğin hidrofobik ayakları',
        "category": 'Su Üstü Robotik',
        "keywords": [
            'minik sensör suya batıyor',
            'su yüzeyinde hafif cihaz hareketi',
            'yüzey gerilimiyle taşıma',
        ],
        "mechanism": 'Su itici mikro tüyler ayakların su yüzeyini delmeden kuvvet iletmesine katkı verir.',
        "solution": 'Hafif cihaz için hidrofobik ince ayaklar.',
        "pilot_test": 'Azami taşınan yükü ve yüzeyin bozulduğu kuvveti ölçün.',
        "source_title": 'Water-repellent legs of water striders',
        "source_url": 'https://www.nature.com/articles/432036a',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Basilisk kertenkelesinin suya vuran ayakları',
        "category": 'Su Üstü Robotik',
        "keywords": [
            'robot su üstünde adımlasın',
            'su yüzeyinde darbeli destek',
            'hareketli ayakla batmayı azaltmak',
        ],
        "mechanism": 'Hızlı ayak vuruşları suya momentum aktararak kısa süreli destek üretir.',
        "solution": 'Hafif deney düzeneğinde darbeli ayak mekanizması.',
        "pilot_test": 'Adım frekansına göre taşınan yükü ve batmayı ölçün.',
        "source_title": 'A hydrodynamic model of locomotion in the Basilisk Lizard',
        "source_url": 'https://www.nature.com/articles/380340a0',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Su dalgıcı örümceğin hava çanı',
        "category": 'Su Altı Robotik',
        "keywords": [
            'sualtı cihazının etrafında hava kabarcığı tutmak',
            'su içinde küçük hava odası',
            'hava çanı oksijen aktarımı',
        ],
        "mechanism": 'Örümcek, ipek yapıda hava tutar ve çanın gaz alışverişinden yararlanır.',
        "solution": 'Gözenekli kafeste kararlı hava cebi deney düzeneği.',
        "pilot_test": 'Derinliğe göre hava hacmi ve gaz değişim hızını ölçün.',
        "source_title": 'The diving bell and the spider: the physical gill of Argyroneta aquatica',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/21653811/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yunusun akışla etkileşen uzun gövdesi',
        "category": 'Akış ve Hareket',
        "keywords": [
            'su sensörünün burnu akışta sallanıyor',
            'uzun sualtı gövdesi için sivri burun',
            'burun akış ayrılması deneyi',
        ],
        "mechanism": 'Yunus gövdesi boyunca hareket sırasında basınç dağılımı ve akış koşulları değişir.',
        "solution": 'Su sensörü için farklı sivrilikte ön uçlar.',
        "pilot_test": 'Aynı akış hızında sürükleme ve titreşimi ölçün.',
        "source_title": 'Swimming of dolphins: experiments and modelling',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/8571225/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Penguen yüzgecinin bükülen kanat profili',
        "category": 'Su Altı Robotik',
        "keywords": [
            'esnek kanatla su altında itki',
            'robot yüzgeci derinlikte de çalışsın',
            'sualtında çırpan kanat',
        ],
        "mechanism": 'Penguenin ön uzvu su altında çırpılırken bükülebilir. Bu bükülme itki oluşumunu etkiler.',
        "solution": 'Yüzgeç açısı ve esnekliği değiştirilebilen bir su altı kanadı.',
        "pilot_test": 'Çırpma frekansına göre itki ve enerji harcamasını ölçün.',
        "source_title": 'Kinematics and hydrodynamics analyses of swimming penguins: wing bending improves propulsion performance',
        "source_url": 'https://doi.org/10.1242/jeb.242140',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Albatrosun dinamik süzülüşü',
        "category": 'Hafif Yapılar ve Aerodinamik',
        "keywords": [
            'rüzgâr tabakasından enerjiyle süzülmek',
            'insansız planör rüzgârla irtifa kazansın',
            'değişken rüzgârda uçuş rotası',
        ],
        "mechanism": 'Albatros farklı rüzgâr hızlarındaki hava katmanları arasında manevra yaparak enerji kazanır.',
        "solution": 'Rüzgâr gradyanını kullanan planör rota simülasyonu.',
        "pilot_test": 'Aynı meteorolojik profilde irtifa ve enerji değişimini karşılaştırın.',
        "source_title": 'Minimum shear wind strength required for dynamic soaring of albatrosses',
        "source_url": 'https://onlinelibrary.wiley.com/doi/10.1111/j.1474-919x.2004.00295.x',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Harris şahinindeki ayrık kanat uçları',
        "category": 'Hafif Yapılar ve Aerodinamik',
        "keywords": [
            'kanat ucunda girdap kaybı',
            'ayrık kanat uçlarını karşılaştırmak',
            'düşük hızda kanat sürüklemesi',
        ],
        "mechanism": 'Yelpaze gibi açılan uç tüyleri birden fazla ayrık uç oluşturur.',
        "solution": 'Çok parçalı uç profili olan düşük hızlı model kanat.',
        "pilot_test": 'Aynı kaldırmada sürüklemeyi ve uç akışını ölçün.',
        "source_title": "Drag reduction by wing tip slots in a gliding Harris' hawk, Parabuteo unicinctus",
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/9318544/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Sineğin denge organları',
        "category": 'Sensörler',
        "keywords": [
            'mini dron dönüşü geç algılıyor',
            'salınan kütleyle açısal hız',
            'mekanik jiroskop küçük olsun',
        ],
        "mechanism": 'Halterler salınım sırasında dönmenin oluşturduğu Coriolis kuvvetlerini algılar.',
        "solution": 'Salınan küçük kütleli dönüş algılama düzeneği.',
        "pilot_test": 'Bilinen açısal hızlarda gecikmeyi ve ölçüm hatasını ölçün.',
        "source_title": 'Visual input to the efferent control system of a fly\'s "gyroscope"',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/9535659/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Bal arısının optik akışla inişi',
        "category": 'Sensörler',
        "keywords": [
            'dron yere yaklaşırken sert iniyor',
            'kamera akışıyla yumuşak iniş',
            'mesafe sensörsüz iniş kontrolü',
        ],
        "mechanism": 'Arılar inişte görsel sahnenin hareketinden yararlanır.',
        "solution": 'Kamera optik akışına dayalı iniş denetleyicisi.',
        "pilot_test": 'Farklı yüzey dokularında iniş hızını ve temas şiddetini ölçün.',
        "source_title": 'Landing strategies in honeybees, and possible applications to autonomous airborne vehicles',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/11341587/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yarasanın yankıyla yön bulması',
        "category": 'Sensörler',
        "keywords": [
            'karanlıkta sesle engel algılama',
            'ultrasonla dar alan haritası',
            'dumanlı ortamda yankıdan mesafe',
        ],
        "mechanism": 'Yarasalar yaydıkları çağrıların gecikmesi ve özellikleriyle çevreyi algılar.',
        "solution": 'Çok frekanslı yankı sensörü ile engel algılama prototipi.',
        "pilot_test": 'Kontrollü ortamda mesafe hatası ve ayırt edilen hedef sayısını ölçün.',
        "source_title": 'Bat guilds, a concept to classify the highly diverse foraging and echolocation behaviors of microchiropteran bats',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3699716/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Fok bıyığının iz algılaması',
        "category": 'Sensörler',
        "keywords": [
            'sualtı akıntısında iz kayboluyor',
            'akıntı türbülansını ince bıyıkla algılamak',
            'robot kendi titreşiminden sinyali ayırsın',
        ],
        "mechanism": 'Dalgalı kesitli bıyık, akış izlerini algılamaya yardımcı olur ve kendi titreşimini sınırlar.',
        "solution": 'Dalgalı kesitli esnek sualtı akış sensörü.',
        "pilot_test": 'Aynı akıntıda iz sinyalini arka plan titreşiminden ayırma oranını ölçün.',
        "source_title": 'Experimental Study on the Effect of the Angle of Attack on the Flow-Induced Vibration of a Harbor Seal’s Whisker',
        "source_url": 'https://www.mdpi.com/2311-5521/8/7/206',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kedi bıyığının temasla mesafe algısı',
        "category": 'Sensörler',
        "keywords": [
            'robot dar aralıkta çarpıyor',
            'esnek temas sensörüyle boşluk ölçmek',
            'karanlıkta duvara yaklaşma algısı',
        ],
        "mechanism": 'Bıyık büküldüğünde kökteki mekanik algılayıcılar uyarılır.',
        "solution": 'Esnek bıyık dizili temas ve boşluk sensörü.',
        "pilot_test": 'Farklı yaklaşma açılarında temas konumu hatasını ölçün.',
        "source_title": 'On the intrinsic curvature of animal whiskers',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9821693/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Pit engereğinin kızılötesi çukuru',
        "category": 'Sensörler',
        "keywords": [
            'karanlıkta ılık parça algılama',
            'küçük sıcaklık farkını yönlü algılamak',
            'termal sensör görüş açısı deneyi',
        ],
        "mechanism": 'Çukur organındaki zar, ısıl ışınımı algılayan sinir uçlarıyla bağlantılıdır.',
        "solution": 'Yön seçici açıklıklı termal algılama prototipi.',
        "pilot_test": 'Bilinen sıcaklıktaki hedeflerde algılama açısı ve eşiği ölçün.',
        "source_title": 'Molecular Basis of Infrared Detection by Snakes',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC2855400/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Elektrikli balığın aktif elektriksel algısı',
        "category": 'Sensörler',
        "keywords": [
            'bulanık suda elektrik alanla nesne bulmak',
            'görüşsüz suda yakın nesne',
            'iletkenlik farkı ile sualtı algısı',
        ],
        "mechanism": 'Zayıf elektrikli balıklar kendi oluşturdukları alanın nesnelerle bozulmasını algılar.',
        "solution": 'Düşük gerilimli sualtı nesne algılama düzeneği.',
        "pilot_test": 'Nesne uzaklığına ve iletkenliğe göre algılama hatasını ölçün.',
        "source_title": 'An end-to-end model of active electrosensation',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12239031/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Çekiçbaş köpekbalığının geniş duyu yüzeyi',
        "category": 'Sensörler',
        "keywords": [
            'geniş alanda zayıf elektrik sinyali',
            'çok noktalı elektrik alan algılama',
            'su dibinde sensör tarama genişliği',
        ],
        "mechanism": 'Geniş baş, elektrik alanı algılayan reseptörleri geniş bir bölgeye yayar.',
        "solution": 'Geniş açıklıklı elektrot dizisi.',
        "pilot_test": 'Aynı algılayıcı sayısıyla tarama alanı ve konum hatasını ölçün.',
        "source_title": 'Head morphology and electrosensory pore distribution of carcharhinid and sphyrnid sharks',
        "source_url": 'https://citeseerx.ist.psu.edu/document?doi=9346813ccbf2419511abbceacfe69c699d14e1cd&repid=rep1&type=pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Köstebeğin yıldız biçimli dokunma organı',
        "category": 'Sensörler',
        "keywords": [
            'dar alanda hızlı yüzey tanıma',
            'çok uçlu temas algılayıcı',
            'küçük parçayı dokunarak ayırt etmek',
        ],
        "mechanism": 'Burundaki radyal uzantılar çok sayıda mekanik algılayıcı taşır.',
        "solution": 'Yıldız biçimli yumuşak temas sensörü.',
        "pilot_test": 'Karışık küçük parçaları tanıma süresini ve hata oranını ölçün.',
        "source_title": 'A nose that looks like a hand and acts like an eye: the unusual mechanosensory system of the star-nosed mole',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/10555270/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kum akrebinin titreşimle yön bulması',
        "category": 'Sensörler',
        "keywords": [
            'zemin titreşiminden kaynak yönü',
            'kum zeminde arıza konumu',
            'dağınık titreşim sensörleriyle yön',
        ],
        "mechanism": 'Ayaklardaki algılayıcılar zeminden yayılan titreşimlerin varış farkına duyarlıdır.',
        "solution": 'Çevreye dağılmış titreşim sensörleriyle kaynak yönü kestirimi.',
        "pilot_test": 'Bilinen kaynak açılarında konum ve yön hatasını ölçün.',
        "source_title": 'Compressional and surface waves in sand: used by desert scorpions to locate prey',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/17783246/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Örümceğin yarık biçimli gerinim organı',
        "category": 'Sensörler',
        "keywords": [
            'çok küçük gövde gerinimini algılamak',
            'ince kiriş çatlağı erken sinyal versin',
            'yarık geometrisi gerinim sensörü',
        ],
        "mechanism": 'Kutikuladaki dar yarıklar mekanik şekil değişimini duyusal sinyale bağlar.',
        "solution": 'Yarık dizili ince gerinim sensörü.',
        "pilot_test": 'Artan yük altında en küçük algılanabilir gerinimi ve tekrar edilebilirliği ölçün.',
        "source_title": 'The spider cuticle: a remarkable material toolbox for functional diversity',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8326826/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Çöl kınkanatlısının yansıtıcı beyaz pulları',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'titanyum pigment kullanmadan beyaz yüzey',
            'ince beyaz tabaka opak değil',
            'az malzemeyle opak beyaz',
        ],
        "mechanism": 'Cyphochilus pullarındaki düzensiz ince kitin ağı ışığı güçlü biçimde saçar.',
        "solution": 'Düşük kütleli gözenekli beyaz optik tabaka.',
        "pilot_test": 'Eş kütlede yayınık yansıma ve opaklığı ölçün.',
        "source_title": 'Structural optimization for broadband scattering in several ultra-thin white beetle scales',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/20676179/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Cam kanatlı kelebeğin düzensiz nano çıkıntıları',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'saydam etiket farklı açılarda parlıyor',
            'şeffaf sensör kapağında geniş açı yansıma',
            'düzensiz nano doku saydamlık',
        ],
        "mechanism": 'Cam kanat bölgelerindeki düzensiz nano çıkıntılar geniş açı aralığında yansımayı azaltır.',
        "solution": 'Geniş açılı yansıma azaltan saydam film.',
        "pilot_test": 'Farklı açılarda yansıma ve sislenme değerini ölçün.',
        "source_title": 'The role of random nanostructures for the omnidirectional anti-reflection properties of the glasswing butterfly',
        "source_url": 'https://www.nature.com/articles/ncomms7909',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Mavi ışık yansıtan Selaginella yaprağı',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'ince film maviyi seçici yansıtsın',
            'yaprak benzeri optik kaplama',
            'ince yüzeyde mavi parıltı',
        ],
        "mechanism": 'Selaginella willdenowii yapraklarının bazı bölgelerinde çok katmanlı kutikula renkli yansıma üretir.',
        "solution": 'İnce ve seçici yansıtıcı yüzey katmanı.',
        "pilot_test": 'Spektrometreyle yansıma tepe dalga boyunu belirleyin.',
        "source_title": 'Physical phenomena of thin surface layers',
        "source_url": 'https://api.repository.cam.ac.uk/server/api/core/bitstreams/6f4c9462-3a03-482f-8181-5a2568e2b847/content',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Sivrisinek gözünün buğuya dirençli mikro yapısı',
        "category": 'Optik Yüzeyler',
        "keywords": [
            'optik sensör nemde görüntüyü kaybediyor',
            'göz benzeri küçük mercek dizisi',
            'mikro mercek yüzeyi buğulanıyor',
        ],
        "mechanism": 'Bileşik göz, mikro ölçekli fasetleri daha küçük yüzey özellikleriyle bir araya getirir.',
        "solution": 'Mikro mercek dizisinde hiyerarşik yüzey dokusu.',
        "pilot_test": 'Nem döngüsünde görüntü kontrastını ve optik yansımayı izleyin.',
        "source_title": 'The dry-style antifogging properties of mosquito compound eyes and artificial analogues prepared by soft lithography',
        "source_url": 'https://doi.org/10.1002/adma.200601946',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Dulavratotu meyvesinin mikro kancaları',
        "category": 'Yeniden Kullanılabilir Bağlantı',
        "keywords": [
            'koli bant olmadan kapanmalı',
            'paket defalarca açılsın',
            'tek kullanımlık bant yerine kancalı kapama',
        ],
        "mechanism": 'Kancalı çıkıntılar liflere mekanik olarak takılır.',
        "solution": 'Değiştirilebilir lif şeridine takılan ambalaj kapağı.',
        "pilot_test": 'Açma kuvvetini ve yüz çevrim sonrası tutuşu ölçün.',
        "source_title": 'Who came up with the idea for Velcro?',
        "source_url": 'https://www.loc.gov/everyday-mysteries/technology/item/who-came-up-with-the-idea-for-velcro/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Güneşgülü bitkisinin yapışkan damlaları',
        "category": 'Islak Bağlantı',
        "keywords": [
            'ince parçacıkları damlayla yakalamak',
            'küçük yüzeyde seçici yapışkan nokta',
            'sıvı damlası uzayarak parçayı tutsun',
        ],
        "mechanism": 'Drosera yapraklarının tüy uçlarındaki viskoelastik salgı, uzayabilen küçük yapışkan damlalar oluşturur.',
        "solution": 'Kuru ince parçacıkları yakalamak için ayrı damlalar taşıyan mikro yüzey.',
        "pilot_test": 'Aynı temas süresinde tutulan parçacık kütlesini ve damlanın kopma uzamasını ölçün.',
        "source_title": 'Microrheometry of sub-nanoliter biopolymer samples: non-Newtonian flow phenomena of carnivorous plant mucilage',
        "source_url": 'https://web.mit.edu/nnf/publications/GHM172.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Fil derisinin su tutan çatlakları',
        "category": 'Su Yönetimi',
        "keywords": [
            'soğutma yüzeyindeki su hemen akıyor',
            'pürüzlü yüzeyde su filmi tutmak',
            'ıslak soğutma yüzeyi çabuk kuruyor',
        ],
        "mechanism": 'Fil derisindeki ince çatlaklar suyun yüzeyde tutulmasına katkıda bulunur.',
        "solution": 'Buharlaşmalı soğutma paneli için mikro kanallı yüzey.',
        "pilot_test": 'Eş miktarda suyla yüzey sıcaklığı ve kuruma süresini ölçün.',
        "source_title": 'Locally-curved geometry generates bending cracks in the African elephant skin',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/30279508/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Dikenli şeytan kertenkelesinin kılcal kanalları',
        "category": 'Su Yönetimi',
        "keywords": [
            'zemindeki damlayı yukarı taşımak',
            'pompasız suyu kenara almak',
            'kılcal kanalla dağınık su toplamak',
        ],
        "mechanism": 'Deri pulları arasındaki kanallar suyu kapiler etkiyle taşır.',
        "solution": 'Kılcal ağla sıvıyı bir toplama noktasına alan yüzey.',
        "pilot_test": 'Aynı su hacminde aktarım hızı ve erişilen mesafeyi ölçün.',
        "source_title": 'Cutaneous Water Acquisition by the Thorny Devil (Moloch horridus: Agamidae) | JSTOR',
        "source_url": 'https://www.jstor.org/stable/1565146?read-now=1',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Phrynosoma kertenkelesinin yönlü su kanalları',
        "category": 'Su Yönetimi',
        "keywords": [
            'yüzeyde su tek tarafa ilerlesin',
            'damla geri yayılıyor',
            'kanalsız pompasız yönlü sıvı aktarımı',
        ],
        "mechanism": 'Bazı boynuzlu kertenkelelerde kanal geometrisi sıvının yönlü yayılmasını destekler.',
        "solution": 'Asimetrik kanallarla pasif yönlü sıvı hattı.',
        "pilot_test": 'İleri ve geri yönde aynı sürede alınan mesafeyi ölçün.',
        "source_title": 'Directional, passive liquid transport: the Texas horned lizard as a model for a biomimetic ‘liquid diode’',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4535411/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Çöl otunun oluklu sis toplama yaprağı',
        "category": 'Su Hasadı',
        "keywords": [
            'sis ağı bitki yaprağı gibi suyu taşısın',
            'sisten toplanan damla kenara akmıyor',
            'oluklu yaprakla sis hasadı',
        ],
        "mechanism": 'Çöl otunun yaprak yüzeyi ve olukları sis damlalarının toplanıp akmasına katkı verir.',
        "solution": 'Boyuna oluklu ince sis toplama şeridi.',
        "pilot_test": 'Birbirinden farklı oluk kesitlerinde birim alan başına suyu ölçün.',
        "source_title": 'Leaf surface structures enable the endemic Namib desert grass Stipagrostis sabulicola to irrigate itself with fog water',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/22356817/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Tropik yaprakların damlama ucu',
        "category": 'Su Yönetimi',
        "keywords": [
            'ıslak kenarda damla asılı kalıyor',
            'yaprak ucu gibi suyu bırakmak',
            'damlatma ucunda su birikiyor',
        ],
        "mechanism": 'Sivri yaprak ucu sıvının yüzeyden ayrıldığı dar bir nokta oluşturur.',
        "solution": 'İnce ucu değiştirilebilir pasif tahliye kenarı.',
        "pilot_test": 'Farklı eğimlerde damlanın ayrılma hacmini ve süreyi ölçün.',
        "source_title": 'An ecological perspective on water shedding from leaves',
        "source_url": 'https://academic.oup.com/jxb/article/73/4/1176/6417382',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Lahana yaprağının mumsu su iticiliği',
        "category": 'Islak Yüzeyler',
        "keywords": [
            'yeşil sebze yüzeyi ıslanmıyor',
            'mumsu gıda yüzeyinde damla yayılması',
            'doğal mumlu yüzeyin su itmesi',
        ],
        "mechanism": 'Yaprak üstü mum kristalleri yüzeyin ıslanma davranışını etkiler.',
        "solution": 'Gözenekli koruyucu numune için mumlu yüzey örneği.',
        "pilot_test": 'Temas açısını ve sürtünme sonrası su iticiliğini ölçün.',
        "source_title": 'Plant cuticles: Multifunctional interfaces',
        "source_url": 'https://www.esalq.usp.br/lepse/imgs/conteudo_thumb/The-Evolution-of-Plant-Physiology-by-Hensley---Poole--2004-.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Pirinç yaprağının yönlü ıslanabilirliği',
        "category": 'Islak Yüzeyler',
        "keywords": [
            'damla yalnızca uzunlamasına aksın',
            'dokuya göre damla yana kaçıyor',
            'yönlü ıslanabilirlik ölçümü',
        ],
        "mechanism": 'Yaprak yüzeyindeki yönlü mikro yapı damla hareketini yönlere göre değiştirir.',
        "solution": 'Yönlü mikro oluklu sıvı kontrol yüzeyi.',
        "pilot_test": 'Yatay ve dik yönde damlanın kayma açısını ölçün.',
        "source_title": 'Fabrication of biomimetic anisotropic super-hydrophobic surface with rice leaf-like structures by femtosecond laser',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/S092534672031079X',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kelebek kanadının yönlü damla tutuşu',
        "category": 'Islak Yüzeyler',
        "keywords": [
            'damla ters yönde yüzeye yapışıyor',
            'yönlü damla bırakma sensörü',
            'doku yönüne göre damla tutuşu',
        ],
        "mechanism": 'Bazı kanat pullarında yönlü düzen, damlanın farklı yönlerde farklı kuvvetle tutulmasına neden olur.',
        "solution": 'Damlaları tek yönde daha kolay serbest bırakan yüzey.',
        "pilot_test": 'İki yönde kopma kuvvetini ölçün.',
        "source_title": 'Directional adhesion of superhydrophobic butterfly wings',
        "source_url": 'https://pubs.rsc.org/en/content/articlelanding/2007/sm/b612667g/unauth',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Sürahi bitkisi iç duvarının mumsu pulları',
        "category": 'Yüzey Tasarımı',
        "keywords": [
            'kuru yüzeyde tutunmayı azaltmak',
            'ince mumla düşük tutuş',
            'kuruyken kaygan mikro doku',
        ],
        "mechanism": 'Bazı Nepenthes türlerinde iç duvardaki mum kristalleri böceklerin kuru yüzeye tutunmasını azaltır.',
        "solution": 'Kuru koşullarda düşük temas tutuşu veren mikro dokulu numune.',
        "pilot_test": 'Standart temas ayağında kuru sürtünme kuvvetini ölçün.',
        "source_title": 'Slippery surfaces of pitcher plants: Nepenthes wax crystals minimize insect attachment via microscopic surface roughness',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/20228348/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yumuşakça Pinna’nın ince tutunma lifleri',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'ıslak bağlantıda çok ince yük taşıyan lif',
            'ince bağlantı suda kopuyor',
            'deniz ortamında lifli ankraj',
        ],
        "mechanism": 'Pinna türleri su altında tutunmak için çok sayıda ince byssus lifi kullanır.',
        "solution": 'Tek bağlantı yerine küçük lif demetli ankraj numunesi.',
        "pilot_test": 'Tek lif ve demet halinde çekme kuvvetini ölçün.',
        "source_title": 'The byssus threads of Pinna nobilis: A histochemical and ultrastructural study',
        "source_url": 'https://www.ejh.it/index.php/ejh/article/view/2779',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kum kale solucanının iki bileşenli yapıştırıcısı',
        "category": 'Islak Bağlantı',
        "keywords": [
            'suda mineral taneleri birleştirmek',
            'ıslak parçacıklarla yerinde bağ oluşsun',
            'su içinde akışkan tutkal ayrılsın',
        ],
        "mechanism": 'Solucan mineral tanelerini suda birleştiren salgı ile tüp inşa eder.',
        "solution": 'Su altında mineral taneleri birleştirmeyi amaçlayan iki aşamalı bağlayıcı.',
        "pilot_test": 'Sertleşme süresi ve kesme dayanımını ölçün.',
        "source_title": 'Localization of the bioadhesive precursors of the sandcastle worm, Phragmatopoma californica (Fewkes)',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/22189779/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Deniz palamudunun sualtı çimentosu',
        "category": 'Islak Bağlantı',
        "keywords": [
            'deniz sensörü bağlantısı su altında ayrılıyor',
            'ıslak yüzeyde kalıcı bağ',
            'deniz taşı üstünde bağlayıcı testi',
        ],
        "mechanism": 'Yetişkin barnacle, ıslak yüzeye bağlanan proteinli çimento salgılar.',
        "solution": 'Islak mineral yüzeyler için protein esinli bağlayıcı numune.',
        "pilot_test": 'Daldırma çevrimi sonrası yapışma dayanımını ölçün.',
        "source_title": '[The adhesion mechanism of barnacle and its cement proteins: a review]',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/36593188/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'İpekböceğinin lif oluşturan kanalı',
        "category": 'Malzeme ve Üretim',
        "keywords": [
            'lif üretirken çözelti düzensiz katılaşıyor',
            'su bazlı ince lif çekimi',
            'akış kanalı boyunca lifleşme',
        ],
        "mechanism": 'İpek kanalındaki akış ve kimyasal ortam fibroinin lif hâline gelmesine katkı verir.',
        "solution": 'Akış hızı ve ortamı kademeli değişen lif çekim kanalı.',
        "pilot_test": 'Çekilen lifin çap dağılımını ve çekme davranışını ölçün.',
        "source_title": 'A brief review on the mechanisms and approaches of silk spinning-inspired biofabrication',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10512026/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Sepet süngerinin katmanlı silika lifleri',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'cam lif eğilince bir anda kırılıyor',
            'mineral lifte ince ara katman',
            'cam elyafta çatlak ilerlemesi',
        ],
        "mechanism": 'Cam süngerinin silika iğneciklerinde eş merkezli mineral ve organik katmanlar bulunur.',
        "solution": 'Eş merkezli katmanlı kırılgan lif prototipi.',
        "pilot_test": 'Kademeli eğmede ilk hasar ve kopma deformasyonunu ölçün.',
        "source_title": 'Skeleton of Euplectella sp.: structural hierarchy from the nanoscale to the macroscale',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/16002612/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Deniz hıyarının sıvı tüplerle tutunması',
        "category": 'Islak Bağlantı',
        "keywords": [
            'temas eden ıslak ağ yapışsın',
            'suda serilen yapışkan lif',
            'çekince yayılan ağın tutuşu',
        ],
        "mechanism": 'Bazı deniz hıyarları savunmada yapışkan Cuvier tüpleri çıkarır.',
        "solution": 'Su içinde açılıp standart yüzeye tutunan deneysel lif ağı.',
        "pilot_test": 'Ağ açılma süresi ile ıslak yüzeyden ayrılma kuvvetini ölçün.',
        "source_title": 'Maintaining the line of defense: regeneration of Cuvierian tubules in the sea cucumber Holothuria forskali (Echinodermata, Holothuroidea)',
        "source_url": 'https://www.journals.uchicago.edu/doi/pdf/10.2307/1542802',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kunduz kesici dişinin demirli ön minesi',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'kesici ucun yalnızca ön yüzü aşınmasın',
            'kenarda metalce zengin tabaka',
            'kesici kenar uzun süre kalsın',
        ],
        "mechanism": 'Kesici dişlerin ön mine bölgesi demirce zengindir ve farklı kimyasal özellikler gösterir.',
        "solution": 'Ön yüzü takviyeli asimetrik kesici uç numunesi.',
        "pilot_test": 'Aşındırma çevrimlerinde kenar yarıçapını ve kütle kaybını izleyin.',
        "source_title": 'Electron microprobe analysis of iron content of incisor enamel in some species of rodentia',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/0003996974902179',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kemirgen kesici dişinin kendi kendini bileyen kesiti',
        "category": 'Malzeme Dayanımı',
        "keywords": [
            'kesici uç kullanımda köreliyor',
            'kendi kendini bileyen katman',
            'asimetrik aşınmayla keskinlik koruma',
        ],
        "mechanism": 'Mine ve dentin farklı hızda aşınarak kesici kenarın korunmasına katkı verir.',
        "solution": 'Farklı aşınma hızına sahip iki katmanlı kesici uç.',
        "pilot_test": 'Aşınma çevrimlerinde kenar geometrisi ve kesme kuvvetini ölçün.',
        "source_title": 'WHO training document on rodent identification and biology',
        "source_url": 'https://iris.who.int/bitstream/handle/10665/61081/WHO_VBC_87.949_eng.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Vatoz derisinin bölgesel dentikül dağılımı',
        "category": 'Yüzey Tasarımı',
        "keywords": [
            'yüzeyde bölgeye göre sürtünme değişsin',
            'farklı yönlerde sert yüzey çıkıntıları',
            'tek tip dokunun temas kontrolü zayıf',
        ],
        "mechanism": 'Bazı vatozların derisinde bölgeye göre değişen küçük dentiküller bulunur.',
        "solution": 'Bölgesel olarak yönü ve sıklığı değişen sert mikro doku.',
        "pilot_test": 'Yönlere ve bölgelerine göre sürtünme katsayısını haritalayın.',
        "source_title": 'Comparison of vertebrate skin structure at class level: A review',
        "source_url": 'https://anatomypubs.onlinelibrary.wiley.com/doi/10.1002/ar.24908',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kanguru sıçanının burun ısı ve nem değişimi',
        "category": 'Isı ve Nem Yönetimi',
        "keywords": [
            'egzoz havasındaki nem kayboluyor',
            'solunum benzeri nem geri kazanımı',
            'sıcak hava çıkışından su geri almak',
        ],
        "mechanism": 'Kanguru sıçanı, burun geçişlerinde solunum havasından su kaybını azaltabilir.',
        "solution": 'Çıkış havasından nemi geri kazanmayı hedefleyen geçiş kanalı.',
        "pilot_test": 'Giriş çıkış nemi, sıcaklık ve basınç kaybını ölçün.',
        "source_title": 'Turbinal bones are still one of the last frontiers of the tetrapod skull: hypotheses, challenges and perspectives',
        "source_url": 'https://onlinelibrary.wiley.com/doi/full/10.1111/brv.13122',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Çöl salyangozunun geçici ağız kapağı',
        "category": 'Isı ve Nem Yönetimi',
        "keywords": [
            'havalandırma açıkken nem kaçıyor',
            'kurumada geçici koruma kapağı',
            'geçici su buharı bariyeri',
        ],
        "mechanism": 'Bazı kara salyangozları kurak dönemde kabuk ağzında epifram oluşturur.',
        "solution": 'Geçici ve kontrollü geçirgen nem kaybı bariyeri.',
        "pilot_test": 'Aynı nem farkında buhar geçişi ve çıkarma kuvvetini ölçün.',
        "source_title": 'Snails in the sun: Strategies of terrestrial gastropods to cope with hot and dry conditions',
        "source_url": 'https://onlinelibrary.wiley.com/doi/full/10.1002/ece3.5607',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yaprak stomalarının ayarlanabilir açıklığı',
        "category": 'Isı ve Nem Yönetimi',
        "keywords": [
            'hava geçişi nem kaybına göre ayarlansın',
            'pasif ayarlı küçük havalandırma',
            'nem hassas açıklık kontrolü',
        ],
        "mechanism": 'Bekçi hücrelerinin turgor değişimi yapraktaki açıklığın boyutunu düzenler.',
        "solution": 'Nem koşullarına göre açıklığı değişen mikro havalandırma.',
        "pilot_test": 'Nem basamaklarında açıklık alanı ve hava akışını ölçün.',
        "source_title": 'Modelling stomatal mechanics: a critical review',
        "source_url": 'https://nph.onlinelibrary.wiley.com/doi/10.1111/nph.70826',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Çam iğnesinin içe gömülü stomaları',
        "category": 'Isı ve Nem Yönetimi',
        "keywords": [
            'hava deliğinde buhar kaybını azaltmak',
            'yüzey içine gömülü havalandırma kanalı',
            'kuru ortamda açıklık fazla buhar geçiriyor',
        ],
        "mechanism": 'Bazı çam iğnelerinde stomalar yüzeye göre içe gömülüdür.',
        "solution": 'İçe gömülü açıklıklardan oluşan hava geçiş plakası.',
        "pilot_test": 'Gaz geçişini ve su buharı kaybını birlikte ölçün.',
        "source_title": 'Conifer Needle Epidermal Imprints for Stomatal Size and Density Measurements',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC13691621/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Zeytin yaprağının alt yüzey tüyleri',
        "category": 'Isı ve Nem Yönetimi',
        "keywords": [
            'açık hava paneli rüzgârda kuruyor',
            'gölgeli mikro tüylerle su kaybı',
            'tüylü yüzeyde buharlaşma deneyi',
        ],
        "mechanism": 'Zeytin yaprağının altında yoğun örtü tüyleri bulunur.',
        "solution": 'Korunan yüzeyde ince lif örtüsü ile yerel mikro ortam.',
        "pilot_test": 'Aynı hava hızında su kaybını ve yüzey sıcaklığını ölçün.',
        "source_title": 'Horticultural Reviews, volume 31: Olive leaf morphology',
        "source_url": 'https://uodiyala.edu.iq/uploads/PDF%20ELIBRARY%20UODIYALA/EL34/Horticultural%20Reviews%20Volume%2031.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kutupsal balığın buz bağlayan proteinleri',
        "category": 'Soğuk Zincir',
        "keywords": [
            'donmuş numunede buz kristalleri büyüyor',
            'dondurma çözme kristal hasarı',
            'buz kristali büyümesini yavaşlatmak',
        ],
        "mechanism": 'Antifriz glikoproteinleri buz yüzeyleriyle etkileşerek kristal büyümesini etkiler.',
        "solution": 'Laboratuvar ölçeğinde buz büyümesini kontrol eden katkı taraması.',
        "pilot_test": 'Mikroskop altında kristal boyutu dağılımını karşılaştırın.',
        "source_title": 'Glycoproteins as biological antifreeze agents in antarctic fishes',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/5574522/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kar piresinin antifriz proteini',
        "category": 'Soğuk Zincir',
        "keywords": [
            'ince su filminde donmayı geciktirmek',
            'soğuk sensörde buz büyümesi',
            'protein benzeri buz bağlayıcı deney',
        ],
        "mechanism": 'Kar piresinde tanımlanan proteinler buz kristali büyümesini etkiler.',
        "solution": 'Soğukta çalışan yüzey için buz oluşumu deney numunesi.',
        "pilot_test": 'Aynı soğutma programında donma başlangıcı ve buz yayılımını ölçün.',
        "source_title": 'Glycine-rich antifreeze proteins from snow fleas',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/16239469/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'İmparator pengueninin bölgesel ısı kaybı',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'yalıtımlı gövdenin uçları ısı kaçırıyor',
            'koruyucu kaplamada sıcaklık farklılıkları',
            'dış yüzeyde bölgesel ısı kaybı ölçmek',
        ],
        "mechanism": 'Isıl görüntüleme, yoğun tüylü gövde ile ayak ve kanat gibi bölgelerin farklı ısı alışverişi gösterdiğini ortaya koyar.',
        "solution": 'Muhafazanın farklı bölgelerine ayrı yalıtım kalınlıkları uygulayan bir numune.',
        "pilot_test": 'Aynı giriş gücünde termal kamera ile yüzey sıcaklıklarını ve toplam enerji kaybını karşılaştırın.',
        "source_title": 'Emperor penguin body surfaces cool below air temperature',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC3645025/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Büyük kulaklı tavşanın ısı yayan kulağı',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'cihaz ısısını kanatçıkla atmak',
            'ısıyı büyük ince yüzeyle yaymak',
            'gövde yanına ısı yayıcı panel',
        ],
        "mechanism": 'Geniş ve damarlı kulak yüzeyi belirli koşullarda ısı alışverişi sağlar.',
        "solution": 'Akışkanla beslenen geniş ince ısı yayma paneli.',
        "pilot_test": 'Aynı güçte iç sıcaklık ve panel ısı akısını ölçün.',
        "source_title": 'Jackrabbit ears: surface temperatures and vascular responses',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/982027/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Pieris kelebeğinin yönelimli güneşlenmesi',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'güneş panelinin açısı sıcaklığa göre değişsin',
            'güneşte pasif yönelimle ısınma',
            'hareketli güneşlenen yüzey',
        ],
        "mechanism": 'Pieris kelebekleri kanat açılarını değiştirerek ışınımın gövdeye ulaşmasını etkileyebilir.',
        "solution": 'Farklı açılara dönebilen hafif güneş yüzeyi deneyi.',
        "pilot_test": 'Işınım sabitken ısınma hızı ve denge sıcaklığını ölçün.',
        "source_title": 'Thermal ecology of Pieris butterflies (Lepidoptera: Pieridae): a new mechanism of behavioral thermoregulation',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/28310796/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kutup ayısının yalıtkan kürk yapısı',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'hafif yalıtım katmanı rüzgârda soğuyor',
            'lifli yalıtımda hava hapsi',
            'gözenekli kürk benzeri yalıtım',
        ],
        "mechanism": 'Kürk lifleri arasında tutulan hava ısıl yalıtıma katkı verir.',
        "solution": 'Hava tutan çok katmanlı lifli yalıtım numunesi.',
        "pilot_test": 'Farklı rüzgâr hızlarında ısı akısını ölçün.',
        "source_title": 'Polar bear thermoregulation: Effect of oil on the insulative properties of fur',
        "source_url": 'https://www.sciencedirect.com/science/article/pii/0306456582900250',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kutup tilkisinin mevsimsel kürk yoğunluğu',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'yalıtım kalınlığı mevsime göre değişsin',
            'sökülebilir kış yalıtımı',
            'iki farklı mevsim için modüler lif katmanı',
        ],
        "mechanism": 'Kürk kalınlığı ve yalıtım özellikleri mevsime göre değişir.',
        "solution": 'Mevsime göre eklenip çıkarılabilen lifli muhafaza.',
        "pilot_test": 'Farklı katman sayılarında enerji kaybı ve kütleyi karşılaştırın.',
        "source_title": 'Adaptation by the Arctic Fox (Alopex lagopus) to the Polar Winter',
        "source_url": 'https://journalhosting.ucalgary.ca/index.php/arctic/article/view/64583',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Misk öküzünün ince qiviut alt kürkü',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'ince lifli iç yalıtım tabakası',
            'kalın dış kabuk yerine yumuşak astar',
            'düşük kütlede sıcak astar',
        ],
        "mechanism": 'Misk öküzünde ince alt kürk daha kaba dış kılların altında yer alır.',
        "solution": 'Kaba dış koruma ve ince iç astardan iki katman.',
        "pilot_test": 'Eş kütlede ısıl direnç ve sıkıştırma sonrası toparlanmayı ölçün.',
        "source_title": 'Fiber characteristics of qiviut and guard hair from wild muskoxen (Ovibos moschatus)',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/11465352/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Küstüm otunun hidrolik yaprak mafsalı',
        "category": 'Pasif Mekanizmalar',
        "keywords": [
            'dokununca hızlı kapanan yumuşak mafsal',
            'sıvı basıncıyla yaprak gibi kapanma',
            'esnek kapak temasla hareket etsin',
        ],
        "mechanism": 'Pulvinus dokusunda hızlı su ve iyon hareketleri turgoru değiştirir.',
        "solution": 'Düşük basınçlı sıvı haznesiyle kapanan yumuşak mafsal.',
        "pilot_test": 'Girdi sinyalinden kapanmaya kadar gecikmeyi ve çevrim ömrünü ölçün.',
        "source_title": 'Mechanical Signaling in the Sensitive Plant Mimosa pudica L',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC7284940',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Su mercimeğinin suda besin alımı',
        "category": 'Su Arıtma ve Döngüsellik',
        "keywords": [
            'suda azot ve fosfor yükünü azaltmak',
            'atık sudan besin geri kazanımı',
            'su bitkisiyle besin toplama',
        ],
        "mechanism": 'Su mercimeği çözünmüş besinleri büyüyen biyokütlesine alabilir.',
        "solution": 'Kontrollü küçük su arıtma pilotunda hasat edilebilir bitki tabakası.',
        "pilot_test": 'Başlangıç ve bitiş azot ve fosfor konsantrasyonlarını ölçün.',
        "source_title": 'Growth and nutrient removal efficiency of duckweed (lemna minor) from synthetic and dumpsite leachate under artificial and natural conditions',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6711526/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Mesane otu tuzağının hızlı emişi',
        "category": 'Akış ve Dozaj',
        "keywords": [
            'küçük sıvı örneğini aniden çekmek',
            'vakumla hızlı örnek yakalama',
            'esnek hazne küçük kapakla açılsın',
        ],
        "mechanism": 'Tuzağın esnek duvarı basınç farkını depolar ve kapak açılınca su içeri girer.',
        "solution": 'Önceden yüklenen esnek hazneli numune alıcı.',
        "pilot_test": 'Açılmadan doluma kadar süreyi ve çekilen hacmi ölçün.',
        "source_title": 'Mechanical model of the ultrafast underwater trap of Utricularia',
        "source_url": 'https://journals.aps.org/pre/abstract/10.1103/PhysRevE.83.021911',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Şeytan hıyarının basınçlı tohum çıkışı',
        "category": 'Akış ve Dozaj',
        "keywords": [
            'depolanan basınçla küçük parçayı bırakmak',
            'bitki gibi basınçlı atış düzeneği',
            'akışkanla aralıklı parça çıkarma',
        ],
        "mechanism": 'Olgun meyve basınç altında tohumları sıvı jetiyle dışarı çıkarır.',
        "solution": 'Kapalı bir deneyde basınçla tek doz bırakan hazne.',
        "pilot_test": 'Basınca göre doz kütlesini ve çıkış gecikmesini ölçün.',
        "source_title": 'Uncovering the mechanical secrets of the squirting cucumber',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/39586000/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kına çiçeğinin gerilimli tohum kapsülü',
        "category": 'Pasif Mekanizmalar',
        "keywords": [
            'tetiklenince açılan elastik paket',
            'yay koymadan hızlı açılan kapak',
            'paket kenarları kıvrılıp ayrılsın',
        ],
        "mechanism": 'Meyve valfleri depolanan elastik enerjiyle hızla kıvrılır.',
        "solution": 'Tetikle açılan, ön gerilimli ince kapak şeridi.',
        "pilot_test": 'Açılma süresi, tetik kuvveti ve çevrim tutarlılığını ölçün.',
        "source_title": 'Finessing the fracture energy barrier in ballistic seed dispersal',
        "source_url": 'https://public.websites.umich.edu/~rddeegan/PDF/Exploding_Seeds.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Cadı fındığının sıkışarak fırlatan tohum kabuğu',
        "category": 'Pasif Mekanizmalar',
        "keywords": [
            'küçük parçaları sıkıştırıp bırakmak',
            'mandal bırakınca parça fırlasın',
            'sıkma ile pasif parça çıkışı',
        ],
        "mechanism": 'Kuruyan kapsül tohumu sıkar ve bir noktada serbest bırakır.',
        "solution": 'Düşük enerjili kontrollü parça çıkarma mandalı.',
        "pilot_test": 'Çıkış kuvvetini ve parçanın yerleşme hatasını ölçün.',
        "source_title": 'A seed flying like a bullet: ballistic seed dispersal in Chinese witch-hazel (Hamamelis mollis OLIV., Hamamelidaceae)',
        "source_url": 'https://royalsocietypublishing.org/doi/pdf/10.1098/rsif.2019.0327',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Banksia’nın ısıyla açılan odunsu meyvesi',
        "category": 'Tarım ve Pasif Mekanizmalar',
        "keywords": [
            'sıcaklık eşiğinde mekanik kapak açılsın',
            'ısınınca kuru tohum kabı açılması',
            'elektriksiz sıcaklıkla açılan kapak',
        ],
        "mechanism": 'Bazı Banksia kapsüllerinde yüksek sıcaklık tohum bırakmaya olanak veren açılmayı tetikler.',
        "solution": 'Kontrollü sıcaklıkta açılan pasif numune haznesi.',
        "pilot_test": 'Sıcaklık basamaklarında açılma eşiğini ve süreyi ölçün.',
        "source_title": 'Temperature-induced self-sealing capability of Banksia follicles',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/29925581/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Bauhinia bitkisinin burulan baklası',
        "category": 'Tarım ve Pasif Mekanizmalar',
        "keywords": [
            'kuruyunca iki şerit ters yöne burulsun',
            'nemle çalışan helisel şerit',
            'iki katlı kuru şeritte burulma',
        ],
        "mechanism": 'Bauhinia baklasının farklı yönlenmiş katmanları kuruma sırasında burulur.',
        "solution": 'Nem değişiminden burulma üreten iki katmanlı şerit.',
        "pilot_test": 'Nem oranına karşı üretilen dönme açısını ve momenti ölçün.',
        "source_title": 'Geometry and mechanics in the opening of chiral seed pods',
        "source_url": 'https://doi.org/10.1126/science.1203874',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Cardamine baklasının asimetrik liflerle açılması',
        "category": 'Tarım ve Pasif Mekanizmalar',
        "keywords": [
            'kuruyan kabuk dikişten açılıyor',
            'kuru kapsülde dikiş gerilimi',
            'kurumayla ayrılan biyobazlı ambalaj',
        ],
        "mechanism": 'Cardamine hirsuta baklasında hücre biçimi ve asimetrik lignin dağılımı valfin hızla kıvrılıp ayrılmasına katkı verir.',
        "solution": 'Tek kenarından açılacak şekilde farklı bölgeleri sertleştirilmiş ince kapsül.',
        "pilot_test": 'Aynı nem döngüsünde ayrılma eşiğini ve dikiş sapmasını ölçün.',
        "source_title": 'Morphomechanical Innovation Drives Explosive Seed Dispersal',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4930488/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Bezelyenin temasla sarılan sülüğü',
        "category": 'Kavrama ve Robotik',
        "keywords": [
            'ince destek dokununca sarılsın',
            'temasla otomatik kablo tutma',
            'direğe kendiliğinden dolanan ince uç',
        ],
        "mechanism": 'Sülük temas sonrasında destek çevresine sarılabilir.',
        "solution": 'Temas sonrasında esnek bir şeridi destek çevresine yönlendiren tutucu.',
        "pilot_test": 'Desteğe temas ile tam sarım arasında süre ve kaymayı ölçün.',
        "source_title": 'Physiological studies on pea tendrils. XIII. Respiration is necessary for contact coiling',
        "source_url": 'https://profiles.wustl.edu/en/publications/physiological-studies-on-pea-tendrils-xiii-respiration-is-necessa/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Salatalık sülüğünün ters yönlü iki spirali',
        "category": 'Pasif Mekanizmalar',
        "keywords": [
            'uçları sabit şerit dönmeden kısalsın',
            'iki ters spiral ile esnek bağlantı',
            'sarılan hat iki uçta tork üretmesin',
        ],
        "mechanism": 'Sülükte farklı yönlerde iki helis oluşur ve arada yön değiştiren bölge bulunur.',
        "solution": 'Her iki ucu sabitken kısalan ters helisli bağlantı.',
        "pilot_test": 'Uç torkunu ve kısalma mesafesini aynı yükte ölçün.',
        "source_title": 'How the cucumber tendril coils and overwinds',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/22936777/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Yer fıstığının toprağa yönelen ginoforu',
        "category": 'Tarım ve Pasif Mekanizmalar',
        "keywords": [
            'ince uç toprağa doğru büyüsün',
            'yer çekimiyle yönlenen tarım işaretçisi',
            'toprak yüzeyine aşağı yönlü küçük prob',
        ],
        "mechanism": 'Yer fıstığının ginoforu aşağı yönelir ve meyve gelişimi toprak altında devam eder.',
        "solution": 'Aşağı yönlü büyüme fikrinden esinlenen yerçekimi yönelimli prob.',
        "pilot_test": 'Eğimli zeminde toprak giriş açısını ve hedef sapmasını ölçün.',
        "source_title": 'Deciphering the Proteome and Phosphoproteome of Peanut (Arachis hypogaea L.) Pegs Penetrating into the Soil',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC11765555/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Samanea ağacının geceleri katlanan yaprakları',
        "category": 'Pasif Mekanizmalar',
        "keywords": [
            'gece ışık olmayınca panel katlansın',
            'gündüz açık gece kapalı yaprak düzeneği',
            'ışık döngüsüne bağlı kapak',
        ],
        "mechanism": 'Yaprakçıkların konumu gün gece döngüsüyle değişebilir.',
        "solution": 'Işık döngüsüne göre katlanan küçük panel.',
        "pilot_test": 'Açık ve karanlık fazda açı farkını ve enerji gereksinimini ölçün.',
        "source_title": 'Bioorganic studies on the nyctinastic leaf-movement of plants',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12950841/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Ayçiçeğinin genç gövdeyle güneş takibi',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'güneşi izleyen küçük panel',
            'güneşe göre doğu batı yönelimi',
            'gün boyunca yavaş izleme düzeneği',
        ],
        "mechanism": 'Genç ayçiçeklerinde gövdenin iki yanındaki farklı büyüme günlük yönelime katkı verir.',
        "solution": 'Gün içi yönelimi değiştiren düşük hızlı güneş takip düzeneği.',
        "pilot_test": 'Sabit ve izleyen panellerin aynı günde enerji çıktısını ölçün.',
        "source_title": 'Circadian regulation of sunflower heliotropism, floral orientation, and pollinator visits',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/27493185/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Parazitik küskütün uçucu koku takibi',
        "category": 'Sensörler',
        "keywords": [
            'havada koku gradyanından kaynak bulmak',
            'gaz izini takip eden mini cihaz',
            'kokuya göre kaynak yönü seçimi',
        ],
        "mechanism": 'Küsküt fideleri bazı konakların uçucu kimyasal ipuçlarına doğru büyüme gösterebilir.',
        "solution": 'Çok noktada örnek alan gaz kaynağı konumlama düzeneği.',
        "pilot_test": 'Farklı hava akımlarında kaynak yönü hatasını ölçün.',
        "source_title": 'Volatile chemical cues guide host location and host selection by parasitic plants',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/17008532/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Söğüt kökünün su içindeki oksijen kanalları',
        "category": 'Su Arıtma ve Döngüsellik',
        "keywords": [
            'su altında kök çevresi oksijensiz kalıyor',
            'doymuş yatağa pasif hava yolu',
            'suya gömülü gözenekli havalandırma',
        ],
        "mechanism": 'Su basmasına uyum sağlayan bazı söğütlerde suya doygun ortamda yeni kökler oluşur ve hava taşıyan doku gelişebilir.',
        "solution": 'Doymuş yatakta gaz taşıyan gözenekli kanallar.',
        "pilot_test": 'Aynı akışta farklı derinliklerde çözünmüş oksijeni ölçün.',
        "source_title": 'Waterlogging effects on Salix viminalis',
        "source_url": 'https://doi.org/10.1017/S0269727000007648',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Pirinç kökünün hava taşıyan dokusu',
        "category": 'Su Arıtma ve Döngüsellik',
        "keywords": [
            'su altında havayı köke taşımak',
            'ıslak filtreye hava ileten kanal',
            'suya doygun yatakta oksijen dağılımı',
        ],
        "mechanism": 'Pirinç kökündeki aerenkima hava taşınmasına olanak sağlar.',
        "solution": 'Suya doygun filtreye uzanan pasif hava kanalı prototipi.',
        "pilot_test": 'Kanal uzunluğuna göre oksijen dağılımını ölçün.',
        "source_title": 'Aerenchyma and an Inducible Barrier to Radial Oxygen Loss Facilitate Root Aeration in Upland, Paddy and Deep‐water Rice (Oryza sativa L.)',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC4795684/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Mangrovun tuz süzen kökleri',
        "category": 'Su Arıtma ve Döngüsellik',
        "keywords": [
            'tuzlu sudan kök benzeri ayırma',
            'membran tuzu geri tutsun',
            'kök benzeri seçici tuz geçişi',
        ],
        "mechanism": 'Bazı mangrovlar su alırken tuzun önemli bölümünün köke girişini sınırlar.',
        "solution": 'Tuz geçişini seçici azaltan katmanlı membran deneyi.',
        "pilot_test": 'Giriş ve çıkış iletkenliğini ve su akısını birlikte ölçün.',
        "source_title": 'Genetic and molecular mechanisms underlying mangrove adaptations to intertidal environments',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC8693430/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Avicennia yaprağının tuz salgılayan bezleri',
        "category": 'Su Arıtma ve Döngüsellik',
        "keywords": [
            'yüzeyde tuzu tek noktada biriktirmek',
            'tuzlu yüzeyde bölgesel kristal toplama',
            'membrandan çıkan tuzu ayrı toplamak',
        ],
        "mechanism": 'Yaprak bezleri tuzu yüzeye salgılayabilir.',
        "solution": 'Tuzun toplanacağı bölgeleri belirleyen seçici dış yüzey.',
        "pilot_test": 'Birikimin konumunu ve alan başına tuz kütlesini ölçün.',
        "source_title": 'Salt secretion in the mangrove Avicennia marina: effects of hypersalinity',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/39916489/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Tuzcul Atriplex’in tuz biriktiren kabarcıkları',
        "category": 'Su Arıtma ve Döngüsellik',
        "keywords": [
            'yüzeyde çözünmüş tuzu ayrı ceplere almak',
            'küçük kesede tuz tutmak',
            'temizlenebilir tuz cebi yüzeyi',
        ],
        "mechanism": 'Atriplex’in epidermal kabarcık hücreleri iyonları depolayabilir.',
        "solution": 'Çıkarılabilir küçük toplama ceplerine sahip iyon tutucu yüzey.',
        "pilot_test": 'Toplanan iyon miktarını ve yüzey yeniden kullanımını ölçün.',
        "source_title": 'Epidermal bladder cells confer salinity stress tolerance in the halophyte quinoa and Atriplex species',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/28558173/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Sphagnum yosununun su depolayan hücreleri',
        "category": 'Su Yönetimi',
        "keywords": [
            'sulama yüzeyi suyu kısa sürede kaybediyor',
            'gözenekli katman su deposu olsun',
            'hafif yüzeyde su tutma hücreleri',
        ],
        "mechanism": 'Sphagnum yosunundaki boş hiyalin hücreler su depolamaya katkı verir.',
        "solution": 'Su depolayan geniş hücrelerden oluşan hafif yüzey katmanı.',
        "pilot_test": 'Eş kütlede emilen suyu ve salım süresini ölçün.',
        "source_title": 'Mechanisms behind species-specific water economy responses to water level drawdown in peat mosses',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC7523593/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Saguaro kaktüsünün genişleyebilen kaburgaları',
        "category": 'Su Yönetimi',
        "keywords": [
            'sıvı tankı dolunca hacmi genişlesin',
            'körüklü hazne dolumda şişiyor',
            'sabit kabuk yerine genişleyen depo',
        ],
        "mechanism": 'Kaburgalı gövde su depolama durumuna göre biçim değiştirebilir.',
        "solution": 'Esnek kaburgalı ve değişken hacimli küçük hazne.',
        "pilot_test": 'Dolum çevrimlerinde hacim değişimini ve gerilimi ölçün.',
        "source_title": 'Plants - Saguaro National Park (U.S. National Park Service)',
        "source_url": 'https://www.nps.gov/sagu/learn/nature/plants.htm',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Mantar meşesi kabuğunun kapalı hücreleri',
        "category": 'Malzeme ve Döngüsellik',
        "keywords": [
            'yalıtım levhası sıkışınca toparlanmıyor',
            'esnek kapalı hücreli izolasyon',
            'az kütlede ısı ve darbe yalıtımı',
        ],
        "mechanism": 'Mantar dokusu hava içeren kapalı hücreli bir yapı oluşturur.',
        "solution": 'Kapalı hücreli hafif yalıtım ve sızdırmazlık numunesi.',
        "pilot_test": 'Isıl direnç ve basma sonrası toparlanmayı ölçün.',
        "source_title": 'The rationale behind cork properties: A review of structure and chemistry',
        "source_url": 'https://bioresources.cnr.ncsu.edu/BioRes_10/BioRes_10_3_Review_Pereira_Rationale_Cork_Prop_Struct_Chem_7095.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kenevir gövdesinin dış lif iç öz ayrımı',
        "category": 'Malzeme ve Döngüsellik',
        "keywords": [
            'aynı malzemeden sert dış yumuşak iç panel',
            'lifli gövdede hafif çekirdek',
            'gövde kabuğu ve özü farklı işlensin',
        ],
        "mechanism": 'Gövde dışındaki bast lifleri ile odunsu iç bölge farklı özellik taşır.',
        "solution": 'Lifli dış yüz ve hafif iç çekirdekten biyobazlı panel.',
        "pilot_test": 'Eş yoğunlukta eğilme rijitliğini ve su alımını ölçün.',
        "source_title": 'Phenotypic Variation of Cell Wall Composition and Stem Morphology in Hemp (Cannabis sativa L.): Optimization of Methods',
        "source_url": 'https://pmc.ncbi.nlm.nih.gov/articles/PMC6671528/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Keten gövdesinin selüloz demetleri',
        "category": 'Malzeme ve Döngüsellik',
        "keywords": [
            'bitkisel çekme takviyesi arıyoruz',
            'keten lifli hafif parça',
            'kompozitte cam lif yerine bitkisel lif',
        ],
        "mechanism": 'Keten bast lifleri selülozca zengin demetler halinde yük taşır.',
        "solution": 'Yönlendirilmiş bitkisel lifli kompozit numune.',
        "pilot_test": 'Çekme dayanımı ve nem çevrimi sonrası değişimi ölçün.',
        "source_title": 'Extraction of cellulose fibers from flax and hemp: a review',
        "source_url": 'https://link.springer.com/article/10.1007/s10570-021-04051-x',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Pamuk lifinin şişip bükülen hücre duvarı',
        "category": 'Malzeme ve Üretim',
        "keywords": [
            'ıslanınca bükülen ince şerit',
            'tek lif nemle şekil değiştirsin',
            'kuruyan lifin doğal kıvrılması',
        ],
        "mechanism": 'Pamuk lifinin hücre duvarı yapısı kuruma sırasında kıvrımlı geometriye katkı verir.',
        "solution": 'Nem değişimiyle geometrisi değişen selüloz lif düzeneği.',
        "pilot_test": 'Nem döngüsünde eğrilik ve geri dönüş süresini ölçün.',
        "source_title": 'Cotton Physiology: Cotton fibre development and structure',
        "source_url": 'https://www.cotton.org/foundation/reference-books/cotton-physiology/upload/COTTON-PHYSIOLOGY-Chapter-23.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Su sümbülünün hava dolu yaprak sapı',
        "category": 'Akışkanlık ve Yüzdürme',
        "keywords": [
            'hafif yüzen sapın içi hava tutmalı',
            'su yüzeyinde gözenekli taşıyıcı',
            'batmayan içi boş biyobazlı destek',
        ],
        "mechanism": 'Bazı su sümbüllerinin şişkin sapındaki hava dokusu yüzdürmeye katkı verir.',
        "solution": 'Hava cepli hafif sap benzeri yüzdürme elemanı.',
        "pilot_test": 'Birim kütlede taşınan yük ve su emilimini ölçün.',
        "source_title": "SS-AGR-380/AG385: Waterhyacinth: Florida's Worst Floating Weed",
        "source_url": 'https://ask.ifas.ufl.edu/publication/AG385',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Kahverengi yosunun gaz kesecikleri',
        "category": 'Akışkanlık ve Yüzdürme',
        "keywords": [
            'suda askıda duran kabloyu yukarı taşımak',
            'ayrık hava keseleri ile yüzdürme',
            'uzun hat boyunca küçük şamandıralar',
        ],
        "mechanism": 'Bazı kahverengi alglerde gaz kesecikleri dokuyu ışığa yakın tutmaya katkı verir.',
        "solution": 'Uzun hat üzerinde dağıtılmış bağımsız yüzdürme keseleri.',
        "pilot_test": 'Derinliğe göre askı yüksekliği ve toplam kaldırmayı ölçün.',
        "source_title": 'BOEM report on kelp and associated marine habitats',
        "source_url": 'https://www.boem.gov/sites/default/files/documents/regions/alaska-ocs-region/BOEM_2021-048.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Deniz çayırının esnek yaprakları',
        "category": 'Kıyı ve Su Yönetimi',
        "keywords": [
            'esnek sualtı bariyeri akışla eğilsin',
            'dalga gelince yatabilen şerit',
            'akıntıya göre direnci değişen yapay çayır',
        ],
        "mechanism": 'Yapraklar akıntı altında biçim değiştirerek akışla farklı şekilde etkileşir.',
        "solution": 'Esnek şeritlerden dalga kanalı bariyeri prototipi.',
        "pilot_test": 'Farklı akıntı hızlarında şerit eğilmesini ve gerideki dalga yüksekliğini ölçün.',
        "source_title": 'Wave damping by seagrass meadows in combined wave-current conditions',
        "source_url": 'https://aslopubs.onlinelibrary.wiley.com/doi/10.1002/lno.12102',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Tuz bataklığı Spartina’sının gövde yoğunluğu',
        "category": 'Kıyı ve Su Yönetimi',
        "keywords": [
            'sığ kıyıda gövde dizisiyle dalga azaltmak',
            'esnek sap yoğunluğu kıyı koruması',
            'bitki örtüsü ile dalga sönümü ölçmek',
        ],
        "mechanism": 'Bataklık bitki gövdeleri dalga akışıyla etkileşerek enerji kaybına katkı verebilir.',
        "solution": 'Farklı gövde yoğunluğunda deneysel kıyı tamponu.',
        "pilot_test": 'Giriş ve çıkış dalga yüksekliğini yoğunluğa göre karşılaştırın.',
        "source_title": 'Wave Attenuation by Spartina Saltmarshes in the Chesapeake Bay Under Storm Surge Conditions',
        "source_url": 'https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2018JC014865',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Çayır köpeğinin havalandırılan yuvası',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'kapalı boşluğa rüzgârla hava verilsin',
            'farklı yükseklikte doğal havalandırma',
            'gömülü haznede pasif hava değişimi',
        ],
        "mechanism": 'Farklı giriş geometrileri dış akışla birlikte yuvada havalandırmayı destekler.',
        "solution": 'Farklı yükseklikte iki açıklığı olan pasif hava kanalı.',
        "pilot_test": 'Rüzgâr hızına göre kanal debisini ve basınç farkını ölçün.',
        "source_title": 'Passive diffusion: Airflow and prairie dog burrow ventilation',
        "source_url": 'https://bpb-ca-c1.wpmucdn.com/sites.uoguelph.ca/dist/c/87/files/2019/11/Okubo-et-al-2002-Passive-Diffusion.pdf',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Çöl tilkisinin büyük kulakla ses yönü bulması',
        "category": 'Sensörler',
        "keywords": [
            'zayıf sesi büyük açıklıkla toplamak',
            'yönlü akustik açıklık tasarımı',
            'zemin altında zayıf ses bulmak',
        ],
        "mechanism": 'Büyük kulak kepçeleri sesi kulak kanalına yönlendirir.',
        "solution": 'Farklı ağız kesitlerinde yönlü akustik toplayıcı.',
        "pilot_test": 'Farklı açılarda sinyal kazancı ve yön hatasını ölçün.',
        "source_title": "Fennec fox | Smithsonian's National Zoo and Conservation Biology Institute",
        "source_url": 'https://nationalzoo.si.edu/animals/fennec-fox',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Balık solungacının karşı akım düzeni',
        "category": 'Isı ve Enerji Yönetimi',
        "keywords": [
            'akış hatları zıt yönde aktarım yapsın',
            'ince kanallarda gaz değişimi',
            'karşı akımla oksijen geçişi',
        ],
        "mechanism": 'Su ile kanın zıt yöndeki akışı solungaç boyunca değişim farkını sürdürür.',
        "solution": 'Karşı akımlı ince kanallı gaz aktarım prototipi.',
        "pilot_test": 'Eş debide paralel ve karşı akım aktarım verimini ölçün.',
        "source_title": '39.1 Systems of Gas Exchange - Biology 2e | OpenStax',
        "source_url": 'https://openstax.org/books/biology-2e/pages/39-1-systems-of-gas-exchange',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Tilapya solungacının çapraz akışla parçacık ayırması',
        "category": 'Su Arıtma ve Döngüsellik',
        "keywords": [
            'ince filtre hızla tıkanıyor',
            'yüzeye paralel akışla ayırmak',
            'filtre üzerindeki parçacık yığılmasını azaltmak',
        ],
        "mechanism": 'Bazı süspansiyonla beslenen balıklarda su filtre yüzeyine paralel bileşenle akarak parçacıkları taşır.',
        "solution": 'Çapraz akışlı küçük filtre prototipi.',
        "pilot_test": 'Eş besleme koşulunda akı, tutma oranı ve tıkanma süresini ölçün.',
        "source_title": 'Crossflow filtration in suspension-feeding fishes',
        "source_url": 'https://www.nature.com/articles/35086574',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Manta vatozunun geri sıçratan filtresi',
        "category": 'Su Arıtma ve Döngüsellik',
        "keywords": [
            'filtre gözenekleri parçacıkla kapanıyor',
            'filtreye değen parçacık geri sekmeli',
            'gözenekten küçük parçacığı ayırmak',
        ],
        "mechanism": 'Manta filtresinde parçacıkların filtre elemanlarından geri sekmesi ayrılmaya katkı verir.',
        "solution": 'Geri sektirici çıkıntıları olan akışlı ayırıcı prototipi.',
        "pilot_test": 'Boyut sınıfına göre ayırma oranını ve basınç kaybını ölçün.',
        "source_title": 'Manta rays feed using ricochet separation, a novel nonclogging filtration mechanism',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/30263959/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Balina köpekbalığının çapraz akışlı filtre pedleri',
        "category": 'Su Arıtma ve Döngüsellik',
        "keywords": [
            'iri parçacık akışta ayrışsın',
            'yüksek debili filtre pedi',
            'geniş yüzeyli su ayırıcısı',
        ],
        "mechanism": 'Balina köpekbalığı filtre pedleriyle sudan besin parçacıklarını ayırır.',
        "solution": 'Geniş yüzeyli ve farklı gözenek dağılımlı ayırıcı ped.',
        "pilot_test": 'Debiye göre parçacık tutma ve basınç kaybını ölçün.',
        "source_title": 'Feeding anatomy, filter-feeding rate, and diet of whale sharks Rhincodon typus during surface ram filter feeding off the Yucatan Peninsula, Mexico',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/20817493/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
    {
        "organism": 'Ay denizanasının kasılma sonrası pasif itişi',
        "category": 'Su Altı Robotik',
        "keywords": [
            'su altı aracında kasılma sonrası süzülmek',
            'aktüatör durduğunda itki devam etsin',
            'vuruşlar arasında itkiyi kullanmak',
        ],
        "mechanism": 'Şemsiye kasılmasından kalan akış yapıları bir sonraki evrede pasif ilerlemeye katkı verir.',
        "solution": 'Aralıklı çalışan şemsiye biçimli itici prototipi.',
        "pilot_test": 'Aynı hareket mesafesinde vuruş aralığına göre enerjiyi ölçün.',
        "source_title": 'Widespread utilization of passive energy recapture in swimming medusae',
        "source_url": 'https://pubmed.ncbi.nlm.nih.gov/29180601/',
        "technical_validation": False,
        "catalogue_expansion": True,
    },
])

model_catalog.extend([{'organism': 'Sinek kuşunun elastik dil pompası',
  'category': 'Akışkanlar ve Mikroakışkanlar',
  'keywords': ['damlayı motorsuz çekmek', 'pasif mikroakışkan emiş', 'mikrokanala sıvı almak'],
  'mechanism': 'Dil ucundaki oluklar yeniden açılırken elastik geri dönüş nektarı içeri çeker.',
  'solution': 'Elastik oluklu pasif mikroakışkan alıcı.',
  'pilot_test': 'Sabit viskozitede dolum süresini ve çekilen sıvı hacmini karşılaştırın.',
  'source_title': 'Hummingbird tongues are elastic micropumps',
  'source_url': 'https://pubmed.ncbi.nlm.nih.gov/26290074/',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Bombus arısının elektrik alan algılayan tüyleri',
  'category': 'Algılama ve Sensörler',
  'keywords': ['zayıf elektrik alanı algılamak',
               'elektrik alanında tüy hareketi',
               'temassız elektrostatik sensör'],
  'mechanism': 'Zayıf elektrik alanı duyusal tüyleri hareket ettirebilir ve bu hareket sinirsel tepki '
               'oluşturabilir.',
  'solution': 'Elektrik alanını algılamak için esnek mikro lif dizisi.',
  'pilot_test': 'Kalibre edilmiş alan altında algılama eşiğini ve hava akımından kaynaklanan yanlış '
                'alarmları ölçün.',
  'source_title': 'Mechanosensory hairs in bumblebees detect weak electric fields',
  'source_url': 'https://pubmed.ncbi.nlm.nih.gov/27247399/',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Kedinin içi boş dil papilleri',
  'category': 'Yüzey Tasarımı ve Sıvı Aktarımı',
  'keywords': ['sıvıyı lif tabakasına dağıtmak',
               'yüzey fırçası sıvıyı düzensiz yayıyor',
               'sıvı taşıyan mikro fırça'],
  'mechanism': 'Dil papillerinin uçlarındaki boşluklar tükürüğü alarak kürkün içine taşır.',
  'solution': 'Lifli yüzeylere sıvı taşıyan oluklu uçlu fırça.',
  'pilot_test': 'Eş sıvı dozunda lif derinliğine ulaşan miktarı ve dağılım homojenliğini ölçün.',
  'source_title': 'Cats use hollow papillae to wick saliva into fur',
  'source_url': 'https://pubmed.ncbi.nlm.nih.gov/30455290/',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Cataglyphis çöl karıncasının adım temelli mesafe hesabı',
  'category': 'Robotik ve Navigasyon',
  'keywords': ['gps olmadan yürüyüş mesafesi ölçmek',
               'adım uzunluğu değişince mesafe sapıyor',
               'yürüyen robot mesafeyi yanlış hesaplıyor'],
  'mechanism': 'Çöl karıncalarında deneysel olarak değiştirilen adım uzunluğu dönüş mesafesinin '
               'tahminini etkiler.',
  'solution': 'Bacaklı robotta adım uzunluğunu güncelleyen mesafe tahmini.',
  'pilot_test': 'Farklı adım uzunluklarında sabit ve güncellenen tahminin dönüş mesafesi hatasını '
                'karşılaştırın.',
  'source_title': 'The ant odometer: stepping on stilts and stumps',
  'source_url': 'https://pubmed.ncbi.nlm.nih.gov/16809544/',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Arapaima pulunun döner lif katmanları',
  'category': 'Malzeme ve Darbe Dayanımı',
  'keywords': ['ince koruyucu tabaka delinmeye dirençli olmalı',
               'esnek laminatta delinme',
               'hafif yüzeyde noktasal yük'],
  'mechanism': 'Pulun içindeki farklı yönlere dizilmiş kolajen katmanları yük altında yeniden yönlenir '
               've mekanik uyum sağlar.',
  'solution': 'Lif yönü katmanlar arasında kademeli değişen koruyucu laminat.',
  'pilot_test': 'Eş kütlede delinme kuvveti ve eğilme rijitliğini ölçün.',
  'source_title': 'Mechanical adaptability of the Bouligand-type structure in natural dermal armour',
  'source_url': 'https://www.nature.com/articles/ncomms3634',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Elektrikli yılan balığının darbeli kas uyarımı',
  'category': 'Algılama ve Kontrol',
  'keywords': ['darbe dizisi kas uyarısını değiştiriyor',
               'uyarı sinyali zamanlamasını karşılaştırmak',
               'darbeli uyarım simülasyonu'],
  'mechanism': 'Yüksek gerilimli darbeler avın motor nöronlarını ve kaslarını uyarabilir.',
  'solution': 'Darbe zamanlamasının ideal bir uyarılabilir sistem modeline etkisini inceleyen '
              'simülasyon.',
  'pilot_test': 'Eş darbe sayısında simüle edilen yanıt gecikmesini ölçün.',
  'source_title': 'The shocking predatory strike of the electric eel',
  'source_url': 'https://pubmed.ncbi.nlm.nih.gov/25477462/',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Örümceğin elektrik alanıyla tetiklenen havalanması',
  'category': 'Algılama ve Sensörler',
  'keywords': ['hava akımıyla elektrik alanını ayırmak',
               'ince lif elektrostatik alanda sapıyor',
               'ortam alanı lif sensörünü etkiliyor'],
  'mechanism': 'Bazı örümceklerde elektrik alanı havalanma davranışını tetikleyebilir ve duyusal '
               'tüylerde farklı hareketler oluşturabilir.',
  'solution': 'Hava akımı ve elektrik alanı etkilerini ayırmak için iki lifli algılayıcı düzeneği.',
  'pilot_test': 'Alanı ve hava akımını ayrı ayrı değiştirip yanlış sınıflandırma oranını ölçün.',
  'source_title': 'Electric Fields Elicit Ballooning in Spiders',
  'source_url': 'https://doi.org/10.1016/j.cub.2018.05.057',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Orkide arısının çevreden koku bileşenleri toplaması',
  'category': 'Algılama ve Sensörler',
  'keywords': ['uçucu bileşikleri pasif toplamak',
               'koku numunesi taşıyıcıya alınamıyor',
               'uçucu karışım örnekleme'],
  'mechanism': 'Bazı erkek orkide arıları çevreden topladıkları uçucu maddeleri arka bacaklarında '
               'biriktirir ve kur davranışında kullanır.',
  'solution': 'Farklı kaplamalı pasif uçucu bileşik örnekleyicilerini karşılaştıran prototip.',
  'pilot_test': 'Aynı maruziyette toplanan bileşik miktarını ve seçiciliği ölçün.',
  'source_title': 'Mate recognition in orchid bees is mediated by acquired chemical signals',
  'source_url': 'https://doi.org/10.1093/beheco/arag124',
  'technical_validation': False,
  'catalogue_expansion': True}])

model_catalog.extend([{'organism': 'Pelikanın su yüzeyine yakın süzülmesi',
  'category': 'Akış ve Aerodinamik',
  'keywords': ['suya yakın uçuşta sürüklemeyi azaltmak'],
  'mechanism': 'Pelikan alçaktan süzülürken yüzeye yakınlık kanadın indüklenmiş sürüklemesini '
               'azaltabilir.',
  'solution': 'Ayarlanabilir yüzey yüksekliğine sahip kanat düzeneği.',
  'pilot_test': 'Aynı kaldırma kuvvetinde sürüklemeyi farklı açıklıklarda ölçün.',
  'source_title': 'Induced drag savings from ground effect and formation flight in brown pelicans',
  'source_url': 'https://scispace.com/pdf/induced-drag-savings-from-ground-effect-and-formation-flight-4jhx3cu5c9.pdf',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Borneo ağaç kovuğu kurbağasının rezonans ayarı',
  'category': 'Akustik',
  'keywords': ['değişen boşluk hacmine göre ses frekansını ayarlamak'],
  'mechanism': 'Erkek kurbağa, çağrısının frekansını kovuktaki hava sütununun rezonansına '
               'yaklaştırabilir.',
  'solution': 'Hacmi değişebilen bir rezonatöre uyarlanan akustik sinyal verici.',
  'pilot_test': 'Eş giriş gücünde ayarlı ve sabit frekanstaki ses basıncını karşılaştırın.',
  'source_title': 'Tree-hole frogs exploit resonance effects',
  'source_url': 'https://www.nature.com/articles/420475a',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Kulağakaçanın iki kararlı kanat kıvrımları',
  'category': 'Mekanik ve Katlanabilir Yapılar',
  'keywords': ['katlanabilir panel iki konumda motorsuz dursun'],
  'mechanism': 'Kanat kıvrımlarındaki elastik yapı, genişleyen kanadın açılma ve kapanma biçimine katkı '
               'sağlar.',
  'solution': 'Kıvrımlarında esnek bağlantılar bulunan iki kararlı açılır panel.',
  'pilot_test': 'Açma kuvvetini, paket hacmini ve çevrim ömrünü ölçün.',
  'source_title': 'Bioinspired spring origami',
  'source_url': 'https://pubmed.ncbi.nlm.nih.gov/29567709/',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Memelilerin titreşimle kürkü kurutması',
  'category': 'Su ve Kaynaklar',
  'keywords': ['lifli yüzeyde kalan damlaları sallayarak uzaklaştırmak'],
  'mechanism': 'Islak memeliler, kürkteki damlaları uzaklaştırmak için boyutlarına göre değişen '
               'frekansta silkelenir.',
  'solution': 'Lifli yüzeylerden suyu ayırmak için frekansı ayarlanabilen sarsma düzeneği.',
  'pilot_test': 'Frekansa göre kalan su miktarını ve enerji tüketimini ölçün.',
  'source_title': 'Wet mammals shake at tuned frequencies to dry',
  'source_url': 'https://pubmed.ncbi.nlm.nih.gov/22904256/',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Derin deniz balıklarının ışık soğuran melanozom tabakası',
  'category': 'Optik ve Yüzey Tasarımı',
  'keywords': ['optik haznenin içindeki yansımayı bastırmak'],
  'mechanism': 'Deri altındaki yakın dizilimli melanozomlar, ışığın soğurulmasını artırarak yüzey '
               'yansımasını düşürür.',
  'solution': 'Optik hazne için pigment yoğunluğu ve parçacık dağılımı değişen kaplama numuneleri.',
  'pilot_test': 'Aynı kaplama kalınlığında dalga boyuna bağlı yansımayı ölçün.',
  'source_title': 'Ultra-black Camouflage in Deep-Sea Fishes',
  'source_url': 'https://www.sciencedirect.com/science/article/pii/S0960982220308605',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Su örümceğinin fiziksel solungaç işlevi gören hava çanı',
  'category': 'Akışkanlar ve Gaz Aktarımı',
  'keywords': ['su altında hava cepleriyle pasif gaz aktarımı'],
  'mechanism': 'Su örümceğinin çanındaki hava ile çevredeki su arasında oksijen aktarımı '
               'gerçekleşebilir.',
  'solution': 'Suya batırılan hava ceplerinde gaz aktarımını karşılaştırmak için gözlem düzeneği.',
  'pilot_test': 'Eş su sıcaklığında hava ceplerinin oksijen oranını ve hacmini zamanla izleyin.',
  'source_title': 'The diving bell and the spider: the physical gill of Argyroneta aquatica',
  'source_url': 'https://pubmed.ncbi.nlm.nih.gov/21653811/',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Hamam böceğinin dar yarıklarda sıkışabilen gövdesi',
  'category': 'Robotik ve Hareket',
  'keywords': ['robot dar yarıklardan sıkışmadan geçsin'],
  'mechanism': 'Gövdenin sıkışabilmesi ve bacakların yana açılması, böceğin düşük açıklıklarda '
               'ilerlemesine olanak verir.',
  'solution': 'Gövde yüksekliği pasif biçimde azalabilen, bacaklı bir inceleme robotu.',
  'pilot_test': 'Aynı zeminde en küçük geçilebilir açıklığı ve ilerleme hızını ölçün.',
  'source_title': 'Cockroaches traverse crevices, crawl rapidly in confined spaces, and inspire a soft, '
                  'legged robot',
  'source_url': 'https://doi.org/10.1073/PNAS.1514591113',
  'technical_validation': False,
  'catalogue_expansion': True},
 {'organism': 'Yarı sucul yaykuyruğun gövdesini düzelterek suya inişi',
  'category': 'Robotik ve Hareket',
  'keywords': ['sıçrayan robot su yüzeyine dengeli insin'],
  'mechanism': 'Yaykuyruklar sıçrama sırasında gövdelerini bükerek yönlerini düzeltebilir ve su '
               'yüzeyine tutunarak inebilir.',
  'solution': 'Sıçrayan robotta esnek gövde ve ıslanabilir iniş pedi.',
  'pilot_test': 'Aynı kalkış koşullarında dengeli iniş oranını ve toparlanma süresini ölçün.',
  'source_title': 'Directional takeoff, aerial righting, and adhesion landing of semiaquatic '
                  'springtails',
  'source_url': 'https://pubmed.ncbi.nlm.nih.gov/36343251/',
  'technical_validation': False,
  'catalogue_expansion': True}])

for model in model_catalog:
    biological_database.append({
        "organism": model["organism"],
        "category": model["category"],
        "keywords": model["keywords"],
        "mechanism": model["mechanism"],
        "solution": model["solution"],
        "pilot_test": model["pilot_test"],
    })
    scientific_evidence[model["organism"]] = {
        "title": model["source_title"],
        "url": model["source_url"],
        "biological_evidence": True,
        "technical_validation": model["technical_validation"],
        "business_validation": False,
        "catalogue_expansion": model.get("catalogue_expansion", False),
        "note": (
            "Kaynak, modelin biyolojik dayanağıyla ilgilidir. "
            "Karttaki tasarım fikri ve deneme planı NatureOS önerisidir."
        ),
    }

model_categories = {
    "Deniz hıyarının değişken sertlikteki dokusu": "Robotik ve Hassas Kavrama",
    "Erodium tohumunun kendini toprağa yerleştirmesi": "Tarım ve Pasif Mekanizmalar",
    "Hagfish’in suyla temas edince açılan lifleri": "Su Yönetimi ve Sızıntı Kontrolü",
}
model_categories.update({model["organism"]: model["category"] for model in model_catalog})


# English translations of the catalogue records (matched by organism and order).
EN_RECORDS = [{'o': 'Termit yuvaları',
  'n': 'Termite mounds',
  'm': 'Passive ventilation and temperature regulation',
  's': 'Energy-saving building ventilation system',
  'e': 'Air flow and heat regulation in some termite mounds can inspire low-energy building designs.',
  'k': ['energy', 'ventilation', 'heat', 'building', 'airflow']},
 {'o': 'Namib çöl böceği',
  'n': 'Namib desert beetle',
  'm': 'Collecting moisture through surface features',
  's': 'Atmospheric water-harvesting surface',
  'e': 'The surface structures of desert beetles can inspire materials that collect moisture from the air.',
  'k': ['water', 'moisture', 'humidity', 'drought', 'harvest']},
 {'o': 'Örümcek ipeği',
  'n': 'Spider silk',
  'm': 'Light and tough fibre structure',
  's': 'Biomimetic composite material',
  'e': 'The mechanical properties of spider silk can serve as a model for developing light and durable '
       'materials.',
  'k': ['durable', 'durability', 'material', 'lightweight', 'tough', 'fibre', 'fiber']},
 {'o': 'Termit yuvaları',
  'n': 'Termite mounds',
  'm': 'Passive heat management',
  's': 'Biomimetic passive cooling system',
  'e': 'Using natural air flow and heat transfer principles can reduce the need for cooling.',
  'k': ['cooling', 'temperature', 'overheat', 'cool']},
 {'o': 'Geko kertenkelesi',
  'n': 'Gecko lizard',
  'm': 'Microscopic surface interactions',
  's': 'Reusable dry adhesive surface',
  'e': 'The foot structures of geckos inspire surface technologies that need no chemical glue.',
  'k': ['adhesion', 'adhesive', 'glue', 'stick', 'grip', 'attach']},
 {'o': 'Lotus yaprağı',
  'n': 'Lotus leaf',
  'm': 'Superhydrophobic surface structure',
  's': 'Self-cleaning coating',
  'e': 'The surface structure of the lotus leaf can inspire coatings on which water droplets carry dirt '
       'away.',
  'k': ['cleaning', 'dirt', 'dirty', 'surface', 'self-cleaning', 'repel water', 'stain']},
 {'o': 'Kuş kanatları',
  'n': 'Bird wings',
  'm': 'Aerodynamic lift and flow control',
  's': 'Efficient wing geometry',
  'e': 'The wing geometries of birds can inspire work on aerodynamic efficiency in aircraft.',
  'k': ['flight', 'wing', 'aerodynamic', 'lift', 'aircraft']},
 {'o': 'Köpekbalığı derisi',
  'n': 'Shark skin',
  'm': 'Microscopic surface grooves and fluid–surface interactions',
  's': 'Biomimetic surface coating to reduce flow resistance',
  'e': 'Some microscopic structures in shark skin can inspire the reduction of skin-friction drag under '
       'suitable flow conditions.',
  'k': ['friction', 'drag', 'flow', 'resistance', 'ship', 'hull', 'hydrodynamic']},
 {'o': 'Çam kozalağı',
  'n': 'Pine cone',
  'm': 'Humidity-driven hygromorphic movement of cone scales',
  's': 'Humidity-responsive, passively moving biomimetic building elements',
  'e': 'Different tissue layers in pine cone scales respond differently to changes in humidity. This can '
       'inspire structures and materials that change shape without external energy.',
  'k': ['humidity', 'moisture', 'facade', 'ventilation', 'opening', 'closing', 'shape change']},
 {'o': 'Kambur balina',
  'n': 'Humpback whale',
  'm': 'Tubercles on the leading edge of the pectoral fins affect flow behaviour',
  's': 'Biomimetic leading-edge geometries for wings, propellers and turbines',
  'e': 'The bumps on humpback whale flippers can delay flow separation under certain conditions and affect '
       'lift. This can inspire aerodynamic designs.',
  'k': ['wing', 'turbine', 'propeller', 'lift', 'aerodynamic', 'efficiency', 'blade', 'stall']},
 {'o': 'Baykuş kanadı',
  'n': 'Owl wing',
  'm': 'Edge and surface structures of wing feathers reduce aerodynamic noise',
  's': 'Biomimetic noise-reduction designs for fans, propellers and turbines',
  'e': 'The comb-like leading edges, fringed trailing edges and surface features of owl feathers can help '
       'reduce noise generated by air flow. These mechanisms inspire quiet aerodynamic systems.',
  'k': ['noise', 'noisy', 'sound', 'quiet', 'silent', 'loud', 'fan', 'propeller', 'vibration']},
 {'o': 'Kaktüs dikenleri',
  'n': 'Cactus spines',
  'm': 'Collecting and transporting water droplets through spine geometry and surface features',
  's': 'Biomimetic surfaces for harvesting water from fog and humid air',
  'e': 'In some cactus species the conical shape and surface features of the spines help capture and guide '
       'fog droplets. This can inspire low-energy water-harvesting designs.',
  'k': ['fog', 'droplet', 'condensation', 'water', 'collect', 'drought']},
 {'o': 'Morpho kelebeği',
  'n': 'Morpho butterfly',
  'm': 'Microscopic structures on wing scales create structural colour by interacting with light',
  's': 'Structurally coloured biomimetic coatings, optical sensors and security labels',
  'e': 'Microscopic structures on Morpho wing scales affect the reflection and interference of light. This '
       'can inspire structural colour systems that reduce pigment use and optical technologies.',
  'k': ['colour', 'color', 'pigment', 'optical', 'light', 'reflection', 'sensor', 'security label']},
 {'o': 'Deniz midyesi',
  'n': 'Sea mussel',
  'm': 'Attachment to wet surfaces through byssus threads and special proteins',
  's': 'Underwater biomimetic adhesives and biocompatible coatings',
  'e': 'Special proteins and chemical interactions play a role in mussel attachment. These mechanisms can '
       'inspire adhesives and biomaterials that work in wet environments.',
  'k': ['adhesion', 'adhesive', 'glue', 'underwater', 'wet', 'attach', 'biomaterial']},
 {'o': 'Abalon deniz kabuğu',
  'n': 'Abalone shell',
  'm': 'Multilayer arrangement of hard mineral platelets and organic layers in nacre',
  's': 'Biomimetic composites resistant to impact and crack growth',
  'e': 'Mineral platelets and organic interlayers in abalone nacre can hinder crack growth and help '
       'dissipate energy. This structure can inspire tough composite designs.',
  'k': ['impact', 'crack', 'fracture', 'composite', 'durability', 'protection', 'brittle']},
 {'o': 'Karınca kolonileri',
  'n': 'Ant colonies',
  'm': 'Collective route choice and foraging through pheromone trails and local interactions',
  's': 'Logistics and route-planning systems inspired by ant colony optimisation',
  'e': 'Ants can make collective choices between alternative paths through pheromone trails and feedback. '
       'This behaviour inspired ant colony optimisation algorithms used in logistics, route planning and '
       'resource allocation.',
  'k': ['logistics',
        'route',
        'routing',
        'optimisation',
        'optimization',
        'distribution',
        'supply',
        'delivery',
        'transport']},
 {'o': 'Bal arısı kolonileri',
  'n': 'Honeybee colonies',
  'm': 'Nest-site selection through information sharing by scout bees and collective evaluation',
  's': 'Distributed decision support and team coordination systems inspired by collective intelligence',
  'e': 'When searching for a new nest, scout bees evaluate alternative sites and share information through '
       'the waggle dance, and the colony can reach a common choice. This can inspire distributed decision '
       'making and collective evaluation in organisations.',
  'k': ['decision', 'team', 'coordination', 'collective', 'consensus', 'organisation', 'organization']},
 {'o': 'Mantar miselyum ağları',
  'n': 'Fungal mycelium networks',
  'm': 'Access to resources and adaptation through branching and fusing hyphal networks',
  's': 'Flexible organisational networks, alternative connections and resilient resource-sharing systems',
  'e': 'Fungal mycelium is a network of spreading hyphae. Its branching and connection properties can be '
       'studied for resource access and adaptation, and can inspire flexible organisations and resilient '
       'supply networks.',
  'k': ['network', 'resilience', 'resilient', 'flexibility', 'resource', 'connection', 'crisis']},
 {'o': 'Termit kolonileri',
  'n': 'Termite colonies',
  'm': 'Collective task coordination through local interactions and stigmergy',
  's': 'Decentralised task allocation, adaptive workflows and self-organising organisational designs',
  'e': "Termites can coordinate their behaviour through environmental cues and traces left by others' "
       'activity. This mechanism, known as stigmergy, can inspire decentralised task coordination and '
       'flexible process design.',
  'k': ['division of labour', 'task', 'workflow', 'coordination', 'process', 'organisation', 'organization']},
 {'o': 'Balık sürüleri',
  'n': 'Fish schools',
  'm': 'Collective movement through local interaction, alignment and spacing',
  's': 'Agile team coordination, distributed decision making and multi-agent systems',
  'e': 'Fish adjust direction and speed in response to nearby neighbours, and collective movement patterns '
       'emerge from these local interactions. This can inspire agile team coordination and multi-agent AI '
       'systems.',
  'k': ['agility', 'agile', 'adaptation', 'coordination', 'movement', 'dynamic', 'team']},
 {'o': 'Ahtapot',
  'n': 'Octopus',
  'm': 'Distributed neural networks and local motor control working with the central nervous system',
  's': 'Distributed AI systems, autonomous team structures and adaptive robotic control',
  'e': "A large share of an octopus's neurons is in its arms, which can perform local sensing and motor "
       'processing linked to the brain. This can inspire distributed control architectures and autonomous '
       'team coordination.',
  'k': ['autonomy',
        'autonomous',
        'distributed',
        'intelligence',
        'decision',
        'adaptation',
        'robotics',
        'robot']},
 {'o': 'Kunduzlar',
  'n': 'Beavers',
  'm': 'Changing water flow and local habitat by building dams',
  's': 'Ecosystem-based resource management, sustainable infrastructure and environmental resilience '
       'strategies',
  'e': 'Beavers build dams that change water movement and local conditions, sometimes creating wetlands and '
       'habitat diversity. This can inspire ecosystem-based strategies and sustainable resource management.',
  'k': ['ecosystem', 'resource', 'sustainability', 'environment', 'water', 'resilience']},
 {'o': 'Orman ekosistemleri',
  'n': 'Forest ecosystems',
  'm': 'Species and functional diversity and ecological interactions supporting ecosystem processes',
  's': 'Strategic diversification, alternative supply networks and organisational resilience designs',
  'e': 'Forests contain many species and functional groups, and functional diversity can support resilience '
       'to some changes. This can inspire risk spreading, supplier diversification and flexible strategy.',
  'k': ['diversity',
        'diversification',
        'risk',
        'resilience',
        'strategy',
        'supply',
        'supplier',
        'flexibility']},
 {'o': 'Göçmen kuşların V uçuş düzeni',
  'n': 'V-formation of migratory birds',
  'm': 'Using aerodynamic interactions in V-shaped flight formations',
  's': 'Biomimetic organisational designs for teamwork, task rotation and shared resource use',
  'e': 'Some migratory birds fly in a V and use air currents created by others, which can lower energy cost. '
       'The mechanism can inspire team coordination, shared resources and operational efficiency.',
  'k': ['cooperation', 'collaboration', 'team', 'coordination', 'efficiency', 'rotation', 'energy']},
 {'o': 'Physarum polycephalum',
  'n': 'Physarum polycephalum (slime mould)',
  'm': 'Branching network formation between food sources that reorganises with conditions',
  's': 'Biomimetic route optimisation, logistics network design and adaptive distribution systems',
  'e': 'Physarum can build tube-like networks between food sources that reorganise with use and conditions. '
       'Computational methods inspired by it can be used to design logistics networks and distribution '
       'routes.',
  'k': ['logistics',
        'route',
        'optimisation',
        'optimization',
        'supply',
        'distribution',
        'transport',
        'network']},
 {'o': 'Ağaç kök sistemleri',
  'n': 'Tree root systems',
  'm': 'Root growth and branching that respond to the distribution of water and nutrients',
  's': 'Adaptive resource allocation, strategic growth planning and opportunity-driven investment priorities',
  'e': 'Tree roots change their growth and branching in response to water and nutrients in the soil. This '
       'can inspire directing resources to changing opportunities, investment decisions and adaptive growth.',
  'k': ['resource', 'growth', 'adaptation', 'opportunity', 'strategy', 'investment', 'allocation']},
 {'o': 'Deniz hıyarının değişken sertlikteki dokusu',
  'n': 'Sea cucumber variable-stiffness tissue',
  'm': 'Connective tissue reversibly changes its mechanical stiffness.',
  's': 'A robot gripper that is soft while wrapping a part and stiffens during transport.',
  'p': 'Compare a fixed-stiffness gripper with a variable-stiffness prototype on the same part and transport '
       'speed. Measure crushing and drop rates.',
  'e': 'Sea cucumber connective tissue can change its mechanical properties under nervous control.',
  'k': ['gripper crushes',
        'crushing',
        'crushes',
        'fragile',
        'gripper',
        'robot arm',
        'breaks parts',
        'delicate']},
 {'o': 'Erodium tohumunun kendini toprağa yerleştirmesi',
  'n': 'Erodium self-burying seed',
  'm': 'A humidity-driven seed awn drives the seed into the soil.',
  's': 'A humidity-powered seed carrier that buries itself in the soil.',
  'p': 'Compare bare seeds with seeds in carriers under the same soil and humidity cycle. Measure burial '
       'rate and depth.',
  'e': 'A wooden carrier able to bury itself in soil was developed in a study inspired by the Erodium seed '
       'awn.',
  'k': ['seeds stay on the surface', 'seeds', 'seeding', 'sowing', 'aerial seeding', 'soil', 'blown away']},
 {'o': 'Hagfish’in suyla temas edince açılan lifleri',
  'n': 'Hagfish fibres that deploy in water',
  'm': 'Tightly coiled fibre skeins released into seawater unravel quickly and form a network with mucin.',
  's': 'A fibrous barrier prototype that deploys on contact with water to slow its flow.',
  'p': 'Test at bench scale with clean water. Measure deployment time and the volume of water passing the '
       'barrier in a fixed time.',
  'e': 'Fibre skeins and mucin in hagfish defensive slime unravel rapidly in seawater and form a fibrous '
       'structure.',
  'k': ['leak', 'leaking', 'spill', 'tank', 'drain', 'water escapes', 'containment']},
 {'o': 'Peygamberdevesi karidesinin darbe sopası',
  'n': 'Mantis shrimp dactyl club',
  'm': 'Helical fibre layers under the impact zone change the path of cracks.',
  's': 'A prototype of fibre layers stacked at different angles for worn impact tips.',
  'p': 'Apply repeated impacts to two samples of equal mass and count cycles to the first crack.',
  'k': ['impact', 'tip cracks', 'repeated impact', 'hammer', 'delamination', 'crack', 'chipping']},
 {'o': 'Derin deniz cam süngerinin çapraz kafesi',
  'n': 'Deep-sea glass sponge lattice',
  'm': 'The square skeletal cells of Euplectella are reinforced with double diagonal struts.',
  's': 'A lightweight load-bearing lattice with double diagonals using the same amount of material.',
  'p': 'Compress plain and double-diagonal lattices of equal mass and compare buckling loads.',
  'k': ['buckling',
        'buckles',
        'lattice',
        'frame',
        'truss',
        'lightweight structure',
        'bends sideways',
        'thin profiles']},
 {'o': 'Deniz tarağının kristal aynaları',
  'n': 'Scallop crystal mirrors',
  'm': 'A mirror of layered guanine crystals in the scallop eye reflects light onto the retina.',
  's': 'A multilayer reflective optical assembly for a shallow sensor housing.',
  'p': 'Measure image brightness and resolution across the field of view at the same housing depth.',
  'k': ['camera', 'dark', 'low light', 'miniature optics', 'mirror', 'lens', 'imaging']},
 {'o': 'Bombardıman böceğinin darbeli püskürtmesi',
  'n': 'Bombardier beetle pulsed spray',
  'm': 'Pressure changes in the reaction chamber close and open the inlet valve, producing a pulsed spray.',
  's': 'A valve that delivers intermittent doses through pressure feedback without chemical reactions.',
  'p': 'Test with water at constant pressure. Measure volume per dose and variation between cycles.',
  'k': ['nozzle', 'spray', 'dosing', 'dose', 'pulsed', 'intermittent', 'dispensing']},
 {'o': 'Su yüzeyi böceğinin bölünmüş gözleri',
  'n': 'Whirligig beetle divided eyes',
  'm': 'The divided eyes of Gyrinidae let them watch above and below the water surface at the same time.',
  's': 'A camera housing with separate optical windows watching both sides of a waterline.',
  'p': 'Compare the simultaneous field of view and number of readable targets on a wavy water surface.',
  'k': ['waterline', 'above and below water', 'underwater camera', 'water surface', 'split view']},
 {'o': 'Salvinia eğreltisinin hava tutan tüyleri',
  'n': 'Salvinia air-retaining hairs',
  'm': 'Hydrophilic tips on water-repellent hairs help pin the air–water interface.',
  's': 'A surface with tips of different wettability designed to hold an air film under water.',
  'p': 'Measure how long the air layer lasts in a transparent tank and how it responds to pressure changes.',
  'k': ['air layer', 'air film', 'underwater', 'drag', 'keep dry', 'plastron', 'bubbles']},
 {'o': 'Venüs sinekkapanının temas sayacı',
  'n': 'Venus flytrap touch counter',
  'm': 'The Dionaea trap responds differently depending on the number of electrical signals from its trigger '
       'hairs.',
  's': 'Sensor logic that filters one-off disturbances by waiting for several signals within a set interval.',
  'p': 'Using recorded sensor data, measure false alarm and missed event rates together.',
  'k': ['false alarm',
        'false alarms',
        'false trigger',
        'triggers too easily',
        'sensor',
        'noise filtering',
        'single touch']},
 {'o': 'Buz çiçeğinin suyla açılan kapsülü',
  'n': 'Ice plant hydro-actuated seed capsule',
  'm': 'Swelling tissue in the seed capsule opens the folded structure when wet.',
  's': 'A sample-collection lid that opens with water and needs no electricity.',
  'p': 'Measure opening angle and opening time over repeated wetting and drying cycles.',
  'k': ['opens when wet', 'rain', 'lid opens', 'water-activated', 'passive opening', 'flap']},
 {'o': 'Akçaağaç tohumunun dönerek inişi',
  'n': 'Maple seed autorotation',
  'm': 'A leading-edge vortex on the spinning winged seed contributes to lift.',
  's': 'A single-winged, passively spinning descent carrier for a light sensor package.',
  'p': 'Measure descent speed and horizontal drift of packages of equal mass in a closed setup.',
  'k': ['drop', 'airdrop', 'falls too fast', 'descent', 'parachute', 'release from air', 'slow fall']},
 {'o': 'Lif kabağının gözenekli iskeleti',
  'n': 'Loofah fibre network',
  'm': 'The three-dimensional fibre network of the loofah absorbs energy by deforming under pressure.',
  's': 'A packaging insert shaped as a porous fibre network compared with standard cushioning of equal mass.',
  'p': 'In a standard drop test, measure the peak acceleration on the product and permanent crushing of the '
       'cushioning.',
  'k': ['shipping damage',
        'packaging',
        'cushioning',
        'breaks in shipping',
        'impact',
        'drop',
        'padding',
        'protect products']},
 {'o': 'Aristolochia sarmaşığının kendini onaran gövdesi',
  'n': 'Aristolochia self-repairing stem',
  'm': 'Stem tissues show a staged repair response to lesions opened by growth stresses.',
  's': 'A coating with a sublayer designed to swell into scratches and fill them.',
  'p': 'Make scratches of equal width and measure closing time and change in permeability.',
  'k': ['coating cracks', 'micro cracks', 'scratch', 'self-healing', 'self-repair', 'surface crack']},
 {'o': 'Çöl yosununun su toplayan kıl uçları',
  'n': 'Desert moss water-collecting hair tips',
  'm': 'Grooves at several scales on the hair tips of Syntrichia caninervis help collect water.',
  's': 'A fog-collection mesh with multi-scale grooves instead of smooth fibres.',
  'p': 'Compare water collected per unit area and hour in the same fog flow.',
  'k': ['fog', 'collect water', 'water harvesting', 'mist', 'droplets', 'humid air']},
 {'o': 'Selaginella’nın kurudukça kıvrılan gövdesi',
  'n': 'Selaginella curling stems',
  'm': 'Selaginella lepidophylla curls its stems inward when drying; research studies its role in limiting '
       'light damage.',
  's': 'A hygromorphic cover that shades a sensitive surface while drying.',
  'p': 'Measure covered area and light reaching the protected surface over a humidity cycle.',
  'k': ['shade when dry', 'drought protection', 'passive cover', 'dries out', 'sun damage', 'humidity']},
 {'o': 'Mürekkep balığının değişken ışıkta kamuflajı',
  'n': 'Cuttlefish camouflage in changing light',
  'm': 'Cuttlefish can change body patterns under dynamic lighting to break up their visible outline.',
  's': 'A low-resolution surface panel that changes contrast patterns with background light.',
  'p': 'Measure how often object outlines are detected under different lighting conditions.',
  'k': ['camouflage', 'pattern', 'changing light', 'contrast', 'visibility', 'blend in']},
 {'o': 'Karahindibanın gözenekli paraşütü',
  'n': 'Dandelion porous parachute',
  'm': "A separated vortex ring forms above the dandelion's porous bristle ring and helps it stay aloft.",
  's': 'An open bristle-ring brake instead of a solid disc for a light marker.',
  'p': 'Compare fall speed and oscillation of porous and solid models of equal mass.',
  'k': ['parachute', 'stay in the air', 'slow descent', 'airborne sensor', 'drift', 'falls too fast']},
 {'o': 'Sahra gümüş karıncasının üçgen tüyleri',
  'n': 'Saharan silver ant triangular hairs',
  'm': 'Triangular hairs increase reflection of sunlight and mid-infrared thermal emission.',
  's': 'An enclosure surface aiming at high solar reflectance and thermal emission.',
  'p': 'Record internal temperature and cooling rate of identical boxes under the same sun.',
  'k': ['overheats', 'overheating', 'sun', 'passive cooling', 'enclosure', 'outdoor sensor', 'heat']},
 {'o': 'Nepenthes’in ıslandığında kayganlaşan kenarı',
  'n': 'Nepenthes slippery wet rim',
  'm': 'When wet, a thin water film on the pitcher rim of some Nepenthes species reduces insect grip.',
  's': 'A micro-grooved surface that carries droplets to a set outlet when wet.',
  'p': 'Measure droplet direction and residual liquid on grooved and flat surfaces.',
  'k': ['droplets', 'slippery', 'drainage', 'guide liquid', 'water direction', 'wet surface']},
 {'o': 'Yabani buğdayın nemle hareket eden kılçıkları',
  'n': 'Wild wheat awns moved by humidity',
  'm': 'Awns open and close with humidity cycles while directional barbs guide the movement of the seed '
       'unit.',
  's': 'A one-way small-part mover powered by humidity cycles.',
  'p': 'Measure movement per cycle and back-slip under a controlled humidity cycle.',
  'k': ['motorless', 'humidity powered', 'one-way movement', 'ratchet', 'small movement', 'no motor']},
 {'o': 'Orman kurbağasının donma sırasında glikoz kullanımı',
  'n': 'Wood frog glucose during freezing',
  'm': 'Glucose levels in Rana sylvatica tissues have been experimentally linked to freeze tolerance.',
  's': 'Monitoring osmotic stress and freeze damage together when selecting protective formulations at '
       'research scale.',
  'p': 'In an authorised laboratory, compare post-thaw viability with different formulations in a suitable '
       'model system.',
  'k': ['freezing', 'frozen cells', 'cell viability', 'thaw', 'cryopreservation', 'cold storage']},
 {'o': 'Halkalı örümcek ağının sesi algılaması',
  'n': 'Orb-weaver web hearing sound',
  'm': 'The orb web vibrates with airborne sound and produces a mechanical signal the spider can sense.',
  's': 'A fault-monitoring prototype linking a tensioned fibre surface to small vibration sensors.',
  'p': 'Measure the detection threshold with known fault sounds and background noise.',
  'k': ['machine fault',
        'fault sound',
        'unusual noise',
        'weak vibration',
        'detect',
        'monitoring',
        'listening']},
 {'o': 'Lithops’un saydam yaprak pencereleri',
  'n': 'Lithops transparent leaf windows',
  'm': 'Epidermal windows in Lithops leaves form optical zones through which light enters the leaf.',
  's': 'Transparent inlet surfaces that carry light into dark inner zones of dense growing racks.',
  'p': 'Compare light distribution at different depths under the same light source.',
  'k': ['light', 'daylight', 'dark', 'shading', 'growing rack', 'vertical farm', 'light distribution']},
 {'o': 'Tabanca karidesinin çöken kabarcığı',
  'n': 'Snapping shrimp collapsing bubble',
  'm': 'A fast claw closure creates a water jet; the cavitation bubble it forms releases a pressure pulse as '
       'it collapses.',
  's': 'A contactless surface-cleaning test using local water-jet pulses in a closed rig.',
  'p': 'Measure remaining deposit and surface damage together at different jet settings.',
  'k': ['contactless cleaning', 'cleaning', 'deposit', 'residue', 'cavitation', 'water jet', 'narrow gap']},
 {'o': 'Kıyı istiridyesi örtüsünün dalgaları sönümlemesi',
  'n': 'Oyster cover damping waves on the coast',
  'm': 'A laboratory study relates oyster cover density on artificial reef balls to wave attenuation.',
  's': 'A preliminary design comparing porous reef modules and surface cover ratios in a wave flume.',
  'p': 'Measure wave height behind the module and water transmission for the same incoming wave.',
  'k': ['waves', 'coastal erosion', 'erosion', 'shoreline', 'harbour', 'harbor', 'breakwater', 'reef']},
 {'o': 'Chiton’un manyetit içeren kazıyıcı dişleri',
  'n': 'Chiton magnetite-capped teeth',
  'm': 'Chiton radula teeth contain mineralised magnetite; mineral distribution and crystal properties have '
       'been studied.',
  's': 'A replaceable scraping tip reinforced with local hard particles.',
  'p': 'Measure mass loss and tip shape change over scraping cycles at the same load.',
  'k': ['wear', 'wears out', 'abrasion', 'scraper', 'scraping', 'tip wear', 'cutting edge']},
 {'o': 'Denizkestanesi dikeninin gözenekli iskeleti',
  'n': 'Sea urchin spine porous skeleton',
  'm': 'The mineral skeleton of the spine forms a three-dimensional porous network.',
  's': 'A lightweight cylindrical support with locally varying porosity.',
  'p': 'Measure compressive load and failure mode at equal mass.',
  'k': ['porous', 'lightweight column', 'support collapses', 'rod', 'strut', 'lattice']},
 {'o': 'Pomelo kabuğunun katmanlı köpüğü',
  'n': 'Pomelo peel layered foam',
  'm': 'The thick peel spreads impact energy through layers of different structure.',
  's': 'Packaging with a hard outer skin and graded porous inner filling.',
  'p': 'Compare peak acceleration and permanent deformation in a drop test.',
  'k': ['packaging', 'drop', 'impact', 'shipping damage', 'fruit damage', 'cushioning', 'foam']},
 {'o': 'Macadamia kabuğunun çatlak yönlendirmesi',
  'n': 'Macadamia shell crack steering',
  'm': 'Differently oriented cells in the shell influence the path of a crack.',
  's': 'A protective fibre shell with varying orientation.',
  'p': 'Measure crack growth energy in a notched sample.',
  'k': ['crack', 'cracks', 'shell', 'housing cracks', 'fracture', 'toughness']},
 {'o': 'Hindistan cevizi lifli kabuğunun çekme ağı',
  'n': 'Coconut husk fibre network',
  'm': 'Fibres in the outer husk carry load and deform under impact.',
  's': 'A fibrous outer wrap that holds pieces together during impact.',
  'p': 'Count fragments and measure peak acceleration after a drop.',
  'k': ['shatters', 'breaks apart', 'drop', 'packaging', 'fragments', 'impact']},
 {'o': 'Deniz salyangozu Strombus kabuğunun çapraz lamelleri',
  'n': 'Conch shell crossed lamellae',
  'm': 'Crossed lamellae form a multilevel arrangement that deflects cracks.',
  's': 'A ceramic-like layered structure with alternating orientations.',
  'p': 'Compare work of fracture and crack path at equal thickness.',
  'k': ['brittle', 'ceramic', 'crack', 'fracture', 'shatters', 'layered']},
 {'o': 'Pangolinin üst üste binen pulları',
  'n': 'Pangolin overlapping scales',
  'm': 'Overlapping keratin scales cover a flexible body.',
  's': 'An articulated sleeve of small overlapping protective plates.',
  'p': 'Measure bending clearance and puncture resistance together.',
  'k': ['armour', 'armor', 'cut resistant', 'flexible protection', 'puncture', 'protective sleeve']},
 {'o': 'Armadillonun hareketli zırh bantları',
  'n': 'Armadillo movable armour bands',
  'm': 'Hard bony plates join through flexible links in the movable bands of the shell.',
  's': 'A movable protective band made of linked rigid modules.',
  'p': 'Measure open gaps and contact load at a set bending angle.',
  'k': ['armour', 'armor', 'flexible guard', 'joint protection', 'gaps when bending', 'rigid']},
 {'o': 'Timsah derisinin kemiksi plakaları',
  'n': 'Alligator osteoderms',
  'm': 'Bony plates in the skin join soft tissue to give local protection.',
  's': 'Hard protective islands embedded in a flexible carrier.',
  'p': 'Measure indentation depth after a point impact at equal mass.',
  'k': ['point impact', 'dent', 'protective panel', 'flexible armour', 'impact']},
 {'o': 'Kirpinin içi boş dikenleri',
  'n': 'Hedgehog hollow spines',
  'm': 'The shell and internal septa of the spines shape their bending behaviour.',
  's': 'A bumper of thin tubes with internal septa that crushes in a controlled way.',
  'p': 'Calculate absorbed energy and peak force from the compression curve.',
  'k': ['bumper', 'crash', 'energy absorption', 'shock absorber', 'collapse', 'impact']},
 {'o': 'Afrika oklu kirpisinin diken iç yapısı',
  'n': 'African porcupine quill core',
  'm': 'A light inner core supports the outer wall of the quill as a composite.',
  's': 'A thin-walled tube with a low-density core.',
  'p': 'Compare strength per mass in three-point bending.',
  'k': ['tube buckles', 'thin tube', 'hollow tube', 'bending', 'lightweight tube', 'ovalises']},
 {'o': 'Bal peteğinin altıgen hücreleri',
  'n': 'Honeycomb hexagonal cells',
  'm': 'A honeycomb consists of cells with shared walls.',
  's': 'Sandwich panel cores with different cell sizes at equal mass.',
  'p': 'Measure stiffness per mass in compression and bending tests.',
  'k': ['panel', 'sandwich', 'lightweight panel', 'too heavy', 'core', 'stiffness']},
 {'o': 'Yusufçuk kanadının oluklu kesiti',
  'n': 'Dragonfly wing corrugation',
  'm': 'Veins and a corrugated cross-section determine how the thin wing bends.',
  's': 'A comparison of corrugated and flat thin sheets of equal mass.',
  'p': 'Record load and deflection curves in three-point bending.',
  'k': ['thin sheet', 'sagging', 'sags', 'stiffness', 'corrugated', 'film']},
 {'o': 'Victoria nilüferinin damarlı yaprağı',
  'n': 'Victoria water lily ribbed leaf',
  'm': 'Thick radial veins under the leaf form a network with thinner links.',
  's': 'A wide platform reinforced with radial and ring ribs.',
  'p': 'Measure deflection at different load points at equal mass.',
  'k': ['platform sags', 'large plate', 'floating platform', 'ribs', 'load distribution', 'deflection']},
 {'o': 'Atkuyruğu gövdesinin silisli yüzeyi',
  'n': 'Horsetail siliceous surface',
  'm': 'Silica accumulates in particular surface and cell regions of horsetail tissues.',
  's': 'A thin shell with local mineral deposits for high surface hardness.',
  'p': 'Measure surface hardness in samples with and without mineral filler.',
  'k': ['surface hardness', 'hardness', 'scratch resistance', 'mineral', 'reinforce surface']},
 {'o': 'Bambu boğumunun iç diyaframı',
  'n': 'Bamboo node diaphragm',
  'm': 'Bamboo nodes contain an internal diaphragm and changing fibre structure.',
  's': 'A tube prototype with internal diaphragms at intervals.',
  'p': 'Compare local crushing load and damage location at equal mass.',
  'k': ['hollow profile', 'tube crushes', 'local buckling', 'pipe', 'tube', 'reinforcement']},
 {'o': 'Ağaçkakan dilinin uzun hiyoid desteği',
  'n': 'Woodpecker tongue hyoid',
  'm': 'A long hyoid apparatus wraps around the skull and helps extend the tongue.',
  's': 'A mechanism routing a flexible transmission strip around the housing.',
  'p': 'Measure reach and friction in the same housing volume.',
  'k': ['long extension', 'small housing', 'retractable', 'reach', 'compact mechanism', 'flexible strip']},
 {'o': 'Tukan gagasının hafif sandviç yapısı',
  'n': 'Toucan beak sandwich structure',
  'm': 'A keratin shell surrounds a light cellular core in the beak.',
  's': 'A long housing with a thin shell and low-density core.',
  'p': 'Measure bending stiffness and damage onset at equal mass.',
  'k': ['lightweight', 'too heavy', 'sandwich', 'shell and core', 'foam core', 'long arm']},
 {'o': 'Boynuzgaga gagasının lifli kompoziti',
  'n': 'Hornbill beak fibrous composite',
  'm': 'A keratin shell and light inner structure work together in the hornbill beak.',
  's': 'A housing with gradually curved inner geometry.',
  'p': 'Compare peak load and mass in compression and bending tests.',
  'k': ['curved panel', 'curved shell', 'lightweight cover', 'cracks', 'housing']},
 {'o': 'Gergedan böceğinin kavisli boynuzu',
  'n': 'Rhinoceros beetle curved horn',
  'm': 'Horn shape and cross-section relate to the type of load the species applies in fights.',
  's': 'A curved holding arm with cross-section matched to load direction.',
  'p': 'Measure bending and torsional stiffness at equal mass.',
  'k': ['arm twists', 'torsion', 'bending', 'hook', 'holder', 'lever']},
 {'o': 'Bighorn koyununun katmanlı boynuzu',
  'n': 'Bighorn sheep layered horn',
  'm': "Oriented keratin layers and tubules shape the horn's energy absorption.",
  's': 'A curved energy-absorbing panel made of oriented layers.',
  'p': 'Measure absorbed energy and permanent deformation after repeated impact.',
  'k': ['repeated impact', 'energy absorption', 'helmet', 'bumper', 'impact plate', 'layers separate']},
 {'o': 'Narval dişinin dışa açık tübülleri',
  'n': 'Narwhal tusk open tubules',
  'm': 'Open canals in the tusk allow contact with the surrounding fluid.',
  's': 'A tip sensor working with fluid that passes through a porous protective layer.',
  'p': 'Determine response time and measurement drift in a controlled solution.',
  'k': ['salinity', 'liquid sensing', 'fluid sensor', 'porous sensor', 'water quality']},
 {'o': 'Denizanasının şeffaf mezogleası',
  'n': 'Jellyfish transparent mesoglea',
  'm': 'Mesoglea is a water-rich, transparent tissue that also gives mechanical support.',
  's': 'A fibre-reinforced transparent hydrogel sample for an optical window.',
  'p': 'Measure light transmission and cyclic compression behaviour.',
  'k': ['transparent', 'hydrogel', 'soft window', 'clear gel', 'cloudy']},
 {'o': 'Çekirge kanadı damarlarının çatlak durdurması',
  'n': 'Locust wing veins stopping cracks',
  'm': 'Veins in the locust hindwing can block cracks running through the thin membrane.',
  's': 'Thin reinforcement lines that cut the crack path in a membrane.',
  'p': 'Measure tear length and fracture energy with a standard notch.',
  'k': ['tear', 'tears', 'membrane', 'film rips', 'rip', 'fabric tear']},
 {'o': 'Yengeç kıskaç kabuğunun dereceli sertliği',
  'n': 'Crab claw graded hardness',
  'm': 'Mineral and structural distribution in the claw cuticle makes hardness vary with position.',
  's': 'A graded transition from a hard contact surface to a tougher body.',
  'p': 'Measure the hardness profile and cracks around the joint.',
  'k': ['hard tip breaks off', 'graded', 'gripper surface wears', 'joint cracks', 'hardness']},
 {'o': 'Istakoz kabuğunun helisel lifleri',
  'n': 'Lobster shell helical fibres',
  'm': 'The cuticle contains fibre layers whose angle rotates from layer to layer.',
  's': 'Gradually rotated layers for an impact plate.',
  'p': 'Measure delamination area after impact.',
  'k': ['delamination', 'layers separate', 'composite', 'impact', 'laminate']},
 {'o': 'Kuş yumurtası kabuğunun eğriliği',
  'n': 'Bird eggshell curvature',
  'm': 'How the curved mineral shell carries load depends on its geometry and load direction.',
  's': 'A thin protective shell with different curvatures.',
  'p': 'Compare compressive load from different directions at equal mass.',
  'k': ['dome', 'thin shell', 'pressure', 'curved housing', 'breaks under load']},
 {'o': 'Mürekkep balığı kemiğinin odacıkları',
  'n': 'Cuttlebone chambers',
  'm': 'Chambers and walls in the cuttlefish internal shell carry load at low density.',
  's': 'A chambered panel core that collapses progressively.',
  'p': 'Measure the collapse sequence and absorbed energy in compression.',
  'k': ['lightweight core', 'progressive collapse', 'core breaks', 'crush', 'energy absorption']},
 {'o': 'Nautilus kabuğunun bölmeli spiral yapısı',
  'n': 'Nautilus chambered shell',
  'm': 'The chambered shell and siphuncle regulate fluid in the chambers and contribute to buoyancy.',
  's': 'A buoyancy prototype with independent chambers.',
  'p': 'Measure remaining buoyancy when one chamber floods.',
  'k': ['buoyancy', 'floating', 'sinks', 'flooding', 'float', 'compartments']},
 {'o': 'Gümüş kanatlı Argyrophorus kelebeğinin optik pulları',
  'n': 'Argyrophorus silver butterfly scales',
  'm': 'The optical structure of Argyrophorus argenteus scales gives silvery broadband reflection.',
  's': 'A thin-layer reflective marker made without metallic pigment.',
  'p': 'Measure reflection by wavelength and angle.',
  'k': ['metallic look', 'shiny', 'reflective', 'silver', 'without pigment', 'glossy']},
 {'o': 'Güve gözünün yansıma azaltan çıkıntıları',
  'n': 'Moth-eye antireflective bumps',
  'm': 'Regular bumps smaller than the wavelength grade the change in refractive index.',
  's': 'An antireflective texture of small bumps on an optical cover.',
  'p': 'Compare angle-dependent reflection across the visible range.',
  'k': ['glare', 'reflection', 'reflects', 'screen', 'antireflective', 'optical window']},
 {'o': 'Cicada kanadının nanodokusu',
  'n': 'Cicada wing nanotexture',
  'm': 'Nanopillars on some cicada wings affect the cell envelope of certain bacteria.',
  's': 'A nanotextured sample for laboratory evaluation.',
  'p': 'In an authorised laboratory, measure the viable surface load for the same bacterial species.',
  'k': ['bacteria', 'hygiene', 'antibacterial', 'germs', 'contamination', 'chemical-free']},
 {'o': 'Zıplayan örümcek pullarının gökkuşağı deseni',
  'n': 'Peacock spider rainbow scales',
  'm': 'Some scales of Maratus spiders have nanogeometry that produces diffraction.',
  's': 'An optical label showing distinct patterns from different viewing angles.',
  'p': 'Measure angle-dependent colour separation and reading error rate.',
  'k': ['security label', 'anti-counterfeit', 'hologram', 'iridescent', 'label', 'colour code']},
 {'o': 'Bukalemunun ayarlanabilir kristal aralığı',
  'n': 'Chameleon tunable crystal spacing',
  'm': 'Changes in the spacing of guanine crystals in iridophores shift reflected colour.',
  's': 'A structurally coloured status indicator that responds to deformation.',
  'p': 'Measure colour shift and hysteresis at known strains.',
  'k': ['colour change', 'color change', 'strain indicator', 'stretch', 'visual indicator']},
 {'o': 'Altın kaplumbağa böceğinin nem kontrollü rengi',
  'n': 'Golden tortoise beetle humidity colour',
  'm': "The liquid state in the beetle's layered optical structure changes its reflection.",
  's': 'A passive coloured indicator layer that changes with humidity.',
  'p': 'Measure colour difference and recovery time over a humidity cycle.',
  'k': ['humidity indicator', 'moisture indicator', 'colour change', 'packaging moisture', 'wet']},
 {'o': 'Pollia meyvesinin selüloz kaynaklı rengi',
  'n': 'Pollia fruit cellulose colour',
  'm': 'A helical arrangement of cellulose fibres reflects selected wavelengths.',
  's': 'A cellulose-based structurally coloured mark or coating.',
  'p': 'Measure angle-dependent spectrum and colour change after ageing.',
  'k': ['blue', 'pigment-free', 'natural colour', 'cellulose', 'sustainable colour', 'dye']},
 {'o': 'Begonya yaprağının fotonik kloroplastları',
  'n': 'Begonia photonic chloroplasts',
  'm': 'Regular internal membrane layers in some Begonia species contribute to optical properties.',
  's': 'A layer prototype that manages specific wavelengths in low light.',
  'p': 'Measure spectral transmission in layered and control samples.',
  'k': ['low light', 'dim light', 'wavelength', 'optical layer', 'light capture']},
 {'o': 'Diatom kabuğunun gözenekli silika düzeni',
  'n': 'Diatom porous silica shell',
  'm': 'Diatom silica shells have regular pores.',
  's': 'A light-transmitting microporous separator sample.',
  'p': 'Measure the transmission spectrum and passage of particles of different sizes.',
  'k': ['filter', 'membrane', 'pores', 'separation', 'particles', 'microporous']},
 {'o': 'Ağaç kurbağasının kanallı ayak pedleri',
  'n': 'Tree frog channelled toe pads',
  'm': 'Microchannels in the pad help regulate liquid and contact area.',
  's': 'A soft gripper pad with microchannels.',
  'p': 'Measure the force at which slipping starts on wet glass.',
  'k': ['slips', 'wet glass', 'wet grip', 'slippery', 'gripper', 'suction']},
 {'o': 'Vatozun dalgalanan göğüs yüzgeci',
  'n': 'Ray undulating pectoral fin',
  'm': 'Waves travelling along the pectoral fin of some rays produce thrust.',
  's': 'An undulating fin mechanism with a flexible edge.',
  'p': 'Measure thrust and turning radius at equal input power.',
  'k': ['underwater robot', 'propeller-free', 'quiet propulsion', 'manoeuvre', 'fin', 'swim']},
 {'o': 'Remora balığının tutunma diski',
  'n': 'Remora suction disc',
  'm': 'Movable lamellae on the disc contribute to attachment by pressure and friction.',
  's': 'A lamellar, detachable connection for wet surfaces.',
  'p': 'Measure sliding and detachment loads on different roughness.',
  'k': ['suction cup',
        'attach underwater',
        'temporary attachment',
        'wet surface',
        'hitchhike',
        'rough surface']},
 {'o': 'Deniz yıldızının tüp ayak yapışkanı',
  'n': 'Starfish tube-foot adhesive',
  'm': 'Tube feet manage temporary attachment and release with secretions.',
  's': 'A wet gripper with separate attach and release stages.',
  'p': 'Measure adhesion force and residue over repeated cycles.',
  'k': ['temporary adhesion', 'release', 'underwater', 'reversible', 'residue', 'wet attachment']},
 {'o': 'Deniz atının kare kesitli kuyruğu',
  'n': 'Seahorse square tail',
  'm': 'Square bony plates in the tail can move during grasping and compression.',
  's': 'A flexible gripper of square articulated rings.',
  'p': 'Measure grasping torque and recovery after compression.',
  'k': ['robot tail', 'gripper', 'crushed', 'flexible arm', 'grasp', 'compression']},
 {'o': 'Yılan pullarının yönlü sürtünmesi',
  'n': 'Snake scale directional friction',
  'm': 'Belly scales can create different friction depending on direction.',
  's': 'A sole texture that slides forward and holds backward.',
  'p': 'Measure friction in both directions and travel efficiency.',
  'k': ['slides back', 'crawling robot', 'directional friction', 'one-way grip', 'slip']},
 {'o': 'Ağaçta yaşayan yılanların kavrayan gövdesi',
  'n': 'Arboreal snake gripping body',
  'm': 'A snake wrapped around a branch applies circumferential squeezing along its body.',
  's': 'A wrapping vertical gripper with several segments.',
  'p': 'Measure slip threshold and energy use on different diameters.',
  'k': ['pole climbing', 'slides down', 'wrap around', 'pipe climbing', 'grip pole', 'cylinder']},
 {'o': 'Dağ keçisinin iki parçalı toynağı',
  'n': 'Mountain goat split hoof',
  'm': 'Two toes and contact pads help the foot adapt to different surfaces.',
  's': 'A two-part robot foot whose halves flex independently.',
  'p': 'Measure slip angle and contact area on controlled slopes.',
  'k': ['robot foot', 'slips on rock', 'rough terrain', 'climbing', 'uneven ground']},
 {'o': 'Deve ayağının yükü yayan pedi',
  'n': 'Camel foot load-spreading pad',
  'm': 'A wide cushioned foot spreads load over a larger contact area.',
  's': 'A soft sole that widens under load.',
  'p': 'Measure sinkage and ground pressure in a sand bed.',
  'k': ['sinks in sand', 'sand', 'soft ground', 'wheel sinks', 'ground pressure', 'mud']},
 {'o': 'Fil hortumunun kas hidrostatı',
  'n': 'Elephant trunk muscular hydrostat',
  'm': 'Antagonistic muscles allow elongation and bending in nearly constant-volume tissue.',
  's': 'An actuator prototype that elongates and wraps around objects.',
  'p': 'Compare grip force with reach.',
  'k': ['soft robot arm', 'jointless', 'wrap around', 'fragile objects', 'reach', 'flexible arm']},
 {'o': 'Koalanın karşılıklı tutuşlu pençesi',
  'n': 'Koala opposable grip',
  'm': 'Opposing finger groups on the forepaw encircle a branch from two sides.',
  's': 'Two finger groups that close at different angles.',
  'p': 'Measure slip during carrying for three cylinder diameters.',
  'k': ['grasp branch', 'irregular cylinder', 'opposed fingers', 'gripper', 'grip']},
 {'o': 'Ağaçkakanın kavrayan çift yönlü parmakları',
  'n': 'Woodpecker zygodactyl toes',
  'm': 'The opposed arrangement of toes helps cling to a vertical trunk.',
  's': 'A vertical-surface holder with opposed hooks.',
  'p': 'Measure maximum slip load on different pole diameters.',
  'k': ['vertical surface', 'cling', 'climb', 'pole', 'hooks', 'wall']},
 {'o': 'Yalıçapkınının sivrilen gagası',
  'n': 'Kingfisher tapered beak',
  'm': 'The narrow tapering beak sets the water-entry geometry during a dive.',
  's': 'Vehicle noses of different taper to reduce tunnel-entry pressure.',
  'p': 'Compare pressure gradients at the same speed and cross-section.',
  'k': ['tunnel', 'train', 'pressure wave', 'sonic boom', 'nose shape', 'entry noise']},
 {'o': 'Yelkenbalığının açılır sırt yüzgeci',
  'n': 'Sailfish retractable dorsal fin',
  'm': 'The large dorsal fin can be raised and folded.',
  's': 'A deployable auxiliary fin for cruising and manoeuvring.',
  'p': 'Measure turning radius and drag with the fin open and closed.',
  'k': ['deployable fin', 'rudder', 'manoeuvre', 'underwater vehicle', 'retractable']},
 {'o': 'Orkinosun ince kuyruk sapı ve orak yüzgeci',
  'n': 'Tuna narrow tail and lunate fin',
  'm': 'A narrow caudal peduncle connects to an oscillating crescent fin.',
  's': 'An oscillating crescent-tail prototype for long-endurance cruising.',
  'p': 'Measure energy per unit distance at a set speed.',
  'k': ['energy consumption', 'endurance', 'underwater robot', 'efficient swimming', 'propulsion']},
 {'o': 'Mavi yüzgeçli orkinosun hidrolik yüzgeç kontrolü',
  'n': 'Bluefin tuna hydraulic fin control',
  'm': 'Fluid pressure around the fin can change its shape and position.',
  's': 'A variable fin with soft hydraulic chambers.',
  'p': 'Measure fin angle and manoeuvre time by pressure.',
  'k': ['hydraulic fin', 'adjust fin', 'underwater vehicle', 'control surface', 'soft actuator']},
 {'o': 'Uçan balığın geniş göğüs yüzgeçleri',
  'n': 'Flying fish pectoral fins',
  'm': 'Large pectoral fins allow gliding in air.',
  's': 'A light wing that deploys after leaving the water.',
  'p': 'Measure glide distance and landing deviation in a closed test.',
  'k': ['glide', 'leave water', 'sensor glide', 'wing deploys', 'skim']},
 {'o': 'Bayağı mürekkep balığının yan yüzgeç dalgası',
  'n': 'Common cuttlefish fin undulation',
  'm': 'Undulating fins along the body edge can help hold posture during slow swimming.',
  's': 'Position correction with opposed undulating side fins.',
  'p': 'Measure position error and power use in a steady current.',
  'k': ['hold position', 'station keeping', 'underwater camera', 'drifts', 'hover']},
 {'o': 'İğne balığının yüzeyde sıçraması',
  'n': 'Needlefish leaping at the surface',
  'm': 'Needlefish can exit the surface and leap into the air.',
  's': 'A slender, light body prototype for brief surface transitions.',
  'p': 'Measure exit angle and leap distance from the surface.',
  'k': ['water exit', 'leap', 'water-air transition', 'jump', 'surface crossing']},
 {'o': 'Su yürüyen böceğin hidrofobik ayakları',
  'n': 'Water strider hydrophobic legs',
  'm': 'Water-repellent microhairs let the legs transmit force without breaking the water surface.',
  's': 'Thin hydrophobic legs for a light device.',
  'p': 'Measure maximum supported load and the force at which the surface breaks.',
  'k': ['sinks', 'float on water', 'water surface', 'walk on water', 'small sensor']},
 {'o': 'Basilisk kertenkelesinin suya vuran ayakları',
  'n': 'Basilisk lizard slapping feet',
  'm': 'Rapid foot strikes transfer momentum to the water and give brief support.',
  's': 'A pulsed foot mechanism in a light test rig.',
  'p': 'Measure supported load and sinking by stride frequency.',
  'k': ['run on water', 'water surface', 'sinks', 'legged robot', 'splash']},
 {'o': 'Su dalgıcı örümceğin hava çanı',
  'n': 'Diving bell spider air bell',
  'm': 'The spider holds air in a silk structure and uses gas exchange across the bell.',
  's': 'A test rig with a stable air pocket in a porous cage.',
  'p': 'Measure air volume and gas exchange rate by depth.',
  'k': ['air pocket', 'underwater air', 'bubble', 'oxygen', 'gas exchange']},
 {'o': 'Yunusun akışla etkileşen uzun gövdesi',
  'n': 'Dolphin streamlined body',
  'm': "Pressure distribution and flow conditions change along the dolphin's body during motion.",
  's': 'Nose shapes of different taper for a water sensor.',
  'p': 'Measure drag and vibration at the same flow speed.',
  'k': ['sensor vibrates in flow',
        'streamlined',
        'drag',
        'underwater body',
        'flow separation',
        'nose shape']},
 {'o': 'Penguen yüzgecinin bükülen kanat profili',
  'n': 'Penguin flexible flipper',
  'm': "The penguin's flipper can bend while flapping under water, which affects thrust.",
  's': 'An underwater wing with adjustable angle and flexibility.',
  'p': 'Measure thrust and energy use by flapping frequency.',
  'k': ['flapping', 'underwater wing', 'thrust', 'fin', 'swimming robot']},
 {'o': 'Albatrosun dinamik süzülüşü',
  'n': 'Albatross dynamic soaring',
  'm': 'The albatross gains energy by manoeuvring between air layers moving at different speeds.',
  's': 'A glider route simulation using the wind gradient.',
  'p': 'Compare altitude and energy change under the same meteorological profile.',
  'k': ['glider', 'wind energy', 'drone endurance', 'soaring', 'flight time', 'wind gradient']},
 {'o': 'Harris şahinindeki ayrık kanat uçları',
  'n': "Harris's hawk slotted wingtips",
  'm': 'Fanned tip feathers form several separate tips.',
  's': 'A low-speed model wing with a multi-part tip.',
  'p': 'Measure drag and tip flow at equal lift.',
  'k': ['wingtip vortex', 'wingtip', 'drag', 'low speed', 'slotted wing']},
 {'o': 'Sineğin denge organları',
  'n': 'Fly halteres',
  'm': 'Halteres sense Coriolis forces from rotation while oscillating.',
  's': 'A rotation sensor using a small oscillating mass.',
  'p': 'Measure latency and error at known angular rates.',
  'k': ['gyroscope', 'rotation sensing', 'drone', 'angular rate', 'stability', 'orientation']},
 {'o': 'Bal arısının optik akışla inişi',
  'n': 'Honeybee optic-flow landing',
  'm': 'Bees use the motion of the visual scene during landing.',
  's': 'A landing controller based on camera optic flow.',
  'p': 'Measure landing speed and touchdown severity on different textures.',
  'k': ['hard landing', 'drone landing', 'landing', 'optic flow', 'no distance sensor', 'camera']},
 {'o': 'Yarasanın yankıyla yön bulması',
  'n': 'Bat echolocation',
  'm': 'Bats sense their surroundings from the delay and features of their echoes.',
  's': 'An obstacle-detection prototype with a multi-frequency echo sensor.',
  'p': 'Measure distance error and number of distinguished targets in a controlled space.',
  'k': ['obstacle detection', 'dark', 'smoke', 'ultrasound', 'sonar', 'distance', 'mapping']},
 {'o': 'Fok bıyığının iz algılaması',
  'n': 'Harbour seal whisker wake sensing',
  'm': 'A wavy whisker helps detect flow wakes and limits its own vibration.',
  's': 'A flexible underwater flow sensor with a wavy cross-section.',
  'p': 'Measure how well the wake signal separates from background vibration in the same current.',
  'k': ['flow sensor', 'wake', 'underwater sensing', 'turbulence', 'vibration noise', 'current']},
 {'o': 'Kedi bıyığının temasla mesafe algısı',
  'n': 'Cat whisker touch sensing',
  'm': 'Mechanoreceptors at the base are triggered when the whisker bends.',
  's': 'A contact and gap sensor with an array of flexible whiskers.',
  'p': 'Measure contact position error at different approach angles.',
  'k': ['robot bumps', 'collision', 'narrow gap', 'touch sensor', 'proximity', 'dark']},
 {'o': 'Pit engereğinin kızılötesi çukuru',
  'n': 'Pit viper infrared pit',
  'm': 'The pit membrane is connected to nerve endings that detect thermal radiation.',
  's': 'A thermal sensing prototype with a direction-selective aperture.',
  'p': 'Measure detection angle and threshold with targets of known temperature.',
  'k': ['infrared', 'thermal', 'heat detection', 'warm object', 'temperature difference']},
 {'o': 'Elektrikli balığın aktif elektriksel algısı',
  'n': 'Weakly electric fish active sensing',
  'm': 'Weakly electric fish sense distortions of their own electric field by objects.',
  's': 'A low-voltage underwater object detection rig.',
  'p': 'Measure detection error by object distance and conductivity.',
  'k': ['murky water', 'turbid', 'underwater detection', 'electric field', 'no visibility']},
 {'o': 'Çekiçbaş köpekbalığının geniş duyu yüzeyi',
  'n': 'Hammerhead shark wide sensory head',
  'm': 'The wide head spreads electroreceptors over a broad area.',
  's': 'A wide-aperture electrode array.',
  'p': 'Measure scan area and position error with the same number of sensors.',
  'k': ['wide area', 'sensor array', 'scanning', 'electric signal', 'seabed']},
 {'o': 'Köstebeğin yıldız biçimli dokunma organı',
  'n': 'Star-nosed mole touch organ',
  'm': 'Radial appendages on the nose carry many mechanoreceptors.',
  's': 'A star-shaped soft touch sensor.',
  'p': 'Measure recognition time and error rate for mixed small parts.',
  'k': ['touch', 'tactile', 'recognise parts', 'sorting', 'small parts']},
 {'o': 'Kum akrebinin titreşimle yön bulması',
  'n': 'Sand scorpion vibration localisation',
  'm': 'Sensors in the legs respond to arrival-time differences of ground vibrations.',
  's': 'Estimating source direction with distributed vibration sensors.',
  'p': 'Measure position and direction error at known source angles.',
  'k': ['vibration source', 'locate', 'ground vibration', 'fault location', 'direction']},
 {'o': 'Örümceğin yarık biçimli gerinim organı',
  'n': 'Spider slit sensilla',
  'm': 'Narrow slits in the cuticle turn mechanical deformation into sensory signals.',
  's': 'A thin strain sensor with slit arrays.',
  'p': 'Measure the smallest detectable strain and repeatability under increasing load.',
  'k': ['strain', 'crack detection', 'early warning', 'structural monitoring', 'deformation']},
 {'o': 'Çöl kınkanatlısının yansıtıcı beyaz pulları',
  'n': 'Cyphochilus beetle white scales',
  'm': 'A disordered thin chitin network in the scales scatters light strongly.',
  's': 'A low-mass porous white optical layer.',
  'p': 'Measure diffuse reflectance and opacity at equal mass.',
  'k': ['white', 'opaque', 'titanium dioxide', 'pigment', 'whiteness', 'thin coating']},
 {'o': 'Cam kanatlı kelebeğin düzensiz nano çıkıntıları',
  'n': 'Glasswing butterfly random nanopillars',
  'm': 'Irregular nanopillars on transparent wing areas reduce reflection over a wide angle range.',
  's': 'A transparent film reducing reflection at wide angles.',
  'p': 'Measure reflection and haze at different angles.',
  'k': ['glare', 'transparent', 'reflection', 'screen', 'cover glass', 'wide angle']},
 {'o': 'Mavi ışık yansıtan Selaginella yaprağı',
  'n': 'Blue-reflecting Selaginella leaf',
  'm': 'A multilayer cuticle in parts of Selaginella willdenowii leaves produces coloured reflection.',
  's': 'A thin, selectively reflective surface layer.',
  'p': 'Determine peak reflection wavelength with a spectrometer.',
  'k': ['blue', 'thin film', 'selective reflection', 'iridescent', 'coating']},
 {'o': 'Sivrisinek gözünün buğuya dirençli mikro yapısı',
  'n': 'Mosquito eye anti-fog structure',
  'm': 'The compound eye combines micro-scale facets with smaller surface features.',
  's': 'A hierarchical surface texture on a microlens array.',
  'p': 'Track image contrast and optical reflection over a humidity cycle.',
  'k': ['fog', 'fogging', 'foggy', 'condensation', 'anti-fog', 'lens', 'glasses', 'humid']},
 {'o': 'Dulavratotu meyvesinin mikro kancaları',
  'n': 'Burdock burr micro-hooks',
  'm': 'Hooked projections catch mechanically on fibres.',
  's': 'A packaging closure that hooks onto a replaceable fibre strip.',
  'p': 'Measure opening force and grip after one hundred cycles.',
  'k': ['reusable closure', 'fastener', 'tape', 'packaging', 'velcro', 'hook']},
 {'o': 'Güneşgülü bitkisinin yapışkan damlaları',
  'n': 'Sundew sticky droplets',
  'm': 'Viscoelastic secretion at Drosera hair tips forms small sticky droplets that can stretch.',
  's': 'A micro-surface with separate droplets to capture fine dry particles.',
  'p': 'Measure captured particle mass and droplet stretch at break for the same contact time.',
  'k': ['dust', 'particles', 'capture', 'sticky', 'trap']},
 {'o': 'Fil derisinin su tutan çatlakları',
  'n': 'Elephant skin water-holding cracks',
  'm': 'Fine cracks in elephant skin help retain water on the surface.',
  's': 'A microchannel surface for an evaporative cooling panel.',
  'p': 'Measure surface temperature and drying time with equal water.',
  'k': ['evaporative cooling', 'dries quickly', 'water film', 'cooling surface', 'retain water']},
 {'o': 'Dikenli şeytan kertenkelesinin kılcal kanalları',
  'n': 'Thorny devil capillary channels',
  'm': 'Channels between skin scales move water by capillary action.',
  's': 'A surface whose capillary network carries liquid to a collection point.',
  'p': 'Measure transport speed and distance for the same water volume.',
  'k': ['capillary', 'pumpless', 'move water', 'collect water', 'wicking']},
 {'o': 'Phrynosoma kertenkelesinin yönlü su kanalları',
  'n': 'Horned lizard directional channels',
  'm': 'Channel geometry in some horned lizards supports directional spreading of liquid.',
  's': 'A passive directional liquid line with asymmetric channels.',
  'p': 'Measure distance covered forwards and backwards in the same time.',
  'k': ['one direction', 'liquid diode', 'directional flow', 'backflow', 'pumpless']},
 {'o': 'Çöl otunun oluklu sis toplama yaprağı',
  'n': 'Desert grass grooved fog leaf',
  'm': 'Leaf surface and grooves help collect fog droplets and let them run off.',
  's': 'A thin fog-collection strip with longitudinal grooves.',
  'p': 'Measure water per unit area for different groove profiles.',
  'k': ['fog', 'fog net', 'water harvesting', 'grooves', 'droplets']},
 {'o': 'Tropik yaprakların damlama ucu',
  'n': 'Tropical leaf drip tip',
  'm': 'A pointed leaf tip forms a narrow point where liquid leaves the surface.',
  's': 'A passive drainage edge with a replaceable thin tip.',
  'p': 'Measure droplet release volume and time at different slopes.',
  'k': ['drip', 'drainage', 'water hangs', 'edge', 'shedding water']},
 {'o': 'Lahana yaprağının mumsu su iticiliği',
  'n': 'Cabbage leaf waxy water repellence',
  'm': 'Wax crystals on the leaf surface affect how it wets.',
  's': 'A waxy surface sample for a porous protective layer.',
  'p': 'Measure contact angle and water repellence after abrasion.',
  'k': ['water repellent', 'waterproof', 'wax', 'wetting', 'hydrophobic']},
 {'o': 'Pirinç yaprağının yönlü ıslanabilirliği',
  'n': 'Rice leaf anisotropic wetting',
  'm': 'Directional microstructure on the leaf surface makes droplets move differently by direction.',
  's': 'A liquid-control surface with directional microgrooves.',
  'p': 'Measure droplet sliding angle in parallel and perpendicular directions.',
  'k': ['droplet direction', 'directional', 'liquid control', 'runs sideways', 'grooves']},
 {'o': 'Kelebek kanadının yönlü damla tutuşu',
  'n': 'Butterfly wing directional droplet adhesion',
  'm': 'Directional arrangement in some wing scales holds droplets with different force by direction.',
  's': 'A surface that releases droplets more easily in one direction.',
  'p': 'Measure detachment force in two directions.',
  'k': ['droplet release', 'directional', 'water shedding', 'rolls off']},
 {'o': 'Sürahi bitkisi iç duvarının mumsu pulları',
  'n': 'Pitcher plant waxy inner wall',
  'm': 'Wax crystals on the inner wall of some Nepenthes reduce insect attachment to the dry surface.',
  's': 'A microtextured sample with low dry contact adhesion.',
  'p': 'Measure dry friction force with a standard contact foot.',
  'k': ['anti-adhesion', 'non-stick', 'slippery', 'low friction', 'dry surface']},
 {'o': 'Yumuşakça Pinna’nın ince tutunma lifleri',
  'n': 'Pinna fine byssus threads',
  'm': 'Pinna species use many fine byssus threads to anchor under water.',
  's': 'An anchor sample of small fibre bundles instead of a single link.',
  'p': 'Measure pull force for a single thread and for a bundle.',
  'k': ['anchor', 'mooring', 'underwater connection', 'thread breaks', 'wet attachment']},
 {'o': 'Kum kale solucanının iki bileşenli yapıştırıcısı',
  'n': 'Sandcastle worm two-part glue',
  'm': 'The worm builds a tube by gluing mineral grains in water with a secretion.',
  's': 'A two-stage binder for joining mineral grains under water.',
  'p': 'Measure setting time and shear strength.',
  'k': ['underwater glue', 'wet bonding', 'binder', 'repair underwater', 'cement']},
 {'o': 'Deniz palamudunun sualtı çimentosu',
  'n': 'Barnacle underwater cement',
  'm': 'Adult barnacles secrete a protein cement that bonds to wet surfaces.',
  's': 'A protein-inspired binder sample for wet mineral surfaces.',
  'p': 'Measure bond strength after immersion cycles.',
  'k': ['underwater adhesive', 'marine', 'wet surface', 'bond fails', 'sensor mount']},
 {'o': 'İpekböceğinin lif oluşturan kanalı',
  'n': 'Silkworm spinning duct',
  'm': 'Flow and chemistry in the silk duct help fibroin turn into a fibre.',
  's': 'A fibre-drawing channel with gradually changing flow and conditions.',
  'p': 'Measure fibre diameter distribution and tensile behaviour.',
  'k': ['fibre production', 'spinning', 'fiber', 'solidifies unevenly', 'water-based']},
 {'o': 'Sepet süngerinin katmanlı silika lifleri',
  'n': 'Glass sponge layered silica spicules',
  'm': 'Silica spicules have concentric mineral and organic layers.',
  's': 'A prototype brittle fibre with concentric layers.',
  'p': 'Measure first damage and failure strain in gradual bending.',
  'k': ['glass fibre', 'brittle', 'snaps', 'optical fibre', 'breaks suddenly']},
 {'o': 'Deniz hıyarının sıvı tüplerle tutunması',
  'n': 'Sea cucumber Cuvierian tubules',
  'm': 'Some sea cucumbers expel sticky Cuvierian tubules in defence.',
  's': 'An experimental fibre network that deploys in water and sticks to a standard surface.',
  'p': 'Measure deployment time and detachment force from a wet surface.',
  'k': ['sticky net', 'wet adhesion', 'capture', 'deploying net', 'underwater']},
 {'o': 'Kunduz kesici dişinin demirli ön minesi',
  'n': 'Beaver incisor iron-rich enamel',
  'm': 'The front enamel of the incisors is rich in iron and chemically distinct.',
  's': 'An asymmetric cutting tip with a reinforced front face.',
  'p': 'Track edge radius and mass loss over abrasion cycles.',
  'k': ['blade dulls', 'cutting edge', 'wear', 'sharp', 'cutter']},
 {'o': 'Kemirgen kesici dişinin kendi kendini bileyen kesiti',
  'n': 'Rodent incisor self-sharpening',
  'm': 'Enamel and dentine wear at different rates, which keeps the cutting edge sharp.',
  's': 'A two-layer cutting tip with different wear rates.',
  'p': 'Measure edge geometry and cutting force over wear cycles.',
  'k': ['self-sharpening', 'blade dulls', 'becomes blunt', 'cutting tool', 'wear']},
 {'o': 'Vatoz derisinin bölgesel dentikül dağılımı',
  'n': 'Stingray skin regional denticles',
  'm': 'Small denticles that vary by region cover the skin of some rays.',
  's': 'A hard microtexture varying in direction and density by region.',
  'p': 'Map friction coefficients by direction and region.',
  'k': ['friction control', 'texture', 'grip', 'surface texture', 'denticles']},
 {'o': 'Kanguru sıçanının burun ısı ve nem değişimi',
  'n': 'Kangaroo rat nasal heat and moisture exchange',
  'm': 'The kangaroo rat can reduce water loss from breath in its nasal passages.',
  's': 'A passage designed to recover moisture from exhaust air.',
  'p': 'Measure inlet and outlet humidity, temperature and pressure loss.',
  'k': ['moisture recovery', 'exhaust air', 'humidity loss', 'water recovery', 'ventilation']},
 {'o': 'Çöl salyangozunun geçici ağız kapağı',
  'n': 'Desert snail temporary epiphragm',
  'm': 'Some land snails form an epiphragm over the shell opening in dry periods.',
  's': 'A temporary, controlled-permeability moisture barrier.',
  'p': 'Measure vapour transmission and removal force at the same humidity difference.',
  'k': ['moisture loss', 'dries out', 'vapour barrier', 'temporary seal', 'drought']},
 {'o': 'Yaprak stomalarının ayarlanabilir açıklığı',
  'n': 'Adjustable leaf stomata',
  'm': 'Turgor changes in guard cells regulate the size of leaf pores.',
  's': 'Micro-ventilation whose opening changes with humidity.',
  'p': 'Measure opening area and air flow at humidity steps.',
  'k': ['ventilation', 'humidity', 'adjustable opening', 'breathable', 'airflow control']},
 {'o': 'Çam iğnesinin içe gömülü stomaları',
  'n': 'Pine needle sunken stomata',
  'm': 'In some pine needles the stomata are sunk below the surface.',
  's': 'An air-exchange plate made of recessed openings.',
  'p': 'Measure gas exchange and water vapour loss together.',
  'k': ['vapour loss', 'ventilation', 'evaporation', 'dry environment', 'breathable']},
 {'o': 'Zeytin yaprağının alt yüzey tüyleri',
  'n': 'Olive leaf underside hairs',
  'm': 'Dense covering hairs lie on the underside of the olive leaf.',
  's': 'A local microclimate on a protected surface using a thin fibre cover.',
  'p': 'Measure water loss and surface temperature at the same air speed.',
  'k': ['dries in wind', 'evaporation', 'microclimate', 'water loss', 'outdoor panel']},
 {'o': 'Kutupsal balığın buz bağlayan proteinleri',
  'n': 'Polar fish antifreeze glycoproteins',
  'm': 'Antifreeze glycoproteins interact with ice surfaces and affect crystal growth.',
  's': 'Laboratory screening of additives that control ice growth.',
  'p': 'Compare crystal size distribution under a microscope.',
  'k': ['ice', 'ice crystals', 'freezing', 'frozen', 'freeze', 'icing', 'cold']},
 {'o': 'Kar piresinin antifriz proteini',
  'n': 'Snow flea antifreeze protein',
  'm': 'Proteins found in snow fleas affect ice crystal growth.',
  's': 'An ice-formation test sample for surfaces working in the cold.',
  'p': 'Measure freezing onset and ice spread under the same cooling program.',
  'k': ['ice', 'icing', 'freezing', 'frost', 'cold surface', 'de-icing']},
 {'o': 'İmparator pengueninin bölgesel ısı kaybı',
  'n': 'Emperor penguin regional heat loss',
  'm': 'Thermal imaging shows that the densely feathered body and the feet or flippers exchange heat '
       'differently.',
  's': 'A sample applying different insulation thickness to different parts of an enclosure.',
  'p': 'Compare surface temperatures and total energy loss with a thermal camera at the same input power.',
  'k': ['heat loss', 'insulation', 'keep warm', 'thermal', 'cold', 'glove']},
 {'o': 'Büyük kulaklı tavşanın ısı yayan kulağı',
  'n': 'Jackrabbit heat-radiating ears',
  'm': 'Large, vascular ears exchange heat under certain conditions.',
  's': 'A wide thin heat-spreading panel fed with fluid.',
  'p': 'Measure internal temperature and panel heat flux at the same power.',
  'k': ['heat sink', 'overheating', 'cooling', 'dissipate heat', 'electronics']},
 {'o': 'Pieris kelebeğinin yönelimli güneşlenmesi',
  'n': 'Pieris butterfly reflectance basking',
  'm': 'Pieris butterflies can change wing angle to control how much radiation reaches the body.',
  's': 'A test of a light solar surface that turns to different angles.',
  'p': 'Measure heating rate and equilibrium temperature at constant irradiance.',
  'k': ['solar', 'sun angle', 'heating', 'solar panel', 'tilt']},
 {'o': 'Kutup ayısının yalıtkan kürk yapısı',
  'n': 'Polar bear insulating fur',
  'm': 'Air trapped between fur fibres contributes to thermal insulation.',
  's': 'A multilayer fibrous insulation sample that traps air.',
  'p': 'Measure heat flux at different wind speeds.',
  'k': ['insulation', 'keep warm', 'cold', 'wind chill', 'thermal', 'heat loss']},
 {'o': 'Kutup tilkisinin mevsimsel kürk yoğunluğu',
  'n': 'Arctic fox seasonal fur',
  'm': 'Fur thickness and insulation change with the seasons.',
  's': 'A fibrous cover that can be added or removed by season.',
  'p': 'Compare energy loss and mass for different numbers of layers.',
  'k': ['seasonal insulation', 'winter', 'removable insulation', 'modular', 'cold']},
 {'o': 'Misk öküzünün ince qiviut alt kürkü',
  'n': 'Muskox qiviut underwool',
  'm': 'Fine underwool lies beneath coarser guard hairs in the muskox.',
  's': 'Two layers: a coarse outer guard and a fine inner lining.',
  'p': 'Measure thermal resistance and recovery after compression at equal mass.',
  'k': ['lining', 'warm layer', 'lightweight insulation', 'glove', 'clothing', 'thermal']},
 {'o': 'Küstüm otunun hidrolik yaprak mafsalı',
  'n': 'Mimosa hydraulic leaf joint',
  'm': 'Rapid water and ion movement in the pulvinus changes turgor.',
  's': 'A soft joint that closes with a low-pressure fluid chamber.',
  'p': 'Measure delay from input signal to closing and cycle life.',
  'k': ['soft hinge', 'touch closing', 'hydraulic', 'fast closing', 'soft actuator', 'flexible joint']},
 {'o': 'Su mercimeğinin suda besin alımı',
  'n': 'Duckweed nutrient uptake',
  'm': 'Duckweed can take dissolved nutrients into its growing biomass.',
  's': 'A harvestable plant layer in a small controlled water-treatment pilot.',
  'p': 'Measure initial and final nitrogen and phosphorus concentrations.',
  'k': ['wastewater', 'nitrogen', 'phosphorus', 'nutrient removal', 'water treatment', 'pollution']},
 {'o': 'Mesane otu tuzağının hızlı emişi',
  'n': 'Bladderwort fast suction trap',
  'm': "The trap's flexible wall stores a pressure difference and water rushes in when the door opens.",
  's': 'A pre-loaded sampler with a flexible chamber.',
  'p': 'Measure time from opening to filling and the volume drawn.',
  'k': ['sampling', 'suction', 'liquid sample', 'fast intake', 'vacuum']},
 {'o': 'Şeytan hıyarının basınçlı tohum çıkışı',
  'n': 'Squirting cucumber pressurised ejection',
  'm': 'The ripe fruit ejects seeds in a jet of liquid under pressure.',
  's': 'A chamber releasing a single dose by pressure in a closed experiment.',
  'p': 'Measure dose mass and ejection delay by pressure.',
  'k': ['ejection', 'single dose', 'pressure release', 'dispensing', 'launch']},
 {'o': 'Kına çiçeğinin gerilimli tohum kapsülü',
  'n': 'Impatiens pre-stressed seed pod',
  'm': 'Fruit valves coil rapidly using stored elastic energy.',
  's': 'A pre-stressed thin lid strip that opens when triggered.',
  'p': 'Measure opening time, trigger force and consistency over cycles.',
  'k': ['trigger opening', 'spring-free', 'snap open', 'quick release', 'packaging opens']},
 {'o': 'Cadı fındığının sıkışarak fırlatan tohum kabuğu',
  'n': 'Witch hazel squeezing seed capsule',
  'm': 'The drying capsule squeezes the seed and releases it at a set point.',
  's': 'A low-energy latch for controlled part ejection.',
  'p': 'Measure ejection force and placement error.',
  'k': ['eject parts', 'latch', 'release part', 'launch', 'placement']},
 {'o': 'Banksia’nın ısıyla açılan odunsu meyvesi',
  'n': 'Banksia heat-opening woody fruit',
  'm': 'In some Banksia follicles high temperature triggers opening that releases the seed.',
  's': 'A passive sample chamber that opens at a controlled temperature.',
  'p': 'Measure the opening threshold and time at temperature steps.',
  'k': ['opens with heat', 'temperature trigger', 'thermal release', 'passive valve', 'fire']},
 {'o': 'Bauhinia bitkisinin burulan baklası',
  'n': 'Bauhinia twisting seed pod',
  'm': 'Differently oriented layers of the Bauhinia pod twist as it dries.',
  's': 'A bilayer strip that produces twisting from humidity change.',
  'p': 'Measure rotation angle and moment against humidity.',
  'k': ['twist', 'humidity actuator', 'bilayer', 'self-shaping', 'motorless']},
 {'o': 'Cardamine baklasının asimetrik liflerle açılması',
  'n': 'Cardamine pod asymmetric opening',
  'm': 'Cell shape and asymmetric lignin in Cardamine hirsuta pods make the valve coil and separate quickly.',
  's': 'A thin capsule stiffened in different regions so that it opens along one edge.',
  'p': 'Measure the separation threshold and seam deviation over the same humidity cycle.',
  'k': ['opens along seam', 'biobased packaging', 'split open', 'drying', 'capsule']},
 {'o': 'Bezelyenin temasla sarılan sülüğü',
  'n': 'Pea tendril contact coiling',
  'm': 'A tendril can coil around a support after contact.',
  's': 'A holder that guides a flexible strip around a support after contact.',
  'p': 'Measure time from contact to full coiling and slipping.',
  'k': ['cable holder', 'wrap on contact', 'coil around', 'self-attaching', 'clip']},
 {'o': 'Salatalık sülüğünün ters yönlü iki spirali',
  'n': 'Cucumber tendril perversion',
  'm': 'Two helices of opposite handedness form in the tendril with a reversal between them.',
  's': 'A counter-helical link that shortens while both ends are fixed.',
  'p': 'Measure end torque and shortening at the same load.',
  'k': ['spring', 'shortens', 'no torque', 'cable', 'tensioner', 'helix']},
 {'o': 'Yer fıstığının toprağa yönelen ginoforu',
  'n': 'Peanut gynophore growing into soil',
  'm': 'The peanut gynophore turns downward and the fruit develops underground.',
  's': 'A gravity-oriented probe inspired by downward growth.',
  'p': 'Measure soil entry angle and target deviation on sloping ground.',
  'k': ['soil probe', 'enter soil', 'downward', 'agriculture', 'marker']},
 {'o': 'Samanea ağacının geceleri katlanan yaprakları',
  'n': 'Samanea night-folding leaves',
  'm': 'Leaflet position can change with the day–night cycle.',
  's': 'A small panel that folds with the light cycle.',
  'p': 'Measure angle difference and energy need in light and dark phases.',
  'k': ['fold at night', 'light cycle', 'shading', 'folding panel', 'daylight']},
 {'o': 'Ayçiçeğinin genç gövdeyle güneş takibi',
  'n': 'Young sunflower solar tracking',
  'm': 'Unequal growth on the two sides of young sunflower stems drives daily orientation.',
  's': 'A slow solar-tracking mechanism changing orientation through the day.',
  'p': 'Measure energy output of fixed and tracking panels on the same day.',
  'k': ['solar tracking', 'solar panel', 'follow the sun', 'orientation', 'energy output']},
 {'o': 'Parazitik küskütün uçucu koku takibi',
  'n': 'Dodder volatile host tracking',
  'm': 'Dodder seedlings can grow towards volatile chemical cues from some hosts.',
  's': 'A gas-source localisation setup sampling at several points.',
  'p': 'Measure source direction error in different air flows.',
  'k': ['gas leak', 'odour source', 'smell', 'locate source', 'gas detection']},
 {'o': 'Söğüt kökünün su içindeki oksijen kanalları',
  'n': 'Willow root aeration under water',
  'm': 'Some flood-adapted willows grow new roots in waterlogged conditions and can develop air-carrying '
       'tissue.',
  's': 'Porous channels that carry gas in a saturated bed.',
  'p': 'Measure dissolved oxygen at different depths at the same flow.',
  'k': ['oxygen', 'waterlogged', 'aeration', 'saturated', 'low oxygen']},
 {'o': 'Pirinç kökünün hava taşıyan dokusu',
  'n': 'Rice root aerenchyma',
  'm': 'Aerenchyma in rice roots allows air transport.',
  's': 'A passive air channel prototype reaching into a water-saturated filter.',
  'p': 'Measure oxygen distribution by channel length.',
  'k': ['aeration', 'oxygen', 'filter', 'saturated', 'passive air']},
 {'o': 'Mangrovun tuz süzen kökleri',
  'n': 'Mangrove salt-filtering roots',
  'm': 'Some mangroves restrict most salt from entering the root while taking up water.',
  's': 'A layered membrane test that selectively reduces salt passage.',
  'p': 'Measure inlet and outlet conductivity and water flux together.',
  'k': ['desalination', 'salt', 'salty water', 'membrane', 'brackish']},
 {'o': 'Avicennia yaprağının tuz salgılayan bezleri',
  'n': 'Avicennia salt glands',
  'm': 'Leaf glands can secrete salt onto the surface.',
  's': 'A selective outer surface that sets where salt collects.',
  'p': 'Measure the location of deposits and salt mass per area.',
  'k': ['salt deposits', 'salt crust', 'scaling', 'salt collection', 'membrane fouling']},
 {'o': 'Tuzcul Atriplex’in tuz biriktiren kabarcıkları',
  'n': 'Atriplex salt bladders',
  'm': 'Epidermal bladder cells of Atriplex can store ions.',
  's': 'An ion-trapping surface with removable small collection pockets.',
  'p': 'Measure collected ions and surface reuse.',
  'k': ['salt removal', 'ions', 'salinity', 'collection pocket', 'reuse']},
 {'o': 'Sphagnum yosununun su depolayan hücreleri',
  'n': 'Sphagnum water-storing cells',
  'm': 'Empty hyaline cells in Sphagnum help store water.',
  's': 'A light surface layer of large water-storing cells.',
  'p': 'Measure absorbed water and release time at equal mass.',
  'k': ['water retention', 'irrigation', 'holds water', 'absorbent', 'dries quickly']},
 {'o': 'Saguaro kaktüsünün genişleyebilen kaburgaları',
  'n': 'Saguaro expandable ribs',
  'm': 'The ribbed stem can change shape with the amount of stored water.',
  's': 'A small chamber with flexible ribs and variable volume.',
  'p': 'Measure volume change and stress over filling cycles.',
  'k': ['expandable tank', 'variable volume', 'bellows', 'storage', 'swells']},
 {'o': 'Mantar meşesi kabuğunun kapalı hücreleri',
  'n': 'Cork oak closed cells',
  'm': 'Cork tissue forms a closed-cell structure containing air.',
  's': 'A lightweight closed-cell insulation and sealing sample.',
  'p': 'Measure thermal resistance and recovery after compression.',
  'k': ['insulation', 'seal', 'gasket', 'does not recover', 'lightweight', 'sound insulation']},
 {'o': 'Kenevir gövdesinin dış lif iç öz ayrımı',
  'n': 'Hemp stem fibre and core',
  'm': 'Bast fibres on the outside of the stem and the woody core have different properties.',
  's': 'A biobased panel with a fibrous face and a light core.',
  'p': 'Measure bending stiffness and water uptake at equal density.',
  'k': ['biobased panel', 'natural fibre', 'sustainable material', 'hemp', 'board']},
 {'o': 'Keten gövdesinin selüloz demetleri',
  'n': 'Flax cellulose fibre bundles',
  'm': 'Flax bast fibres carry load as cellulose-rich bundles.',
  's': 'An oriented plant-fibre composite sample.',
  'p': 'Measure tensile strength and change after humidity cycles.',
  'k': ['natural fibre', 'glass fibre replacement', 'composite', 'plant fibre', 'sustainable']},
 {'o': 'Pamuk lifinin şişip bükülen hücre duvarı',
  'n': 'Cotton fibre convolutions',
  'm': 'The cell wall structure of cotton fibre contributes to its twisted shape on drying.',
  's': 'A cellulose fibre setup whose geometry changes with humidity.',
  'p': 'Measure curvature and recovery time over a humidity cycle.',
  'k': ['humidity responsive', 'curl when wet', 'smart textile', 'fibre bends']},
 {'o': 'Su sümbülünün hava dolu yaprak sapı',
  'n': 'Water hyacinth air-filled petiole',
  'm': 'Air tissue in the swollen petiole of some water hyacinths contributes to floating.',
  's': 'A light stalk-like floating element with air pockets.',
  'p': 'Measure load carried per mass and water absorption.',
  'k': ['float', 'buoyancy', 'floating support', 'sinks', 'lightweight float']},
 {'o': 'Kahverengi yosunun gaz kesecikleri',
  'n': 'Brown seaweed gas bladders',
  'm': 'Gas bladders in some brown algae help keep tissue near the light.',
  's': 'Independent buoyancy bladders distributed along a long line.',
  'p': 'Measure suspension height and total lift by depth.',
  'k': ['buoyancy', 'cable', 'line floats', 'mooring', 'float']},
 {'o': 'Deniz çayırının esnek yaprakları',
  'n': 'Seagrass flexible blades',
  'm': 'Blades change shape under current and interact with the flow in different ways.',
  's': 'A wave-flume barrier prototype made of flexible strips.',
  'p': 'Measure strip bending and wave height behind it at different current speeds.',
  'k': ['waves', 'erosion', 'flexible barrier', 'coastal protection', 'current']},
 {'o': 'Tuz bataklığı Spartina’sının gövde yoğunluğu',
  'n': 'Salt marsh Spartina stem density',
  'm': 'Marsh plant stems interact with wave flow and can contribute to energy loss.',
  's': 'An experimental coastal buffer with different stem densities.',
  'p': 'Compare incoming and outgoing wave height by density.',
  'k': ['wave damping', 'coastal', 'storm', 'erosion', 'shoreline', 'flooding']},
 {'o': 'Çayır köpeğinin havalandırılan yuvası',
  'n': 'Prairie dog ventilated burrow',
  'm': 'Different entrance geometries work with outside flow to ventilate the burrow.',
  's': 'A passive air channel with two openings at different heights.',
  'p': 'Measure channel flow rate and pressure difference by wind speed.',
  'k': ['ventilation', 'passive ventilation', 'air exchange', 'underground', 'stale air', 'wind']},
 {'o': 'Çöl tilkisinin büyük kulakla ses yönü bulması',
  'n': 'Fennec fox large ears',
  'm': 'Large pinnae guide sound into the ear canal.',
  's': 'A directional acoustic collector with different mouth profiles.',
  'p': 'Measure signal gain and direction error at different angles.',
  'k': ['weak sound', 'microphone', 'directional', 'acoustic', 'hearing', 'sound direction']},
 {'o': 'Balık solungacının karşı akım düzeni',
  'n': 'Fish gill counter-current exchange',
  'm': 'Water and blood flowing in opposite directions maintain the exchange gradient along the gill.',
  's': 'A counter-current gas transfer prototype with thin channels.',
  'p': 'Compare transfer efficiency of parallel and counter-current flow at equal flow rate.',
  'k': ['heat exchanger', 'gas exchange', 'counter current', 'transfer efficiency', 'oxygen']},
 {'o': 'Tilapya solungacının çapraz akışla parçacık ayırması',
  'n': 'Tilapia gill cross-flow filtration',
  'm': 'In some suspension-feeding fish, water flows parallel to the filter surface and carries particles '
       'along.',
  's': 'A small cross-flow filter prototype.',
  'p': 'Measure flux, retention and time to clogging under the same feed.',
  'k': ['filter clogs', 'clogging', 'clogged', 'fine filter', 'filtration', 'particles build up']},
 {'o': 'Manta vatozunun geri sıçratan filtresi',
  'n': 'Manta ray ricochet filter',
  'm': 'Particles ricocheting off filter elements help separation in the manta filter.',
  's': 'A flow separator prototype with ricochet ridges.',
  'p': 'Measure separation by size class and pressure loss.',
  'k': ['non-clogging filter', 'filter clogs', 'particles', 'separation', 'microplastics']},
 {'o': 'Balina köpekbalığının çapraz akışlı filtre pedleri',
  'n': 'Whale shark cross-flow filter pads',
  'm': 'The whale shark separates food particles from water with its filter pads.',
  's': 'A large-area separation pad with different pore distributions.',
  'p': 'Measure particle retention and pressure loss by flow rate.',
  'k': ['high flow filter', 'filtration', 'particles', 'screen', 'large volume']},
 {'o': 'Ay denizanasının kasılma sonrası pasif itişi',
  'n': 'Moon jellyfish passive energy recapture',
  'm': 'Flow structures left by bell contraction add passive forward motion in the next phase.',
  's': 'An intermittently operating bell-shaped thruster prototype.',
  'p': 'Measure energy by stroke interval over the same travel distance.',
  'k': ['energy efficient propulsion', 'underwater robot', 'coasting', 'thrust', 'pulse']},
 {'o': 'Sinek kuşunun elastik dil pompası',
  'n': 'Hummingbird elastic tongue pump',
  'm': 'As the grooves at the tongue tip reopen, elastic recoil draws nectar inside.',
  's': 'A passive microfluidic intake with elastic grooves.',
  'p': 'At fixed viscosity, compare filling time and the volume of liquid drawn in.',
  'k': ['draw droplet without pump',
        'passive microfluidic suction',
        'liquid into microchannel',
        'microfluidic',
        'capillary',
        'pumpless',
        'suction']},
 {'o': 'Bombus arısının elektrik alan algılayan tüyleri',
  'n': 'Bumblebee electric-field-sensing hairs',
  'm': 'A weak electric field can move sensory hairs, and this movement can trigger a neural response.',
  's': 'A flexible micro-fibre array for sensing electric fields.',
  'p': 'Under a calibrated field, measure the detection threshold and false alarms caused by air currents.',
  'k': ['detect weak electric field',
        'contactless electrostatic sensor',
        'electric field',
        'electrostatic',
        'static charge',
        'sensor']},
 {'o': 'Kedinin içi boş dil papilleri',
  'n': 'Cat hollow tongue papillae',
  'm': 'Cavities at the tips of the tongue papillae take up saliva and carry it deep into the fur.',
  's': 'A brush with grooved tips that carries liquid into fibrous surfaces.',
  'p': 'At equal liquid dose, measure the amount reaching fibre depth and the uniformity of spreading.',
  'k': ['spread liquid into fibres',
        'brush spreads liquid unevenly',
        'liquid-carrying brush',
        'brush',
        'coating',
        'fibrous',
        'applicator']},
 {'o': 'Cataglyphis çöl karıncasının adım temelli mesafe hesabı',
  'n': 'Cataglyphis desert ant step-based odometry',
  'm': 'In desert ants, experimentally altered stride length changes the estimate of the homeward distance.',
  's': 'A distance estimate in a legged robot that updates with stride length.',
  'p': 'At different stride lengths, compare the homing distance error of a fixed and an updated estimate.',
  'k': ['measure walking distance without gps',
        'walking robot misjudges distance',
        'odometry',
        'navigation',
        'legged robot',
        'stride',
        'dead reckoning']},
 {'o': 'Arapaima pulunun döner lif katmanları',
  'n': 'Arapaima scale rotating fibre layers',
  'm': 'Collagen layers oriented in different directions inside the scale reorient under load and provide '
       'mechanical compliance.',
  's': 'A protective laminate whose fibre direction changes gradually between layers.',
  'p': 'At equal mass, measure puncture force and bending stiffness.',
  'k': ['puncture resistant thin layer',
        'flexible laminate punctures',
        'point load on light surface',
        'puncture',
        'armour',
        'laminate',
        'penetration']},
 {'o': 'Elektrikli yılan balığının darbeli kas uyarımı',
  'n': 'Electric eel pulsed muscle stimulation',
  'm': 'High-voltage pulses can stimulate the motor neurons and muscles of prey.',
  's': 'A simulation of how pulse timing affects an idealised excitable system.',
  'p': 'At equal pulse count, measure the simulated response delay.',
  'k': ['pulse train stimulation',
        'compare stimulus timing',
        'pulsed stimulation',
        'stimulation',
        'pulse',
        'excitable']},
 {'o': 'Örümceğin elektrik alanıyla tetiklenen havalanması',
  'n': 'Spider ballooning triggered by electric fields',
  'm': 'In some spiders an electric field can trigger ballooning and move sensory hairs in distinct ways.',
  's': 'A two-fibre sensor arrangement that separates the effects of air flow and electric field.',
  'p': 'Vary field and air flow separately and measure the misclassification rate.',
  'k': ['separate air flow from electric field',
        'fibre deflects in electrostatic field',
        'electric field',
        'electrostatic',
        'airflow sensor',
        'sensor']},
 {'o': 'Orkide arısının çevreden koku bileşenleri toplaması',
  'n': 'Orchid bee collection of environmental fragrances',
  'm': 'Some male orchid bees store volatile compounds gathered from the environment in their hind legs and '
       'use them in courtship.',
  's': 'A prototype comparing passive volatile samplers with different coatings.',
  'p': 'Under the same exposure, measure the amount and selectivity of compounds collected.',
  'k': ['passive sampling of volatile compounds',
        'odour sample not captured',
        'volatile sampling',
        'odour',
        'odor',
        'smell',
        'sampler']},
 {'o': 'Pelikanın su yüzeyine yakın süzülmesi',
  'n': 'Pelican gliding close to the water surface',
  'm': 'When a pelican glides low, proximity to the surface can reduce the induced drag of the wing.',
  's': 'A wing set-up with adjustable height above a surface.',
  'p': 'At equal lift, measure drag at different heights.',
  'k': ['reduce drag flying near water', 'ground effect', 'drag', 'glide', 'wing', 'low flight']},
 {'o': 'Borneo ağaç kovuğu kurbağasının rezonans ayarı',
  'n': 'Bornean tree-hole frog resonance tuning',
  'm': 'The male frog can bring the frequency of its call close to the resonance of the air column in the '
       'tree hole.',
  's': 'An acoustic emitter tuned to a resonator whose volume can change.',
  'p': 'At equal input power, compare sound pressure at tuned and fixed frequency.',
  'k': ['tune sound frequency to cavity volume',
        'resonance',
        'acoustic',
        'loudspeaker',
        'resonator',
        'sound']},
 {'o': 'Kulağakaçanın iki kararlı kanat kıvrımları',
  'n': 'Earwig bistable wing folds',
  'm': 'Elastic structures in the wing folds contribute to how the expanding wing opens and closes.',
  's': 'A bistable deployable panel with flexible joints in its folds.',
  'p': 'Measure opening force, packed volume and cycle life.',
  'k': ['folding panel stays in two positions without motor',
        'bistable',
        'deployable',
        'folding',
        'foldable',
        'hinge']},
 {'o': 'Memelilerin titreşimle kürkü kurutması',
  'n': 'Mammal wet-dog shake drying',
  'm': 'Wet mammals shake at a frequency that depends on their size to throw off droplets held in the fur.',
  's': 'An adjustable-frequency shaking device for removing water from fibrous surfaces.',
  'p': 'Measure residual water and energy use as a function of frequency.',
  'k': ['shake droplets off fibrous surface', 'drying', 'dewatering', 'wet fabric', 'vibration', 'shake']},
 {'o': 'Derin deniz balıklarının ışık soğuran melanozom tabakası',
  'n': 'Deep-sea fish light-absorbing melanosome layer',
  'm': 'Closely packed melanosomes under the skin increase light absorption and reduce surface reflection.',
  's': 'Coating samples for optical housings with varied pigment density and particle distribution.',
  'p': 'At equal coating thickness, measure reflectance as a function of wavelength.',
  'k': ['suppress reflection inside optical housing',
        'stray light',
        'reflection',
        'glare',
        'black coating',
        'ultra-black']},
 {'o': 'Su örümceğinin fiziksel solungaç işlevi gören hava çanı',
  'n': 'Diving bell spider air bell as a physical gill',
  'm': 'Oxygen can pass between the air in the spider’s bell and the surrounding water.',
  's': 'An observation set-up comparing gas exchange in submerged air pockets.',
  'p': 'At equal water temperature, track the oxygen fraction and volume of the air pockets over time.',
  'k': ['passive gas exchange with underwater air pockets',
        'underwater breathing',
        'oxygen',
        'gas exchange',
        'air pocket']},
 {'o': 'Hamam böceğinin dar yarıklarda sıkışabilen gövdesi',
  'n': 'Cockroach compressible body for narrow crevices',
  'm': 'A compressible body and sideways-splayed legs let the insect move through low openings.',
  's': 'A legged inspection robot whose body height can reduce passively.',
  'p': 'On the same surface, measure the smallest passable gap and travel speed.',
  'k': ['robot passes through narrow gaps',
        'squeeze',
        'narrow gap',
        'squeeze through crevice',
        'inspection robot',
        'crevice',
        'compressible',
        'confined space']},
 {'o': 'Yarı sucul yaykuyruğun gövdesini düzelterek suya inişi',
  'n': 'Semiaquatic springtail aerial righting and water landing',
  'm': 'Springtails bend their bodies during a jump to correct their orientation and can land adhering to '
       'the water surface.',
  's': 'A flexible body and wettable landing pad for a jumping robot.',
  'p': 'Under the same take-off conditions, measure the rate of stable landings and recovery time.',
  'k': ['jumping robot lands stably on water', 'landing', 'jumping robot', 'water surface', 'righting']}]

NEW_CATEGORY_EN = {'Akustik': 'Acoustics',
 'Akış ve Aerodinamik': 'Flow and Aerodynamics',
 'Akışkanlar ve Gaz Aktarımı': 'Fluids and Gas Exchange',
 'Akışkanlar ve Mikroakışkanlar': 'Fluids and Microfluidics',
 'Algılama ve Kontrol': 'Sensing and Control',
 'Algılama ve Sensörler': 'Sensing and Sensors',
 'Mekanik ve Katlanabilir Yapılar': 'Mechanics and Deployable Structures',
 'Robotik ve Hareket': 'Robotics and Locomotion',
 'Robotik ve Navigasyon': 'Robotics and Navigation',
 'Su ve Kaynaklar': 'Water and Resources',
 'Yüzey Tasarımı ve Sıvı Aktarımı': 'Surface Design and Liquid Transport'}

problem_categories = {
    "Enerji ve İklim": [
        "enerji",
        "havalandırma",
        "ısı",
        "soğutma",
        "sıcaklık",
        "iklim"
    ],
    "Su ve Kaynaklar": [
        "su",
        "nem",
        "kuraklık",
        "yağmur",
        "arıtma"
    ],
    "Malzeme Teknolojileri": [
        "malzeme",
        "dayanıklılık",
        "hafif",
        "kompozit",
        "lif"
    ],
    "Akış ve Aerodinamik": [
        "sürtünme",
        "direnç",
        "gemi",
        "uçuş",
        "kanat",
        "aerodinamik"
    ],
       "Lojistik ve Tedarik Zinciri Yönetimi": [
        "lojistik",
        "tedarik",
        "rota",
        "dağıtım",
        "ulaşım",
        "optimizasyon"
    ]
}

 

# Each context rule requires one match from both groups.
context_rules = {
    "Tilapya solungacının çapraz akışla parçacık ayırması": (
        ("filtre", "filtrasyon", "süzgeç"),
        ("tıkan", "parçacık birik", "partikül birik", "katı madde birik",
         "debi düş", "debi azal", "debisi düş", "debisi azal", "akış düş", "akış azal", "geçen su miktarı azal"),
    ),
    "Derin deniz cam süngerinin çapraz kafesi": (
        ("ince profil", "hafif taşıyıcı", "raf taşıyıcısı", "kafes", "çerçeve"),
        ("yana yat", "yük altında eğil", "burkul", "yandan eğil"),
    ),
    "Deniz hıyarının değişken sertlikteki dokusu": (
        ("robot kol", "tutucu", "kıskaç", "kavra"),
        ("ez", "kırıl", "çatlat", "düşür"),
    ),
    "Lif kabağının gözenekli iskeleti": (
        ("kargo", "paket", "ambalaj", "sevkiyat"),
        ("darbe", "ezil", "kırıl", "çatla", "çatlı", "birbirine çarp"),
    ),
    "Venüs sinekkapanının temas sayacı": (
        ("sensör", "algılayıcı", "sinyal", "temas"),
        ("yanlış alarm", "yanlış tetik", "gereksiz dur", "parazit"),
    ),
    "Erodium tohumunun kendini toprağa yerleştirmesi": (
        ("tohum", "ekim"),
        ("toprağa gir", "yüzeyde kal", "gömül", "rüzgârla dağıl"),
    ),
    "Hagfish’in suyla temas edince açılan lifleri": (
        ("su", "tank", "depo", "gider"),
        ("sızıntı", "kaçak", "dökül", "sız"),
    ),
    "Halkalı örümcek ağının sesi algılaması": (
        ("makine", "motor", "rulman"),
        ("arıza sesi", "anormal ses", "zayıf titreşim", "uğultu"),
    ),
    "Sahra gümüş karıncasının üçgen tüyleri": (
        ("muhafaza", "sensör", "kutu", "kabin"),
        ("güneşte ısın", "aşırı ısın", "güneş altında", "güneşte çok ısın"),
    ),
    "Çöl yosununun su toplayan kıl uçları": (
        ("sis", "nemli hava", "pus"),
        ("su topla", "damla birik", "su elde et", "su hasadı"),
    ),
    "Buz çiçeğinin suyla açılan kapsülü": (
        ("yağmur", "ıslan", "su gel"),
        ("kapak açıl", "açılan kapak", "kendiliğinden aç"),
    ),
}


# ---------------------------------------------------------------------------
# Bilingual layer (Türkçe / English)
# ---------------------------------------------------------------------------

def T(tr, en):
    return en if english else tr


# Attach the English record to each Turkish record. Records are matched by
# organism name and order, so a record without a translation stays Turkish.
_en_queue = {}
for _en in EN_RECORDS:
    _en_queue.setdefault(_en["o"], []).append(_en)
for _item in biological_database:
    _queue = _en_queue.get(_item["organism"])
    if _queue:
        _item["en"] = _queue.pop(0)

EN_NAMES = {}
for _en in EN_RECORDS:
    EN_NAMES.setdefault(_en["o"], _en["n"])

CATEGORY_EN = {
    "Akış ve Dozaj": "Flow and Dosing",
    "Akış ve Gürültü": "Flow and Noise",
    "Akış ve Hareket": "Flow and Locomotion",
    "Akış ve Yüzey Temizliği": "Flow and Surface Cleaning",
    "Akışkanlık ve Yüzdürme": "Fluidics and Buoyancy",
    "Ambalaj ve Darbe": "Packaging and Impact",
    "Ambalaj ve Darbe Dayanımı": "Packaging and Impact Resistance",
    "Hafif Yapılar": "Lightweight Structures",
    "Hafif Yapılar ve Aerodinamik": "Lightweight Structures and Aerodynamics",
    "Hafif Yapılar ve Yapısal Tasarım": "Lightweight and Structural Design",
    "Islak Bağlantı": "Wet Adhesion",
    "Islak Yüzeyler": "Wet Surfaces",
    "Islak Yüzeyler ve Akış": "Wet Surfaces and Flow",
    "Isı ve Enerji Yönetimi": "Heat and Energy Management",
    "Isı ve Nem Yönetimi": "Heat and Moisture Management",
    "Kavrama ve Robotik": "Gripping and Robotics",
    "Koruyucu Tasarım": "Protective Design",
    "Kıyı ve Su Yönetimi": "Coastal and Water Management",
    "Malzeme Dayanımı": "Material Strength",
    "Malzeme ve Aşınma Dayanımı": "Materials and Wear Resistance",
    "Malzeme ve Darbe Dayanımı": "Materials and Impact Resistance",
    "Malzeme ve Döngüsellik": "Materials and Circularity",
    "Malzeme ve Yüzey Tasarımı": "Materials and Surface Design",
    "Malzeme ve Üretim": "Materials and Manufacturing",
    "Optik Yüzeyler": "Optical Surfaces",
    "Optik ve Filtrasyon": "Optics and Filtration",
    "Optik ve Görüntüleme": "Optics and Imaging",
    "Optik ve Malzeme": "Optics and Materials",
    "Optik ve Yüzey Tasarımı": "Optics and Surface Design",
    "Pasif Mekanizmalar": "Passive Mechanisms",
    "Sensörler": "Sensors",
    "Sensörler ve Otomasyon": "Sensors and Automation",
    "Soğuk Zincir": "Cold Chain",
    "Soğuk Zincir ve Biyomalzemeler": "Cold Chain and Biomaterials",
    "Su Altı Robotik": "Underwater Robotics",
    "Su Arıtma ve Döngüsellik": "Water Treatment and Circularity",
    "Su Hasadı": "Water Harvesting",
    "Su Hasadı ve Yüzey Tasarımı": "Water Harvesting and Surface Design",
    "Su Yönetimi": "Water Management",
    "Su Üstü Robotik": "Water-Surface Robotics",
    "Tarım ve Pasif Mekanizmalar": "Agriculture and Passive Mechanisms",
    "Yeniden Kullanılabilir Bağlantı": "Reusable Fastening",
    "Yüzey Hijyeni": "Surface Hygiene",
    "Yüzey Tasarımı": "Surface Design",
    "Robotik ve Hassas Kavrama": "Robotics and Delicate Gripping",
    "Su Yönetimi ve Sızıntı Kontrolü": "Water Management and Leak Control",
    "Kategorisi girilmemiş": "Uncategorised",
}
CATEGORY_EN.update(NEW_CATEGORY_EN)

NOTE_EN = {
    "Kaynak, modelin biyolojik dayanağıyla ilgilidir. Karttaki tasarım fikri ve deneme planı NatureOS önerisidir.":
        "The source concerns the biological basis of the model. The design idea and test plan on the card are NatureOS proposals.",
    "Biyolojik ag olusumu ve matematiksel ag modeli arastirilmistir. Isletme uygulamasi bu kaynakla dogrulanmamistir.":
        "Biological network formation and a mathematical network model were studied. Business use is not validated by this source.",
    "Koklerin besin dagilimina verdigi tepkiler literaturde incelenmistir. Isletme uygulamasi bir tasarim onerisidir.":
        "Root responses to nutrient distribution have been studied in the literature. The business application is a design proposal.",
    "Karinca kolonilerinden esinlenen Ant System optimizasyon algoritmasi bilimsel olarak tanitilmistir. Bu makale belirli bir isletmede uygulama basarisini dogrulamaz.":
        "The ant-colony-inspired Ant System optimisation algorithm was introduced in the scientific literature. The paper does not validate success in a specific business.",
    "Derleme biyolojik mekanizmayı ve biyomimetik çalışmaları ele alır. Bu karttaki robot tutucu ayrı bir tasarım önerisidir.":
        "The review covers the biological mechanism and biomimetic studies. The robot gripper on this card is a separate design proposal.",
    "Araştırma bir tohum taşıyıcı prototipini inceler. İşletme koşullarındaki performans ayrıca değerlendirilmeli.":
        "The study examines a seed-carrier prototype. Performance under business conditions must be assessed separately.",
    "Çalışma liflerin biyolojik açılma mekanizmasını inceler. Sızıntı bariyeri test edilecek bir tasarım önerisidir.":
        "The study examines how the fibres deploy biologically. The leak barrier is a design proposal still to be tested.",
}

# English problem categories. Keywords are matched as word prefixes (4+ letters).
problem_categories_en = {
    "Energy and Climate": ["energy", "ventilation", "heat", "cooling", "temperature", "climate", "insulation"],
    "Water and Resources": ["water", "humidity", "moisture", "drought", "rain", "treatment", "purification"],
    "Material Technologies": ["material", "durability", "lightweight", "composite", "fibre", "fiber", "strength"],
    "Flow and Aerodynamics": ["friction", "drag", "resistance", "ship", "flight", "wing", "aerodynamic", "noise"],
    "Logistics and Supply Chain Management": ["logistics", "supply", "route", "routing", "distribution", "transport", "optimisation", "optimization"],
}

# English context rules: one term from each group must appear in the problem.
context_rules_en = {
    "Tilapya solungacının çapraz akışla parçacık ayırması": (
        ("filter", "filtration", "strainer", "sieve", "screen"),
        ("clog", "block", "foul", "particle build", "flow drop", "flow rate drop", "flow decrease", "flow falls"),
    ),
    "Derin deniz cam süngerinin çapraz kafesi": (
        ("thin profile", "lightweight frame", "light frame", "shelf support", "lattice", "frame"),
        ("buckl", "bends sideways", "tilts sideways", "bends under load", "leans"),
    ),
    "Deniz hıyarının değişken sertlikteki dokusu": (
        ("robot arm", "gripper", "grip", "clamp"),
        ("crush", "break", "crack", "drop", "damag"),
    ),
    "Lif kabağının gözenekli iskeleti": (
        ("cargo", "parcel", "package", "packaging", "shipping", "shipment"),
        ("impact", "crush", "break", "crack", "hit each other", "dent"),
    ),
    "Venüs sinekkapanının temas sayacı": (
        ("sensor", "detector", "signal", "touch"),
        ("false alarm", "false trigger", "triggers too easily", "unnecessary stop", "noise"),
    ),
    "Erodium tohumunun kendini toprağa yerleştirmesi": (
        ("seed", "sowing", "planting"),
        ("enter the soil", "stay on the surface", "bury", "blown away", "scattered by wind"),
    ),
    "Hagfish’in suyla temas edince açılan lifleri": (
        ("water", "tank", "reservoir", "drain"),
        ("leak", "spill", "seep"),
    ),
    "Halkalı örümcek ağının sesi algılaması": (
        ("machine", "motor", "bearing", "engine"),
        ("fault sound", "unusual noise", "abnormal sound", "weak vibration", "humming"),
    ),
    "Sahra gümüş karıncasının üçgen tüyleri": (
        ("enclosure", "sensor", "box", "cabinet", "housing"),
        ("overheat", "heats up in the sun", "under the sun", "in direct sun"),
    ),
    "Çöl yosununun su toplayan kıl uçları": (
        ("fog", "humid air", "mist"),
        ("collect water", "harvest water", "droplets", "water harvesting"),
    ),
    "Buz çiçeğinin suyla açılan kapsülü": (
        ("rain", "wet", "water"),
        ("lid open", "opening lid", "opens by itself", "open automatically"),
    ),
}


def model_name(organism):
    return EN_NAMES.get(organism, organism) if english else organism


def category_name(category):
    return CATEGORY_EN.get(category, category) if english else category


def field(item, key):
    """Return a record field in the selected language."""
    short = {"mechanism": "m", "solution": "s", "pilot_test": "p", "explanation": "e"}[key]
    if english and item.get("en", {}).get(short):
        return item["en"][short]
    return item.get(key, "")


def localized_authors(authors):
    if not english:
        return authors
    return authors.replace(" ve ark.", " et al.").replace(" ve ", " and ")


def show_scientific_evidence(organism, *, heading=True):
    evidence = scientific_evidence.get(organism)
    if evidence is None:
        st.caption(T("Bu model için bilimsel kaynak henüz veri tabanına eklenmedi.",
                     "No scientific source has been added for this model yet."))
        return
    if heading:
        st.markdown(T("#### Bilimsel Dayanak", "#### Scientific basis"))
    st.write(T("**Kaynak:**", "**Source:**"), evidence["title"])
    if "authors" in evidence:
        st.write(T("**Yazar ve yıl:**", "**Authors and year:**"), localized_authors(evidence["authors"]), evidence["year"])
        st.write(T("**Dergi:**", "**Journal:**"), evidence["journal"])
    source_url = evidence.get("url") or f"https://doi.org/{evidence['doi']}"
    st.markdown(f"[{T('Kaynağı aç', 'Open source')}]({source_url})")

    verified, pending = T("Doğrulandı", "Validated"), T("Henüz doğrulanmadı", "Not yet validated")
    if evidence.get("catalogue_expansion"):
        st.caption(T("Biyolojik mekanizma için kaynak bağlantısı eklendi.",
                     "A source link was added for the biological mechanism."))
    else:
        (st.success if evidence["biological_evidence"] else st.info)(
            T("Biyolojik mekanizma: ", "Biological mechanism: ") + (verified if evidence["biological_evidence"] else pending))
    (st.success if evidence["technical_validation"] else st.info)(
        T("Teknik modelleme: ", "Technical modelling: ") + (verified if evidence["technical_validation"] else pending))
    (st.success if evidence["business_validation"] else st.info)(
        T("İşletme uygulaması: ", "Business application: ") + (verified if evidence["business_validation"] else pending))
    note = evidence["note"]
    st.caption(NOTE_EN.get(" ".join(note.split()), note) if english else note)


def model_keyword_matches(keyword, words, normalized_problem):
    if " " in keyword:
        return f" {normalize_text(keyword)} " in f" {normalized_problem} "

    keyword_stem = keyword[:-1] + "c" if keyword.endswith("ç") else keyword
    return any(
        word == keyword
        or (len(keyword) >= 4 and word.startswith((keyword, keyword_stem)))
        for word in words
    )


def normalize_text(text):
    text = unicodedata.normalize("NFC", text).replace("İ", "i").casefold()
    text = unicodedata.normalize("NFKD", text.replace("ı", "i"))
    text = "".join(char for char in text if not unicodedata.combining(char))
    return " ".join(re.findall(r"[^\W_]+", text))


def context_terms(organism, normalized, rules):
    groups = rules.get(organism, ())
    hits = []
    for group in groups:
        matched = next(
            (term for term in group
             if re.search(r"(?<!\w)" + re.escape(normalize_text(term)) + r"(?:\w*)\b", normalized)),
            None,
        )
        if not matched:
            return []
        hits.append(matched)
    return hits


def analyze_models(problem, language=None):
    use_english = english if language is None else language == "en"
    rules = context_rules_en if use_english else context_rules
    normalized = normalize_text(problem)
    legacy_words = [word.strip(".,!?;:()\"'") for word in problem.lower().split()]
    grouped = {}
    for item in biological_database:
        organism = item["organism"]
        keywords = item.get("en", {}).get("k", []) if use_english else item["keywords"]
        matched = {}
        for keyword in keywords:
            if model_keyword_matches(keyword, legacy_words, normalized):
                matched.setdefault(normalize_text(keyword), keyword)
        matched = set(matched.values())
        context = context_terms(organism, normalized, rules)
        if not matched and not context:
            continue

        group = grouped.setdefault(organism, {
            "total_score": 0, "mechanisms": [], "matched_keywords": set(), "context": set(),
            "all_keywords": set(),
        })
        group["matched_keywords"].update(matched)
        group["context"].update(context)
        group["all_keywords"].update(keywords)
        group["total_score"] += len(matched)
        group["mechanisms"].append(item)

    def rank(entry):
        group = entry[1]
        return (
            any(" " in term for term in group["matched_keywords"]),
            bool(group["context"]),
            group["total_score"],
        )

    return dict(sorted(grouped.items(), key=rank, reverse=True))


def model_reason(group):
    parts = []
    if group["matched_keywords"]:
        parts.append(T("Eşleşen ifadeler ", "Matched terms: ") + ", ".join(sorted(group["matched_keywords"])))
    if group["context"]:
        parts.append(T("Birlikte görülen problem ipuçları ", "Problem cues found together: ") + ", ".join(sorted(group["context"])))
    return ". ".join(parts)


def csv_bytes(fields, rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for row in rows:
        writer.writerow({
            key: "'" + value if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")) else value
            for key, value in row.items()
        })
    return ("﻿" + output.getvalue()).encode("utf-8")


def problem_category_hits(problem):
    categories = problem_categories_en if english else problem_categories
    problem_lower = problem.replace("I", "ı").replace("İ", "i").lower() if not english else problem.lower()
    words = [word.strip(".,!?;:()\"'") for word in problem_lower.split()]
    results = []
    for category, keywords in categories.items():
        score = 0
        for keyword in keywords:
            stem = keyword[:-1] + "c" if keyword.endswith("ç") else keyword
            if any(word == keyword or (len(keyword) >= 4 and word.startswith((keyword, stem))) for word in words):
                score += 1
        if score:
            results.append((score, category))
    return results


def render_discovery():
    st.header(T("Biyolojik modelleri keşfet", "Explore biological models"))
    st.caption(T(f"Katalogda {len({i['organism'] for i in biological_database})} biyolojik model var.",
                 f"The catalogue holds {len({i['organism'] for i in biological_database})} biological models."))
    query = normalize_text(st.text_input(T("Model, mekanizma veya işlev ara", "Search by model, mechanism or function")))
    categories = sorted(set(model_categories.values()), key=category_name)
    options = ["__all__", *categories, "Kategorisi girilmemiş"]
    selected = st.selectbox(
        T("Uygulama alanı", "Application area"), options,
        format_func=lambda c: T("Tümü", "All") if c == "__all__" else category_name(c),
    )
    by_name = {}
    for item in biological_database:
        organism = item["organism"]
        category = model_categories.get(organism, "Kategorisi girilmemiş")
        if selected not in ("__all__", category):
            continue
        en = item.get("en", {})
        text = normalize_text(" ".join([
            organism, category, item["mechanism"], item["solution"], *item["keywords"],
            en.get("n", ""), CATEGORY_EN.get(category, ""), en.get("m", ""), en.get("s", ""), *en.get("k", []),
        ]))
        if all(term in text for term in query.split()):
            by_name.setdefault(organism, []).append(item)

    st.caption(T(f"{len(by_name)} model", f"{len(by_name)} models"))
    page_size = 20
    page_count = (len(by_name) + page_size - 1) // page_size
    page = st.selectbox(T("Katalog sayfası", "Catalogue page"), list(range(1, page_count + 1))) if page_count > 1 else 1
    start = (page - 1) * page_size
    ordered = sorted(by_name.items(), key=lambda entry: normalize_text(model_name(entry[0])))
    for organism, items in ordered[start:start + page_size]:
        category = model_categories.get(organism)
        label = model_name(organism) + (f"  ·  {category_name(category)}" if category else "")
        with st.expander(label):
            for item in items:
                st.write(T("**Doğal mekanizma:**", "**Natural mechanism:**"), field(item, "mechanism"))
                st.write(T("**Teknik çözüm önerisi:**", "**Proposed technical solution:**"), field(item, "solution"))
                if field(item, "pilot_test"):
                    st.write(T("**İlk deneme:**", "**First test:**"), field(item, "pilot_test"))
            show_scientific_evidence(organism, heading=False)


pilot_cases = {
    "Ambalaj darbe testi": ("Lif kabağının gözenekli iskeleti", "Tepe ivme", "g", False),
    "Hafif kafes burkulma testi": ("Derin deniz cam süngerinin çapraz kafesi", "Burkulma yükü", "N", True),
    "Hassas robot kavrama testi": ("Deniz hıyarının değişken sertlikteki dokusu", "Hasarlı ürün oranı", "%", False),
}
PILOT_EN = {
    "Kendi denemem": "My own test",
    "Ambalaj darbe testi": "Packaging drop test",
    "Hafif kafes burkulma testi": "Lightweight lattice buckling test",
    "Hassas robot kavrama testi": "Delicate robot gripping test",
    "Tepe ivme": "Peak acceleration",
    "Burkulma yükü": "Buckling load",
    "Hasarlı ürün oranı": "Damaged product rate",
}


def pilot_change(baseline, candidate, higher_is_better):
    difference = candidate - baseline
    benefit = difference if higher_is_better else -difference
    return difference, benefit / abs(baseline) * 100 if baseline else None


def render_pilot():
    st.header(T("İşletme pilotu ve ölçüm", "Business pilot and measurement"))
    st.write(T("Mevcut tasarımınızı biyolojik modelden esinlenen deneme tasarımıyla karşılaştırın ve sonucu kaydedin.",
               "Compare your current design with a test design inspired by a biological model, and record the result."))
    tr_label = lambda key: PILOT_EN.get(key, key) if english else key
    case = st.selectbox(T("Pilot senaryosu", "Pilot scenario"), ["Kendi denemem", *pilot_cases], format_func=tr_label)
    if case in pilot_cases:
        model, metric, unit, higher = pilot_cases[case]
        st.write(T("**Biyolojik model**", "**Biological model**"), model_name(model))
        item = next(item for item in biological_database if item["organism"] == model)
        st.write(T("**Deneme planı**", "**Test plan**"), field(item, "pilot_test"))
        metric = tr_label(metric)
    else:
        model = st.selectbox(T("Biyolojik model", "Biological model"),
                             sorted({item["organism"] for item in biological_database}, key=lambda o: normalize_text(model_name(o))),
                             format_func=model_name)
        metric, unit, higher = "", "", False

    lower_label, higher_label = T("Daha düşük değer", "Lower value"), T("Daha yüksek değer", "Higher value")
    with st.form(f"pilot_{case}_{english}"):
        case_id = st.text_input(T("Vaka kodu", "Case ID"), placeholder=T("Örn. PILOT-001", "e.g. PILOT-001"))
        measure = st.text_input(T("Gösterge", "Indicator"), value=metric)
        measure_unit = st.text_input(T("Ölçü birimi", "Unit"), value=unit)
        baseline = st.number_input(T("Mevcut tasarımın ölçümü", "Current design measurement"), value=None)
        candidate = st.number_input(T("Deneme tasarımının ölçümü", "Test design measurement"), value=None)
        direction = st.selectbox(T("Hedef", "Goal"), [lower_label, higher_label], index=int(higher))
        conditions = st.text_area(T("Karşılaştırma koşulları, tekrar sayısı ve gözlemler",
                                    "Test conditions, number of repeats and observations"))
        submitted = st.form_submit_button(T("Sonucu hesapla", "Calculate result"))
    if submitted:
        if baseline is None or candidate is None or not all(
            value.strip() for value in (case_id, measure, measure_unit)
        ):
            st.warning(T("Vaka kodunu, göstergeyi, ölçü birimini ve iki ölçümü girin.",
                         "Enter the case ID, indicator, unit and both measurements."))
            return
        difference, benefit = pilot_change(baseline, candidate, direction == higher_label)
        if english:
            row = dict(natureos_version=NATUREOS_VERSION, case=case_id, model=model_name(model), indicator=measure,
                       unit=measure_unit, current=baseline, test=candidate, difference=difference, goal=direction,
                       change_toward_goal_percent=benefit, conditions=conditions)
        else:
            row = dict(natureos_surumu=NATUREOS_VERSION, vaka=case_id, model=model, gosterge=measure, birim=measure_unit,
                       mevcut=baseline, deneme=candidate, fark=difference, hedef=direction,
                       hedef_yonunde_degisim_yuzde=benefit, kosullar=conditions)
        st.session_state["pilot_result"] = (case, english, row, difference, benefit, measure_unit)
    saved = st.session_state.get("pilot_result")
    if saved and saved[0] == case and saved[1] == english:
        _, _, row, difference, benefit, measure_unit = saved
        st.write(T("**Ölçüm farkı**", "**Measured difference**"), f"{difference:+.3g} {measure_unit}")
        if benefit is None:
            st.caption(T("Başlangıç değeri sıfır olduğunda yüzde değişim hesaplanamaz.",
                         "Percentage change cannot be calculated when the baseline is zero."))
        else:
            st.caption(T(f"Hedef yönünde değişim %{benefit:+.2f}", f"Change toward the goal: {benefit:+.2f}%"))
        st.download_button(T("Vaka kaydını CSV olarak indir", "Download case record as CSV"),
                           csv_bytes(row.keys(), [row]), "natureos_pilot.csv", "text/csv")


def evaluate_cases(rows):
    known_models = {item["organism"] for item in biological_database}
    results = []
    for index, row in enumerate(rows, 1):
        problem = (row.get("problem") or "").strip()
        expected = {(value.strip()) for value in (row.get("expected_models") or "").split("|") if value.strip()}
        if not problem or not expected:
            raise ValueError(f"{index}. vaka için problem ve beklenen model girilmeli.")
        unknown = expected - known_models - {"NO_MATCH"}
        if unknown:
            raise ValueError(f"{index}. vakada tanınmayan model: {', '.join(sorted(unknown))}")
        if "NO_MATCH" in expected and len(expected) > 1:
            raise ValueError(f"{index}. vakada NO_MATCH tek başına kullanılmalı.")

        ranked = list(analyze_models(problem, language="tr"))
        no_match = expected == {"NO_MATCH"}
        results.append({
            "natureos_version": NATUREOS_VERSION,
            "case_id": (row.get("case_id") or str(index)).strip(),
            "problem": problem,
            "expected_models": " | ".join(sorted(expected)),
            "ranked_models": " | ".join(ranked),
            "top_1": (not ranked if no_match else bool(expected.intersection(ranked[:1]))),
            "top_3": (not ranked if no_match else bool(expected.intersection(ranked[:3]))),
            "no_result": not ranked,
            "irrelevant_top_3": sum(model not in expected for model in ranked[:3]),
        })
    return results



# ---------------------------------------------------------------------------
# Enriched access layer (version 2.5.0)
# A record keeps its original keywords, phrases and contextual rules. Two further
# access points are derived automatically: (1) word stems taken from the record's
# keywords and proposed application, and (2) function tags from a small controlled
# vocabulary of functions. Matches found only through these access points are shown
# as weak matches, after all original matches.
# ---------------------------------------------------------------------------
import math

STEM_LENGTH = 5
WEAK_LIMIT = 5
WEAK_THRESHOLD = 2.5
FUNCTION_WEIGHT = 1.5

STOPWORDS = {
    "tr": set(normalize_text(
        "ve ile için bir bu şu o da de ki mi mı mu mü gibi daha çok az en her hiç ama fakat veya ya "
        "olan olarak olur olması oluyor olmalı olsun var yok gibi kadar sonra önce aynı farklı eş "
        "istiyorum istiyoruz isteriz gerek gerekiyor lazım biz bizim sizin onun kendi yeni sabit "
        "ölçün ölçmek ölçüm karşılaştırın karşılaştırma deneme prototip numune örnek tasarım sistem "
        "biyomimetik yüzey yapı çalışıyor çalışma çalışan yapabiliriz yapmak yapıyor ne nasıl neden çıkarıyor "
        "azaltmak azalt artırmak artır sağlamak sağlar kullanmak kullanılan hızlı hızla çabuk").split())
    | {"altinda", "uzerinde", "icinde", "arasinda", "boyunca", "sirasinda", "zaman", "durum"},
    "en": set(normalize_text(
        "the a an and or of to in on at for with by from into is are was were be been being it its "
        "this that these those as than then so too very more most less our we you they their my "
        "want need must should can could would will not no yes same different new fixed equal "
        "measure measured compare comparing test tests prototype sample samples design system "
        "biomimetic surface structure using use used under over during make makes much many too "
        "reduce increase improve quickly fast work works working").split()),
}

# Controlled vocabulary of functions. Each function has stem triggers in both languages.
FUNCTIONS = {
    "separate particles": (["ayir", "suz", "filtr", "parcac", "partik", "tikan", "elek", "aritm"],
                           ["separ", "filte", "sieve", "parti", "clog", "purif", "strai"]),
    "reduce noise": (["gurul", "ses$", "sesi", "sesl", "sessi", "akust", "titre", "ugult"],
                     ["noise", "noisy", "sound", "quiet", "silen", "acous", "vibra"]),
    "reduce drag": (["surtu", "surukl", "diren", "aerod", "hidrod"],
                    ["drag$", "frict", "aerod", "hydrod", "strea"]),
    "regulate temperature": (["sogut", "isi$", "isin", "isit", "sicak", "serin", "terma", "yalit"],
                             ["cool", "heat", "therm", "tempe", "insul", "overh"]),
    "ventilate": (["havala", "nefes"],
                  ["venti", "airfl"]),
    "adhere": (["yapis", "tutun", "baglan"],
               ["adhes", "stick", "attac", "bond$", "glue"]),
    "keep clean": (["kir$", "kirli", "kirle", "temiz", "biyof", "leke", "buzla", "hijye"],
                   ["dirt", "clean", "fouli", "biofi", "stain", "icing", "hygie"]),
    "grip": (["kavra", "tutuc", "tutma", "pens"],
             ["grip", "grasp", "hold$", "clamp"]),
    "absorb impact": (["darbe", "carp", "catl", "kiril", "ezil", "eziy", "ezer", "hasar", "sok$"],
                      ["impac", "shock", "crack", "break", "crush", "damag", "drop$", "dropp"]),
    "strengthen lightly": (["hafif", "dayan", "mukav", "burku", "sertl", "rijit", "kafes"],
                           ["lightw", "stren", "stiff", "buckl", "latti", "tough"]),
    "sense": (["algil", "senso", "tespi", "alarm", "sinya"],
              ["sens", "detec", "alarm", "signa", "monit"]),
    "harvest water": (["nem$", "nemi", "neml", "sis$", "yogus", "su top", "damla"],
                      ["humid", "fog$", "conde", "harve", "dropl", "mist$"]),
    "manage wetting": (["islan", "su it", "sizdi", "sizin", "geciri"],
                       ["wet$", "wetti", "repel", "waterp", "leak", "seep", "hydrop"]),
    "control light": (["yansi", "parla", "isik", "renk", "opti", "gorun"],
                      ["refle", "glare", "light$", "colou", "color", "optic"]),
    "move": (["hareke", "yuru", "tirma", "yuzm", "ucus", "sicra", "ilerl"],
             ["locom", "walk", "climb", "swim", "fly$", "flyin", "jump", "crawl"]),
    "fold and deploy": (["katla", "acil", "paket", "kivri"],
                        ["fold", "deplo", "unfol"]),
    "navigate": (["rota", "yol$", "navig", "mesaf", "konum"],
                 ["route", "navig", "path$", "dista", "odome"]),
    "self-repair": (["onar", "iyiles"],
                    ["heal", "repai"]),
    "transport fluid": (["pompa", "emis", "sivi", "akisk", "kanal", "dozaj"],
                        ["pump", "sucti", "liqui", "fluid", "chann", "dosin"]),
    "save energy": (["enerj", "verim", "tasar"],
                    ["energ", "effic", "savin"]),
}


def stems(text, language):
    stop = STOPWORDS[language]
    return {word[:STEM_LENGTH] for word in normalize_text(text).split() if len(word) >= 3 and word not in stop}


def function_tags(text, language):
    normalized = " " + normalize_text(text) + " "
    tokens = normalized.split()
    tags = set()
    for name, (tr_terms, en_terms) in FUNCTIONS.items():
        for term in (tr_terms if language == "tr" else en_terms):
            if " " in term:
                hit = f" {term}" in normalized
            elif term.endswith("$"):
                hit = term[:-1] in tokens
            else:
                hit = any(token.startswith(term) for token in tokens)
            if hit:
                tags.add(name)
                break
    return tags


def record_text(item, language, fields):
    en = item.get("en", {})
    parts = []
    if "keywords" in fields:
        parts += item["keywords"] if language == "tr" else en.get("k", [])
    if "application" in fields:
        parts.append(item["solution"] if language == "tr" else en.get("s", ""))
    if "mechanism" in fields:
        parts.append(item["mechanism"] if language == "tr" else en.get("m", ""))
    return " ".join(parts)


# The enriched index uses keywords and the proposed application; mechanism descriptions
# are left out so that they can serve as held-out queries in the evaluation.
ENRICH_FIELDS = ("keywords", "application")
_ENRICHED = {}


def stem_list(text, language):
    stop = STOPWORDS[language]
    return [word[:STEM_LENGTH] for word in normalize_text(text).split() if len(word) >= 3 and word not in stop]


def enriched_index(language, fields=ENRICH_FIELDS):
    key = (language, fields)
    if key not in _ENRICHED:
        by_model = {}
        for item in biological_database:
            entry = by_model.setdefault(item["organism"], {"terms": [], "functions": set(), "items": []})
            text = record_text(item, language, fields)
            entry["terms"] += stem_list(text, language)
            entry["functions"] |= function_tags(text, language)
            entry["items"].append(item)
        n = len(by_model)
        df = {}
        for entry in by_model.values():
            entry["stems"] = set(entry["terms"])
            entry["tf"] = {t: entry["terms"].count(t) for t in entry["stems"]}
            for stem in entry["stems"]:
                df[stem] = df.get(stem, 0) + 1
        idf = {stem: math.log(1 + (n - count + 0.5) / (count + 0.5)) for stem, count in df.items()}
        avg = sum(len(e["terms"]) for e in by_model.values()) / n
        _ENRICHED[key] = (by_model, idf, avg)
    return _ENRICHED[key]


def bm25(entry, query_stems, idf, avg, k1=1.2, b=0.75):
    length = len(entry["terms"])
    return sum(idf[t] * entry["tf"][t] * (k1 + 1) / (entry["tf"][t] + k1 * (1 - b + b * length / avg))
               for t in query_stems if t in entry["tf"])


def weak_matches(problem, language, exclude, use_stems=True, use_functions=True, limit=WEAK_LIMIT):
    """Candidates reached only through derived stems (BM25-weighted) or shared functions."""
    by_model, idf, avg = enriched_index(language)
    query_stems = stems(problem, language)
    query_functions = function_tags(problem, language)
    scored = []
    for index, (organism, entry) in enumerate(by_model.items()):
        if organism in exclude:
            continue
        shared = query_stems & entry["stems"] if use_stems else set()
        functions = query_functions & entry["functions"] if use_functions else set()
        score = (bm25(entry, shared, idf, avg) if shared else 0) + FUNCTION_WEIGHT * len(functions)
        if score >= WEAK_THRESHOLD:
            scored.append((-score, index, organism, shared, functions, entry["items"]))
    scored.sort()
    result = {}
    for neg, _, organism, shared, functions, items in scored[:limit]:
        result[organism] = {
            "total_score": 0, "mechanisms": items, "matched_keywords": set(), "context": set(),
            "all_keywords": set(), "weak": True, "weak_score": -neg,
            "shared_terms": shared, "functions": functions,
        }
    return result


analyze_models_original = analyze_models
RESULT_LIMIT = 8
PHRASE_BONUS, CONTEXT_BONUS, KEYWORD_BONUS = 8.0, 4.0, 1.0


def analyze_models(problem, language=None, mode="hybrid", limit=RESULT_LIMIT):
    """mode: 'original' (index as built); 'tiered' (original matches first, then weak matches);
    'hybrid' (one score combining original matches, BM25 on derived stems and shared functions)."""
    strong = analyze_models_original(problem, language)
    if mode == "original":
        return strong
    lang = "en" if (english if language is None else language == "en") else "tr"
    if mode == "tiered":
        return {**strong, **weak_matches(problem, lang, set(strong))}
    by_model, idf, avg = enriched_index(lang)
    query_stems = stems(problem, lang)
    query_functions = function_tags(problem, lang)
    scored = []
    for index, (organism, entry) in enumerate(by_model.items()):
        shared = query_stems & entry["stems"]
        functions = query_functions & entry["functions"]
        score = (bm25(entry, shared, idf, avg) if shared else 0) + FUNCTION_WEIGHT * len(functions)
        group = strong.get(organism)
        if group:
            score += (PHRASE_BONUS * any(" " in k for k in group["matched_keywords"])
                      + CONTEXT_BONUS * bool(group["context"]) + KEYWORD_BONUS * group["total_score"])
        elif score < WEAK_THRESHOLD:
            continue
        scored.append((-score, index, organism, shared, functions, entry["items"]))
    scored.sort()
    result = {}
    for neg, _, organism, shared, functions, items in scored[:limit]:
        result[organism] = strong.get(organism) or {
            "total_score": 0, "mechanisms": items, "matched_keywords": set(), "context": set(),
            "all_keywords": set(), "weak": True, "weak_score": -neg,
            "shared_terms": shared, "functions": functions,
        }
    return result


def model_reason(group):
    if group.get("weak"):
        parts = []
        if group["functions"]:
            parts.append(T("Ortak işlev ", "Shared function: ") + ", ".join(sorted(group["functions"])))
        if group["shared_terms"]:
            parts.append(T("Ortak kelime kökleri ", "Shared word stems: ") + ", ".join(sorted(group["shared_terms"])))
        return T("Zayıf eşleşme. ", "Weak match. ") + ". ".join(parts)
    parts = []
    if group["matched_keywords"]:
        parts.append(T("Eşleşen ifadeler ", "Matched terms: ") + ", ".join(sorted(group["matched_keywords"])))
    if group["context"]:
        parts.append(T("Birlikte görülen problem ipuçları ", "Problem cues found together: ") + ", ".join(sorted(group["context"])))
    return ". ".join(parts)


def render_evaluation():
    st.header("Makale için eşleştirme değerlendirmesi")
    st.write("Kuralları geliştirmek için kullanılmamış Türkçe problem cümleleri seçin. Uygun modelleri sonuçları görmeden uzman değerlendirmesiyle belirleyin. Birden fazla uygun modeli | ile ayırın. Eşleşme beklenmiyorsa NO_MATCH yazın.")
    with st.expander("Makale için yöntem taslağı"):
        st.markdown(
            "**Amaç.** İşletme problemlerini biyolojik mekanizmalarla eşleştiren "
            "NatureOS prototipinin önerilerini değerlendirmek.\n\n"
            "**Yöntem.** Prototip, sözlükteki problem ifadelerini ve birlikte "
            "görülen problem ipuçlarını eşleştirir. Değerlendirmede kod sürümü, "
            "senaryo seçimi, uzman etiketleme süreci, ilk sıra ve ilk üç isabeti raporlanır. "
            "İşletme denemelerinde ölçüm koşulları ve karşılaştırılan tasarımlar kaydedilir.\n\n"
            "**Yapay zekâ kullanımı.** Python/Streamlit kodu, yazarın belirlediği "
            "işlevsel gereksinimler doğrultusunda OpenAI ChatGPT kullanılarak üretildi ve güncellendi. "
            "Yerel tarayıcı kontrolleri ve araştırma değerlendirmesi yöntem bölümünde belgelenir."
        )
    fields = ("case_id", "problem", "expected_models")
    template = [{"case_id": f"TEST-{index:03d}", "problem": "", "expected_models": ""} for index in range(1, 51)]
    st.download_button("50 vakalık boş şablonu indir", csv_bytes(fields, template), "natureos_degerlendirme.csv", "text/csv")
    names = [{"model": name} for name in sorted({item["organism"] for item in biological_database})]
    st.download_button("Etiketleme için model adlarını indir", csv_bytes(("model",), names), "natureos_model_adlari.csv", "text/csv")
    upload = st.file_uploader("Etiketli CSV dosyası", type=["csv"])
    if upload is None or not st.button("Değerlendirmeyi çalıştır"):
        return
    try:
        data = upload.getvalue().decode("utf-8-sig")
        delimiter = ";" if data.splitlines() and ";" in data.splitlines()[0] else ","
        reader = csv.DictReader(io.StringIO(data), delimiter=delimiter)
        if not set(fields).issubset(reader.fieldnames or []):
            raise ValueError("CSV, case_id, problem ve expected_models sütunlarını içermeli.")
        results = evaluate_cases(reader)
        if not results:
            raise ValueError("CSV en az bir etiketli vaka içermeli.")
    except (ValueError, csv.Error) as error:
        st.error(str(error))
        return
    positive_cases = [row for row in results if row["expected_models"] != "NO_MATCH"]
    negative_cases = [row for row in results if row["expected_models"] == "NO_MATCH"]
    st.write(f"**Toplam vaka sayısı** {len(results)}")
    if positive_cases:
        top_1 = 100 * sum(row["top_1"] for row in positive_cases) / len(positive_cases)
        top_3 = 100 * sum(row["top_3"] for row in positive_cases) / len(positive_cases)
        st.write(f"**Model beklenen vakalar** {len(positive_cases)} · **İlk sırada isabet** %{top_1:.1f} · **İlk üçte isabet** %{top_3:.1f}")
    if negative_cases:
        correctly_unmatched = sum(row["no_result"] for row in negative_cases)
        st.write(f"**Model beklenmeyen vakalar** {len(negative_cases)} · **Doğru biçimde eşleşmesiz** {correctly_unmatched}")
    st.write(f"**Sonuç bulunamayan tüm vakalar** {sum(row['no_result'] for row in results)} · **İlk üçteki ilgisiz öneriler** {sum(row['irrelevant_top_3'] for row in results)}")
    st.dataframe(results, hide_index=True)
    st.download_button("Değerlendirme sonuçlarını indir", csv_bytes(results[0].keys(), results), "natureos_test_sonuclari.csv", "text/csv")


def comparison_status(evidence, key):
    if evidence is None:
        return T("Kaynak kaydı yok", "No source record")
    return T("Doğrulandı", "Validated") if evidence[key] else T("Henüz doğrulanmadı", "Not yet validated")


EXAMPLES = {
    "tr": [
        "İnce filtre hızla tıkanıyor.",
        "Cam kavanozlarımız kargoda birbirine çarpıp çatlıyor.",
        "Robot tutucu hassas parçaları eziyor.",
        "Binalarda soğutma için harcanan enerjiyi azaltmak istiyorum.",
        "Fan çok gürültülü çalışıyor.",
    ],
    "en": [
        "The fine filter clogs quickly.",
        "Our glass jars crack when they hit each other during shipping.",
        "The robot gripper crushes fragile parts.",
        "We want to reduce the energy used to cool our buildings.",
        "The fan is too noisy.",
    ],
}


def render_analysis():
    st.header(T("🔬 Akıllı Problem Analizi", "🔬 Problem analysis"))
    st.write(T(
        "Bir tasarım ya da işletme problemini kendi cümlelerinizle yazın. NatureOS, problemi "
        f"{len({i['organism'] for i in biological_database})} biyolojik modelden oluşan katalogla eşleştirir.",
        "Describe a design or business problem in your own words. NatureOS matches it against a catalogue of "
        f"{len({i['organism'] for i in biological_database})} biological models.",
    ))
    language = "en" if english else "tr"
    own = T("Kendi problemimi yazacağım", "I will write my own problem")
    example = st.selectbox(T("Örnek problem (isteğe bağlı)", "Example problem (optional)"), [own, *EXAMPLES[language]])
    problem = st.text_area(
        T("Çözmek istediğiniz problemi açıklayın:", "Describe the problem you want to solve:"),
        value="" if example == own else example,
        placeholder=T("Örneğin: Binalarda enerji tüketimini azaltmak istiyorum.",
                      "For example: We want to reduce energy use in our buildings."),
        height=130,
        key=f"problem_{language}_{example}",
    )

    if st.button(T("🔍 Problemi Analiz Et", "🔍 Analyse problem"), type="primary"):
        if not problem.strip():
            st.warning(T("Lütfen bir problem yazın.", "Please describe a problem."))
        else:
            st.session_state["analysis"] = (language, problem)

    saved = st.session_state.get("analysis")
    if not saved or saved[0] != language:
        return
    problem = saved[1]
    grouped_results = analyze_models(problem)

    st.subheader(T("📊 NatureOS Analiz Raporu", "📊 NatureOS analysis report"))
    category_results = problem_category_hits(problem)
    existing = {category for _, category in category_results}
    for organism, group in grouped_results.items():
        if group.get("weak"):
            continue
        category = model_categories.get(organism)
        if category and category_name(category) not in existing:
            category_results.append((0, category_name(category)))
            existing.add(category_name(category))
    category_results.sort(reverse=True)

    if category_results:
        st.markdown(T("### 🧭 Problem Kategorileri", "### 🧭 Problem categories"))
        for score, category in category_results:
            if score:
                st.write(f"**{category}** — " + T(f"{score} anahtar kelime eşleşmesi", f"{score} keyword match(es)"))
            else:
                st.write(f"**{category}** — " + T("problem ifadesi eşleşmesi", "matched through a problem phrase"))
    else:
        st.info(T("Problem için henüz bir teknoloji kategorisi belirlenemedi.",
                  "No technology category could be identified for this problem yet."))

    if not grouped_results:
        st.info(T("Bu problem için henüz bir biyolojik eşleşme bulunamadı. Bilgi tabanı geliştirilmeye devam ediyor.",
                  "No biological match was found for this problem yet. The knowledge base is still growing."))
        st.caption(T("Parçayı veya süreci ve gözlediğiniz sorunu birlikte yazın. Örnek: İnce profiller yük altında yana yatıyor.",
                     "Name the part or process together with the problem you observe. Example: The thin frame buckles under load."))
        return

    def coverage(group):
        total = group["all_keywords"]
        return len(group["matched_keywords"]) / len(total) * 100 if total else 0

    n_weak = sum(1 for g in grouped_results.values() if g.get("weak"))
    n_strong = len(grouped_results) - n_weak
    st.success(T(f"{n_strong} güçlü ve {n_weak} zayıf eşleşme bulundu.",
                 f"{n_strong} strong and {n_weak} weak match(es) found."))
    if n_weak:
        st.caption(T("Zayıf eşleşmeler yalnızca ortak kelime kökleri veya ortak işlev üzerinden bulunmuştur; dikkatle değerlendirin.",
                     "Weak matches were found only through shared word stems or a shared function; assess them with care."))

    comparison_data = []
    for organism, group in grouped_results.items():
        evidence = scientific_evidence.get(organism)
        comparison_data.append({
            T("Biyolojik Model", "Biological model"): model_name(organism),
            T("Eşleşme türü", "Match type"): T("Zayıf", "Weak") if group.get("weak") else T("Güçlü", "Strong"),
            T("Uygulama alanı", "Application area"): category_name(model_categories.get(organism, "")) or "—",
            T("Eşleşme Sayısı", "Matches"): group["total_score"],
            T("Kapsama Oranı", "Coverage"): f"{coverage(group):.0f}%" if english else f"%{coverage(group):.0f}",
            T("Problem İpuçları", "Problem cues"): ", ".join(sorted(group["context"])) or "—",
            T("Teknik Doğrulama", "Technical validation"): comparison_status(evidence, "technical_validation"),
            T("İşletme Uygulaması", "Business application"): comparison_status(evidence, "business_validation"),
        })
    st.subheader(T("📊 Biyomimetik Çözüm Karşılaştırma Tablosu", "📊 Comparison of biomimetic solutions"))
    st.dataframe(comparison_data, hide_index=True)
    st.download_button(
        T("📥 Karşılaştırma tablosunu indir (CSV)", "📥 Download comparison table (CSV)"),
        csv_bytes(comparison_data[0].keys(), comparison_data),
        T("NatureOS_Karsilastirma.csv", "NatureOS_Comparison.csv"), "text/csv", key="download_comparison",
    )

    report = [
        T("NATUREOS - BİYOMİMETİK ANALİZ RAPORU", "NATUREOS - BIOMIMETIC ANALYSIS REPORT"), "=" * 45, "",
        T("Problem: ", "Problem: ") + problem, "",
        T("Bulunan biyolojik model sayısı: ", "Biological models found: ") + str(len(grouped_results)), "",
    ]
    for index, (organism, group) in enumerate(grouped_results.items(), 1):
        weak_label = T(" (zayıf eşleşme)", " (weak match)") if group.get("weak") else ""
        with st.expander(T(f"🌿 Biyolojik Model {index}: ", f"🌿 Biological model {index}: ") + model_name(organism) + weak_label,
                         expanded=index <= 3 and not group.get("weak")):
            st.write(T("**Bu model neden önerildi?**", "**Why was this model suggested?**"), model_reason(group))
            if not group.get("weak"):
                st.progress(min(coverage(group) / 100, 1.0))
                st.caption(T(f"Anahtar kelime kapsama oranı: %{coverage(group):.0f}",
                             f"Keyword coverage: {coverage(group):.0f}%"))
            show_scientific_evidence(organism)
            for number, item in enumerate(group["mechanisms"], 1):
                st.markdown(T(f"### Çözüm Kartı {number}", f"### Solution card {number}"))
                st.write(T("**Doğal mekanizma:**", "**Natural mechanism:**"), field(item, "mechanism"))
                st.write(T("**Teknik çözüm önerisi:**", "**Proposed technical solution:**"), field(item, "solution"))
                if field(item, "explanation"):
                    st.write(T("**Bilimsel açıklama:**", "**Scientific explanation:**"), field(item, "explanation"))
                if field(item, "pilot_test"):
                    st.write(T("**İlk deneme ve ölçülecek sonuç**", "**First test and what to measure**"), field(item, "pilot_test"))
                    st.caption(T("Ölçümlerinizi kaydetmek için İşletme pilotu sayfasını kullanabilirsiniz.",
                                 "You can record your measurements on the Business pilot page."))
                st.divider()

        report += [T("BİYOLOJİK MODEL: ", "BIOLOGICAL MODEL: ") + model_name(organism) + weak_label, "-" * 35]
        if not group.get("weak"):
            report.append(T(f"Eşleşen anahtar kelime: {len(group['matched_keywords'])} / {len(group['all_keywords'])}",
                            f"Matched keywords: {len(group['matched_keywords'])} / {len(group['all_keywords'])}"))
        report += [model_reason(group), ""]
        record = scientific_evidence.get(organism)
        if record:
            source_url = record.get("url") or f"https://doi.org/{record['doi']}"
            report.append(T("Bilimsel kaynak: ", "Scientific source: ") + f"{record['title']} ({source_url})")
        for item in group["mechanisms"]:
            report.append(T("Doğal mekanizma: ", "Natural mechanism: ") + field(item, "mechanism"))
            report.append(T("Teknik çözüm: ", "Technical solution: ") + field(item, "solution"))
            if field(item, "explanation"):
                report.append(T("Açıklama: ", "Explanation: ") + field(item, "explanation"))
            if field(item, "pilot_test"):
                report.append(T("İlk deneme: ", "First test: ") + field(item, "pilot_test"))
            report.append("")
    report.append(T(
        "Not: Bu rapor otomatik anahtar kelime eşleştirmesiyle oluşturulmuştur. Teknik öneriler bilimsel olarak doğrulanmalıdır.",
        "Note: This report was produced by automatic keyword matching. Technical suggestions must be validated scientifically.",
    ))
    st.subheader(T("📄 Analiz Raporunu İndir", "📄 Download the analysis report"))
    st.download_button(
        T("📥 Raporu indir (TXT)", "📥 Download report (TXT)"), "\n".join(report).encode("utf-8"),
        T("NatureOS_Analiz_Raporu.txt", "NatureOS_Analysis_Report.txt"), "text/plain", key="download_report",
    )


def render_evidence_centre():
    st.header(T("Bilimsel Kanıt ve Kaynak Merkezi", "Scientific evidence and sources"))
    choice = st.selectbox(
        T("Kaynağını görmek istediğiniz modeli seçin", "Choose a model to see its source"),
        ["__none__", *sorted(scientific_evidence, key=lambda o: normalize_text(model_name(o)))],
        format_func=lambda o: T("Model seçin", "Choose a model") if o == "__none__" else model_name(o),
    )
    if choice in scientific_evidence:
        show_scientific_evidence(choice, heading=False)


def render_paid_pilot():
    st.header(T("Ücretli kurumsal pilot", "Paid corporate pilot"))
    st.write(T(
        "İşletmenizin bir tasarım problemini birlikte ele alalım. Ayşe Meriç Yazıcı, NatureOS önerilerini "
        "değerlendirerek işletmenize özel bir rapor ve ilk deneme planı hazırlar.",
        "Bring us a design challenge from your business. Ayşe Meriç Yazıcı will review NatureOS recommendations "
        "and prepare a tailored report and initial test plan.",
    ))
    st.write(T("Kapsam ve fiyat, görüşme sonrasında teklif olarak paylaşılır.",
               "Scope and pricing are provided in a proposal after the initial discussion."))
    label = T("Pilot için e-posta gönder", "Email us about a pilot")
    subject = T("NatureOS%20kurumsal%20pilot", "NatureOS%20corporate%20pilot")
    st.markdown(f"[{label}](mailto:{CONTACT_EMAIL}?subject={subject})")


PAGES = {
    "analysis": (("Problem analizi", "Problem analysis"), render_analysis),
    "discovery": (("Model keşfi", "Model catalogue"), render_discovery),
    "pilot": (("İşletme pilotu", "Business pilot"), render_pilot),
    "evidence": (("Bilimsel kaynaklar", "Scientific sources"), render_evidence_centre),
    "paid": (("Ücretli kurumsal pilot", "Paid corporate pilot"), render_paid_pilot),
}
if research_mode:
    PAGES["evaluation"] = (("Makale değerlendirmesi", "Paper evaluation (TR)"), render_evaluation)

page = st.sidebar.radio(
    "NatureOS", list(PAGES), format_func=lambda key: PAGES[key][0][1 if english else 0], key="page",
)
PAGES[page][1]()

st.markdown(
    f'<footer class="natureos-footer"><p>NatureOS {NATUREOS_VERSION} · '
    f'{T("İletişim", "Contact")} <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>'
    f'<p>{T("Öneriler otomatik eşleştirmeyle üretilir; uygulamadan önce test edilmelidir. Her hakkı saklıdır.", "Suggestions are produced by automatic matching and must be tested before use. All rights reserved.")}</p></footer>',
    unsafe_allow_html=True,
)

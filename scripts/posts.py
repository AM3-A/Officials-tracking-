"""Arabic post titles. Titles are built from known parts; anything unknown returns None and stays in English."""
import re

def _table(text):
    out = {}
    for line in text.strip().splitlines():
        for item in line.split(" ; "):
            en, ar = item.split("=")
            for k in en.split("/"):
                out[k.strip()] = ar.strip()
    return out


# adjective: masculine | feminine (also used with plurals of things)
ADJ = {k: v.split("|") for k, v in _table("""
national=الوطني|الوطنية ; social=الاجتماعي|الاجتماعية ; economic=الاقتصادي|الاقتصادية ; public=العام|العامة ; local=المحلي|المحلية
rural=الريفي|الريفية ; urban=الحضري|الحضرية ; digital=الرقمي|الرقمية ; foreign=الخارجي|الخارجية ; international/intl=الدولي|الدولية
internal/domestic=الداخلي|الداخلية ; cultural=الثقافي|الثقافية ; scientific=العلمي|العلمية ; technical=الفني|الفنية ; vocational/professional=المهني|المهنية
natural=الطبيعي|الطبيعية ; marine/maritime=البحري|البحرية ; regional=الإقليمي|الإقليمية ; agricultural=الزراعي|الزراعية ; industrial=الصناعي|الصناعية
religious=الديني|الدينية ; administrative=الإداري|الإدارية ; parliamentary=البرلماني|البرلمانية ; political=السياسي|السياسية ; legal=القانوني|القانونية
constitutional=الدستوري|الدستورية ; financial=المالي|المالية ; human=البشري|البشرية ; environmental=البيئي|البيئية ; sustainable=المستدام|المستدامة
renewable=المتجدد|المتجددة ; strategic=الاستراتيجي|الاستراتيجية ; civil=المدني|المدنية ; military=العسكري|العسكرية ; african=الأفريقي|الأفريقية
european=الأوروبي|الأوروبية ; islamic=الإسلامي|الإسلامية ; external=الخارجي|الخارجية ; judicial=القضائي|القضائية ; higher/tertiary=العالي|العالية
secondary=الثانوي|الثانوية ; primary/elementary=الابتدائي|الابتدائية ; basic=الأساسي|الأساسية ; technological=التقني|التقنية ; creative=الإبداعي|الإبداعية
medical=الطبي|الطبية ; federal=الاتحادي|الاتحادية ; territorial=الإقليمي|الإقليمية ; institutional=المؤسسي|المؤسسية ; traditional=التقليدي|التقليدية
ecological=البيئي|البيئية ; numerical=الرقمي|الرقمية ; historic/historical=التاريخي|التاريخية ; commercial=التجاري|التجارية ; private=الخاص|الخاصة
small=الصغير|الصغيرة ; consumer=الاستهلاكي|الاستهلاكية ; humanitarian=الإنساني|الإنسانية ; general=العام|العامة ; indigenous=الأصلي|الأصلية ; ethnic=العرقي|العرقية
nuclear=النووي|النووية ; atomic=الذري|الذرية ; blue=الأزرق|الزرقاء ; green=الأخضر|الخضراء ; strategic=الاستراتيجي|الاستراتيجية ; inclusive=الشامل|الشاملة
universal=الشامل|الشاملة ; democratic=الديمقراطي|الديمقراطية ; peaceful=السلمي|السلمية ; geological=الجيولوجي|الجيولوجية ; coastal=الساحلي|الساحلية ; integrated=المتكامل|المتكاملة
multicultural=متعدد الثقافات|متعددة الثقافات ; ecclesiastical=الكنسي|الكنسية ; metropolitan=الحضري|الحضرية ; provincial=الإقليمي|الإقليمية ; presidential=الرئاسي|الرئاسية ; special=الخاص|الخاصة
""").items()}
# noun: with article | gender
NOUN = {k: v.split("|") for k, v in _table("""
affairs=الشؤون|f ; development=التنمية|f ; resources=الموارد|f ; security=الأمن|m ; education=التعليم|m ; training=التدريب|m ; planning=التخطيط|m
services/service=الخدمات|f ; policy/policies=السياسات|f ; protection=الحماية|f ; relations=العلاقات|f ; administration=الإدارة|f ; works=الأشغال|f ; trade=التجارة|f
economy=الاقتصاد|m ; transformation=التحول|m ; energy/energies=الطاقة|f ; heritage=التراث|m ; cooperation=التعاون|m ; integration=التكامل|m ; reform/reforms=الإصلاح|m
research=البحث|m ; health=الصحة|f ; safety=السلامة|f ; government=الحكم|m ; governance=الحوكمة|f ; institutions=المؤسسات|f ; enterprises/companies=المؤسسات|f
industry/industries=الصناعات|f ; transport/transportation=النقل|m ; communication/communications=الاتصالات|f ; media=الإعلام|m ; commerce=التجارة|f ; law=القانون|m
solidarity=التضامن|m ; cohesion=التماسك|m ; welfare=الرعاية|f ; action=العمل|m ; inclusion=الشمول|m ; dialogue=الحوار|m ; justice=العدالة|f ; insurance=التأمين|m
investment/investments=الاستثمار|m ; infrastructure=البنية التحتية|f ; communities/community=المجتمعات|f ; authorities=السلطات|f ; market/markets=السوق|f ; innovation=الابتكار|m
technology/technologies=التقنية|f ; growth=النمو|m ; sector=القطاع|m ; land/lands=الأراضي|f ; water=المياه|f ; areas=المناطق|f ; peoples/people=الشعوب|f ; housing=الإسكان|m
projects=المشاريع|f ; defense/defence=الدفاع|m ; order=النظام|m ; finance/finances=المالية|f ; property=الممتلكات|f ; function=الوظيفة|f ; participation=المشاركة|f ; council=المجلس|m
transition=التحول|m ; monitoring=الرصد|m ; environment=البيئة|f ; aviation=الطيران|m ; tourism=السياحة|f ; art/arts=الفنون|f ; organizations=المنظمات|f ; matters=الشؤون|f
statistics=الإحصاء|m ; minorities=الأقليات|f ; hygiene=النظافة|f ; utilities=المرافق|f ; coordination=التنسيق|m ; unity=الوحدة|f ; employment=التوظيف|m ; sovereignty=السيادة|f ; skills=المهارات|f
fisheries=مصايد الأسماك|f ; parks=المتنزهات|f ; revenue/revenues=الإيرادات|f ; assets=الأصول|f ; identity=الهوية|f ; culture=الثقافة|f ; care=الرعاية|f ; engagement=التواصل|m
""").items()}
# fixed phrases: always with the article (or already definite)
PHRASE = _table("""
finance/finances=المالية ; health=الصحة ; justice=العدل ; foreign affairs/foreign/external affairs/foreign relations/external relations=الخارجية ; agriculture=الزراعة ; culture=الثقافة
education=التعليم ; environment=البيئة ; tourism=السياحة ; energy=الطاقة ; labor/labour/work=العمل ; defense/defence/national defense/national defence=الدفاع ; sports/sport=الرياضة ; industry/industries=الصناعة
transport/transportation/transportations=النقل ; youth=الشباب ; interior/internal affairs/home affairs/internal/home=الداخلية ; housing=الإسكان ; economy=الاقتصاد ; fisheries/fishing/fishery=الثروة السمكية ; science/sciences=العلوم
trade/commerce=التجارة ; infrastructure/infrastructures=البنية التحتية ; higher education=التعليم العالي ; public works=الأشغال العامة ; innovation/innovations=الابتكار ; technology/technologies=التقنية ; communications/communication/telecommunications/telecommunication=الاتصالات
information=الإعلام ; employment/jobs=التوظيف ; planning=التخطيط ; central bank=البنك المركزي ; social security/social insurance=الضمان الاجتماعي ; family/families=الأسرة ; arts/art=الفنون ; women/woman=المرأة ; livestock/animal husbandry/animal resources=الثروة الحيوانية
local government/local governments/local self-government/self-government=الحكم المحلي ; mines/mining/mining industries=التعدين ; water/waters=المياه ; development=التنمية ; forestry/forests/forest=الغابات ; public service/civil service/public function=الخدمة المدنية ; investment/investments=الاستثمار
scientific research/research=البحث العلمي ; climate change=التغير المناخي ; climate/climate action=المناخ ; construction=التشييد ; lands/land=الأراضي ; children/child=الطفولة ; urban planning/urbanism/town planning=التخطيط العمراني ; human rights=حقوق الإنسان ; immigration=الهجرة ; food=الغذاء
civil aviation/aviation=الطيران المدني ; security=الأمن ; works=الأشغال ; public health=الصحة العامة ; national security=الأمن الوطني ; petroleum/oil/hydrocarbons=النفط ; gas=الغاز ; religious affairs/religion/religions/worship=الشؤون الدينية ; information technology/information technologies/information & communications technology=تقنية المعلومات
public security=الأمن العام ; parliamentary affairs/relations with parliament/parliamentary relations/parliament relations/relations with the parliament=شؤون البرلمان ; decentralization/decentralisation=اللامركزية ; gender/gender affairs/gender issues=شؤون النوع الاجتماعي ; gender equality/equality=المساواة ; budget/public accounts=الميزانية ; solidarity=التضامن ; heritage=التراث ; digital transformation/digitalization/digitization/digitalisation/digital transition=التحول الرقمي
cooperation=التعاون ; sanitation=الصرف الصحي ; media=الإعلام ; irrigation=الري ; police=الشرطة ; presidency=الرئاسة ; mineral resources/minerals=الثروة المعدنية ; cooperatives=التعاونيات ; entrepreneurship/entrepreneurs=ريادة الأعمال ; population=السكان ; handicrafts/crafts/handicraft/craft industry=الحرف اليدوية
territorial administration/local administration/territorial development=الإدارة المحلية ; posts/post/postal services=البريد ; european affairs/europe=الشؤون الأوروبية ; food security=الأمن الغذائي ; wellness/wellbeing/well-being=جودة الحياة ; migration=الهجرة ; public utilities/utilities=المرافق العامة ; cabinet of ministers/cabinet/council of ministers/cabinet affairs=مجلس الوزراء
blue economy=الاقتصاد الأزرق ; electricity/power=الكهرباء ; veterans affairs/veterans/war veterans/veterans' affairs/veterans’ affairs=شؤون المحاربين القدامى ; disaster management/disaster risk reduction/disaster risk management/disaster preparedness=إدارة الكوارث ; law=الشؤون القانونية ; administration=الإدارة ; government spokesperson/spokesperson of the government/government spokesman=المتحدث باسم الحكومة ; artificial intelligence/ai=الذكاء الاصطناعي
ecology=البيئة ; consumer affairs/consumer protection=حماية المستهلك ; geology=الجيولوجيا ; human resources=الموارد البشرية ; treasury=الخزانة ; diaspora/diaspora affairs/expatriates/expatriate affairs/emigrants=شؤون المغتربين ; business/enterprise/enterprises/business affairs=الأعمال ; integration=الاندماج ; ecological transition/energy transition=التحول البيئي ; governance=الحوكمة
logistics=الخدمات اللوجستية ; civic education/citizenship/citizenship education=المواطنة ; recreation/leisure=الترفيه ; training/professional training/vocational training=التدريب المهني ; mobility=التنقل ; emergency situations/emergencies/emergency management/emergency=إدارة الطوارئ ; correctional services/corrections/prisons/correctional facilities=السجون والإصلاح ; ports/port affairs=الموانئ ; revenue=الإيرادات
equipment=التجهيز ; meteorology=الأرصاد الجوية ; administrative reform/administration reform/modernization of the administration=الإصلاح الإداري ; highways/roads/roads & bridges=الطرق ; nature/nature conservation=حماية الطبيعة ; cities/city/city affairs=المدن ; disability/persons with disabilities/people with disabilities/disabilities/disabled persons=ذوي الإعاقة ; skills=المهارات ; small business/small businesses/small enterprises=المنشآت الصغيرة
railways/railway/rail=السكك الحديدية ; external trade/foreign trade/international trade/overseas trade=التجارة الخارجية ; coordination=التنسيق ; humanitarian affairs/humanitarian action=الشؤون الإنسانية ; prevention=الوقاية ; audit=المراجعة ; customs=الجمارك ; supply/supplies=التموين ; hydraulics=الموارد المائية ; literacy=محو الأمية ; demography=الشؤون السكانية ; peace=السلام
rural=الشؤون الريفية ; nutrition=التغذية ; survey/surveys=المساحة ; intelligence=الاستخبارات ; statistics=الإحصاء ; domestic trade/internal trade=التجارة الداخلية ; seniors/elderly/senior citizens/the elderly/older persons=كبار السن ; resources=الموارد ; broadcasting=البث ; architecture=العمارة ; asylum/refugees/refugee affairs=شؤون اللاجئين ; pensions=المعاشات ; human development=التنمية البشرية
wildlife=الحياة الفطرية ; state property/state properties/state domains=أملاك الدولة ; francophonie=الفرنكوفونية ; industrialization/industrialisation=التصنيع ; armed forces=القوات المسلحة ; sea/oceans/ocean/maritime/maritime affairs/marine affairs=الشؤون البحرية ; human settlements/habitat=الإسكان ; universal health coverage=التغطية الصحية الشاملة ; public enterprises/state enterprises/state-owned enterprises/parastatals/public companies=المؤسسات العامة
social justice=العدالة الاجتماعية ; poverty alleviation/poverty reduction/poverty eradication/fight against poverty=مكافحة الفقر ; space/space affairs=الفضاء ; digital/digital affairs/digital technology/digital technologies=الشؤون الرقمية ; equal opportunity/equal opportunities=تكافؤ الفرص ; endowments/awqaf/endowments (awqaf)/awqaf (endowments)/religious endowments/habous=الأوقاف ; displaced persons/internally displaced persons/displaced affairs=شؤون النازحين
territories/regions/regional affairs/provinces/regional development=التنمية الإقليمية ; textiles/textile industry=المنسوجات ; relief=الإغاثة ; shipping=الملاحة ; informatization/informatics=المعلوماتية ; national bank=البنك الوطني ; modernization=التحديث ; constitution=الشؤون الدستورية ; urban renewal=التجديد الحضري ; solid waste management/waste management=إدارة النفايات ; hajj/haj/pilgrimage=الحج ; umrah=العمرة ; water resources/water resource=الموارد المائية
population/population affairs=شؤون السكان ; quality of life=جودة الحياة ; sustainability=الاستدامة ; sustainable development=التنمية المستدامة ; social affairs=الشؤون الاجتماعية ; economic affairs/economics=الشؤون الاقتصادية ; international cooperation=التعاون الدولي ; international development/development cooperation/overseas development=التعاون الإنمائي ; public administration=الإدارة العامة ; legal affairs=الشؤون القانونية ; social welfare=الرعاية الاجتماعية
social protection=الحماية الاجتماعية ; food sovereignty/food production=الأمن الغذائي ; food industry/food industries/agro-industry/agribusiness/agro-processing=الصناعات الغذائية ; land management/land use/spatial planning/physical planning/territorial planning/land planning/land use planning=تخطيط الأراضي ; land reform/agrarian reform=الإصلاح الزراعي ; land affairs/state lands=شؤون الأراضي ; creative economy/creative industries/orange economy=الصناعات الإبداعية
keeper of the seals/keeper of seals=حافظ الأختام ; attorney general=النائب العام ; government=الحكومة ; antiquities=الآثار ; tourism & antiquities=السياحة والآثار ; music=الموسيقى ; national guard=الحرس الوطني ; royal office=المكتب السلطاني ; municipalities/municipal affairs=الشؤون البلدية ; islamic affairs=الشؤون الإسلامية ; guidance=الإرشاد ; call=الدعوة
pharmaceutical industry/pharmaceuticals=الصناعات الدوائية ; startups=الشركات الناشئة ; knowledge economy=اقتصاد المعرفة ; micro enterprises/microenterprises/micro=المنشآت متناهية الصغر ; medium enterprises/medium-sized enterprises/small enterprises/small & medium enterprises/smes/medium business=المنشآت الصغيرة والمتوسطة ; special duties/special affairs/special tasks/special assignments/special projects=المهام الخاصة ; indigenous affairs/indigenous peoples/first nations/indigenous people=شؤون الشعوب الأصلية
national unity/national cohesion/social cohesion/cohesion=التماسك الوطني ; reconciliation/national reconciliation=المصالحة الوطنية ; ethics/integrity/anti-corruption/good governance=النزاهة ; e-governance/e-government/electronic government/digital government=الحكومة الرقمية ; cybersecurity/cyber security=الأمن السيبراني ; ict/information & communication technology/communications technology/communication technology/communication technologies/information & communication technologies/new technologies=تقنية الاتصالات
government communication=الاتصال الحكومي ; political affairs=الشؤون السياسية ; political development=التنمية السياسية ; strategic planning=التخطيط الاستراتيجي ; privatization=التخصيص ; competitiveness=التنافسية ; tolerance=التسامح ; coexistence=التعايش ; future=المستقبل ; advanced technology=التقنية المتقدمة ; land reclamation=استصلاح الأراضي ; military production/defense production/defense industry/defense industries=الإنتاج الحربي ; shura council=مجلس الشورى
house of representatives=مجلس النواب ; reconstruction=إعادة الإعمار ; islands=الجزر ; outer islands=الجزر النائية ; environmental protection/environment protection=حماية البيئة ; urban development=التنمية الحضرية ; public service reform/public sector reform/state reform=إصلاح القطاع العام ; communities/community affairs/community=شؤون المجتمع ; community development/community empowerment/community services=تنمية المجتمع ; social development=التنمية الاجتماعية
homeland security=الأمن الداخلي ; national economy=الاقتصاد الوطني ; economic development=التنمية الاقتصادية ; citizens abroad/nationals abroad/overseas employment=شؤون المواطنين في الخارج ; drug control/narcotics control/drug prevention=مكافحة المخدرات ; border management/border control/borders/border security=إدارة الحدود ; plantation industries/plantations/plantation=المزارع ; commodities=السلع ; irrigation & water resources=الري والموارد المائية ; dairy=الألبان
jute=الجوت ; steel=الصلب ; coal=الفحم ; chemicals=الكيماويات ; fertilizers=الأسمدة ; drinking water=مياه الشرب ; public distribution=التوزيع العام ; corporate affairs=شؤون الشركات ; minority affairs/minorities/national minorities=شؤون الأقليات ; tribal affairs=شؤون القبائل ; hygiene/public hygiene=النظافة العامة ; urban affairs/urbanization=الشؤون الحضرية ; financial services=الخدمات المالية ; consumer goods=السلع الاستهلاكية
national education/public education/school education=التربية الوطنية ; teaching/instruction/schools=التعليم المدرسي ; early childhood/preschool education/early childhood education/early childhood development=الطفولة المبكرة ; universities=الجامعات ; student affairs/students=شؤون الطلاب ; young people/youth affairs=شؤون الشباب ; aging/ageing=كبار السن ; victims=شؤون الضحايا ; equity=الإنصاف ; diversity=التنوع ; inclusion/social inclusion=الإدماج الاجتماعي
relations with institutions/relations with the institutions/institutional relations=العلاقات مع المؤسسات ; national assembly/parliament=البرلمان ; national assembly affairs=شؤون مجلس الأمة ; senate=مجلس الشيوخ ; congress=البرلمان ; political parties=الأحزاب السياسية ; elections=الانتخابات ; state=الدولة ; people=الشعب ; coast guard=خفر السواحل ; navy=البحرية ; army=الجيش ; air force=القوات الجوية ; borders=الحدود
defense industry/defense industries/defence industry=الصناعات الدفاعية ; rail transport=السكك الحديدية ; road transport/land transport/road traffic/inland transport=النقل البري ; air transport=النقل الجوي ; maritime transport/sea transport/merchant marine/merchant shipping=النقل البحري ; road maintenance/maintenance=الصيانة ; human resource development/human capital development/human capital/human resources development/manpower/manpower development=تنمية الموارد البشرية ; workplace relations/industrial relations/labor relations=علاقات العمل
communal services=الخدمات البلدية ; marine conservation=حماية البيئة البحرية ; human settlement=الإسكان ; management=الإدارة ; airports=المطارات ; transparency=الشفافية ; medium enterprise development/small business development/enterprise development/sme development=تنمية المنشآت الصغيرة والمتوسطة ; the president's office/president's office/office of the president=مكتب الرئيس ; prime minister's office/the prime minister's office/office of the prime minister=مكتب رئيس الوزراء ; state modernization/state transformation=تحديث الدولة ; agri-food/agrifood=الأغذية الزراعية
intergovernmental affairs/intergovernmental relations=العلاقات بين الجهات الحكومية ; reintegration=إعادة الإدماج ; hydraulic resources=الموارد المائية ; hunting=الصيد ; bilingualism=ثنائية اللغة ; civic promotion=تعزيز المواطنة ; foresight=الاستشراف ; waterways/inland waterways/inland water transport=الممرات المائية ; preschool=التعليم قبل المدرسي ; state assets/public assets/state assets management=أصول الدولة ; nordic cooperation=تعاون دول الشمال ; animal welfare=رفق الحيوان ; human resource planning=تخطيط الموارد البشرية ; production/productive development=الإنتاج
information society/digital society=مجتمع المعلومات ; transports=النقل ; biodiversity=التنوع الحيوي ; building/buildings=البناء ; empowerment=التمكين ; citizen protection/civil protection/public safety/civil defense=الحماية المدنية ; export development/exports/export/export promotion=تنمية الصادرات ; physical development=التنمية العمرانية ; implementation=التنفيذ ; children's affairs/child protection/childhood/children affairs=شؤون الطفولة ; women's empowerment/empowerment of women/women empowerment/advancement of women/promotion of women/the promotion of women=تمكين المرأة ; women's affairs/women affairs/status of women=شؤون المرأة
national resilience/resilience=المرونة الوطنية ; entertainment=الترفيه ; light industry=الصناعات الخفيفة ; heavy industry/heavy industries=الصناعات الثقيلة ; municipality=البلديات ; rehabilitation=إعادة التأهيل ; public credit=الائتمان العام ; minority rights=حقوق الأقليات ; biosecurity=الأمن الحيوي ; conservation=المحافظة على البيئة ; hospitality/hotels=الضيافة ; postal=البريد ; grassroots development=التنمية القاعدية ; restoration=إعادة التأهيل ; eu integration/european integration=التكامل الأوروبي ; standards=المواصفات ; renewables=الطاقة المتجددة ; hospital reform=إصلاح المستشفيات ; family work=العمل الأسري
homeland=شؤون الوطن ; former combatants=شؤون المقاتلين السابقين ; corporate governance=حوكمة الشركات ; deregulation=تحرير الأنظمة ; high-tech industry=الصناعات المتقدمة ; aged care=رعاية المسنين ; homelessness=شؤون المشردين ; indigenous australians=شؤون السكان الأصليين ; pacific island affairs/pacific affairs=شؤون جزر المحيط الهادئ ; mass education=التعليم الجماهيري ; bridges=الجسور ; nutritional security/nutrition security=الأمن الغذائي ; criminal justice=العدالة الجنائية ; pan african affairs=الشؤون الأفريقية ; african affairs=الشؤون الأفريقية ; elder affairs/elderly affairs/senior affairs=شؤون كبار السن ; talent development=تنمية المواهب
antimonopoly regulation=مكافحة الاحتكار ; taxes/taxation/tax/duties/tax affairs=الضرائب ; administrative simplification=تبسيط الإجراءات ; metallurgy=التعدين والمعادن ; micro-finance/microfinance=التمويل الأصغر ; family farming=الزراعة الأسرية ; fish=الثروة السمكية ; aquaculture/aquiculture=الاستزراع المائي ; racial equality=المساواة العرقية ; war=الحرب ; border affairs=شؤون الحدود ; electric power=الكهرباء ; resettlement=إعادة التوطين ; goods=السلع ; cults=الشؤون الدينية ; fine arts=الفنون الجميلة ; inspection/supervision=الرقابة ; land tenure=حيازة الأراضي ; animal industries/animal production/animal health/animal resources development=الإنتاج الحيواني
physical education=التربية البدنية ; gendarmerie=الدرك ; national identity=الهوية الوطنية ; official languages/national languages/languages=اللغات ; procurement/public procurement/public contracts=المشتريات العامة ; arctic affairs=شؤون القطب الشمالي ; disarmament=نزع السلاح ; demobilization=التسريح ; agricultural production=الإنتاج الزراعي ; war victims=ضحايا الحرب ; guardian of the seals=حافظ الأختام ; national meteorology/meteorological services=الأرصاد الجوية ; knowledge=المعرفة ; banking sector/banking/banks=القطاع المصرفي ; public administrations=الإدارة العامة ; development assistance=المساعدات الإنمائية ; humanitarian actions=العمل الإنساني
medium sized enterprises/medium businesses/medium-sized businesses/micro & small enterprises/small and medium enterprises=المنشآت المتوسطة ; informal economy/the informal economy=الاقتصاد غير الرسمي ; consumption=الاستهلاك ; public-private partnerships/the promotion of public-private partnerships/public-private partnership=الشراكة بين القطاعين العام والخاص ; special economic zones/economic zones=المناطق الاقتصادية الخاصة ; public domain=الأملاك العامة ; handic crafts=الحرف اليدوية ; apprenticeship=التدريب المهني ; civic service/national service=الخدمة الوطنية ; european union funds/eu funds/european funds=الصناديق الأوروبية ; prices=الأسعار
shipping=الملاحة ; preparedness/crisis management/civil preparedness=إدارة الأزمات ; penal affairs=الشؤون الجزائية ; productivity=الإنتاجية ; rural modernization=تحديث الريف ; citizen empowerment=تمكين المواطنين ; social partnership=الشراكة المجتمعية ; university studies=الدراسات الجامعية ; budgets=الميزانية ; press=الصحافة ; radio=الإذاعة ; penitentiary institutions/penitentiary affairs=السجون ; missions=البعثات ; sugar industry/sugar=صناعة السكر ; policing=الشرطة ; multi-ethnic affairs/ethnic affairs=الشؤون العرقية ; physical activity=النشاط البدني ; autonomy=الاستقلالية ; overseas territories/overseas=أقاليم ما وراء البحار ; purchasing power=القدرة الشرائية ; community life=الحياة المجتمعية
youth entrepreneurship=ريادة الأعمال للشباب ; debt/debt management=الدين العام ; land registry=السجل العقاري ; full employment=التوظيف الكامل ; new information & communication technologies/new information=تقنيات المعلومات الحديثة ; parks/national parks=المتنزهات الوطنية ; monuments=المعالم الأثرية ; hinterland affairs=شؤون المناطق الداخلية ; lagoon=البحيرات ; reforestation=التشجير ; desertification/fight against desertification=مكافحة التصحر ; drought=مكافحة الجفاف ; soil=التربة ; crops=المحاصيل ; natural disasters=الكوارث الطبيعية ; fire services/fire/fire service/fire & rescue=الدفاع المدني ; rescue=الإنقاذ ; rescue services=خدمات الإنقاذ
elderly care=رعاية المسنين ; welfare/family welfare/social care/social solidarity=الرعاية الاجتماعية ; care=الرعاية ; reform/reforms/institutional reform/institutional reforms/economic reforms/economic reform/structural reform=الإصلاح ; good governance=الحوكمة الرشيدة ; democracy/democratic renewal/democratic affairs=الشؤون الديمقراطية ; political reform=الإصلاح السياسي ; relations with civil society/civil society=المجتمع المدني ; relations with the national assembly=العلاقات مع البرلمان ; social dialogue=الحوار الاجتماعي ; trade unions=النقابات ; cassava=الزراعة ; carbon markets=أسواق الكربون ; low carbon transition=التحول منخفض الكربون ; net zero=الحياد الكربوني
energy security=أمن الطاقة ; energy efficiency=كفاءة الطاقة ; energy resources=موارد الطاقة ; renewable energy/renewable energies/new energy=الطاقة المتجددة ; atomic energy/nuclear energy/nuclear power=الطاقة الذرية ; critical minerals=المعادن الحرجة ; mineral development=تنمية الثروة المعدنية ; petrochemicals/petrochemical=البتروكيماويات ; oil & gas=النفط والغاز ; environment, water=البيئة والمياه ; water supply/water security=إمدادات المياه ; water sanitation=الصرف الصحي ; sewerage/sewage/drainage=الصرف الصحي ; flood control=مكافحة الفيضانات ; ganga rejuvenation=تأهيل نهر الغانج ; river development=تنمية الأنهار ; dams=السدود
overseas indian affairs/overseas citizens/overseas affairs/non-resident affairs/overseas/overseas vietnamese=شؤون المواطنين في الخارج ; cooperation & regional integration/regional cooperation/regional integration/regional integration affairs=التكامل الإقليمي ; african integration=التكامل الأفريقي ; east african community affairs/east african community/eac affairs=شؤون جماعة شرق أفريقيا ; caricom affairs/caribbean community affairs/caricom=شؤون الجماعة الكاريبية ; asean affairs=شؤون رابطة آسيان ; arab affairs=الشؤون العربية ; african union=الاتحاد الأفريقي ; european union affairs/european union/eu affairs=شؤون الاتحاد الأوروبي ; united nations=الأمم المتحدة
planning & investment promotion/investment promotion=تشجيع الاستثمار ; foreign investment=الاستثمار الأجنبي ; private sector development/private sector/private sector promotion=تنمية القطاع الخاص ; industrial development=التنمية الصناعية ; economic growth=النمو الاقتصادي ; economic cooperation=التعاون الاقتصادي ; economic planning=التخطيط الاقتصادي ; economic transformation=التحول الاقتصادي ; national planning=التخطيط الوطني ; national development=التنمية الوطنية ; public finance/public finances=المالية العامة ; public debt=الدين العام ; public expenditure=الإنفاق العام ; public investment/public investments=الاستثمارات العامة ; customs administration=الجمارك ; financial inclusion=الشمول المالي ; financial affairs/fiscal affairs/fiscal policy=الشؤون المالية ; insurance=التأمين ; capital markets/capital market=أسواق المال
moral education/moral/ethics & integrity=القيم ; girl child/girls=شؤون الفتيات ; gender promotion/promotion of gender/promotion of gender equality=تعزيز المساواة بين الجنسين ; marriage=شؤون الأسرة ; child development=تنمية الطفل ; social cohesion=التماسك الاجتماعي ; national solidarity/national solidarity affairs=التضامن الوطني ; social action=العمل الاجتماعي ; social integration=الاندماج الاجتماعي ; social economy=الاقتصاد الاجتماعي ; solidarity economy=الاقتصاد التضامني ; popular education=التعليم الشعبي ; lifelong learning=التعلم المستمر ; curriculum=المناهج ; science & technology=العلوم والتقنية ; scientific innovation=الابتكار العلمي ; technical education/technical/technical & vocational education=التعليم الفني ; vocational education=التعليم المهني
medicine=الطب ; medical education=التعليم الطبي ; medical industry/medical industries=الصناعات الطبية ; medical supplies=الإمدادات الطبية ; medicines=الأدوية ; mental health=الصحة النفسية ; hospitals/hospital=المستشفيات ; epidemics/pandemics/aids=مكافحة الأوبئة ; preventive health=الصحة الوقائية ; traditional medicine/indigenous medicine/ayush=الطب التقليدي ; nutrition & food=التغذية والغذاء ; drugs/drug=مكافحة المخدرات ; fight against corruption/the fight against corruption/anti-corruption affairs=مكافحة الفساد ; terrorism/counterterrorism/combating terrorism/counter-terrorism=مكافحة الإرهاب ; organized crime=الجريمة المنظمة ; crime prevention/crime=مكافحة الجريمة
chieftaincy/chieftaincy affairs/traditional leaders/traditional affairs/traditional authorities/chiefs=شؤون الزعامات التقليدية ; customary affairs=الشؤون العرفية ; reconciliation/national reconciliation/peacebuilding=المصالحة ; national unity=الوحدة الوطنية ; unification=التوحيد ; national dialogue=الحوار الوطني ; historical memory/memory/remembrance=الذاكرة الوطنية ; ex-combatants=المقاتلين السابقين ; repatriation=إعادة المواطنين ; martyrs/martyrs' affairs=شؤون الشهداء ; prisoners/detainees=شؤون الأسرى ; jerusalem/jerusalem affairs=شؤون القدس ; negev=النقب ; galilee=الجليل ; settlements=المستوطنات ; heritage affairs=شؤون التراث ; intelligence affairs=شؤون الاستخبارات ; strategic affairs=الشؤون الاستراتيجية ; aliyah=الهجرة ; absorption=الاستيعاب
digital economy=الاقتصاد الرقمي ; digital development=التنمية الرقمية ; digital policy=السياسات الرقمية ; digital infrastructure=البنية التحتية الرقمية ; data=البيانات ; electronics=الإلكترونيات ; public information/national information=الإعلام ; public communications/social communication/social communications=الإعلام ; printing=الطباعة ; publishing=النشر ; cinema/film=السينما ; music industry=الموسيقى ; libraries=المكتبات ; museums=المتاحف ; national archives/archives=الأرشيف الوطني ; olympics/olympic games=الألعاب الأولمبية ; school sports=الرياضة المدرسية ; community sports=الرياضة المجتمعية ; events=الفعاليات ; gaming=الألعاب ; exhibition/exhibitions=المعارض
quarantine=الحجر الصحي ; veterinary services/veterinary affairs/veterinary=الخدمات البيطرية ; seafood=المأكولات البحرية ; wine/viticulture=زراعة الكروم ; cotton=القطن ; tea=الشاي ; coffee=القهوة ; cocoa=الكاكاو ; rice=الأرز ; palm oil=زيت النخيل ; rubber=المطاط ; timber/wood=الأخشاب ; mechanization/agricultural mechanization=الميكنة الزراعية ; food & agriculture=الغذاء والزراعة ; food security & nutrition=الأمن الغذائي والتغذية ; agricultural development=التنمية الزراعية ; agricultural industry=الصناعات الزراعية ; livestock production=الإنتاج الحيواني ; rural affairs=الشؤون الريفية ; rural transformation=التحول الريفي ; rural infrastructure=البنية التحتية الريفية ; peasants/farmers=شؤون المزارعين ; cooperative development=تنمية التعاونيات
housing development=تنمية الإسكان ; affordable housing/social housing=الإسكان الميسر ; cities & housing=المدن والإسكان ; urban housing=الإسكان الحضري ; land development=تطوير الأراضي ; real estate=العقار ; spatial development=التنمية المكانية ; town & country planning/country planning=تخطيط المدن ; national infrastructure=البنية التحتية الوطنية ; infrastructure development=تطوير البنية التحتية ; major projects/strategic projects/large projects/great works=المشاريع الكبرى ; public transport=النقل العام ; metropolitan affairs/capital city affairs/capital affairs/capital territory/bangkok=شؤون العاصمة ; northern affairs/northern development=شؤون الشمال ; hill development=تنمية المرتفعات ; border areas/border development=المناطق الحدودية
priority tasks/special missions/special programs/presidential affairs/presidential initiatives/state affairs/state house=شؤون الرئاسة ; protocol=المراسم ; performance/government performance/performance management/monitoring & evaluation/evaluation=قياس الأداء ; policy=السياسات ; policy coordination=تنسيق السياسات ; program/programs=البرامج ; delivery=التنفيذ ; public sector=القطاع العام ; public sector development=تطوير القطاع العام ; government affairs=الشؤون الحكومية ; government development=التطوير الحكومي ; general affairs=الشؤون العامة ; bureaucratic reform=الإصلاح الإداري ; state apparatus=جهاز الدولة ; legislation/legislative affairs=الشؤون التشريعية ; judiciary/judicial affairs=الشؤون القضائية ; public prosecution=النيابة العامة ; prosecution=الادعاء العام
military products=الإنتاج الحربي ; military affairs/defense affairs/defence affairs=شؤون الدفاع ; veteran affairs/retired soldiers=شؤون المحاربين القدامى ; national guard affairs=شؤون الحرس الوطني ; frontier regions=المناطق الحدودية ; interior & public security=الداخلية ; citizenship & immigration=المواطنة والهجرة ; border protection=حماية الحدود ; asylum & migration=اللجوء والهجرة ; diplomatic affairs=الشؤون الدبلوماسية ; bilateral relations=العلاقات الثنائية ; multilateral affairs/multilateral relations=الشؤون متعددة الأطراف ; international affairs/international relations=العلاقات الدولية ; international business=الأعمال الدولية ; economic relations=العلاقات الاقتصادية ; foreign economic relations=العلاقات الاقتصادية الخارجية ; international economic cooperation=التعاون الاقتصادي الدولي
""")
HEAD = {  # "X Development" -> تنمية X
    "development": "تنمية", "management": "إدارة", "affairs": "شؤون", "reform": "إصلاح", "protection": "حماية", "services": "خدمات", "security": "أمن",
    "promotion": "تعزيز", "policy": "سياسات", "planning": "تخطيط", "empowerment": "تمكين", "relations": "علاقات", "resources": "موارد", "conservation": "المحافظة على",
    "industry": "صناعة", "industries": "صناعات", "economy": "اقتصاد", "education": "تعليم", "safety": "سلامة", "issues": "شؤون", "administration": "إدارة", "welfare": "رعاية",
    "infrastructure": "البنية التحتية لقطاع", "transport": "نقل", "technology": "تقنية", "production": "إنتاج", "support": "دعم", "matters": "شؤون", "supply": "إمدادات", "regulation": "تنظيم",
    "quality": "جودة", "equality": "المساواة في", "control": "مراقبة", "integration": "دمج", "rights": "حقوق", "investment": "استثمارات", "resilience": "الصمود في مجال", "innovation": "ابتكار",
    "governance": "حوكمة", "cooperation": "التعاون في مجال", "coordination": "تنسيق", "enterprises": "مؤسسات", "training": "تدريب", "utilities": "مرافق", "policies": "سياسات", "care": "رعاية"}
OF = {"promotion": "تعزيز", "protection": "حماية", "development": "تنمية", "management": "إدارة", "coordination": "تنسيق", "advancement": "النهوض", "modernization": "تحديث", "integration": "دمج",
      "empowerment": "تمكين", "reform": "إصلاح", "status": "وضع", "rights": "حقوق", "quality": "جودة", "implementation": "تنفيذ", "supervision": "الإشراف على", "monitoring": "متابعة",
      "office": "مكتب", "prevention": "الوقاية من", "conservation": "المحافظة على", "house": "بيت"}


def segment(s):
    s = re.sub(r"[’`]", "'", s.lower()).strip(" .")
    s = re.sub(r"^(the|for|of|in the field of)\s+", "", s)
    s = re.sub(r"^the\s+", "", s)
    if s in PHRASE:
        return PHRASE[s]
    m = re.match(r"(.+?) \((.+)\)$", s)
    if m:
        return segment(m.group(1))
    w = s.split()
    if len(w) == 2 and w[0] in ADJ and w[1] in NOUN:
        n, g = NOUN[w[1]]
        return f"{n} {ADJ[w[0]][g == 'f']}"
    if len(w) == 3 and w[0] in ADJ and w[1] in ADJ and w[2] in NOUN:
        n, g = NOUN[w[2]]
        return f"{n} {ADJ[w[1]][g == 'f']} {ADJ[w[0]][g == 'f']}"
    m = re.match(r"([\w-]+) of (?:the )?(.+)$", s)
    if m and m.group(1) in OF:
        x = segment(m.group(2))
        return x and f"{OF[m.group(1)]} {x}"
    if len(w) >= 2 and w[-1] in HEAD:
        x = segment(" ".join(w[:-1]))
        if x:
            if w[-1] == "affairs" and (x.startswith("شؤون") or x.startswith("الشؤون")):
                return x
            return f"{HEAD[w[-1]]} {x}"
    m = re.match(r"([\w' -]+?)(?:ians?|ans?|ese|ish|is|i)? (?:abroad|living abroad|overseas|in the diaspora)$", s)
    if m:
        return "شؤون المواطنين في الخارج"
    if s.endswith("'s affairs"):
        return segment(s.replace("'s affairs", " affairs"))
    if w and w[0] in NOUN and len(w) == 1:
        return NOUN[w[0]][0]
    return None


def subjects(text):
    """'Labor, Employment, & Social Security' -> 'العمل والتوظيف والضمان الاجتماعي'"""
    text = text.strip(" .,")
    whole = segment(text)
    if whole:
        return whole
    parts = [p for p in re.split(r"\s*,\s*(?:&|and)\s+|\s*,\s*|\s+&\s+|\s+and\s+|\s*;\s*|\s*/\s*", text) if p.strip()]
    if len(parts) < 2:
        return None
    # 'Social & Economic Affairs': the first word borrows the noun of the next part
    out = []
    for i, p in enumerate(parts):
        a = segment(p)
        if not a and i + 1 < len(parts) and p.lower().split()[-1:] and p.lower().strip() in ADJ:
            a = segment(p + " " + parts[i + 1].split()[-1])
        if not a:
            return None
        if a not in out:
            out.append(a)
    return " و".join(out)


FIXED = _table("""
president/president of the republic/state president=الرئيس ; acting president=الرئيس بالإنابة ; vice president=نائب الرئيس ; first vice president=النائب الأول للرئيس ; second vice president=النائب الثاني للرئيس ; deputy president=نائب الرئيس
co-president=الرئيس المشارك ; transition president/transitional president=الرئيس الانتقالي ; president (acting)=الرئيس بالإنابة ; prime minister/prime min=رئيس الوزراء ; premier/premier, state council/premier, cabinet/premier, executive yuan/head of government=رئيس الوزراء ; caretaker prime minister=رئيس وزراء تصريف الأعمال ; acting prime minister=رئيس الوزراء بالإنابة
president of the government/president of the council of ministers/chairman, council of ministers=رئيس مجلس الوزراء ; chancellor=المستشار ; vice chancellor=نائب المستشار ; taoiseach (prime minister)/taoiseach=رئيس الوزراء ; tanaiste (deputy prime minister)=نائب رئيس الوزراء ; deputy prime minister/deputy premier/vice prime minister/vice premier/dep. prime minister=نائب رئيس الوزراء ; first deputy prime minister/first vice prime minister=النائب الأول لرئيس الوزراء
second deputy prime minister/second vice prime minister=النائب الثاني لرئيس الوزراء ; third deputy prime minister=النائب الثالث لرئيس الوزراء ; senior deputy prime minister=نائب رئيس الوزراء الأول ; vice premier, state council/vice premier, cabinet=نائب رئيس الوزراء ; state councilor, state council=عضو مجلس الدولة ; deputy chmn, cabinet of ministers/deputy chairman, cabinet of ministers=نائب رئيس مجلس الوزراء
king=الملك ; queen=الملكة ; emperor=الإمبراطور ; sultan=السلطان ; amir/emir=الأمير ; deputy amir=نائب الأمير ; crown prince=ولي العهد ; grand duke=الدوق الأكبر ; governor general/governor-general=الحاكم العام ; head of state/chief of state=رئيس الدولة ; head of state (co-prince)=رئيس الدولة (أمير مشارك) ; supreme leader=المرشد الأعلى ; overall taliban leader=زعيم طالبان ; king & prime minister=الملك ورئيس الوزراء
supreme pontiff, roman catholic church=بابا الكنيسة الكاثوليكية ; captain regent (co-head of state)=القبطان الوصي (رئيس دولة مشارك) ; crown prince & deputy prime minister=ولي العهد ونائب رئيس الوزراء ; president, presidency council=رئيس المجلس الرئاسي ; deputy president, presidency council=نائب رئيس المجلس الرئاسي ; chairperson, presidential council=رئيس مجلس القيادة الرئاسي ; vice chairperson, presidential council=عضو مجلس القيادة الرئاسي
chairman, sovereignty council (sc)=رئيس مجلس السيادة ; deputy chairman, sc=نائب رئيس مجلس السيادة ; member, sc=عضو مجلس السيادة ; president, swiss confederation=رئيس الاتحاد السويسري ; president, state affairs commission (sac)=رئيس لجنة شؤون الدولة ; first president, sac=النائب الأول لرئيس لجنة شؤون الدولة ; vice president, sac=نائب رئيس لجنة شؤون الدولة ; member, sac=عضو لجنة شؤون الدولة
presidency member (bosniak)=عضو مجلس الرئاسة (بوسني) ; presidency member (croat)=عضو مجلس الرئاسة (كرواتي) ; presidency member (serb)=عضو مجلس الرئاسة (صربي) ; minister of state & president of the governing council=وزير الدولة رئيس مجلس الحكومة ; president of zanzibar=رئيس زنجبار ; first lady=السيدة الأولى
attorney general/attorney-general=المدعي العام ; prosecutor general/chief prosecutor/chief public prosecutor/procurator general=النائب العام ; solicitor general=المحامي العام ; chief justice=رئيس القضاة ; treasurer=وزير الخزانة ; assistant treasurer=مساعد وزير الخزانة ; chancellor of the exchequer=وزير المالية ; chief secretary to the treasury=كبير أمناء الخزانة ; secretary of state=وزير الخارجية ; secretary of homeland security=وزير الأمن الداخلي ; secretary of defense=وزير الدفاع
secretary of the treasury=وزير الخزانة ; minister of state/state minister=وزير دولة ; minister without portfolio/minister of state without portfolio/minister, without portfolio=وزير بلا حقيبة ; senior minister=الوزير الأول المستشار ; minister of state, prime minister's office=وزير دولة في مكتب رئيس الوزراء ; minister in the prime minister's office/minister in the prime minister’s office/minister of the prime minister's office=وزير في مكتب رئيس الوزراء ; chief cabinet secretary=كبير أمناء مجلس الوزراء
cabinet secretary/secretary of the cabinet/secretary to the cabinet/secretary general of the cabinet/cabinet secretary general=أمين عام مجلس الوزراء ; secretary general of the government/secretary-general of the government/government secretary general/secretary general of government=الأمين العام للحكومة ; secretary general of the presidency/secretary-general of the presidency/secretary general to the presidency=الأمين العام لرئاسة الجمهورية ; executive secretary=السكرتير التنفيذي
minister of the presidency/minister in the presidency/minister of presidency/minister to the presidency=وزير شؤون الرئاسة ; minister of the presidency of the council of ministers/minister of the cabinet/minister of cabinet/minister of cabinet affairs=وزير شؤون مجلس الوزراء ; chief of staff to the president/chief of staff of the president/president's chief of staff/chief of staff, office of the president/presidential chief of staff=رئيس ديوان الرئاسة
chief of staff to the prime minister/prime minister's chief of staff/chief of staff, prime minister's office=رئيس مكتب رئيس الوزراء ; chief of defense/chief of defense staff/chief of the general staff/chief of staff of the armed forces/chief, defense staff=رئيس هيئة الأركان العامة ; national security adviser/national security advisor=مستشار الأمن الوطني ; secretary, security council/secretary of the security council/secretary of the national security council/secretary, national security council=أمين مجلس الأمن الوطني
speaker of parliament/speaker of the parliament/speaker, national assembly/speaker of the national assembly/president of the national assembly/speaker, parliament=رئيس البرلمان ; chief of cabinet/chief of the cabinet of ministers=رئيس ديوان مجلس الوزراء ; chief executive=الرئيس التنفيذي ; chief secretary=الأمين الأول ; grand mufti=المفتي العام ; chief of the national police=مدير عام الشرطة ; director of intelligence/director, national intelligence service/director of national intelligence=رئيس جهاز الاستخبارات
charge d'affaires, embassy, washington/charge d'affaires in the us/charge d’affaires to the us/charge d'affaires to the us/charge to the united states/charge d’affaires, embassy, washington=القائم بالأعمال لدى الولايات المتحدة ; ambassador to the us/ambassador to the united states/ambassador to us=السفير لدى الولايات المتحدة ; ambassador-designate to the us=السفير المعين لدى الولايات المتحدة
permanent representative to the un, new york/permanent representative to the un/permanent representative to the united nations, new york=المندوب الدائم لدى الأمم المتحدة ; charge d'affaires to the un, new york/charge d'affaires, permanent mission to the un, new york=القائم بالأعمال لدى الأمم المتحدة ; president of the presidential leadership council=رئيس مجلس القيادة الرئاسي ; leader of the house of commons=زعيم مجلس العموم ; leader of the house of lords=زعيم مجلس اللوردات
minister for prime ministry affairs/minister of state for prime ministry affairs=وزير الدولة لشؤون رئاسة الوزراء ; minister of federal supreme council affairs=وزير شؤون المجلس الأعلى للاتحاد
minister of state for foreign affairs=وزير الدولة للشؤون الخارجية ; minister delegate to the prime minister=الوزير المنتدب لدى رئيس الوزراء ; minister delegate=وزير منتدب ; minister of women's affairs=وزير شؤون المرأة
member, spa standing committee=عضو اللجنة الدائمة لمجلس الشعب الأعلى ; vice chairman, spa=نائب رئيس مجلس الشعب الأعلى ; minister to the prime minister's office/minister at the prime minister's office/prime minister's office/minister in the prime minister office/minister in the office of the prime minister/minister, office of the prime minister=وزير في مكتب رئيس الوزراء ; minister=وزير ; governor=محافظ البنك المركزي ; deputy chairman, council of ministers=نائب رئيس مجلس الوزراء ; deputy secretary general of the presidency=نائب الأمين العام لرئاسة الجمهورية
vice president of the republic=نائب رئيس الجمهورية ; vice president of the government=نائب رئيس الحكومة ; deputy secretary general, executive yuan/secretary general, executive yuan=الأمين العام لمجلس الوزراء ; minister-member of the council of ministers=وزير عضو في مجلس الوزراء ; chairman, state committee for national security/chairman, committee for state security (bkgb)=رئيس لجنة أمن الدولة ; commissioner, independent commission against corruption=مفوض هيئة مكافحة الفساد ; spokesman/government spokesman/minister spokesperson of the government/government spokesperson=المتحدث باسم الحكومة
chief of the military house of the president=رئيس الديوان العسكري للرئيس ; chief of staff of the president of the republic/chief of staff of the presidency=رئيس ديوان الرئاسة ; chief, presidential administration/head, presidential administration/head of the presidential administration=رئيس الإدارة الرئاسية ; chairman, state border committee=رئيس لجنة الحدود ; commander in chief of the armed forces/commander of the armed forces=القائد الأعلى للقوات المسلحة ; president of the constitutional court=رئيس المحكمة الدستورية ; permanent deputy prime minister=نائب رئيس الوزراء الدائم
secretary general of the presidency of the republic=الأمين العام لرئاسة الجمهورية ; secretary-general of the government & of the council of ministers=الأمين العام للحكومة ومجلس الوزراء ; deputy secretary general of the government=نائب الأمين العام للحكومة ; special adviser=مستشار خاص ; ambassador to the u.s.=السفير لدى الولايات المتحدة ; executive vice premier, state council=نائب رئيس الوزراء التنفيذي ; secretary general, state council=الأمين العام لمجلس الدولة ; chairman, central military commission=رئيس اللجنة العسكرية المركزية
auditor general, national audit office/auditor general/comptroller general/comptroller general of the republic=رئيس ديوان المحاسبة ; chief secretary for administration=كبير أمناء الإدارة ; senate president/president of the senate=رئيس مجلس الشيوخ ; president, treasury board=رئيس مجلس الخزانة ; president, king's privy council for canada=رئيس المجلس الملكي الخاص ; leader of the government, house of commons=زعيم الحكومة في مجلس العموم ; associate minister of national defense=وزير الدفاع المشارك ; commander of the air force=قائد القوات الجوية ; commander of the army=قائد الجيش ; commander of the navy=قائد القوات البحرية
head of the office of the prime minister/director of the prime minister's office=رئيس مكتب رئيس الوزراء ; minister to the president of the republic=وزير لدى رئيس الجمهورية ; deputy minister to the president=نائب وزير لدى الرئيس ; minister general secretariat of the presidency=وزير الأمانة العامة للرئاسة ; minister general secretariat of government (spokesperson)=وزير الأمانة العامة للحكومة ; ambassador to venezuela=السفير لدى فنزويلا ; minister for economy ii=وزير الاقتصاد الثاني ; minister of finance ii=وزير المالية الثاني ; minister of defense ii=وزير الدفاع الثاني ; minister of foreign affairs ii=وزير الخارجية الثاني
speaker/speaker of the house of representatives=رئيس البرلمان ; president of the national assembly acting=رئيس البرلمان بالإنابة ; director, federal security service (fsb)=مدير جهاز الأمن الفيدرالي ; secretary, security council of russia=أمين مجلس الأمن الروسي ; chairman, trade bank of iraq=رئيس المصرف العراقي للتجارة ; member, state council=عضو مجلس الدولة ; inspector general of police/chief of police=المفتش العام للشرطة ; minister of regional development & public works=وزير التنمية الإقليمية والأشغال العامة ; parliamentary secretary to the treasury (chief whip)=رئيس كتلة الحكومة في البرلمان ; paymaster general=أمين الصرف العام
lord chancellor=وزير العدل ; lord president of the council=رئيس المجلس الخاص ; chancellor of the duchy of lancaster=مستشار دوقية لانكستر ; lord privy seal=حامل الختم الملكي الخاص ; first lord of the treasury=اللورد الأول للخزانة ; prime minister, first lord of the treasury=رئيس الوزراء ; director, office of management & budget=مدير مكتب الإدارة والميزانية ; min of finance=وزير المالية ; president, national bank=محافظ البنك المركزي ; chairman, federal reserve=رئيس الاحتياطي الفيدرالي ; president of the european affairs=وزير الشؤون الأوروبية
""")
ROLE = [  # (pattern, Arabic before the subject, separate word?)
    (r"minister(?:[- ]del\.?|[- ]delegate)?,? (?:at|to|in) the (?:presidency|office of the president)(?: of the republic)?,? (?:in charge of|for)", "وزير لدى الرئاسة مكلف بشؤون", ""),
    (r"minister(?:[- ]del\.?|[- ]delegate)?,? (?:at|to|in) the (?:prime minister's office|office of the prime minister|prime ministry|prime minister),? (?:in charge of|for)", "وزير لدى رئاسة الوزراء مكلف بشؤون", ""),
    (r"deputy prime minister in charge of|deputy prime minister in charge of coordination,", "نائب رئيس الوزراء لشؤون", ""), (r"(?:senior|full|union|cabinet|chief) minister (?:of|for)", "وزير", ""),
    (r"minister responsible for", "وزير مكلف بشؤون", ""), (r"(?:first )?(?:deputy|vice) (?:premier|chancellor) (?:of|for)", "نائب رئيس الوزراء لشؤون", ""), (r"commissioner (?:of|for)", "مفوض شؤون", ""),
    (r"(?:chairman|president|head),? (?:national |state )?(?:committee|commission|council|agency) (?:of|for|on)", "رئيس هيئة", ""),
    (r"(?:acting|interim) minister (?:of|for)", "وزير", " بالإنابة"), (r"caretaker minister (?:of|for)", "وزير", " (تصريف أعمال)"),
    (r"(?:first )?deputy prime minister (?:for|of)", "نائب رئيس الوزراء لشؤون", ""), (r"coordinating minister (?:of|for)", "الوزير المنسق لشؤون", ""),
    (r"minister of state(?:,| and minister| & minister)? in charge of", "وزير الدولة المكلف بشؤون", ""), (r"minister of state (?:for|of)", "وزير الدولة لشؤون", ""), (r"state minister (?:for|of)", "وزير الدولة لشؤون", ""),
    (r"(?:minister[- ]delegate|minister[- ]del\.?|del\. minister) to the minister of", "الوزير المنتدب لدى وزير", ""), (r"(?:minister[- ]delegate|minister[- ]del\.?|delegate minister)(?: (?:for|of|in charge of))", "الوزير المنتدب لشؤون", ""),
    (r"deputy minister (?:of|for)", "نائب وزير", ""), (r"(?:co-)?min(?:ister)? (?:of|for|in charge of|responsible for)", "وزير", ""),
    (r"cabinet secretary (?:for|of)", "وزير", ""), (r"(?:state secretary|secretary of state) (?:for|of|in charge of)", "كاتب الدولة لشؤون", ""), (r"secretary (?:of|for)", "وزير", ""),
    (r"head of the ministry of|head, ministry of", "رئيس وزارة", ""), (r"(?:special )?advis[eo]r (?:for|on|of)", "مستشار لشؤون", "")]


def role(t):
    s = re.sub(r"[’`]", "'", " ".join(t.split())).strip(" ,.;*")
    low = s.lower()
    if low in FIXED:
        return FIXED[low]
    if re.search(r"\b(bank|monetary authority)\b", low):
        m = re.match(r"(deputy |acting |vice )?(governor|president|chairman|chair|chairperson|director|executive president|managing director)\b", low)
        if m and not re.search(r"trade bank|development bank", low):
            return {"deputy ": "نائب ", "vice ": "نائب "}.get(m.group(1) or "", "") + "محافظ البنك المركزي" + (" بالإنابة" if m.group(1) == "acting " else "")
    for pattern, ar, after in ROLE:
        m = re.match("(?:" + pattern + r")\s+(.+)$", s, re.I)
        if m:
            rest = m.group(1)
            extra = ""
            c = re.match(r"(.+?),? (?:in charge of|responsible for|with responsibility for) (.+)$", rest, re.I)
            if c:
                x = subjects(c.group(2))
                if not x:
                    return None
                rest, extra = c.group(1), " المكلف بشؤون " + re.sub(r"^(شؤون |الشؤون )", lambda k: "" if k.group(1) == "شؤون " else "الشؤون ", x)
                extra = extra.replace("بشؤون الشؤون", "بالشؤون")
            x = subjects(rest)
            if not x:
                return None
            if ar.endswith("لشؤون") or ar.endswith("بشؤون"):
                x = re.sub(r"^شؤون ", "", x)
                x = re.sub(r"^الشؤون ", "الشؤون ", x)
                if x.startswith("الشؤون "):
                    ar = ar[:-4] + "ـ" if ar.endswith("لشؤون") else ar
                    if ar.endswith("لـ"):
                        return ar[:-2] + "لل" + x[2:] + after + extra
            return f"{ar} {x}{after}{extra}"
    return None


# titles written out by hand (Arab states, G20, Iran, Israel, Pakistan)
WHOLE = {a.lower().replace("’", "'"): b for a, b in (line.split("=", 1) for line in """
Minister of Municipal, Rural Affairs & Housing=وزير الشؤون البلدية والقروية والإسكان
Grand Mufti and Chairman, Council of Senior Scholars=المفتي العام ورئيس هيئة كبار العلماء
Minister of Human Resources & Emiratization=وزير الموارد البشرية والتوطين
Minister of State for Artificial Intelligence, Digital Economy, & Teleworking Applications=وزير الدولة للذكاء الاصطناعي والاقتصاد الرقمي وتطبيقات العمل عن بعد
Minister of State for Amiri Diwan Affairs=وزير الدولة لشؤون الديوان الأميري
Minister of Justice, Islamic Affairs, & Waqf=وزير العدل والشؤون الإسلامية والأوقاف
Minister for Shura Council and House of Representative Affairs=وزير شؤون مجلسي الشورى والنواب
Minister of Diwan of the Royal Court=وزير ديوان البلاط السلطاني
Minister of Endowments and Religious Guidance=وزير الأوقاف والإرشاد
Minister of Displacement & Migration=وزير الهجرة والمهجرين
Minister of State for Public Sector Development:=وزير الدولة لتطوير القطاع العام
Minister of Displaced Affairs and State Minister for Technology & Artificial Intelligence=وزير المهجرين ووزير الدولة لشؤون التقنية والذكاء الاصطناعي
Minister of Foreign Affairs, International Cooperation, & Egyptian Expatriates=وزير الخارجية والتعاون الدولي وشؤون المصريين بالخارج
Minister of the Fed. Governance Office=وزير ديوان الحكم الاتحادي
Minister of State for Prime Ministerial & Cabinet Affairs=وزير الدولة لشؤون رئيس الحكومة ومجلس الوزراء
Speaker, People's Representative Assembly=رئيس مجلس نواب الشعب
Minister of War Veterans & Rights-Holders=وزير المجاهدين وذوي الحقوق
Minister-Delegate of National Defense; Chief of Staff, People's National Army=الوزير المنتدب لدى وزير الدفاع الوطني رئيس أركان الجيش الوطني الشعبي
Minister-Del. for Investment, Convergence, & Policy Evaluation=الوزير المنتدب المكلف بالاستثمار والتقائية وتقييم السياسات العمومية
Minister of Animal Development=وزير التنمية الحيوانية
Minister of Defense & Veterans Affairs & Martyrs’ Families=وزير الدفاع وشؤون المتقاعدين وأولاد الشهداء
Minister of Fisheries, Maritime, & Port Infrastructure=وزير الصيد والبنى التحتية البحرية والمينائية
Minister of Islamic Affairs & Original Education=وزير الشؤون الإسلامية والتعليم الأصلي
Minister of Vocational Training, Crafts, & Trades=وزير التكوين المهني والصناعة التقليدية والحرف
Minister of Islamic Affairs & Charitable Assets=وزير الشؤون الإسلامية والأوقاف
Minister of Labor in Charge of Formalization & Social Protection=وزير العمل المكلف بتنظيم القطاع غير الرسمي والحماية الاجتماعية
Minister Social Affairs & Solidarity=وزير الشؤون الاجتماعية والتضامن
Chief of Staff for Defense=مدير الديوان المكلف بالدفاع
Minister of Economy, Industry, Investments, Head of Economic Integration=وزير الاقتصاد والصناعة والاستثمار والتكامل الاقتصادي
Minister of National Education, Teachings, Scientific Research, Training, & Occupational Integration=وزير التربية الوطنية والتعليم والبحث العلمي والتدريب والإدماج المهني
First Secretary of State, Chancellor of the Duchy of Lancaster, and Minister for the Cabinet Office=وزير الدولة الأول ومستشار دوقية لانكستر ووزير شؤون مجلس الوزراء
Secretary of State for Foreign, Commonwealth, & Development Affairs=وزير الخارجية والكومنولث والتنمية
Secretary of State for the Home Department=وزير الداخلية
Minister for Women & Equalities=وزير شؤون المرأة والمساواة
Secretary of State for Northern Ireland=وزير شؤون أيرلندا الشمالية
Secretary of State for Scotland=وزير شؤون اسكتلندا
Secretary of State for Wales=وزير شؤون ويلز
Leader of the House of Commons & Lord President of the Council=زعيم مجلس العموم رئيس المجلس الخاص
Leader of the House of Lords & Lord Privy Seal=زعيم مجلس اللوردات حامل الختم الملكي
Minister of the Armies & Veterans=وزير القوات المسلحة وشؤون المحاربين القدامى
Minister of the Ecological Transition, Biodiversity, & International Negotiations on Climate & Nature=وزير التحول البيئي والتنوع الحيوي والمفاوضات الدولية بشأن المناخ والطبيعة
Fed. President=الرئيس الاتحادي
Head of the Fed. Chancellery & Minister for Special Tasks=رئيس ديوان المستشارية الاتحادية وزير المهام الخاصة
President, Bundesbank=رئيس البنك المركزي الألماني
Under Secretary for the Presidency of the Council of Ministers=وكيل رئاسة مجلس الوزراء
Minister of Regions & Autonomous Areas=وزير الأقاليم والمناطق ذات الحكم الذاتي
Minister of the Sea and South=وزير البحر والجنوب
Minister for the Atlantic Canada Opportunities Agency=وزير وكالة فرص كندا الأطلسية
Minister for Canada Economic Development for Quebec Regions=وزير التنمية الاقتصادية لأقاليم كيبيك
Minister of Canadian Identity & Culture=وزير الهوية الكندية والثقافة
Minister for the Canadian Northern Economic Development Agency=وزير الوكالة الكندية للتنمية الاقتصادية للشمال
Minister for Canada-US Trade=وزير التجارة الكندية الأمريكية
Minister of Crown-Indigenous Relations=وزير العلاقات بين التاج والشعوب الأصلية
Minister for the Federal Economic Development Agency for Northern Ontario=وزير وكالة التنمية الاقتصادية لشمال أونتاريو
Minister for the Federal Economic Development Agency for Southern Ontario=وزير وكالة التنمية الاقتصادية لجنوب أونتاريو
Minister of Government Transformation=وزير التحول الحكومي
Minister of Northern & Arctic Affairs=وزير شؤون الشمال والقطب الشمالي
Minister of One Canadian Economy=وزير الاقتصاد الكندي الموحد
Minister for Pacific Economic Development Canada=وزير التنمية الاقتصادية لكندا المطلة على المحيط الهادئ
Minister for Prairies Economic Development Canada=وزير التنمية الاقتصادية لمقاطعات البراري
Minister for the 2025 World Exposition in Osaka=وزير معرض إكسبو 2025 في أوساكا
Minister for the 2027 World Horticultural Exposition in Yokohama=وزير معرض البستنة الدولي 2027 في يوكوهاما
Minister in Charge of the Abduction Issue=وزير مكلف بقضية المختطفين
Minister in Charge of Building National Resilience=وزير مكلف ببناء المرونة الوطنية
Minister in Charge of Cohesive Society=وزير مكلف بالتماسك المجتمعي
Minister in Charge of Comprehensive Policy Coordination for Revival From the Nuclear Accident at Fukushima=وزير مكلف بتنسيق سياسات التعافي من حادث فوكوشيما النووي
Minister in Charge of Economic Revitalization=وزير مكلف بإنعاش الاقتصاد
Minister in Charge of Industrial Competitiveness=وزير مكلف بالتنافسية الصناعية
Minister in Charge of Infectious Disease Crisis Management=وزير مكلف بإدارة أزمات الأمراض المعدية
Minister in Charge of Mitigating the Impact of US Forces in Okinawa=وزير مكلف بتخفيف أثر وجود القوات الأمريكية في أوكيناوا
Minister in Charge of New Capitalism=وزير مكلف بالرأسمالية الجديدة
Minister in Charge of New Regional Economy & Living Environment Revitalization=وزير مكلف بإنعاش الاقتصاد الإقليمي وبيئة المعيشة
Minister in Charge of Overcoming Deflation=وزير مكلف بمكافحة الانكماش
Minister in Charge of the Response to the Economic Impact Caused by the Nuclear Incident=وزير مكلف بمعالجة الأثر الاقتصادي للحادث النووي
Minister in Charge of Territorial Issues=وزير مكلف بالقضايا الإقليمية
Minister in Charge of Wage Increases=وزير مكلف برفع الأجور
Minister in Charge of Water Cycle Policy=وزير مكلف بسياسات دورة المياه
Minister of State for Ainu-Related Policies=وزير الدولة لسياسات شعب الآينو
Minister of State for Cohesion & Mutual Assistance=وزير الدولة للتماسك والتكافل
Minister of State for "Cool Japan" Strategy=وزير الدولة لاستراتيجية "كول جابان"
Minister of State for Intellectual Property Strategy=وزير الدولة لاستراتيجية الملكية الفكرية
Minister of State for Measures for Declining Birthrate=وزير الدولة لتدابير انخفاض المواليد
Minister of State for the Nuclear Damage Compensation & Decommissioning Facilitation Corporation=وزير الدولة لمؤسسة تعويضات الأضرار النووية
Minister of State for Nuclear Emergency Preparedness=وزير الدولة للتأهب للطوارئ النووية
Minister of State for Okinawa & Northern Territories Affairs=وزير الدولة لشؤون أوكيناوا والأقاليم الشمالية
Minister of State for Policies Related to Children=وزير الدولة لسياسات الطفولة
Minister of State for Regional Revitalization=وزير الدولة لإنعاش الأقاليم
Minister of State for Regulatory Reform=وزير الدولة للإصلاح التنظيمي
Minister of State for S&T Policy=وزير الدولة لسياسات العلوم والتقنية
Chair, National Public Safety Commission=رئيس اللجنة الوطنية للسلامة العامة
Chairman, National Development & Reform Commission=رئيس اللجنة الوطنية للتنمية والإصلاح
Minister in Charge of the National Health Commission=وزير مكلف باللجنة الوطنية للصحة
Minister in Charge of the State Ethnic Affairs Commission=وزير مكلف بلجنة الدولة للشؤون العرقية
Minister of Housing & Urban-Rural Development=وزير الإسكان والتنمية الحضرية والريفية
Secretary for Constitutional & Mainland Affairs=وزير الشؤون الدستورية وشؤون البر الرئيسي
Chief Executive, Hong Kong Monetary Authority=الرئيس التنفيذي لسلطة النقد في هونغ كونغ
President, Legislative Council=رئيس المجلس التشريعي
Director of Audit=مدير ديوان المراجعة
President, Court of Final Appeal=رئيس محكمة الاستئناف النهائي
President, Legislative Assembly=رئيس الجمعية التشريعية
Commissioner, Audit=مفوض المراجعة
First Deputy Premier=النائب الأول لرئيس الوزراء
Minister of Development of the Far East and the Arctic=وزير تنمية الشرق الأقصى والقطب الشمالي
Minister of Digital Development, Communications, & Mass Media=وزير التنمية الرقمية والاتصالات والإعلام
Director, Foreign Intelligence Service (SVR)=مدير جهاز الاستخبارات الخارجية
Minister of Agriculture & Farmer Welfare=وزير الزراعة ورعاية المزارعين
Minister of State (Independent Charge) for Ayurveda, Yoga & Naturopathy, Unani, Siddha & Homeopathy=وزير الدولة (مسؤولية مستقلة) للطب التقليدي (أيوش)
Minister of Development of Northeastern Region=وزير تنمية المنطقة الشمالية الشرقية
Minister of Fisheries, Animal Husbandry, & Dairying=وزير الثروة السمكية والحيوانية والألبان
Minister of Food Processing Industries=وزير الصناعات الغذائية
Minister of Jal Shakti (Drinking Water, Hydroelectricity, & Water Resources)=وزير الموارد المائية ومياه الشرب
Minister of State (Independent Charge) for Law & Justice=وزير الدولة (مسؤولية مستقلة) للقانون والعدل
Minister of New & Renewable Energy=وزير الطاقة الجديدة والمتجددة
Minister of Panchayati Raj=وزير الحكم المحلي القروي
Minister of Personnel, Public Grievances, & Pensions=وزير شؤون الموظفين والتظلمات العامة والمعاشات
Minister of Petroleum & Natural Gas=وزير النفط والغاز الطبيعي
Minister of State (Independent Charge) for Skill Development & Entrepreneurship=وزير الدولة (مسؤولية مستقلة) لتنمية المهارات وريادة الأعمال
Minister of State (Independent Charge) for Earth Sciences=وزير الدولة (مسؤولية مستقلة) لعلوم الأرض
Minister of State (Independent Charge) for Planning=وزير الدولة (مسؤولية مستقلة) للتخطيط
Minister of State (Independent Charge) for Science and Technology=وزير الدولة (مسؤولية مستقلة) للعلوم والتقنية
Minister of State (Independent Charge) for Statistics & Program Implementation=وزير الدولة (مسؤولية مستقلة) للإحصاء وتنفيذ البرامج
Head, Department of Atomic Energy=رئيس إدارة الطاقة الذرية
Head, Department of Space=رئيس إدارة الفضاء
Chief of the Civilian House of the Presidency=رئيس الديوان المدني للرئاسة
Minister of Institutional Security Cabinet=وزير ديوان الأمن المؤسسي
Minister of Transparency & Comptroller General of the Republic=وزير الشفافية رئيس ديوان المحاسبة
Attorney General of the Union=المدعي العام للاتحاد
Minister of Cooperative Governance & Traditional Affairs=وزير الحكم التعاوني والشؤون التقليدية
Minister of Defense & Military Veterans=وزير الدفاع وشؤون المحاربين القدامى
Minister of Mineral and Petroleum Resources=وزير الموارد المعدنية والنفطية
Minister of Trade, Industry, and Competition=وزير التجارة والصناعة والمنافسة
Min . of Patriots & Veterans Affairs=وزير شؤون الوطنيين والمحاربين القدامى
Minister of Science & ICT (Information & Communication Technologies)=وزير العلوم وتقنية المعلومات والاتصالات
Minister of SMEs (Small & Medium-Sized Enterprises) & Startups=وزير المنشآت الصغيرة والمتوسطة والشركات الناشئة
Director, National Intelligence Service (NIS)=مدير جهاز الاستخبارات الوطني
Director, Office of National Security, Office of the President=مدير مكتب الأمن الوطني في الديوان الرئاسي
Minister for Defense Personnel=وزير شؤون أفراد الدفاع
Minister for Disability & the National Disability Insurance Scheme=وزير شؤون ذوي الإعاقة والبرنامج الوطني لتأمين الإعاقة
Minister for the National Disability Insurance Scheme=وزير البرنامج الوطني لتأمين الإعاقة
Minister for Northern Australia=وزير شمال أستراليا
Secretary of Agrarian, Territorial, & Urban Development=وزير التنمية الزراعية والإقليمية والحضرية
Secretary of Science, Humanities, Technology, & Innovation=وزير العلوم والإنسانيات والتقنية والابتكار
Legal Adviser to the Presidency=المستشار القانوني للرئاسة
Minister of Agrarian Affairs & Spatial Planning=وزير الشؤون الزراعية والتخطيط المكاني
Minister of Housing & Settlement Areas=وزير الإسكان والمناطق السكنية
Minister of Investment & Downstream=وزير الاستثمار والصناعات التحويلية
Minister of Migrant Workers Protection=وزير حماية العمال المهاجرين
Minister of State Secretary=وزير أمانة الدولة
Minister of Transmigration=وزير إعادة توطين السكان
Minister of Villages & Development of Disadvantaged Regions=وزير القرى وتنمية المناطق الأقل نموًا
Chief of the State Intelligence Agency=رئيس جهاز الاستخبارات
Chief of Staff=رئيس الديوان
Vice President for Economic Affairs=نائب الرئيس للشؤون الاقتصادية
Vice President for Executive Affairs=نائب الرئيس للشؤون التنفيذية
Vice President for Legal Affairs=نائب الرئيس للشؤون القانونية
Vice President for Parliamentary Affairs=نائب الرئيس لشؤون البرلمان
Vice President & Head, Planning and Budget Organization=نائب الرئيس رئيس منظمة التخطيط والموازنة
Vice President for Science & Technology=نائب الرئيس للعلوم والتقنية
Vice President for Women's & Family Affairs=نائب الرئيس لشؤون المرأة والأسرة
Vice President & Head, Administrative and Employment Affairs=نائب الرئيس رئيس منظمة الشؤون الإدارية والتوظيف
Vice President & Head, Atomic Energy Organization of Iran=نائب الرئيس رئيس منظمة الطاقة الذرية الإيرانية
Vice President & Head, Environmental Protection Organization=نائب الرئيس رئيس منظمة حماية البيئة
Vice President & Head, Martyrs & War Veterans Affairs Foundation=نائب الرئيس رئيس مؤسسة الشهداء والمحاربين القدامى
Minister of Agricultural Jihad=وزير الجهاد الزراعي
Minister of Culture & Islamic Guidance=وزير الثقافة والإرشاد الإسلامي
Minister of Defense & Armed Forces Logistics=وزير الدفاع وإسناد القوات المسلحة
Minister of Health, Treatment, & Medical Education=وزير الصحة والعلاج والتعليم الطبي
Minister of Diaspora Affairs & Social Equality=وزير شؤون الشتات والمساواة الاجتماعية
Minister of Jerusalem and Jewish Tradition=وزير شؤون القدس والتراث اليهودي
Minister of National Missions=وزير المهام الوطنية
Minister for Board of Investment=وزير مجلس الاستثمار
Minister for Economic Affairs & Establishment=وزير الشؤون الاقتصادية وشؤون الخدمة
Minister for National Food Security & Research=وزير الأمن الغذائي الوطني والبحوث
Minister for National Health Services, Regulations, & Coordination=وزير الخدمات الصحية الوطنية والتنظيم والتنسيق
Minister for Overseas Pakistanis & Human Resource Development=وزير شؤون الباكستانيين في الخارج وتنمية الموارد البشرية
Minister for Planning, Development, & Special Initiatives=وزير التخطيط والتنمية والمبادرات الخاصة
Minister for Public Affairs Unit=وزير وحدة الشؤون العامة
Minister for Religious Affairs & Interfaith Harmony=وزير الشؤون الدينية والوئام بين الأديان
Minister for Kashmir Affairs, Gilgit-Baltistan, & States and Frontier Regions (SAFRON)=وزير شؤون كشمير وغلغت بلتستان والمناطق الحدودية
""".strip().splitlines())}
# how a country itself names the post
LOCAL = {(c, a.lower()): b for c, a, b in (line.split("=") for line in """
saudi-arabia=Prime Minister=رئيس مجلس الوزراء
saudi-arabia=Minister of the Haj and Umrah=وزير الحج والعمرة
saudi-arabia=Minister of Islamic Affairs, Call, & Guidance=وزير الشؤون الإسلامية والدعوة والإرشاد
saudi-arabia=Minister of Media=وزير الإعلام
saudi-arabia=Minister of Transport=وزير النقل والخدمات اللوجستية
saudi-arabia=Governor, Saudi Central Bank=محافظ البنك المركزي السعودي
united-arab-emirates=Minister of Education=وزير التربية والتعليم
united-arab-emirates=Minister of Cabinet Affairs & the Future=وزير شؤون مجلس الوزراء والمستقبل
kuwait=Minister of State for National Assembly=وزير الدولة لشؤون مجلس الأمة
bahrain=Minister of Education=وزير التربية والتعليم
oman=Minister of Commerce, Industry, & Investment Promotion=وزير التجارة والصناعة وترويج الاستثمار
oman=Minister of Education=وزير التربية والتعليم
iraq=Minister of Education=وزير التربية
iraq=Minister of Construction, Housing, & Municipalities=وزير الإعمار والإسكان والبلديات
syria=Minister of Education=وزير التربية والتعليم
syria=Minister of Religious Endowments=وزير الأوقاف
lebanon=Minister of Education & Higher Education=وزير التربية والتعليم العالي
egypt=Minister of Education=وزير التربية والتعليم
egypt=Minister of Petroleum & Mineral Resources=وزير البترول والثروة المعدنية
egypt=Minister of Religious Affairs=وزير الأوقاف
egypt=Minister of Social Solidarity=وزير التضامن الاجتماعي
egypt=Minister of Water Resources & Irrigation=وزير الموارد المائية والري
sudan=Minister of General Education=وزير التربية والتعليم
algeria=Prime Minister=الوزير الأول
algeria=Minister of National Education=وزير التربية الوطنية
algeria=Minister of Foreign Affairs & Diaspora=وزير الشؤون الخارجية والجالية الوطنية بالخارج
tunisia=Prime Minister=رئيس الحكومة
tunisia=Minister of Education=وزير التربية
morocco=Prime Minister=رئيس الحكومة
morocco=Minister of Habous & Islamic Affairs=وزير الأوقاف والشؤون الإسلامية
mauritania=Prime Minister=الوزير الأول
libya=Prime Minister=رئيس حكومة الوحدة الوطنية
""".strip().splitlines())}

BREAK = (r"\s*(?:,\s*(?:and|&)\s+|\s+(?:and|&)\s+|;\s*|,\s+)(?=(?:the )?(?:acting |deputy |first |second |vice |caretaker |senior )*(?:min(?:ister)?[ -]|minister$|prime min|president\b|"
         r"attorney|governor|head of|chief of|chief cabinet|keeper|government spokes|spokes|commander|chancellor|secretary|chairman|speaker|premier|adviser|leader of))")


def arabic(position, slug=""):
    """Whole title, or None when a part is unknown."""
    p = " ".join(position.split())
    known = LOCAL.get((slug, p.lower())) or WHOLE.get(re.sub(r"[’`]", "'", p.lower()))
    if known:
        return known
    if slug == "united-kingdom":
        p = re.sub(r"Secretary of State for", "Minister for", p)
    r = role(p)
    if r:
        return r
    parts = [x for x in re.split(BREAK, p, flags=re.I) if x and x.strip()]
    if len(parts) < 2:
        return None
    out = []
    for x in parts:
        a = role(x) or PHRASE.get(x.lower().strip())
        if not a:
            return None
        out.append(a)
    return " و".join(dict.fromkeys(out))

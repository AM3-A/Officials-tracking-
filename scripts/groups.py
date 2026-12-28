"""Country groups and regions. Edit here when a membership changes. Checked December 2026."""
import re

GROUPS = {  # key: (English, Arabic, members)
    "gcc": ("GCC", "مجلس التعاون الخليجي", "bahrain kuwait oman qatar saudi-arabia united-arab-emirates"),
    "arab": ("Arab League", "جامعة الدول العربية", "algeria bahrain comoros djibouti egypt iraq jordan kuwait lebanon libya mauritania morocco oman palestine qatar "
             "saudi-arabia somalia sudan syria tunisia united-arab-emirates yemen"),
    "g20": ("G20", "مجموعة العشرين", "argentina australia brazil canada china france germany india indonesia italy japan mexico russia saudi-arabia south-africa korea-south "
            "turkey united-kingdom united-states"),
    "oic": ("OIC", "منظمة التعاون الإسلامي", "afghanistan albania algeria azerbaijan bahrain bangladesh benin brunei burkina-faso cameroon chad comoros cote-divoire djibouti egypt "
            "gabon gambia-the guinea guinea-bissau guyana indonesia iran iraq jordan kazakhstan kuwait kyrgyzstan lebanon libya malaysia maldives mali mauritania morocco mozambique "
            "niger nigeria oman pakistan palestine qatar saudi-arabia senegal sierra-leone somalia sudan suriname syria tajikistan togo tunisia turkey turkmenistan uganda "
            "united-arab-emirates uzbekistan yemen"),
}
REGIONS = {
    "mena": ("Middle East & North Africa", "الشرق الأوسط وشمال أفريقيا", "algeria bahrain egypt iran iraq israel jordan kuwait lebanon libya morocco oman palestine qatar saudi-arabia syria "
             "tunisia turkey united-arab-emirates yemen"),
    "africa": ("Sub-Saharan Africa", "أفريقيا جنوب الصحراء", "angola benin botswana burkina-faso burundi cabo-verde cameroon central-african-republic chad comoros "
               "congo-democratic-republic-of-the congo-republic-of-the cote-divoire djibouti equatorial-guinea eritrea eswatini ethiopia gabon gambia-the ghana guinea guinea-bissau kenya "
               "lesotho liberia madagascar malawi mali mauritania mauritius mozambique namibia niger nigeria rwanda sao-tome-and-principe senegal seychelles sierra-leone somalia "
               "south-africa south-sudan sudan tanzania togo uganda zambia zimbabwe"),
    "europe": ("Europe", "أوروبا", "albania andorra austria belarus belgium bosnia-and-herzegovina bulgaria croatia cyprus czechia denmark estonia finland france germany greece "
               "holy-see-vatican-city hungary iceland ireland italy kosovo latvia liechtenstein lithuania luxembourg malta moldova monaco montenegro netherlands north-macedonia norway "
               "poland portugal romania russia san-marino serbia slovakia slovenia spain sweden switzerland ukraine united-kingdom"),
    "asia": ("Asia & Pacific", "آسيا والمحيط الهادئ", "afghanistan armenia australia azerbaijan bangladesh bhutan brunei burma cambodia china cook-islands fiji georgia india indonesia "
             "japan kazakhstan kiribati korea-north korea-south kyrgyzstan laos malaysia maldives marshall-islands micronesia-federated-states-of mongolia nauru nepal new-zealand niue "
             "pakistan palau papua-new-guinea philippines samoa singapore solomon-islands sri-lanka taiwan tajikistan thailand timor-leste tonga turkmenistan tuvalu uzbekistan "
             "vanuatu vietnam"),
    "americas": ("Americas", "الأمريكتان", "antigua-and-barbuda argentina aruba bahamas-the barbados belize bermuda bolivia brazil canada chile colombia costa-rica cuba dominica "
                 "dominican-republic ecuador el-salvador grenada guatemala guyana haiti honduras jamaica mexico nicaragua panama paraguay peru saint-kitts-and-nevis saint-lucia "
                 "saint-vincent-and-the-grenadines suriname trinidad-and-tobago united-states uruguay venezuela"),
}

VIEWS = {  # posts that can be compared across countries: key: (English, Arabic)
    "state": ("Heads of state", "رؤساء الدول"), "pm": ("Prime ministers", "رؤساء الوزراء"), "foreign": ("Foreign affairs", "الخارجية"), "finance": ("Finance", "المالية"),
    "defence": ("Defense", "الدفاع"), "interior": ("Interior", "الداخلية"), "justice": ("Justice", "العدل"), "economy": ("Economy", "الاقتصاد"), "energy": ("Energy & oil", "الطاقة والنفط"),
    "trade": ("Trade & commerce", "التجارة"), "health": ("Health", "الصحة"), "education": ("Education", "التعليم"), "bank": ("Central bank", "البنك المركزي"),
}
TOPIC = {
    "justice": [r"justice"], "economy": [r"\beconomy\b(?! at)|economic affairs|economic development", r"\beconomic\b"], "energy": [r"\benergy\b", r"petroleum|\boil\b|hydrocarbon|electricity"],
    "trade": [r"\btrade\b|commerce"], "health": [r"\bhealth\b"],
    "education": [r"(?<!higher )(?<!tertiary )(?<!vocational )(?<!technical )(?<!medical )(?<!physical )education(?! reform)", r"education"],
}


def of(slug):
    return [k for t in (GROUPS, REGIONS) for k, v in t.items() if slug in v[2].split()]


SECTIONS = {
    "National Government": "الحكومة الوطنية", "National Govt.": "الحكومة الوطنية", "Federation Government": "حكومة الاتحاد", "Republika Srpska Government": "حكومة جمهورية صرب البوسنة",
    "Hong Kong": "هونغ كونغ", "Macau": "ماكاو", "Special Administrative Region of Hong Kong": "منطقة هونغ كونغ الإدارية الخاصة", "Special Administrative Region of Macau": "منطقة ماكاو الإدارية الخاصة"}


def section(name):
    if name in SECTIONS or not name:
        return SECTIONS.get(name, "")
    return "هونغ كونغ" if re.search("hong kong", name, re.I) else "ماكاو" if re.search("maca[uo]", name, re.I) else name

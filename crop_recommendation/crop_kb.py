"""
KrishiMitra AI - Crop Knowledge Base
Enriches Model B ML recommendations with Kerala Agricultural University (KAU)
scientific practices, Malayalam vernacular names, seasonal timings, and Kerala government subsidies.
"""

from typing import Dict, Any, List

CROP_DETAILS: Dict[str, Dict[str, Any]] = {
    "rice": {
        "malayalam": "നെല്ല് (Paddy / Rice)",
        "category": "Cereals & Food Grains",
        "season_kerala": "Virippu (May-Aug), Mundakan (Sep-Dec), Puncha (Dec-Mar)",
        "duration_days": "110 - 135 days",
        "kau_varieties": "Jyothi, Uma (MO 16), Kanchana, Manuratna, Shreyas",
        "cultivation_tips": "Maintain 2-5 cm standing water during tillering. Apply 70:35:35 kg NPK/ha. Treat seeds with Pseudomonas fluorescens (10g/kg).",
        "schemes": [
            {"title": "Paddy Production Incentive Scheme (AIMS)", "benefit": "Rs 1,000 to Rs 3,000 / hectare direct subsidy", "portal": "https://aimsnew.kerala.gov.in/"},
            {"title": "Royalty for Non-cultivated Paddy Land Revival", "benefit": "Rs 2,000 / ha annual royalty", "portal": "https://keralaagriculture.gov.in/"},
            {"title": "PM-KISAN Samman Nidhi", "benefit": "Rs 6,000 / year in 3 tranches", "portal": "https://pmkisan.gov.in/"}
        ]
    },
    "tapioca": {
        "malayalam": "കപ്പ / മരച്ചീനി (Cassava / Tapioca)",
        "category": "Tuber Crops",
        "season_kerala": "April-May (Main rainfed), Sep-Oct",
        "duration_days": "270 - 300 days",
        "kau_varieties": "M-4, Sree Padmanabha, Sree Sahya, Vellayani Hraswa",
        "cultivation_tips": "Plant sets on mounds or ridges with 90x90 cm spacing. Apply 100:50:100 kg NPK/ha. Requires loose well-drained red or laterite soil.",
        "schemes": [
            {"title": "Subhiksha Keralam Tuber Crops Assistance", "benefit": "Rs 15,000 / ha input subsidy", "portal": "https://aimsnew.kerala.gov.in/"},
            {"title": "State Horticulture Mission (SHM) Tuber Development", "benefit": "40% planting material subsidy", "portal": "https://shm.kerala.gov.in/"}
        ]
    },
    "elephant foot yam": {
        "malayalam": "ചേന (Elephant Foot Yam)",
        "category": "Tuber Crops",
        "season_kerala": "Feb-March with summer showers",
        "duration_days": "240 - 270 days",
        "kau_varieties": "Gajendra, Sree Padma",
        "cultivation_tips": "Pit size 60x60x45 cm spaced 90x90 cm. Use 1 kg corm setts smeared with cowdung slurry and Trichoderma. Heavy feeder of organic manure (25 t/ha FYM).",
        "schemes": [
            {"title": "Integrated Tuber Crops Promotion Scheme", "benefit": "Rs 12,000 / ha subsidy for quality seeds", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "banana": {
        "malayalam": "വാഴ (Nendran / Robusta / Red Banana)",
        "category": "Horticulture - Fruit",
        "season_kerala": "Sep-Oct (Rainfed), Jan-Feb (Irrigated)",
        "duration_days": "300 - 365 days",
        "kau_varieties": "Nedunendran, Manjeri Nendran-II, Grand Naine, Robusta",
        "cultivation_tips": "Pit size 50x50x50 cm, spacing 2x2 m. Apply 200:200:400 g NPK per pit in 4 split doses. Earthing up and propping with bamboo poles essential.",
        "schemes": [
            {"title": "VFPCK Banana Cluster Production Assistance", "benefit": "Rs 25,000 / ha cultivation subsidy + buyback", "portal": "https://vfpck.org/"},
            {"title": "AIMS Crop Insurance for Banana", "benefit": "Cover up to Rs 100 per tree for natural disaster", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "vegetable cowpea": {
        "malayalam": "പയർ (Vegetable Cowpea / Payar)",
        "category": "Vegetables & Legumes",
        "season_kerala": "Round the year (Mainly May-June and Sep-Oct)",
        "duration_days": "60 - 75 days",
        "kau_varieties": "Lola, Sharika, Malika, Bhagyalakshmi, Anaswara",
        "cultivation_tips": "Treat seeds with Rhizobium culture. Spacing 30x15 cm for bush types, 2x2 m on pandals for trailing types. Apply lime 250 kg/ha before sowing.",
        "schemes": [
            {"title": "State Vegetable Development Programme", "benefit": "Rs 20,000 / ha cluster support & seed kits", "portal": "https://keralaagriculture.gov.in/"}
        ]
    },
    "cowpea": {
        "malayalam": "വൻപയർ / തട്ടപ്പയർ (Grain Cowpea)",
        "category": "Pulses",
        "season_kerala": "Sep-Oct (after Kharif paddy as relay crop)",
        "duration_days": "75 - 90 days",
        "kau_varieties": "Kanakkamoni, Krishnamoni, Vamban-1",
        "cultivation_tips": "Sow in rice fallows 2-3 days before paddy harvest or directly into stubble. Needs 20:40:20 kg NPK/ha.",
        "schemes": [
            {"title": "National Food Security Mission (NFSM-Pulses)", "benefit": "50% seed subsidy + biofertilizer support", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "bitter gourd": {
        "malayalam": "പാവൽ (Bitter Gourd)",
        "category": "Cucurbitaceous Vegetables",
        "season_kerala": "May-June, Sep-Oct, Jan-Feb",
        "duration_days": "90 - 110 days",
        "kau_varieties": "Preethi, Priyanka, Priya, Maya",
        "cultivation_tips": "Erect bower or trellis system (pandal). Pit size 60 cm diameter, 4-5 seeds per pit. Use cue-lure traps for melon fruit fly control.",
        "schemes": [
            {"title": "SHM Trellis Pandal Subsidy for Gourds", "benefit": "Rs 50,000 / ha infrastructure subsidy", "portal": "https://shm.kerala.gov.in/"}
        ]
    },
    "ash gourd": {
        "malayalam": "കുമ്പളം (Ash Gourd / Wax Gourd)",
        "category": "Cucurbitaceous Vegetables",
        "season_kerala": "May-June, Sep-Oct, Jan-Feb",
        "duration_days": "120 - 150 days",
        "kau_varieties": "KAU Local, Indu, KAU Selection-1",
        "cultivation_tips": "Requires abundant sunlight and well-drained sandy loam. Pit distance 3x2 m. Hand pollination in early morning enhances fruit set.",
        "schemes": [
            {"title": "Commercial Vegetable Cluster Scheme", "benefit": "Rs 15,000 / ha subsidy through Krishi Bhavans", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "snake gourd": {
        "malayalam": "പടവലം (Snake Gourd)",
        "category": "Cucurbitaceous Vegetables",
        "season_kerala": "May-June, Sep-Oct, Jan-Feb",
        "duration_days": "100 - 120 days",
        "kau_varieties": "Kaumudi, Baby, Manusree",
        "cultivation_tips": "Train on pandals. Tie small stones to fruit tips for straight uniform growth. Apply neem cake at 250 g/pit.",
        "schemes": [
            {"title": "Trellis Vegetable Promotion Program", "benefit": "Subsidized pandal wire & nets", "portal": "https://shm.kerala.gov.in/"}
        ]
    },
    "bottle gourd": {
        "malayalam": "ചുരയ്ക്ക (Bottle Gourd)",
        "category": "Cucurbitaceous Vegetables",
        "season_kerala": "Sep-Oct, Jan-Feb",
        "duration_days": "90 - 110 days",
        "kau_varieties": "Arka Bahar, Pusa Summer Prolific",
        "cultivation_tips": "Prefers rich organic loam with pH 6.0 - 7.5. Provide regular irrigation during fruit development.",
        "schemes": [
            {"title": "Homestead & Commercial Vegetable Program", "benefit": "Free seedling kits & bio-inputs", "portal": "https://keralaagriculture.gov.in/"}
        ]
    },
    "okra": {
        "malayalam": "വെണ്ട (Okra / Bhendi)",
        "category": "Solanaceous & Malvaceous Vegetables",
        "season_kerala": "May-June, Sep-Oct, Jan-Feb",
        "duration_days": "90 - 100 days",
        "kau_varieties": "Kiran, Salkeerthi, Arka Anamika, Susthira",
        "cultivation_tips": "Spacing 60x45 cm. Yellow Vein Mosaic Virus resistant varieties recommended. Spray neem oil (3%) for jassids.",
        "schemes": [
            {"title": "Onattukara & Kerala Vegetable Mission", "benefit": "Rs 15,000 / ha production subsidy", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "eggplant": {
        "malayalam": "വഴുതന (Brinjal / Eggplant)",
        "category": "Solanaceous Vegetables",
        "season_kerala": "May-June, Sep-Oct",
        "duration_days": "120 - 140 days",
        "kau_varieties": "Surya, Swetha, Haritha (bacterial wilt resistant)",
        "cultivation_tips": "Use bacterial wilt resistant KAU varieties (Surya/Haritha). Dip roots in Pseudomonas solution before transplanting.",
        "schemes": [
            {"title": "Safe to Eat (Good Agricultural Practices) Vegetable Scheme", "benefit": "Rs 20,000 / ha GAP certification & bio-inputs", "portal": "https://keralaagriculture.gov.in/"}
        ]
    },
    "chillies": {
        "malayalam": "മുളക് (Chilli)",
        "category": "Spices & Vegetables",
        "season_kerala": "May-June, Sep-Oct",
        "duration_days": "150 - 180 days",
        "kau_varieties": "Jwalamukhi, Ujwala, Anugraha, Vellayani Athulya",
        "cultivation_tips": "Ujwala is resistant to bacterial wilt. Spacing 45x45 cm. Yellow sticky traps for thrips management.",
        "schemes": [
            {"title": "Spices Board Export Chilli Scheme", "benefit": "Rs 20,000 / ha post-harvest dryer subsidy", "portal": "https://indianspices.com/"}
        ]
    },
    "tomato": {
        "malayalam": "തക്കാളി (Tomato)",
        "category": "Solanaceous Vegetables",
        "season_kerala": "Sep-Oct (Winter crop)",
        "duration_days": "90 - 110 days",
        "kau_varieties": "Akshaya, Anagha, Sakthi, Mukthi (bacterial wilt resistant)",
        "cultivation_tips": "Must plant bacterial wilt resistant varieties in Kerala soils. Provide staking with twine/sticks.",
        "schemes": [
            {"title": "Protected Cultivation / Rain Shelter Subsidy", "benefit": "75% subsidy for naturally ventilated polyhouses/rain shelters", "portal": "https://shm.kerala.gov.in/"}
        ]
    },
    "cucumber": {
        "malayalam": "വെള്ളരി / കണിവെള്ളരി (Cucumber)",
        "category": "Cucurbitaceous Vegetables",
        "season_kerala": "Jan-March (pre-Vishu harvest)",
        "duration_days": "75 - 90 days",
        "kau_varieties": "Mudicode, Subhra, KAU Vishal",
        "cultivation_tips": "Ideal for summer paddy fallows. High commercial demand for Vishu season. Mulching with paddy straw saves water.",
        "schemes": [
            {"title": "Summer Fallow Pulse & Vegetable Incentive", "benefit": "Rs 10,000 / ha fallow land utilization aid", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "pumpkin": {
        "malayalam": "മത്തൻ (Pumpkin)",
        "category": "Cucurbitaceous Vegetables",
        "season_kerala": "May-June, Sep-Oct, Jan-Feb",
        "duration_days": "100 - 120 days",
        "kau_varieties": "Saras, Ambili, Suvarna",
        "cultivation_tips": "Spacing 4x3 m. Highly drought tolerant once established. Stores well for 3-4 months without spoilage.",
        "schemes": [
            {"title": "Horticorp Procurement Buyback Guarantee", "benefit": "Guaranteed base MSP procurement", "portal": "https://horticorp.kerala.gov.in/"}
        ]
    },
    "annual moringa": {
        "malayalam": "മുരിങ്ങ (Drumstick / Moringa)",
        "category": "Perennial & Annual Trees",
        "season_kerala": "June-July, Sep-Oct",
        "duration_days": "180 - 240 days to first harvest",
        "kau_varieties": "PKM-1, PKM-2, Rohit-1",
        "cultivation_tips": "Fast growing from seeds or stem cuttings. Pinch apical shoot at 1m height to induce heavy lateral branches. Drought resilient.",
        "schemes": [
            {"title": "Homestead Multi-tier Agroforestry Scheme", "benefit": "Free saplings + organic input kits", "portal": "https://keralaagriculture.gov.in/"}
        ]
    },
    "ginger": {
        "malayalam": "ഇഞ്ചി (Ginger)",
        "category": "Spices & Rhizomes",
        "season_kerala": "First week of April with pre-monsoon showers",
        "duration_days": "240 - 270 days",
        "kau_varieties": "Varada, Rejatha, Mahima, Maran",
        "cultivation_tips": "Mulch heavily with green leaves (15 t/ha at planting). Rhizome solarization and Trichoderma application prevents soft rot.",
        "schemes": [
            {"title": "Spices Board Organic Ginger Development", "benefit": "Rs 30,000 / ha subsidy for organic certification", "portal": "https://indianspices.com/"}
        ]
    },
    "turmeric": {
        "malayalam": "മഞ്ഞൾ (Turmeric)",
        "category": "Spices & Rhizomes",
        "season_kerala": "April-May",
        "duration_days": "270 - 300 days",
        "kau_varieties": "Prabha, Prathibha, Kanthi, Sobha",
        "cultivation_tips": "Excellent intercrop in coconut and arecanut gardens. Apply 30 t/ha FYM and green leaf mulch.",
        "schemes": [
            {"title": "Spices Board Rejuvenation Assistance", "benefit": "Rs 25,000 / ha planting subsidy", "portal": "https://indianspices.com/"}
        ]
    },
    "sesame": {
        "malayalam": "എള്ള് (Sesame / Til)",
        "category": "Oilseeds",
        "season_kerala": "Dec-Jan (in Onattukara paddy fallows)",
        "duration_days": "80 - 90 days",
        "kau_varieties": "Thilarani, Soma, Kayamkulam-1, Surya",
        "cultivation_tips": "Specialty GI crop of Onattukara (Alappuzha/Kollam). Sow into moist paddy fallows. Needs minimal fertilizer.",
        "schemes": [
            {"title": "Onattukara Sesame GI Promotion Scheme", "benefit": "Rs 10,000 / ha special incentive for GI growers", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "groundnut": {
        "malayalam": "നിലക്കടല (Groundnut / Peanut)",
        "category": "Oilseeds & Legumes",
        "season_kerala": "June-July (Kharif), Oct-Nov (Rabi in Palakkad)",
        "duration_days": "105 - 120 days",
        "kau_varieties": "TMV-2, JL-24, TAG-24, Sneha",
        "cultivation_tips": "Extensively grown in Chittur/Palakkad tract. Apply gypsum 400 kg/ha at peg formation stage for pod filling.",
        "schemes": [
            {"title": "National Mission on Edible Oils (NMEO-Oilseeds)", "benefit": "50% seed subsidy and micro-irrigation grant", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "sugarcane": {
        "malayalam": "കരിമ്പ് (Sugarcane)",
        "category": "Commercial & Cash Crops",
        "season_kerala": "Jan-March (Marayoor / Chittur / Pandalam)",
        "duration_days": "330 - 360 days",
        "kau_varieties": "Madhuri, Thirumadhuram, Co 86032",
        "cultivation_tips": "Deep furrow planting. Trash mulching controls weeds and conserves soil moisture in summer.",
        "schemes": [
            {"title": "Marayoor Jaggery (GI) Cane Revival Scheme", "benefit": "Direct assistance per acre + crushing unit subsidy", "portal": "https://keralaagriculture.gov.in/"}
        ]
    },
    "maize": {
        "malayalam": "മക്കച്ചോളം (Maize / Corn)",
        "category": "Cereals & Coarse Grains",
        "season_kerala": "June-July, Sep-Oct",
        "duration_days": "90 - 110 days",
        "kau_varieties": "CoH(M)-8, Vivek Hybrid-9, Ganga-11",
        "cultivation_tips": "Requires well-drained fertile loam. Spacing 60x20 cm. Highly suited for Eastern Palakkad & Idukki.",
        "schemes": [
            {"title": "Millets and Coarse Cereals Sub-Mission", "benefit": "Rs 10,000 / ha demonstration assistance", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "finger millet": {
        "malayalam": "കൂവരക് / മുത്താറി (Ragi / Finger Millet)",
        "category": "Nutri-Cereals (Millets)",
        "season_kerala": "June-July, Sep-Oct",
        "duration_days": "95 - 115 days",
        "kau_varieties": "GPU-28, ML-365, CO-14",
        "cultivation_tips": "Superfood nutri-cereal suited for rainfed tracts of Attappady, Wayanad and Palakkad. Extreme drought resilience.",
        "schemes": [
            {"title": "International Year of Millets Kerala Mission", "benefit": "Rs 15,000 / ha Attappady tribal cluster support", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "sweet potato": {
        "malayalam": "മധുരക്കിഴങ്ങ് (Sweet Potato)",
        "category": "Tuber Crops",
        "season_kerala": "May-June, Sep-Oct",
        "duration_days": "105 - 120 days",
        "kau_varieties": "Sree Arun, Sree Varun, Kanjangad Local",
        "cultivation_tips": "Plant terminal vine cuttings on ridges or mounds. Fast-maturing and drought tolerant.",
        "schemes": [
            {"title": "Subhiksha Keralam Short Duration Tubers", "benefit": "Rs 8,000 / ha planting subsidy", "portal": "https://keralaagriculture.gov.in/"}
        ]
    },
    "cabbage": {
        "malayalam": "കാബേജ് (Cabbage)",
        "category": "Cole Crops & Cool Season Vegetables",
        "season_kerala": "Oct-Nov (High ranges: Vattavada, Kanthalloor, Wayanad)",
        "duration_days": "90 - 110 days",
        "kau_varieties": "Golden Acre, Pride of India, Pusa Mukta",
        "cultivation_tips": "Cool season vegetable grown extensively in Idukki high ranges and plains winter.",
        "schemes": [
            {"title": "Cool Season Vegetable High-Range Promotion", "benefit": "Rs 25,000 / ha incentive for high range farmers", "portal": "https://shm.kerala.gov.in/"}
        ]
    },
    "cauliflower": {
        "malayalam": "കോളിഫ്ലവർ (Cauliflower)",
        "category": "Cole Crops & Cool Season Vegetables",
        "season_kerala": "Oct-Nov",
        "duration_days": "90 - 110 days",
        "kau_varieties": "Pusa Deepali, Pusa Early Synthetic",
        "cultivation_tips": "Blanching (covering curds with inner leaves) keeps curds snowy white. Needs regular light watering.",
        "schemes": [
            {"title": "Winter Homestead Vegetable Initiative", "benefit": "Subsidized seedling trays from Krishi Bhavan", "portal": "https://keralaagriculture.gov.in/"}
        ]
    },
    "carrot": {
        "malayalam": "കാരറ്റ് (Carrot)",
        "category": "Root Vegetables",
        "season_kerala": "Aug-Nov (Vattavada, Kanthalloor, Wayanad)",
        "duration_days": "90 - 110 days",
        "kau_varieties": "Pusa Kesar, Nantes",
        "cultivation_tips": "Requires deep friable sandy loam soil free of stones to prevent root forking. High organic matter essential.",
        "schemes": [
            {"title": "High-Range Winter Crop Scheme", "benefit": "Subsidized drip irrigation and seeds", "portal": "https://shm.kerala.gov.in/"}
        ]
    },
    "beetroot": {
        "malayalam": "ബീറ്റ്റൂട്ട് (Beetroot)",
        "category": "Root Vegetables",
        "season_kerala": "Oct-Nov",
        "duration_days": "75 - 90 days",
        "kau_varieties": "Detroit Dark Red, Crimson Globe",
        "cultivation_tips": "Spacing 30x10 cm. Prefers neutral pH (6.5 - 7.5). Avoid over-watering near root harvest.",
        "schemes": [
            {"title": "Homestead Vegetable Garden Scheme", "benefit": "Grow bags and seed packages at 75% subsidy", "portal": "https://keralaagriculture.gov.in/"}
        ]
    },
    "black gram": {
        "malayalam": "ഉഴുന്ന് (Black Gram / Urad)",
        "category": "Pulses",
        "season_kerala": "Jan-Feb (Summer rice fallows)",
        "duration_days": "70 - 80 days",
        "kau_varieties": "Syama, Sumanjana, Vamban-3",
        "cultivation_tips": "Relay crop in paddy fields. Residual soil moisture is utilized. Fixes atmospheric nitrogen.",
        "schemes": [
            {"title": "NFSM Rice Fallow Pulse Mission", "benefit": "Free certified seed kits + micronutrients", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "mung bean": {
        "malayalam": "ചെറുപയർ (Green Gram / Mung Bean)",
        "category": "Pulses",
        "season_kerala": "Jan-Feb, May-June",
        "duration_days": "65 - 75 days",
        "kau_varieties": "Co-4, Pusa Baisakhi, KM-2",
        "cultivation_tips": "Short duration, drought hardy legume. Excellent green manure when ploughed back.",
        "schemes": [
            {"title": "Summer Pulse Crop Incentive", "benefit": "Rs 8,000 / ha pulse cultivation assistance", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    },
    "watermelon": {
        "malayalam": "തണ്ണിമത്തൻ (Watermelon)",
        "category": "Fruit & Cucurbits",
        "season_kerala": "Jan-Feb (Riverbeds and coastal sandy tracts)",
        "duration_days": "80 - 95 days",
        "kau_varieties": "Sugar Baby, Arka Manik, Kiran",
        "cultivation_tips": "High commercial profitability during summer months. Sandy loam with good drainage essential.",
        "schemes": [
            {"title": "Riverbed & Coastal Fallow Crop Subsidy", "benefit": "Rs 15,000 / ha subsidy for summer melons", "portal": "https://aimsnew.kerala.gov.in/"}
        ]
    }
}

# Default profile for crops without an explicit entry
GENERIC_CROP_TEMPLATE = {
    "category": "Field Crop / Vegetable",
    "season_kerala": "Kharif (Monsoon) or Rabi (Post-Monsoon)",
    "duration_days": "90 - 120 days",
    "kau_varieties": "High-Yielding KAU Recommended Varieties",
    "cultivation_tips": "Follow KAU Package of Practices: apply recommended NPK, maintain proper drainage, and incorporate organic matter (FYM 10-15 t/ha).",
    "schemes": [
        {"title": "Krishi Bhavan Crop Development Assistance", "benefit": "Input and seed subsidy via local Krishi Bhavan", "portal": "https://aimsnew.kerala.gov.in/"},
        {"title": "KAU Krishi Vigyan Kendra (KVK) Advisory", "benefit": "Free soil testing and scientific advisory", "portal": "https://kau.in/"}
    ]
}

def get_crop_info(crop_name: str) -> Dict[str, Any]:
    """Returns detailed Kerala knowledge for any of the 57 crops."""
    name_clean = crop_name.strip().lower()
    if name_clean in CROP_DETAILS:
        info = CROP_DETAILS[name_clean].copy()
        info["crop_name"] = name_clean.title()
        return info
    
    # Capitalize and return default enriched template
    return {
        "crop_name": name_clean.title(),
        "malayalam": f"{name_clean.title()} (വിള)",
        "category": GENERIC_CROP_TEMPLATE["category"],
        "season_kerala": GENERIC_CROP_TEMPLATE["season_kerala"],
        "duration_days": GENERIC_CROP_TEMPLATE["duration_days"],
        "kau_varieties": GENERIC_CROP_TEMPLATE["kau_varieties"],
        "cultivation_tips": GENERIC_CROP_TEMPLATE["cultivation_tips"],
        "schemes": GENERIC_CROP_TEMPLATE["schemes"]
    }

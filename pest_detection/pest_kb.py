"""
Kerala Agriculture Pest & Crop Disease Knowledge Base.
Grounded in Kerala Agricultural University (KAU) Package of Practices (POP)
and matched with Department of Agriculture & Farmers Welfare subsidy schemes.
"""

from typing import Dict, Any, List

PEST_DATABASE: Dict[str, Dict[str, Any]] = {
    "brown_planthopper": {
        "id": "brown_planthopper",
        "name": "Brown Planthopper (BPH)",
        "malayalam_name": "മുഞ്ഞ (ബ്രൗൺ പ്ലാന്റ് ഹോപ്പർ)",
        "scientific_name": "Nilaparvata lugens",
        "affected_crop": "Paddy (നെല്ല്)",
        "symptoms": [
            "Leaves turn yellow and dry up, forming circular dried patches known as 'Hopper Burn'.",
            "Nymphs and adults congregate at the base of the plant above the water level.",
            "Sooty mold develops on honeydew excreted by insects, turning base black."
        ],
        "organic_treatment": [
            "Drain the field water for 3 to 4 days to disrupt nymph survival.",
            "Apply Neem Oil emulsion (Azadirachtin 10000 ppm) @ 2 ml per litre of water.",
            "Spray entomopathogenic fungus Beauveria bassiana @ 5g/litre in the evening."
        ],
        "chemical_treatment": [
            "Spray Pymetrozine 50% WG @ 0.6 g/litre or Triflumuron 20% SC @ 1.25 ml/litre directed at the base.",
            "Avoid excessive use of synthetic pyrethroids which cause pest resurgence.",
            "Split nitrogen fertilizer doses and use potassium to increase crop resistance."
        ],
        "severity": "High",
        "eligible_schemes": [
            {
                "scheme_name": "Department Plant Protection & Biopesticide Distribution (AIMS)",
                "benefit": "50% subsidy on KAU-approved biopesticides and biocontrol agents",
                "portal_url": "https://aimsnew.kerala.gov.in/"
            },
            {
                "scheme_name": "Kerala State Natural Calamity / Pest Epidemic Crop Relief",
                "benefit": "Assistance up to ₹35,000 per hectare for major hopper burn damage",
                "portal_url": "https://aimsnew.kerala.gov.in/"
            }
        ]
    },
    "rhinoceros_beetle": {
        "id": "rhinoceros_beetle",
        "name": "Coconut Rhinoceros Beetle",
        "malayalam_name": "ചെല്ലി / കൊമ്പൻ ചെല്ലി",
        "scientific_name": "Oryctes rhinoceros",
        "affected_crop": "Coconut (തെങ്ങ്)",
        "symptoms": [
            "Characteristic geometric 'V-shaped' or scissor-like cuts on opened coconut leaves.",
            "Holes bored into the crown and spathe with chewed fibrous frass protruding.",
            "Stunted palm growth and death of growing spindle in severe juvenile infestations."
        ],
        "organic_treatment": [
            "Hook out adult beetles from the crown using an iron wire hook.",
            "Fill innermost leaf axils with a 1:1 mixture of Sevidol/Naphthalene balls and sand (10.5g/palm).",
            "Apply green muscardine fungus Metarhizium anisopliae @ 5 x 10^11 spores/m3 to compost/manure pits.",
            "Install Rhinolure pheromone traps @ 1 trap per 2 hectares."
        ],
        "chemical_treatment": [
            "Place 3 Naphthalene balls (3.5g each) in innermost leaf axils and cover with sand twice a year.",
            "Prophylactic crown application of Chlorantraniliprole 0.4% G (5g per palm) during pre-monsoon."
        ],
        "severity": "Medium",
        "eligible_schemes": [
            {
                "scheme_name": "Coconut Development Board Laying out of Demonstration Plots (LODP)",
                "benefit": "Financial assistance of ₹35,000/ha for integrated pest management (IPM)",
                "portal_url": "https://coconutboard.gov.in/"
            },
            {
                "scheme_name": "AIMS Coconut Comprehensive Health Management Scheme",
                "benefit": "Subsidized pheromone traps and biocontrol kits through Krishi Bhavan",
                "portal_url": "https://aimsnew.kerala.gov.in/"
            }
        ]
    },
    "pepper_quick_wilt": {
        "id": "pepper_quick_wilt",
        "name": "Pepper Quick Wilt / Foot Rot",
        "malayalam_name": "ദ്രുതവാട്ടം (കുരുമുളക്)",
        "scientific_name": "Phytophthora capsici",
        "affected_crop": "Black Pepper (കുരുമുളക്)",
        "symptoms": [
            "Sudden blackening and flaccidity of tender leaves followed by rapid defoliation.",
            "Collar rot with peeling of bark near ground level emitting a foul odor.",
            "Complete wilting and vine death within 10 to 14 days of monsoon onset."
        ],
        "organic_treatment": [
            "Ensure proper drainage in pepper gardens before southwest monsoon.",
            "Soil drenching and basin application of Trichoderma viride / harzianum enriched farmyard manure @ 5 kg/vine.",
            "Spray 1% Bordeaux mixture on foliage and drench collar region with 0.2% Copper Oxychloride."
        ],
        "chemical_treatment": [
            "Foliar spray with Potassium phosphonate (Akomin) @ 0.3% (3 ml/litre) before monsoon.",
            "Soil drenching with Metalaxyl-Mancozeb (Ridomil MZ) @ 1.25 g/litre at onset of monsoon."
        ],
        "severity": "Critical",
        "eligible_schemes": [
            {
                "scheme_name": "Spices Board Pepper Rejuvenation & Disease Management Scheme",
                "benefit": "50% replanting and disease control subsidy up to ₹40,000 per grower",
                "portal_url": "https://www.indianspices.com/"
            },
            {
                "scheme_name": "State Horticulture Mission Kerala - Spices Development",
                "benefit": "Assistance for prophylactic bio-agent application and copper fungicides",
                "portal_url": "https://aimsnew.kerala.gov.in/"
            }
        ]
    },
    "banana_pseudostem_weevil": {
        "id": "banana_pseudostem_weevil",
        "name": "Banana Pseudostem Weevil",
        "malayalam_name": "തടതുരപ്പൻ പുഴു (വാഴ)",
        "scientific_name": "Odoiporus longicollis",
        "affected_crop": "Banana / Plantain (വാഴ)",
        "symptoms": [
            "Small pin-head size holes on pseudostem with transparent jelly-like gummy exudation.",
            "Internal tunneling in pseudostem by grubs leading to rotting and breaking under wind.",
            "Premature yellowing of lower leaves and failure of bunch emergence."
        ],
        "organic_treatment": [
            "Clean cultivation: remove dried leaves and decaying sheath materials regularly.",
            "Install longitudinal split pseudostem traps or disc-on-stump traps @ 65 per hectare.",
            "Swab stem with Beauveria bassiana @ 20g/litre or entomopathogenic nematode (EPN) suspension."
        ],
        "chemical_treatment": [
            "Stem injection or spray with Chlorpyrifos 20 EC @ 2.5 ml/litre or Fipronil 5 SC @ 1.5 ml/litre.",
            "Injection of 2 ml insecticide solution into pseudostem at 30, 60, and 90 days after planting."
        ],
        "severity": "High",
        "eligible_schemes": [
            {
                "scheme_name": "AIMS Integrated Pest Management (IPM) in Banana",
                "benefit": "Subsidized pheromone lure traps and biocontrol kits via Krishi Bhavan",
                "portal_url": "https://aimsnew.kerala.gov.in/"
            },
            {
                "scheme_name": "VFPCK Banana Farmer Protection Scheme",
                "benefit": "Production inputs and crop loss risk coverage",
                "portal_url": "https://aimsnew.kerala.gov.in/"
            }
        ]
    },
    "fall_armyworm": {
        "id": "fall_armyworm",
        "name": "Fall Armyworm (FAW)",
        "malayalam_name": "പട്ടാളപ്പുഴു (ഫാൾ ആർമിവേം)",
        "scientific_name": "Spodoptera frugiperda",
        "affected_crop": "Maize, Fodder, Millets & Vegetables (ചോളം, പച്ചക്കറി)",
        "symptoms": [
            "Severe leaf skeletonization with paper-like window panes on young whorl leaves.",
            "Extensive fecal frass (sawdust-like droppings) packed deep inside the central whorl.",
            "Destruction of growing funnel leaves leading to total crop defoliation."
        ],
        "organic_treatment": [
            "Intercrop with cowpea or pulses to increase predatory natural enemies.",
            "Erect pheromone traps @ 12 traps/ha for monitoring and mass trapping.",
            "Spray Metarhizium rileyi or Bacillus thuringiensis (Bt) kurstaki @ 2g/litre."
        ],
        "chemical_treatment": [
            "Poison baiting with jaggery (10 kg) + rice bran (10 kg) + Thiodicarb (100g) per hectare.",
            "Foliar spray with Chlorantraniliprole 18.5 SC @ 0.4 ml/litre or Emamectin Benzoate 5 SG @ 0.4 g/litre."
        ],
        "severity": "Critical",
        "eligible_schemes": [
            {
                "scheme_name": "State Mission on Millets & Fodder Pest Management",
                "benefit": "Free distribution of pheromone lures and bio-agent inputs",
                "portal_url": "https://aimsnew.kerala.gov.in/"
            }
        ]
    },
    "tea_mosquito_bug": {
        "id": "tea_mosquito_bug",
        "name": "Tea Mosquito Bug",
        "malayalam_name": "തേയില കൊതുക് (കശുമാവ് / കൊക്കോ)",
        "scientific_name": "Helopeltis antonii",
        "affected_crop": "Cashew, Cocoa, Cardamom (കശുമാവ്, കൊക്കോ, ഏലം)",
        "symptoms": [
            "Angular necrotic spots and water-soaked lesions on tender shoots, leaves, and panicles.",
            "Shoots dry up displaying 'blossom blight' appearance.",
            "Corky scabs on tender nuts and cherelles."
        ],
        "organic_treatment": [
            "Prune infected branches and destroy them before new flushing season.",
            "Spray 5% neem seed kernel extract (NSKE) or Pongamia oil 3% during flushing and flowering."
        ],
        "chemical_treatment": [
            "Spray Lambda cyhalothrin 5 EC @ 0.6 ml/litre or Thiamethoxam 25 WG @ 0.2 g/litre during morning hours."
        ],
        "severity": "Medium",
        "eligible_schemes": [
            {
                "scheme_name": "Cashew Development Board Rejuvenation & Plant Protection Scheme",
                "benefit": "Subsidy for plant protection sprayers and approved formulations",
                "portal_url": "https://aimsnew.kerala.gov.in/"
            }
        ]
    },
    "healthy_crop": {
        "id": "healthy_crop",
        "name": "Healthy Crop / No Active Pest Infestation",
        "malayalam_name": "ആരോഗ്യമുള്ള വിള / രോഗബാധയില്ല",
        "scientific_name": "Planta sana",
        "affected_crop": "All Crops (എല്ലാ വിളകളും)",
        "symptoms": [
            "Vigorous foliage, uniform chlorophyll pigmentation, and normal growth nodes.",
            "No visible leaf lesions, borer holes, or fungal spore colonies detected."
        ],
        "organic_treatment": [
            "Continue prophylactic biopesticide sprays (Panchagavya 3% or Jeevamrutha) once every 15 days.",
            "Maintain soil organic carbon with farmyard manure and green manuring."
        ],
        "chemical_treatment": [
            "No chemical intervention required. Avoid unnecessary prophylactic pesticide sprays."
        ],
        "severity": "None",
        "eligible_schemes": [
            {
                "scheme_name": "Paramparagat Krishi Vikas Yojana (PKVY) - Organic Farming Promotion",
                "benefit": "Assistance up to ₹50,000 per hectare over 3 years for certified organic farming",
                "portal_url": "https://aimsnew.kerala.gov.in/"
            }
        ]
    }
}

def get_pest_info(pest_key: str) -> Dict[str, Any]:
    """Retrieves pest information from KB by key, or returns healthy plant fallback."""
    return PEST_DATABASE.get(pest_key, PEST_DATABASE["healthy_crop"])


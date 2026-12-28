"""18 Distinct Rigged MakeHuman Characters (All Ages, Genders, Indian & World Attire) for Asset Vault."""

def mac_any(gender="male", age="young", eth="asian", musc=0.48, wt=0.46):
    m = {}
    age_k = age if age in ("young", "old", "child") else "young"
    m[f"macrodetails/{eth}-{gender}-{age_k}"] = 0.85
    if eth != "caucasian":
        m[f"macrodetails/caucasian-{gender}-{age_k}"] = 0.15
    for mu, kw in (("averagemuscle", 1 - abs(musc - 0.5) * 2), ("maxmuscle", max(0, musc * 2 - 1)), ("minmuscle", max(0, 1 - musc * 2))):
        for w, kk in (("averageweight", 1 - abs(wt - 0.5) * 2), ("maxweight", max(0, wt * 2 - 1)), ("minweight", max(0, 1 - wt * 2))):
            if kw * kk > 0.01:
                m[f"macrodetails/universal-{gender}-{age_k}-{mu}-{w}"] = kw * kk
    return m

def bclean(name, macro, face, proxies, skin, smock=None):
    if os.path.exists(f"web/assets/{name}.bin"):
        return
    bake(name, macro, face, proxies, smock=smock, skin=skin)

SK_M_Y = "young_asian_male/textures/young_lightskinned_male_diffuse3.png"
SK_M_M = "middleage_asian_male/textures/middleage_lightskinned_male_diffuse2.png"
SK_M_O = "old_asian_male/textures/old_lightskinned_male_diffuse2.png"
SK_F_Y = "young_asian_female/textures/young_lightskinned_female_diffuse3.png"
SK_F_M = "middleage_asian_female/textures/middleage_lightskinned_female_diffuse2.png"
SK_C_Y = "young_caucasian_male/textures/young_lightskinned_male_diffuse2.png"

# 1. Young Casual Man
bclean("man_casual", mac_any("male", "young", "asian", 0.5, 0.44), {"head/head-oval": 0.4},
       base + [("eyebrows", "eyebrow003"), ("hair", "short02"), ("clothes", "male_casualsuit01"), ("clothes", "shoes02")], SK_M_Y)

# 2. Businessman / Politician / CEO Suit
bclean("man_suit_ceo", mac_any("male", "young", "asian", 0.45, 0.55), {"head/head-square": 0.4},
       base + [("eyebrows", "eyebrow007"), ("hair", "short04"), ("hair", "Moustache"), ("clothes", "male_elegantsuit01"), ("clothes", "shoes04")], SK_M_M)

# 3. Industrial / Construction Worker + Helmet
bclean("man_worker_helmet", mac_any("male", "young", "asian", 0.60, 0.46), {"head/head-oval": 0.35},
       base + [("eyebrows", "eyebrow003"), ("hair", "short02"), ("hair", "Moustache"), ("clothes", "male_worksuit01"), ("clothes", "pith_helmet"), ("clothes", "shoes03")], SK_M_Y)

# 4. Indian Villager / Farmer (Tunic & Sash + Trousers covering legs)
bclean("man_villager_kurta", mac_any("male", "young", "asian", 0.50, 0.38), {"head/head-oval": 0.45},
       base + [("eyebrows", "eyebrow003"), ("hair", "short01"), ("hair", "Moustache"), ("clothes", "male_casualsuit02"), ("clothes", "Asymmetric_Tunic_and_Sash"), ("clothes", "shoes01")], SK_M_M)

# 5. Male Doctor (White Coat)
bclean("man_doctor", mac_any("male", "young", "asian", 0.44, 0.46), {"head/head-rectangular": 0.35},
       base + [("eyebrows", "eyebrow007"), ("hair", "short04"), ("clothes", "Coat"), ("clothes", "male_casualsuit01"), ("clothes", "shoes04")], SK_M_M)

# 6. Police Inspector (Khaki / Pith Helmet)
bclean("man_police", mac_any("male", "young", "asian", 0.65, 0.52), {"head/head-square": 0.5},
       base + [("eyebrows", "eyebrow003"), ("hair", "short02"), ("hair", "Moustache"), ("clothes", "male_worksuit01"), ("clothes", "pith_helmet"), ("clothes", "shoes03")], SK_M_M)

# 7. Army Soldier (Camo Tee + Cargo + Helmet + Rucksack)
bclean("man_soldier", mac_any("male", "young", "asian", 0.72, 0.48), {"head/head-square": 0.45},
       base + [("eyebrows", "eyebrow003"), ("hair", "short01"), ("clothes", "short_tail_camo_tee"), ("clothes", "Tightjeans"), ("clothes", "pith_helmet"), ("clothes", "Rucksack1"), ("clothes", "shoes03")], SK_M_Y)

# 8. Scientist / Lab Researcher (Coat + Glasses + Gloves)
bclean("man_scientist", mac_any("male", "young", "caucasian", 0.40, 0.42), {"head/head-oval": 0.4},
       base + [("eyebrows", "eyebrow007"), ("hair", "short04"), ("clothes", "Coat"), ("clothes", "glasses"), ("clothes", "Harvey_MadScientistGlovesV1"), ("clothes", "male_casualsuit02"), ("clothes", "shoes04")], SK_C_Y)

# 9. Noir Detective / Agent (Fedora + Trench Coat)
bclean("man_detective", mac_any("male", "young", "caucasian", 0.52, 0.45), {"head/head-square": 0.45},
       base + [("eyebrows", "eyebrow007"), ("hair", "short02"), ("clothes", "Coat"), ("clothes", "fedora"), ("clothes", "male_casualsuit03"), ("clothes", "shoes04")], SK_C_Y)

# 10. Elder Wise Man (Full Beard + Old Skin + Sweater)
bclean("man_elder_beard", mac_any("male", "old", "asian", 0.35, 0.45), {"head/head-oval": 0.35},
       base + [("eyebrows", "eyebrow001"), ("hair", "short01"), ("hair", "Full_beard"), ("clothes", "Harvey_Sweater2"), ("clothes", "male_casualsuit02"), ("clothes", "shoes01")], SK_M_O)

# 11. Indian Woman in Saree
bclean("woman_saree", mac_any("female", "young", "asian", 0.42, 0.44), {"head/head-oval": 0.45},
       base + [("eyebrows", "eyebrow001"), ("hair", "Wig_bun_blonde"), ("clothes", "Sari1"), ("clothes", "shoes02")], SK_F_Y)

# 12. Modern Woman Casual
bclean("woman_casual", mac_any("female", "young", "asian", 0.45, 0.42), {"head/head-oval": 0.40},
       base + [("eyebrows", "eyebrow001"), ("hair", "ponytail01"), ("clothes", "female_casualsuit01"), ("clothes", "shoes02")], SK_F_Y)

# 13. Formal Businesswoman / Anchor
bclean("woman_exec", mac_any("female", "young", "asian", 0.44, 0.44), {"head/head-oval": 0.38},
       base + [("eyebrows", "eyebrow007"), ("hair", "bob01"), ("clothes", "female_casualsuit01"), ("clothes", "female_elegantsuit01"), ("clothes", "shoes05")], SK_F_M)

# 14. Woman Doctor / Nurse
bclean("woman_doctor", mac_any("female", "young", "asian", 0.42, 0.43), {"head/head-oval": 0.35},
       base + [("eyebrows", "eyebrow001"), ("hair", "long01"), ("clothes", "Tightjeans"), ("clothes", "Coat"), ("clothes", "shoes02")], SK_F_Y)

# 15. Sport Runner / Athlete Woman
bclean("woman_sport", mac_any("female", "young", "asian", 0.62, 0.40), {"head/head-oval": 0.35},
       base + [("eyebrows", "eyebrow001"), ("hair", "ponytail01"), ("clothes", "female_sportsuit01"), ("clothes", "shoes06")], SK_F_Y)

# 16. Boy Student / Kid (Backpack)
bclean("boy_student", mac_any("male", "child", "asian", 0.45, 0.45), {"head/head-oval": 0.4},
       base + [("eyebrows", "eyebrow003"), ("hair", "short02"), ("clothes", "male_casualsuit02"), ("clothes", "Rucksack1"), ("clothes", "shoes02")], SK_M_Y)

# 17. Girl Student / Kid (Dress + Leggings + Braid)
bclean("girl_student", mac_any("female", "child", "asian", 0.45, 0.45), {"head/head-oval": 0.4},
       base + [("eyebrows", "eyebrow001"), ("hair", "Braid01"), ("clothes", "Tightjeans"), ("clothes", "F_Dress_01"), ("clothes", "shoes02")], SK_F_Y)

# 18. Horror Shadow / Ghost Silhouette
bclean("horror_entity", mac_any("male", "young", "caucasian", 0.30, 0.25), {"head/head-oval": 0.5, **two("eyes/eye-bag-incr", 0.6)},
       base + [("eyebrows", "eyebrow007"), ("hair", "long2_alpha7"), ("clothes", "Coat"), ("clothes", "male_casualsuit03")], SK_M_O)

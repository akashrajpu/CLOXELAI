# Cast for the Mona Lisa short. Run: python <skill>/code3d/bake.py cast_mona.py (from the project folder)
# bake(name, macro, face_targets, proxies, smock=dict(...) or None, skin=...)
# mac(young, old, muscle, weight): age/build mix.  two('cheek/cheek-volume-decr', w): both sides.
bake('hero',mac(.88,.12,.45,.42),{'nose/nose-hump-incr':.7,'nose/nose-scale-vert-incr':.3,'nose/nose-scale-depth-incr':.35,'chin/chin-width-decr':.3,'head/head-oval':.5,'cheek/l-cheek-bones-incr':.4,'cheek/r-cheek-bones-incr':.4,**two('cheek/cheek-volume-decr',.35),**two('eyes/eye-scale-incr',.35)},
  base+[('eyebrows','eyebrow003'),('hair','short02'),('hair','Moustache'),('clothes','male_casualsuit01'),('clothes','shoes01')],smock=dict(off=.022,lo=.34,hi=.05,col=.5))
bake('cop1',mac(.6,.4,.6,.65),{'head/head-square':.6,'chin/chin-width-incr':.5,'nose/nose-scale-horiz-incr':.5,**two('eyes/eye-bag-incr',.5)},
  base+[('eyebrows','eyebrow001'),('hair','short04'),('hair','Moustache'),('clothes','male_casualsuit01'),('clothes','shoes03')],smock=dict(off=.016,lo=.16,hi=.055,col=.55),skin='middleage_caucasian_male/textures/middleage_lightskinned_male_diffuse.png')
bake('cop2',mac(.85,.15,.6,.4),{'head/head-rectangular':.7,'nose/nose-curve-concave':.5,'chin/chin-height-incr':.4},
  base+[('eyebrows','eyebrow007'),('hair','short04'),('clothes','male_casualsuit01'),('clothes','shoes03')],smock=dict(off=.016,lo=.16,hi=.055,col=.55))
bake('dealer',mac(.15,.85,.4,.7),{'head/head-round':.6,'nose/nose-volume-incr':.5,'neck/neck-double-incr':.6,**two('eyes/eye-bag-incr',.5)},
  base+[('eyebrows','eyebrow001'),('hair','short02'),('hair','Full_beard'),('clothes','male_elegantsuit01'),('clothes','shoes03')],skin='old_caucasian_male/textures/old_lightskinned_male_diffuse.png')

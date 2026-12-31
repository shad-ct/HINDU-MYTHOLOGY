"""Build linked, draft-only character review documents from explicit design seeds.

No network calls or image generation. Does not touch original source files.
"""
from pathlib import Path
import re, json, hashlib, datetime

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime.datetime.now().astimezone().isoformat(timespec='seconds')

# Name | Malayalam display | distinctive proposed design and dramatic behaviour.
# All ages, palettes and physiognomy below are creative proposals, not textual claims.
SEEDS = '''Ekalavya|ഏകലവ്യൻ|Young adult; deep warm brown skin, oval face, broad cheekbones, observant eyes, black hair in a practical low knot, lean archer. Forest-green shoulder cloth, brown handwoven dhoti, woven belt, bronze earrings, longbow and quiver. Quiet discipline; grief held in the eyes, never a caricature of a forest community.
Dronacharya|ദ്രോണാചാര്യർ|Elderly teacher; angular face, deep brow, greying tied hair, short white beard, wiry upright stance. Undyed cotton and ochre wrap, worn archery bracers, simple beads; commander variant adds restrained protection. Calm instruction becomes alarm and then grief; no ornate king's crown.
Arjuna|അർജുനൻ|Adult athletic archer; warm brown skin, long face, straight nose, concentrated eyes, thick black hair tied high. Indigo cloth, muted silver fittings, pale sash, traditional bow. Younger training and mature battlefield variants share the same eye shape; concentrated attention rather than permanent anger.
Karna|കർണ്ണൻ|Adult broad-shouldered warrior; bronze-brown skin, square jaw, long straight nose, deep-set eyes, long black hair pulled back. Burnished gold divine chest armour and matching earrings over oxblood and ochre garments. Generous open posture with restrained pride. Armour-on and post-donation states are mandatory; no blood in reference sheets.
Kunti|കുന്തി|Mature royal woman; warm brown skin, long oval face and watchful eyes, centre-parted dark hair streaked with grey. Muted maroon and ivory draped cloth, small gold ornaments. Young-mother variant retains her nose and eye shape. Affection and concealed sorrow should be readable without melodrama.
Surya|സൂര്യദേവൻ|Adult radiant deity; copper-brown skin with natural pores, strong composed face, dark wavy hair, upright symmetrical stance. Copper-gold crown, russet drapery, restrained sun-disc motif; luminosity sits behind rather than bleaching the face. Compassionate authority; chariot and horses are separate scene assets.
Indra|ഇന്ദ്രൻ|Mature celestial king; medium brown skin, rounded-square face, shaped dark beard, expressive proud eyes. Pale gold and storm-blue textiles, compact crown, separate vajra prop. Noble bearing can shift into anxiety and wounded pride. Brahmin-disguise design must keep the same underlying face and remove royal props.
Adhiratha|അധിരഥൻ|Middle-aged charioteer; warm brown weathered skin, broad gentle face, short dark beard, strong forearms. Clay-red cotton, indigo shoulder cloth, practical belt and chariot reins. Foster-parent warmth; no royal crown or costume suggesting helpless poverty.
Radha|രാധ — കർണ്ണന്റെ വളർത്തമ്മ|Mature foster mother of Karna; deep brown skin, broad face, kind dark eyes, black hair with silver at the temples in a low bun. Terracotta and cream cotton, modest bangles. Protective tenderness and concern. This identity is not Krishna's devotional Radha.
Abhimanyu|അഭിമന്യു|Youthful warrior with clearly young face, slim athletic build, warm brown skin and wavy dark hair. Blue-grey cloth, restrained bronze chest protection and bow. Hopeful courage, momentary fear, then resolve. Do not use an adult bodybuilder face or sexualised presentation; exact age is not locked by design.
Subhadra|സുഭദ്ര|Adult royal woman; warm brown skin, wide expressive eyes and a rounded face, long black braided hair. Yellow-cream and lapis cloth, small gold hair ornaments. Familial warmth and maternal dread; facial resemblance to Krishna is subtle, not an identical face.
Jayadratha|ജയദ്രഥൻ|Adult warrior king; medium brown skin, narrow face, pronounced nose, dark moustache and tied hair. Dusty plum and brass garments, compact crown and bow. Controlled confidence with defensive alertness; recognisable silhouette without a grotesque villain face.
Bhima|ഭീമൻ|Large muscular adult; deep brown skin, broad rounded jaw, thick brows, short tied dark hair. Rust and forest-green cloth, broad simple belt, weighty mace as a separate prop. Warm family affection as credible as fury; natural strongman proportions, not inflated anatomy.
Hidimbi|ഹിഡിംബി|Tall powerful adult forest woman; deep brown skin, broad cheekbones, long textured black hair, strong stance. Dark plum and leaf-green woven drapery, copper jewellery. Dignity, protectiveness and direct curiosity. Rakshasi identity does not require savage tribal stereotypes or sexualised costume.
Ghatotkacha|ഘടോൽക്കചൻ|Massive adult rakshasa warrior with deep brown skin, broad Bhima-like jaw, bald head and expressive dark eyes. Oxblood and dark bronze waist garments, broad cuffs, powerful grounded feet. Two states: neutral human-relative scale for review and explicit giant battle scale. Warmth and sacrifice accompany battle ferocity.
Duryodhana|ദുര്യോധനൻ|Adult muscular royal warrior; medium brown skin, broad square face, close dark beard and thick tied hair. Deep green, dark bronze and muted gold, separate mace. Commanding pride and real concern for allies; no automatic demonic eyes or darker skin as moral shorthand.
Yudhishthira|യുധിഷ്ഠിരൻ|Mature lean king; brown skin, long balanced face, thoughtful eyes, neatly tied dark hair and restrained beard. Ivory, muted saffron and a narrow gold border. Open hands and deliberative stance. Conflict over truth should show hesitation and shame, not a constantly smiling saint.
Nakula|നകുലൻ|Young adult athletic prince; warm brown skin, fine cheekbones, clear dark eyes, smooth jaw, shoulder-length tied hair. Pale blue and steel-grey with restrained ornament. Outwardly attentive and poised; family resemblance to Sahadeva but distinct eyebrow arc and hair fastening.
Sahadeva|സഹദേവൻ|Young adult athletic prince; warm brown skin, fine cheekbones shared with Nakula, slightly narrower eyes and quieter mouth, hair in lower knot. Sage green and ivory. Reflective listening, restrained sorrow and steady determination. Do not imply prophetic powers without selecting a source.
Draupadi|ദ്രൗപദി|Adult queen; deep brown skin, long expressive eyes, strong straight nose, thick black wavy hair. Deep indigo and crimson drapery, dignified gold jewellery. Regal self-possession, anger and grief given equal weight; never a passive decorative figure.
Ashwatthama|അശ്വത്ഥാമാവ്|Adult warrior; warm brown skin, long severe face, intense eyes, dark hair in high knot, short beard. Dark ochre and iron-grey cloth; forehead jewel belongs only to the selected pre-curse state. Grief develops into fury and exhaustion. Post-curse state removes jewel; no infected wound spectacle.
Kripacharya|കൃപാചാര്യർ|Older wiry teacher; brown skin, narrow lined face, small white beard, silver hair tied back. Ash-beige and faded blue cloth with simple archery gear. Measured guarded concern; distinguish from Drona through shorter beard and narrower build.
Kritavarma|കൃതവർമ്മാവ്|Adult Yadava commander; brown skin, broad nose, clipped beard, compact muscular frame. Dark olive and dull bronze, low helmet or tied hair depending on scene. Watchful practical restraint, morally uneasy silence; avoid duplicating Duryodhana's face.
Dhrishtadyumna|ധൃഷ്ടദ്യുമ്നൻ|Adult athletic Panchala warrior; warm brown skin, high cheekbones, strong chin, swept-back black hair. Red-orange cloth with restrained gold and bow. Resolute purposeful posture, anger without manic distortion; flame motifs are textile accents, not literal burning skin.
Shikhandi|ശിഖണ്ഡി|Adult male warrior in the war-period design; warm brown skin, long face, direct dark eyes, black hair tied back. Smoky violet and steel-blue protection, bow, straight confident stance. Share a subtle eye motif with prior-life Amba, not an identical costume. Respectful identity; no sensationalised body reveal.
Bhishma|ഭീഷ്മർ|Elderly tall warrior; medium brown lined skin, aquiline nose, deep-set eyes, long silver hair and white beard. White and muted silver, longbow. Young Devavrata has matching facial bone structure with black hair. Command, affection and solemn acceptance; arrow-bed is a later scene asset, not the base reference.
Shantanu|ശന്തനു|Mature king; warm brown skin, long nose and brow echoing Bhishma, black hair silvered at temples, short beard. Cream and antique-gold royal cloth, restrained crown. Tenderness and troubled desire; no borrowed actor resemblance.
Ganga|ഗംഗാദേവി|Adult river goddess; medium brown skin, long oval face, dark flowing hair, calm attentive eyes. Ivory, river-teal and restrained silver ornaments; water is a separate effects layer. Maternal tenderness and immense power without turning skin into transparent water.
Amba|അംബ|Adult princess; warm brown skin, long face, dark intense eyes, braided black hair. Early amber and deep rose royal drapery; later austere ochre with minimal ornaments. Resolve grows from hurt and refusal. Distinct from Ambika and Ambalika and from Shikhandi's later-life body.
Ambika|അംബിക|Adult royal woman; warm brown skin, rounded cheeks, wide dark eyes, black hair in formal braid. Dark green and ivory drapery with pearl accents. Apprehension and dignity; independently identifiable from her sisters.
Ambalika|അംബാലിക|Adult royal woman; medium brown skin, narrower face, softer brow and black hair in low braided coil. Dusty peach and cream, small gold ornaments. Quiet unease and composure; do not permanently whiten her complexion as a simplistic emotional effect.
King Shalva|ശാൽവൻ|Adult king; warm brown skin, long angular face, arched brows, dark moustache and beard. Slate-blue and bronze royal garments. Pride, uncertainty and refusal expressed by posture. Distinguish this Amba-story king from unrelated similarly named figures.
Parashurama|പരശുരാമൻ|Mature ascetic warrior; deep brown skin, broad brow, long dark beard and matted hair. Ochre cloth, plain sacred thread and separate axe prop. Stillness before formidable anger; never European axe armour or a permanently raging caricature.
King Drupada|ദ്രുപദൻ|Mature Panchala king; medium brown skin, square face, salt-and-pepper beard, tied dark hair. Deep crimson and antique gold, modest royal crown. Injured pride and paternal authority; features subtly related to Draupadi and Dhrishtadyumna.
King Nala|നളൻ — രാജാവ്|Adult Nishadha king; brown skin, balanced oval face, expressive eyes, black wavy hair and neat moustache. Peacock-blue and ivory court cloth. Bahuka disguise changes posture, hair and clothing under a separately reviewed transformation brief; do not use disability as moral ugliness. Not the Vanara engineer.
Damayanti|ദമയന്തി|Adult princess then queen; warm brown skin, heart-shaped face, dark thoughtful eyes, long braided black hair. Rosewood and cream royal cloth; travel state uses faded ochre and fewer ornaments. Intelligence and decisive love, followed by exhaustion and hope.
Kali|കലി — നളകഥയിലെ പുരുഷരൂപം|Male personification of discord; adult brown-skinned figure, angular face, watchful eyes, swept-back black hair. Smoke-grey and dull purple cloth with irregular border. Insidious stillness rather than horror make-up; distinct from Goddess Kali, no goddess weapons or tongue iconography.
Pushkara|പുഷ്കരൻ|Adult prince; medium brown skin, rounder face than Nala, thick brows, short dark beard. Ochre and dull plum royal cloth, dice as separate prop. Competitive satisfaction and later discomfort; no grotesque body used to signal vice.
Karkotaka|കർക്കോടകൻ|Naga serpent character; realistic articulated cobra anatomy, dark olive scales and copper hood markings. Distinct hood pattern locked across shots. Serpent and any humanised form are separate variants; do not give a snake human teeth or arbitrary extra limbs.
King Rituparna|ഋതുപർണ്ണൻ|Mature king; brown skin, slender long face, fine dark beard streaked grey, neat hair. Muted green and pale gold royal drapery. Observant thoughtful gaze; dice knowledge and chariot sequences require independent prop planning.
Divine Golden Swan|സ്വർണ്ണഹംസം|Graceful swan-like divine messenger; ivory-gold plumage, long elegant neck, dark eyes, subtle metallic sheen confined to feather highlights. Natural wings and feet; no human face. Calm attention, alertness and flight posture replace human expression clichés.
Savitri|സാവിത്രി|Adult woman; warm brown skin, oval face, steady expressive eyes, long practical braid. Ochre-red and ivory drapery with modest gold jewellery. Compassionate focus, exhaustion and unbroken resolve; no ornamental helplessness while confronting Yama.
Satyavan|സത്യവാൻ|Young adult forest-dwelling prince; brown skin, soft square face, dark wavy hair, lean working build. Faded green and raw cotton, modest belt and separate woodcutting tool. Gentle affection and fatigue; dignified simple living.
Yama|യമധർമ്മൻ|Mature deity; deep brown skin, powerful composed face, dark moustache, broad steady stance. Deep red and aged bronze garments, compact crown; noose and staff separate. Serious impartial attention and compassion. Buffalo is a separate mount asset; not a grim-reaper skeleton.
King Ashwapati|അശ്വപതി|Older royal father; warm brown lined face, thoughtful eyes, short silver beard. Muted saffron and cream, restrained gold crown. Concern, blessing and patient affection; no generic duplicate of Dasharatha.
Dyumatsena|ദ്യുമത്സേനൻ|Older former king living in the forest; brown lined skin, long white beard, tied silver hair. Weathered cream and brown drapery. Blind and restored-sight states keep the same eyes and identity; portray blindness through orientation and behaviour, not grotesque white eyeballs.
Narada|നാരദമുനി|Ageless mature sage; brown skin, long lively face, alert eyes, hair in traditional high knot. Saffron and pale cream, simple beads, separate veena. Curious, compassionate and occasionally playful; no comic buffoon caricature. Instrument design is visual only, no song reconstruction.
Barbarika|ബർബരീകൻ|Young adult warrior; deep brown skin, broad cheekbones, wavy dark hair and focused eyes. Deep blue and muted crimson, restrained gold headband, bow and exactly three distinctive arrow props. Courage and serene surrender; later devotional tradition label mandatory. No severed head in base review sheet.
Morvi|മോർവി — പതിപ്പ് പരിശോധിക്കണം|Provisional adult warrior-mother design; warm brown skin, long dark braid, strong oval face. Rust and indigo practical drapery, restrained copper jewellery. Protective attention and resolve. Name and parentage depend on the selected Barbarika tradition; do not lock family resemblance yet.
Yaksha / Dharma|യക്ഷൻ / ധർമ്മദേവൻ|Mature enigmatic guardian; deep brown skin, broad calm face, dark hair with silver strands. Bark-brown and muted teal drapery with minimal ornaments. Quiet penetrating attention. Unseen lake voice and revealed guardian are separate scene states; relationship to Yama/Dharma requires episode-level source selection, not an automatic face merge.
Yaksha Sthuna|സ്ഥൂണാകർണ്ണൻ|Adult supernatural forest guardian; brown skin, long narrow face, black hair and calm eyes. Moss-green and pale bronze drapery, simple carved jewellery. Compassion and apprehension. Distinct from the lake Yaksha; transformation imagery requires selected-source review.
Elephant named Ashwatthama|അശ്വത്ഥാമാവ് — ആന|Adult Asian elephant with grey wrinkled skin, small rounded ears relative to an African elephant, domed head and natural trunk anatomy. Modest dull-red harness and bronze fittings. Lock tusk shape and harness; no forehead jewel, human eyes or battle wounds on reference sheet.
The five Upapandavas|ഉപപാണ്ഡവർ|Ensemble of five individually distinguishable youthful princes, brown skin tones, varied faces and practical blue, cream, green, ochre and rust garments. Assign five member IDs before scene production. Peaceful sleeping scene must not become graphic child violence; ages and names require passage research.
Muka|മൂകാസുരൻ|Boar-form adversary in the Kirata story; realistic massive wild boar, coarse dark brown bristles, stout legs and curved tusks. Low grounded centre of mass, alert ears and threatening forward posture. Humanoid form is not necessary for the planned encounter; no random horns.
Lord Shiva|ശിവൻ|Ageless mature ascetic deity; brown skin under subtle pale ash, angular face, compassionate dark eyes, vertical third eye, long matted hair with crescent. Muted ochre animal-pattern wrap, rudraksha beads, serpent, separate trident and damaru. Calm immense presence. Neelakantha blue throat and hunter disguise are separate states, never full neon-blue skin by default.
Goddess Parvati|പാർവതി|Adult mountain goddess; warm brown skin, strong oval face, dark expressive eyes, thick black hair. Deep red and moss-green drapery, traditional restrained gold. Warmth, formidable resolve and worry; distinct personhood rather than a decorative consort. Austere tapas and ceremonial variants separate.
Markandeya|മാർക്കണ്ഡേയൻ|Young devotee with age-appropriate slim body, brown skin, rounded youthful face and dark hair tied simply. Plain ivory cotton, ochre waist cloth and small beads. Trust, fear and devotion; no muscular adult face or sexualised styling. Exact age belongs to the chosen story version.
Sage Mrikandu|മൃകണ്ഡുമുനി|Mature ascetic father; warm brown skin, narrow lined face, greying beard and matted hair. Undyed cotton and faded ochre, simple beads. Affection under anxiety; no royal ornaments or weapon.
Marudvati|മരുദ്വതി|Adult ascetic mother; brown skin, oval face, dark hair tied back, observant eyes. Plain terracotta and cream cotton, minimal jewellery. Protective fear and prayerful hope; grounded domestic presence rather than generic palace styling.
Vrikasura|വൃകാസുരൻ|Adult formidable asura; warm brown skin, heavy brow, sharp cheekbones, thick dark hair, scar-free review face. Dull red and smoke-brown cloth, worn bronze cuffs. Ambition, suspicion and dawning panic. Brahmachari-Vishnu version selected; no required Mohini scene.
Narada|നാരദമുനി|Use recurring master identity; no separate season-specific face.
Vishnu (Brahmachari disguise)|വിഷ്ണു|Divine base: adult serene face, natural muted blue-grey skin, dark curls, yellow silk and restrained gold crown, four-arm iconographic state with conch, discus, mace and lotus. Vrikasura scene: youthful brown-skinned student disguise, plain ochre cotton, staff and beads, two arms; separate state, no crown or four divine props. Kind attention with quiet strategic intelligence.
Devas|ദേവഗണം|Ensemble of celestial adults with varied brown complexions, individual faces, ivory, pale gold and storm-blue drapery. Roles and props assigned per scene. No cloned Indras and no automatic extra arms; named deities always use their own master records.
Asuras|അസുരഗണം|Ensemble with varied brown complexions and individual adult faces, dark red, bronze and muted purple woven garments. Disciplined, fearful and proud personalities, not a uniformly grotesque race. Role-specific body scale and props; do not duplicate a named antagonist.
Vasuki|വാസുകി|Great serpent king; olive-black cobra scales, pale underside, distinctive copper dorsal markings and anatomically consistent hood. Ocean-churning scale reference separate from Shiva's neck-serpent scene asset; do not assume the same visible size in both contexts.
Mandara Mountain (as a visual subject)|മന്ദരപർവ്വതം|Environment subject: steep rocky mountain with layered ochre stone, weathered slopes and sparse greenery. Stable silhouette and churning-axis reference. No human face or emotions unless a selected tradition explicitly needs personification; scale and geography remain production inventions.
Bhagiratha|ഭഗീരഥൻ|Adult ascetic king; deep brown skin, angular face, matted dark hair, lean posture. Faded ochre wrap in penance, restrained gold and cream in royal state. Persistence, awe and relief; Ganga's flow is a separate effects asset.
King Sagara|സഗരൻ|Mature royal ancestor; brown skin, broad lined face, grey-black beard and dark tied hair. Rust-red and gold drapery, substantial but restrained crown. Authority and concern; do not confuse with Samudra, the ocean personification.
Sagara's sons|സഗരപുത്രന്മാർ|Large royal ensemble represented through a small approved set of varied adult faces, brown skin tones and ochre-blue garments. No single repeated face copied to suggest an immense number. Curiosity, pride and fear; no claim that all members appear individually on screen.
Sage Kapila|കപിലമുനി|Mature contemplative sage; deep brown skin, calm long face, dark matted hair with grey and short beard. Earth-ochre cloth, unadorned posture. Meditation and grave attention; divinity treatment requires selected narrative, no default laser eyes.
Shiva as Kirata|ശിവൻ — കിരാതരൂപം|Variant of Shiva, not a separate identity. Adult forest hunter with the same underlying face, natural brown skin, tied dark hair, practical ochre-brown woven cloth and bow. No crescent, trident or glowing third eye in concealed state. Respectful regional research before specific community adornments; never a primitive caricature.
Ravana|രാവണൻ|Mature powerful king; brown skin, strong square jaw, long nose, deep expressive eyes, long black hair, shaped moustache and beard. Wine-red and black-gold royal cloth with restrained Lankan ornament. Scholar, ruler and warrior; grief and pride as real as anger. Single-face dialogue state and ten-headed mythic state explicitly separate, never accidental extra heads.
Nandi|നന്ദി|Sacred bull; natural powerful white-grey zebu anatomy, pronounced hump, dark eyes, upward-curving horns and modest bronze bell collar. Calm patient attention, alertness and protective stance. Humanoid guardian form only if an episode specifically selects it.
Andhakasura|അന്ധകാസുരൻ|Adult powerful asura; deep brown skin, broad face, thick black hair and heavy bronze cuffs over dark ochre drapery. Strong grounded stance, desire, defiance and fear. Blindness and bodily details vary by source; no disability-based villain shorthand. Source selection pending.
Hiranyaksha|ഹിരണ്യാക്ഷൻ|Adult asura king; warm brown skin, tall muscular frame, high broad cheekbones, black hair and beard. Burnished copper, dark teal and a restrained crown. Commanding pride. Relationship and appearance in the chosen Andhaka account remain research questions, not automatic on-screen casting.
Brahma|ബ്രഹ്മാവ്|Elderly creator deity; natural brown skin, lined serene face, white beard, tied silver hair. Ivory and pale red, lotus-seated scene state and four-headed iconographic state. Four heads are planned anatomy, not duplication errors; two-arm costume reference separate from four-arm prop sheet if needed.
Jalandhara|ജലന്ധരൻ|Adult asura ruler; brown skin, broad jaw, wavy dark hair and intense eyes. Deep sea-green and aged bronze, wave-worked border as a design motif. Proud command and possessiveness; no automatic Shiva-face duplicate despite origin traditions.
Vrinda|വൃന്ദ|Adult woman; warm brown skin, long oval face, dark alert eyes and braided black hair. Leaf-green and cream drapery, modest gold jewellery. Devotion, suspicion, anger and violated trust; preserve agency. Deception and transformation details require careful source selection.
Kalanemi|കാലനേമി|Mature asura; brown skin, long face, arched brows, black-grey beard, purple-brown garments and bronze ornament. Watchful reserve. Jalandhara-family role and Ramayana homonym are not automatically the same individual; selected source must resolve identity.
Samudra Deva / Ocean personification|സമുദ്രദേവൻ|Adult ocean deity; medium brown skin, strong calm face, long dark hair, sea-teal and pale gold drapery. Pearlescent rather than plastic jewellery. Vast stillness and concern. Ocean surface and waves are separate assets; do not render him as a transparent water monster.
Krishna (infant, child and young adult variants)|കൃഷ്ണൻ|Adult base: muted deep blue-brown skin with natural texture, oval face, large dark eyes, gentle curved smile and curly black hair. Yellow silk, restrained gold, peacock-feather detail only in selected pastoral/ceremonial states. Infant, child, adolescent pastoral, royal adult and charioteer variants mandatory. Flute is not automatically present in a battlefield scene.
Balarama|ബലരാമൻ|Adult strong older brother; natural warm brown skin, broad face, dark wavy hair, white and blue garments. Plough and mace are separate role-specific props. Protective affection and robust humour; younger pastoral version age-matched to Krishna.
Nanda|നന്ദഗോപൻ|Mature pastoral father; medium brown weathered skin, round face, dark beard streaked grey, cloth headwrap. Cream and earthy red cotton, practical ornaments. Warmth, worry and communal authority without a royal crown.
Yashoda|യശോദ|Adult mother; deep brown skin, softly rounded face, expressive eyes, black hair in low braided bun. Indigo and warm ochre cotton with modest bangles. Affection, exasperation, fear and relief; naturally textured face rather than glamour make-up.
Kamsa|കംസൻ|Adult king; warm brown skin, rectangular face, strong moustache, thick dark hair and tense eyes. Dark plum and brass royal cloth, compact crown. Anxiety and paranoia underneath command; no grotesque demon skin.
Devaki|ദേവകി|Adult royal mother; brown skin, long oval face, dark eyes, long black hair tied simply. Muted blue and cream, reduced ornaments in confinement. Love, dread and resilient dignity. Distinct from Yashoda; prison distress is not her only emotional state.
Vasudeva|വസുദേവൻ|Adult strong father; brown skin, long thoughtful face, dark hair and short beard. Cream dhoti and faded indigo wrap; prison variant removes ornaments. Protective urgency and hope. Infant-carrying basket is a separate prop with safe believable hand placement.
Putana|പൂതന|Adult rakshasi with two separately controlled forms: graceful visitor in muted rose and ivory, and colossal revealed form with natural brown skin, strong angular features and wind-tossed black hair. Preserve recognisable eyes across forms. Deception, surprise and terror; no sexualised nursing close-up or gore.
Kaliya|കാളിയൻ|Great multi-hooded serpent with dark charcoal-olive scales, pale belly and individually articulated hood geometry. Choose a manageable reference hood count for close shots and label it a visual simplification, not a textual count. Alert menace, strain and submission through coils and hood angle; no humanoid lips.
Kaliya's wives (Naga queens)|നാഗപത്നിമാർ|Ensemble of adult naga queens; varied brown skin tones, individually shaped faces, dark hair, sea-green and muted pearl-gold drapery. Human upper bodies with serpent lower bodies only in the explicitly selected iconographic state. Concern, supplication and relief without cloned faces.
Garuda|ഗരുഡൻ|Divine eagle-associated being; powerful eagle head, dark eyes, hooked beak, bronze-brown feathers, golden wing highlights and humanlike strong torso in selected anthropomorphic form. Separate natural-bird form if required. Wings attach consistently; no angel feathers pasted onto arbitrary human anatomy.
Cowherd boys of Vrindavan|വൃന്ദാവനത്തിലെ ഗോപബാലന്മാർ|Age-appropriate pastoral ensemble with individual brown faces and body sizes, simple ochre, cream and green cotton. Playful attention, alarm and relief. No adult faces on child bodies; no identical cloned group or sexualised costumes.
Akrura|അക്രൂരൻ|Mature Yadava envoy; brown skin, long refined face, short dark beard and tied hair. Muted blue and pale gold court cloth. Reverence mixed with responsibility; chariot journey state uses practical outer wrap, not a battlefield helmet.
Uddhava|ഉദ്ധവൻ|Young adult envoy; warm brown skin, long slim face, dark curls tied back, thoughtful eyes. Pale gold and teal drapery, restrained ornaments. Begins composed and intellectually assured, becomes humbled and moved. Distinct face from Krishna despite a related court palette.
Radha (in the selected devotional tradition)|രാധ — ഭക്തിപാരമ്പര്യം|Adult devotional figure; warm brown skin, expressive almond eyes, rounded oval face and long black braid. Deep rose and yellow-cream drapery, restrained gold ornaments. Joy, longing and dignified sorrow. Inclusion depends on selected tradition; do not name a Bhagavata gopi as Radha without qualification.
Gopis of Vrindavan|വൃന്ദാവനത്തിലെ ഗോപികമാർ|Ensemble of adult pastoral women with distinct brown faces and varied builds, indigo, ochre, madder and cream cotton. Affection, longing, curiosity and resolve. Assign foreground member IDs; no identical beauty-pageant faces or sexualised camera framing.
Rohini|രോഹിണി|Mature mother; brown skin, broad face, observant eyes and dark hair with a few silver strands. Soft green and cream cotton, modest gold. Grounded care and concern; distinct from Yashoda by narrower brow and higher hair knot.
Narakasura / Bhaumasura|നരകാസുരൻ|Adult powerful ruler; warm brown skin, angular jaw, heavy brows, long black hair and beard. Dark red and copper royal clothing with a compact crown. Pride and alarm; no exaggerated racialised features. Battlefield props verified per scene.
Satyabhama|സത്യഭാമ|Adult queen; brown skin, strong oval face, confident dark eyes, long braided hair. Deep green and muted gold, travel-state practical drapery. Courage and directness. Presence and combat role depend on chosen account; do not automatically credit her with Naraka's killing in a Bhagavata retelling.
Bhudevi|ഭൂദേവി|Adult earth goddess; deep brown skin, broad calm face, long dark hair. Earth-red, leaf-green and restrained gold. Maternal grief, dignity and appeal. Keep distinct from Satyabhama unless a selected tradition explicitly discusses an association.
Mura|മുരൻ|Adult male formidable defender; brown skin, powerful build, long dark hair, bronze and dark blue protective clothing. Multi-headed account requires a separately specified effects sheet, not arbitrary heads on the base costume reference. Vigilance, rage and surprise.
Aditi|അദിതി|Mature divine mother; warm brown skin, oval lined face, long dark hair with silver, cream and pale gold garments. Gentle concern and dignified authority. Earrings are separately tracked props in the Naraka story; not identical to Karna's earrings.
The imprisoned princesses (collective character group)|തടവിലായ രാജകുമാരിമാർ|Ensemble of adult captive royal women with varied brown complexions and individually distinguishable faces, weathered cream, dusty rose and indigo garments. Dignity, solidarity, fear and relief. No erotic captivity or identical rescued-princess clones; source-specific number belongs in narration research.
Shishupala|ശിശുപാലൻ|Adult king; brown skin, long angular face, narrow intent eyes, black hair and short beard. Dark violet and gold royal cloth. Contempt, resentment and shock. Extraordinary infant anatomy is a separate flashback asset only if sourced; adult form remains ordinary two-armed anatomy.
Shrutashrava|ശ്രുതശ്രവസ്|Mature royal mother; brown skin, long oval face, dark attentive eyes, black hair streaked silver. Muted red and ivory drapery, modest gold. Maternal alarm and pleading compassion; distinct from Subhadra and Kunti.
King Damaghosha|ദമഘോഷൻ|Mature royal father; brown skin, broad face, greying short beard, dark hair. Dull plum and cream court cloth. Concern and formal dignity; family resemblance to Shishupala through brow and nose only.
Sudama / Kuchela|കുചേലൻ / സുദാമാവ്|Adult lean friend; brown sun-weathered skin, long gentle face, dark-grey beard and tied hair. Worn clean cream cotton, faded shoulder cloth, small cloth bundle of flattened rice. Affection, hesitancy, surprise and gratitude. Poverty is not dirt, grotesque emaciation or loss of dignity.
Sudama's wife|കുചേലന്റെ ഭാര്യ|Adult woman; warm brown skin, tired expressive eyes, oval face, dark hair tied back. Faded terracotta and cream cotton, minimal jewellery. Practical concern, hope and affection. Name remains unassigned until selected-source check; avoid inventing one as canonical.
Sage Sandipani|സാന്ദീപനിമുനി|Older teacher; brown lined face, calm eyes, silver-dark beard and matted tied hair. Ochre and undyed cotton. Patient instruction and affectionate seriousness; no duplicate of Drona's costume or face.
Rukmini|രുക്മിണി|Adult queen; deep brown skin, long gentle face, steady dark eyes and neatly braided hair. Crimson and muted gold silk, balanced refined ornaments. Quiet attentive warmth and dignity; distinct from Satyabhama's stronger angular brow and green palette.
Rama|രാമൻ|Adult lean athletic prince; natural muted blue-brown skin, long oval face, composed dark eyes, long black hair. Forest state: tied matted knot, ochre wrap and bark-textured drapery, bow and quiver, no crown. Royal state: same face, cream and gold cloth and restrained crown. Resolve, tenderness and grief rather than permanent serenity.
Sita|സീത|Adult woman; warm deep brown skin, oval face, strong eyebrows, wide expressive dark eyes, long black hair. Forest/captive state: weathered ochre-ivory drapery, minimal jewellery, practical braid. Royal state: madder red and gold. Inner dignity, anger, love and grief; no helpless glamour or sexualised captivity.
Lakshmana|ലക്ഷ്മണൻ|Young adult athletic brother; warm brown skin, narrow long face, alert eyes and tied black hair. Muted green and ochre exile garments, bow and quiver. Protective vigilance, urgency and sorrow. Shared family brow with Rama but independent face; crown removed in exile.
Bharata|ഭരതൻ|Adult prince; brown skin, square-oval face, thoughtful eyes, tied black hair and restrained beard. Court state cream and gold; austere waiting state faded ochre. Grief, loyalty and relieved joy. Rama's sandals are carefully tracked separate props, not his everyday footwear.
Shatrughna|ശത്രുഘ്നൻ|Young adult prince; brown skin, broad nose, clean jaw and tied dark hair. Muted blue and cream royal cloth with restrained gold. Attentive support and quiet resolve; visually distinct from Lakshmana despite sibling resemblance.
King Dasharatha|ദശരഥൻ|Elderly king; warm brown lined skin, broad face, silver moustache and short beard, tired dark eyes. Wine-red and antique gold, modestly weighty crown. Warmth, helpless grief and exhaustion; no physically frail caricature used in place of performance.
Kaikeyi|കൈകേയി|Mature royal woman; warm brown skin, strong chin, arched brows, black hair arranged formally. Peacock-teal and muted gold. Affection, fear, stubborn resolve and later distress; never a permanent snarling villain face.
Kausalya|കൗസല്യ|Mature royal mother; brown skin, long lined oval face, compassionate eyes, black hair silvered at temples. Ivory and deep red with restrained gold. Maternal love and sorrow; quiet ceremonial bearing.
Sumitra|സുമിത്ര|Mature royal mother; deep brown skin, broad face, calm dark eyes, grey-black hair in low bun. Pale green and cream with subtle gold. Composure and heartfelt concern; independent face from Kausalya and Kaikeyi.
Manthara|മന്ഥര|Older palace attendant; brown lined skin, sharp observant eyes, greying hair tied simply. Muted plum and brown cotton, small ornaments. Persuasive urgency and anxiety. Any physical difference is portrayed respectfully and is not a visual cause of deceit.
Urmila|ഊർമ്മിള|Adult princess; brown skin, rounded face, expressive dark eyes, long black braid. Pale blue and rose garments with restrained ornaments. Affection, private grief and resolve. Do not invent the long-sleep tradition without a labelled source.
Mandavi|മാണ്ഡവി|Adult princess; warm brown skin, long oval face, dark braided hair and attentive eyes. Sage-green and cream drapery with modest gold. Dignified concern and warm family attention; independent identity rather than duplicate Sita.
Shrutakirti|ശ്രുതകീർത്തി|Adult princess; brown skin, heart-shaped face, lively dark eyes and dark hair in braided coil. Muted saffron and dusty rose. Gentle warmth and attentive concern; distinct from Urmila and Mandavi.
Vishwamitra|വിശ്വാമിത്രൻ|Older ascetic; brown skin, broad forehead, intense deep-set eyes, long grey-dark beard and matted hair. Ochre and bark-brown cloth, staff and simple beads. Commanding attention softened by approval; no royal crown in sage state.
Ahalya|അഹല്യ|Adult ascetic woman; warm brown skin, fine long face, thoughtful eyes and long tied dark hair. Ash-beige and faded cream drapery, no ornate royal crown. Same body before/after liberation; invisible-state effects and restored visibility separate. No stone statue in the selected Valmiki baseline.
Gautama|ഗൗതമമുനി|Older sage; deep brown lined face, long dark-silver beard, matted hair. Bark-brown and cream cloth, staff and ritual sticks. Stern restraint, anger and reflective calm; divine impersonation is a separate Indra variant, never a careless face merge.
King Janaka|ജനകൻ|Mature king; brown skin, long thoughtful face, neatly groomed grey beard, hair tied back. Ivory and restrained gold, small crown. Reflective authority, paternal warmth and surprise; Shiva's bow is a separate ceremonial prop.
Jatayu|ജടായു|Great aged vulture-like being; weathered brown feathers, pale neck plumage, hooked beak, intelligent dark eyes, powerful natural wings. No human torso in base form. Courage, strain and final tenderness expressed through posture; torn-wing injury belongs only to a restrained story state.
Shabari|ശബരി|Elderly ascetic woman; deep brown weathered skin, expressive kind eyes, grey hair tied simply. Faded earth-red and cream woven garments, fruit basket separate. Joy, patient longing and devotion. No community caricature; tasting berries requires an explicitly labelled later devotional version.
Sage Matanga|മതംഗമുനി|Older ascetic; brown lined skin, narrow kind face, white beard and matted hair. Undyed cotton and ochre, simple staff. Patient guidance and warmth. Background/flashback status must be decided before making new scenes.
Guha (optional supporting character)|ഗുഹൻ|Adult Nishada leader; deep brown skin, broad face, dark beard and tied hair, strong practical build. Indigo and earthy red handwoven drapery, boat pole separate. Hospitality, loyalty and alert concern; no primitive forest stereotype or European sailor costume.
Hanuman|ഹനുമാൻ|Adult divine Vanara; realistic white-grey fur, warm brown expressive eyes, short simian muzzle, strong natural torso and long anatomically attached tail. Rust-red dhoti, cloth waist sash, restrained bronze cuffs and separate mace. Humility, intelligence and courage. No human face pasted on an ape; tail and fur patterns locked across angles.
Sugriva|സുഗ്രീവൻ|Adult Vanara king; golden-brown fur, broad muzzle, attentive dark eyes, sturdy athletic build. Ochre-red cloth and restrained bronze royal accents. Fear, relief and renewed authority. Distinguish from Vali using muzzle, brow and fur pattern, not merely costume.
Vali|വാലി|Adult powerful Vanara king; dark tawny fur, heavy brow, longer muzzle and muscular grounded stance. Deep red cloth, gold-toned belt and selected garland prop. Confidence, anger and wounded disbelief. Natural proportions and independent identity from Sugriva.
Tara|താര|Adult Vanara queen; brown-gold fur, expressive eyes, short natural muzzle, graceful strong posture. Muted teal and antique-gold drapery, restrained jewellery. Intelligence, grief and authoritative counsel; neither a human model with pasted ears nor sexualised animal anatomy.
Angada|അംഗദൻ|Young adult Vanara prince; tawny fur, slightly narrower face than Vali, bright dark eyes, lean athletic build. Rust and pale gold cloth, modest armlets. Youthful courage, grief and determination; share brow resemblance with Vali without copying face.
Jambavan|ജാംബവാൻ|Elderly bear-associated being; realistic dark brown fur silvered around muzzle, heavy strong body and thoughtful eyes. Minimal ochre waist cloth in anthropomorphic state. Patient wisdom, concern and renewed hope. Lock paws, claws and upright anatomy; not a cartoon bear.
Nala (Vanara engineer — NOT King Nala from Season 1)|നളൻ — വാനരശില്പി|Adult Vanara engineer; ash-brown fur, short muzzle, focused dark eyes and compact strong build. Blue-grey waist cloth, simple rope belt and separate measuring rope. Practical observation and teamwork. Distinct from human King Nala and from Nila.
Nila|നീലൻ|Adult Vanara leader; dark grey-brown fur, longer brow ridge, alert eyes and lean powerful frame. Ochre and muted indigo cloth. Resolute teamwork and quick concern. Engineering responsibilities must match the selected Ramayana passage rather than assuming every later motif.
Mandodari|മണ്ഡോദരി|Adult queen; deep brown skin, long oval face, watchful dark eyes, formal black braid. Deep plum and muted gold silk. Intelligence, concern, grief and moral courage; not an extension of Ravana's anger.
Vibhishana|വിഭീഷണൻ|Adult Lankan prince; warm brown skin, long face, calm deep-set eyes, dark hair and short beard. Cream and sea-green drapery, restrained gold ornaments. Uneasy resolve, appeal and relief. Family resemblance to Ravana without identical face or monstrous coding.
Kumbhakarna|കുംഭകർണ്ണൻ|Gigantic adult warrior; brown skin, broad rounded face, thick black beard and hair, huge strong body with natural weight. Deep ochre and dark red cloth, broad bronze belt. Sleepy disorientation, frank concern, affection and determined battle presence; not a gluttonous joke.
Indrajit / Meghanada|ഇന്ദ്രജിത്ത് / മേഘനാദൻ|Adult athletic Lankan prince; brown skin, long sharp face, dark swept-back hair and focused eyes. Blackened bronze, crimson and restrained gold, bow and quiver. Confidence, concentration and urgency. Invisibility is a scene effect, not permanent transparency in references.
Trijata|ത്രിജട|Older Lankan woman; brown lined skin, long thoughtful face, greying dark braid. Muted brown and faded teal garments with little ornament. Compassion, concern and quiet reassurance. Rakshasi identity does not require grotesque skin or random horns.
Akshayakumara|അക്ഷയകുമാരൻ|Youthful Lankan prince; brown skin, narrow face with Ravana-family brow, dark tied hair and lean athletic body. Rust-red and bronze protection, bow. Eagerness, resolve and alarm; no adult bodybuilder face on a young character.
Prahasta|പ്രഹസ്തൻ|Mature Lankan commander; brown skin, broad lined face, thick black-grey beard, strong compact frame. Dark bronze and dull purple military cloth. Disciplined command and concern; distinct from Ravana's royal costume and face.
Shurpanakha|ശൂർപ്പണഖ|Adult rakshasi; brown skin, strong cheekbones, expressive dark eyes, long black hair, deep green and dark red drapery. Two controlled presentation states only if needed by selected account. Desire, fury, hurt and fear portrayed without misogynist grotesquerie; no mutilation on review sheets.
Khara|ഖരൻ|Adult rakshasa commander; brown skin, broad jaw, dark short beard and black hair, strong compact body. Rust and dull bronze protection. Command and rage; separate facial geometry from Dushana, no arbitrary monstrous racial features.
Dushana|ദൂഷണൻ|Adult rakshasa commander; brown skin, narrower face and higher cheekbones than Khara, dark tied hair. Muted purple and iron-grey protection. Alert command and alarm; weapon and armour type require scene-source check.
Maricha|മാരീചൻ|Mature rakshasa in humanlike state; brown lined face, grey-black beard, dark ochre cloth and watchful eyes. Golden-deer disguise is separate: natural cervid anatomy, warm golden coat and subtle jewel-like highlights, no human face. Fear and reluctance matter alongside deception.
Tataka|താടക|Adult formidable rakshasi; brown skin, powerful tall body, broad face and long textured dark hair. Weathered brown and dark red drapery, restrained copper ornaments. Fury and grief; no sexualised monster anatomy or community caricature. Supporting/flashback status subject to script selection.
Simhika|സിംഹിക|Ocean adversary; adult female rakshasi with brown skin, strong angular face, long wet dark hair and dark sea-green drapery. Giant sea-rise state separately scaled, expressive eyes and powerful hands. Menace through scale and action, not sexualised horror or random anatomy.
Surasa|സുരസ|Adult naga mother; brown skin, dignified long face, dark hair, deep teal and bronze garments. Humanlike and colossal serpent testing states separately mapped. Authority, curiosity and approving warmth; not automatically a hostile villain.
Mainaka|മൈനാകം|Environment/being: stable golden-brown mountain silhouette rising from ocean, stone strata, sparse greenery and optional separately labelled personified adult form. Winged mythic state is its own anatomy/effects study. Hospitality expressed through scene action; no default face carved into every rock.
Agni Deva|അഗ്നിദേവൻ|Adult fire deity; copper-brown skin, calm strong face, dark-red hair glow treated subtly, rust and gold drapery. Fire is a separate compositing layer, not burned skin. Grave assurance and compassion. Multi-faced or multi-armed iconography requires a specifically chosen variant.
Matali|മാതലി|Adult celestial charioteer; brown skin, long observant face, tied dark hair and short beard. Cream, storm-blue and restrained gold, reins and chariot separate. Alert practical counsel, calm under danger; no king's crown or duplicated Indra face.'''

def slug(s):
    return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')

ALIASES = {
 'Lord Shiva':'Shiva', 'Goddess Parvati':'Parvati',
 'Vishnu (Brahmachari disguise)':'Vishnu', 'Shiva as Kirata':'Shiva',
 'Krishna (infant, child and young adult variants)':'Krishna',
 'Samudra Deva / Ocean personification':'Samudra Deva',
 'Mandara Mountain (as a visual subject)':'Mandara Mountain',
 'Radha (in the selected devotional tradition)':'Radha (devotional tradition)',
 'Narakasura / Bhaumasura':'Narakasura', 'Sudama / Kuchela':'Sudama',
 'Guha (optional supporting character)':'Guha',
 'Nala (Vanara engineer — NOT King Nala from Season 1)':'Nala (Vanara engineer)',
 'Indrajit / Meghanada':'Indrajit', 'Agni':'Agni Deva',
 'The Devas':'Devas', 'Muka, the demon in the Kirata story (also appears in Season 2)':'Muka',
 "Morvi (Barbarika's mother in a popular tradition; alternative parentage names require version selection)":'Morvi',
 'Kali (male personification of discord, not Goddess Kali)':'Kali',
 'Radha':"Radha (Karna's adoptive mother)",
}
def canon(s): return ALIASES.get(s,s)

designs={}
for line in SEEDS.splitlines():
    name,ml,desc=line.split('|',2)
    key=canon(name)
    if key=='Narada' and key in designs: continue
    if key=='Shiva' and key in designs:
        designs[key]['design']+=' Hunter variant: '+desc
        continue
    designs[key]={'name':key,'ml':ml,'design':desc,'seasons':[],'aliases':[name]}

registry=(ROOT/'characters2.md').read_text()
current=None
future=[]
for line in registry.splitlines():
    if line.startswith('# **The recurring character master library'):
        break
    m=re.match(r'## \*\*Season (\d)',line)
    if m: current=int(m.group(1))
    m=re.match(r'\d+\. (.+)',line)
    if not m or current is None: continue
    raw=m.group(1)
    key=canon(raw)
    if current>4:
        if key not in future: future.append(key)
        continue
    if key not in designs: raise ValueError(f'Missing custom design for {raw!r}: {key!r}')
    d=designs[key]
    if current not in d['seasons']: d['seasons'].append(current)
    if raw not in d['aliases']: d['aliases'].append(raw)
# Krishna is present in Season 1 source story even though absent from its registry section.
if 1 not in designs['Krishna']['seasons']: designs['Krishna']['seasons'].insert(0,1)

VARIANTS={
 'Krishna':['infant','pastoral-child','pastoral-adolescent','royal-adult','battlefield-charioteer'],
 'Karna':['divine-armour-on','armour-and-earrings-donated'],
 'Shiva':['ascetic','neelakantha-blue-throat','concealed-kirata-hunter'],
 'Vishnu':['four-armed-divine','two-armed-brahmachari-disguise'],
 'Rama':['royal-prince','forest-exile','battlefield-exile','coronation-king'],
 'Sita':['royal','forest-exile','ashoka-grove-captive','solemn-ordeal-scene','coronation-queen'],
 'Ravana':['single-face-dialogue','ten-head-mythic','battlefield'],
 'Bhishma':['young-devavrata','elder-commander','arrow-bed-scene'],
 'Kunti':['young-mother','mature-mother'],
 'Dronacharya':['teacher','elder-commander'],
 'Ashwatthama':['pre-curse-jewel-present','post-curse-jewel-absent'],
 'Ekalavya':['training-intact-right-thumb','after-sacrifice-right-thumb-absent'],
 'King Nala':['royal','bahuka-disguise-transformation-review-required'],
 'Ahalya':['ascetic-visible-reference','invisible-state-effects','restored-visible'],
 'Putana':['visitor-disguise','revealed-giant-form'],
 'Maricha':['humanlike','golden-deer'],
 'Balarama':['pastoral-youth','adult'],
 'Hanuman':['base','expanded-scale','tail-fire-scene'],
 'Indra':['celestial-king','brahmin-disguise','gautama-impersonation-review-required'],
 'Shikhandi':['war-period-male-warrior'], 'Amba':['royal-princess','ascetic-seeker'],
 'Ganga':['river-goddess','humanlike-royal','descent-effects'],
 'Dyumatsena':['blind-forest-king','restored-sight'],
 'Surasa':['humanlike-naga-mother','colossal-serpent'],
 'Ghatotkacha':['neutral-scale-reference','giant-battle-scale'],
 'Brahma':['four-head-iconographic','costume-reference'],
}

ANIMALS={'Elephant named Ashwatthama','Divine Golden Swan','Muka','Karkotaka','Vasuki','Kaliya','Nandi','Jatayu'}
GROUPS={'The five Upapandavas','Devas','Asuras',"Sagara's sons","Kaliya's wives (Naga queens)",'Cowherd boys of Vrindavan','Gopis of Vrindavan','The imprisoned princesses (collective character group)'}
ENV={'Mandara Mountain','Mainaka'}
LINKS={
 'Mahabharata':'https://www.wisdomlib.org/hinduism/book/the-mahabharata-mohan',
 'Bhagavata':'https://vedabase.net/sb/10/',
 'Ramayana':'https://www.valmikiramayan.net/',
 'Iconography':'https://www.metmuseum.org/essays/recognizing-the-gods',
}

BASE='''Original realistic cinematic Indian mythology design; natural skin/fur/scales, consistent anatomy and age, tactile handwoven cloth, restrained aged metal, soft neutral studio lighting, warm-grey backdrop. No actor or television-character likeness, modern objects, European plate armour, plastic CGI surface, caricature, gore, beauty-filter skin or random sacred symbols. Full body fully inside frame. All face, complexion, body, clothing, fasteners and props must remain identical across views of the same state. Physical dimensions, facial design and palette are creative proposals, not historical claims.'''

def write(path,text):
    path=ROOT/path
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(text.rstrip()+'\n')

def asset_table(folder):
    rows=[]
    for kind in ['review-sheet','portrait','turnaround','expressions','props','variants']:
        found=sorted(p for p in (folder/'previews').glob(kind+'-v*.*') if p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'})
        if found:
            rows.append(f'| {kind} | Generated draft; inspect and review | '+', '.join(f'[{p.name}](previews/{p.name})' for p in found)+' |')
        else: rows.append(f'| {kind} | Planned; no image generated | — |')
    return '\n'.join(rows)

items=[]
for i,(key,d) in enumerate(designs.items(),1):
    sid=slug(key)
    folder=ROOT/'characters'/sid
    (folder/'previews').mkdir(parents=True,exist_ok=True)
    variants=VARIANTS.get(key,['base-scene-appropriate-costume'])
    typ='ensemble' if key in GROUPS else 'environment subject' if key in ENV else 'animal / serpent / bird' if key in ANIMALS else 'individual'
    seasons=', '.join(f'S{n:02}' for n in sorted(d['seasons'])) or 'supporting reference; appearance audit pending'
    source='Ramayana' if 4 in d['seasons'] and 1 not in d['seasons'] and 2 not in d['seasons'] else 'Bhagavata' if 3 in d['seasons'] and 1 not in d['seasons'] and 2 not in d['seasons'] else 'Mahabharata' if 1 in d['seasons'] else 'Iconography'
    note=''
    if key in {'Morvi','Barbarika','Andhakasura','Jalandhara','Vrinda','Kalanemi','Yaksha Sthuna','Radha (devotional tradition)'}:
        note='**Research gate:** selected tradition and passage-level verification remain open. This is a provisional artistic design, not a verified narrative claim.\n\n'
    elif 2 in d['seasons']:
        note='**Research gate:** verify the relevant Shaiva/Puranic passage before story production; museum iconography does not establish the narrative version.\n\n'
    # Original material retained as a clearly noncanonical appendix when a matching heading exists.
    old=(ROOT/'characters.md').read_text()
    blocks=re.split(r'(?=^## \*\*\d{2}\. )',old,flags=re.M)
    aliases={'Shiva':'Lord Shiva','Radha (Karna\'s adoptive mother)':"Radha (Karna's adoptive mother)",'Divine Golden Swan':'The Divine Swan Messenger','Ganga':'Goddess Ganga','Bhishma':'Bhishma / Devavrata','Elephant named Ashwatthama':'The Elephant Named Ashwatthama'}
    for b in blocks:
        heading=b.splitlines()[0] if b else ''
        if re.search(r'— '+re.escape(aliases.get(key,key))+r'\*\*$',heading):
            body=re.split(r'^# \*\*PART ',b,flags=re.M)[0]
            write(Path('characters')/sid/'SOURCE_DRAFT.md','# Imported source draft — reference only\n\nUnverified original design material, preserved for comparison. The new DESIGN.md takes precedence. Original text may contain superseded style or anatomy choices.\n\n'+body)
            break
    preview_files=sorted(p for p in (folder/'previews').glob('review-sheet-v*.*') if p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'})
    preview='\n'.join(f'![{d["ml"]} — generated draft](previews/{p.name})' for p in preview_files) or 'No rendered preview yet. The prompts below are not images. See BACKLOG.md for asset status.'
    individual='''Stable face landmarks: brow spacing, eye shape, nose bridge, jaw, hairline and ear shape. Record changes by version; never reroll the face silently. Keep jewellery location and garment overlap consistent. Show both hands and feet clearly in the base sheet.'''
    if typ=='ensemble': individual='''Create member-01 through member-05 as initial distinct foreground IDs; this is a production sample, not the total population. Each needs its own face/age/costume record before close-ups. Do not make five copies of one face. Group approval cannot stand in for individual identity approval.'''
    if key in ANIMALS: individual='''Lock species-specific anatomy, eye placement, ear/hood shape, skin/fur/feather pattern, limb count and scale. Emotions are posture studies rather than human smiles. Do not add human teeth, eyebrows or limbs to make the expression readable.'''
    if key in ENV: individual='''Lock silhouette, strata, scale and scene lighting. This is a subject asset, not an ordinary humanoid character. Use weather/light studies instead of a human emotion sheet; any personified form is a separate explicit variant.'''
    write(Path('characters')/sid/'DESIGN.md',f'''# {d['ml']}

**Production name:** {key} · **ID:** CH-{i:03} · **Type:** {typ}

**Status:** Draft v1; not user-approved. **Seasons:** {seasons}.

[Master registry](../README.md) · [Turnaround](TURNAROUND.md) · [Expressions](EXPRESSIONS.md) · [Generation prompts](PROMPTS.md) · [Backlog](BACKLOG.md)

Executed image prompts and inspections, when present, are recorded separately in `previews/GENERATION_LOG.md` so rebuilding this draft library cannot erase them.

## Design intention

{note}{d['design']}

## Identity locks

{individual}

Props are separately tracked assets. No weapon is welded to the hand or used in every scene merely because it is iconic. Keep neutral studio lighting for identity review; narrative lighting comes later. Supernatural scale must be tested beside a human-height marker in a separate scale sheet, not inferred from a portrait.

## State and continuity plan

'''+ '\n'.join(f'- `{v}`: separate named state; review face continuity, costume, props and anatomy before using in scenes.' for v in variants)+f'''

The variant names are a production plan. They do not imply that an image exists. Use a reviewed base image as the identity reference for subsequent renders. A text seed or a random numeric seed alone is insufficient evidence of visual continuity.

## Behaviour and performance

Use the individual emotional cues above with the [expression sheet](EXPRESSIONS.md). For non-speaking appearances, prioritise gaze, breath, hand tension and posture. Malayalam dialogue will be written in the episode phase; no invented line here is presented as scripture. The narrator remains the same series voice rather than changing voice for every figure.

## Portrait and mobile framing

Create a 9:16 full-body portrait with face readable at phone size, then a chest-up crop as a separate approved composition. Keep visual information away from the bottom caption area and right-side platform controls. Test the final episode layout in the actual player; safe areas are editorial guides, not universal platform specifications. Model sheets may be landscape for readable comparison; videos stay portrait.

## Preview

{preview}

## Asset inventory

| Asset | State | File |
| --- | --- | --- |
{asset_table(folder)}

## Source status

Aliases from local registry: {', '.join(d['aliases'])}. Narrative starting point: [{source}]({LINKS[source]}). Read [research ledger](../../planning/RESEARCH.md) for checked claims and remaining uncertainties. Source-draft appearance listings are planned appearances, not evidence that every character needs an on-screen shot.

## Review record

No user approval recorded. Review face, age, complexion, hair, costume, iconography, scale, props and dignity. Record requested changes in BACKLOG.md with the affected state and version. Do not overwrite v1 when generating v2.
''')
    angles=[('front','0°','relaxed neutral stance, face and garment closure readable'),('three-quarter-left','45°','face planes and costume depth'),('profile-left','90°','nose, jaw and body silhouette'),('back','180°','hair fastening, cloth overlap and rear prop attachment'),('profile-right','270°','check opposite side and real asymmetry; do not mirror blindly'),('three-quarter-right','315°','confirm face symmetry and jewellery placement')]
    write(Path('characters')/sid/'TURNAROUND.md',f'''# {d['ml']} — angle specification

[Design](DESIGN.md) · [Prompts](PROMPTS.md)

**State:** specification complete; renders remain individually tracked. Use one state per sheet. Keep camera height, neutral light, ground plane and subject scale fixed. Orthographic-like long-lens reference, no dramatic wide-angle distortion.

| View | Rotation | Review purpose |
| --- | --- | --- |
'''+ '\n'.join(f'| {a} | {b} | {c} |' for a,b,c in angles)+'''

Add face front/profile, hands or species-equivalent anatomy, feet, garment fasteners and a separate prop board. For winged/tail-bearing/multi-headed figures include attachment diagrams and unoccluded silhouette studies. For ensembles repeat per foreground member. For environments use matched map/silhouette views instead of a body rotation.

Four-view generated contact sheets are an initial sketch. They do not fulfil missing right-side views, separate close-ups or every variant. Verify handedness, number of limbs, eye placement, costume closure and prop continuity before treating any view as a production reference.
''')
    emotions=[('neutral','relaxed jaw; attentive gaze; still shoulders'),('joy','eyes soften; small genuine smile; natural cheek rise'),('sorrow','lower eyelid tension; softened mouth; no mandatory tears'),('anger','brow tension; firm mouth; controlled jaw, no caricature'),('fear','focused widened attention; breath held; guarded posture'),('surprise','brows lift briefly; parted lips without a frozen scream'),('determination','steady gaze; set jaw; upright purposeful posture'),('compassion','soft gaze; open posture; gentle concern'),('awe','upward attention; quiet intake of breath; stillness'),('exhaustion','heavy eyelids; lowered shoulders; retained identity'),('doubt','slight brow asymmetry; searching gaze'),('relief','released jaw and shoulders; soft exhale')]
    write(Path('characters')/sid/'EXPRESSIONS.md',f'''# {d['ml']} — emotion and performance sheet

[Design](DESIGN.md) · [Prompts](PROMPTS.md)

Eight core review expressions plus four optional dramatic studies. These cover the production range; this is not a claim to enumerate every possible emotion. All are direction, not proof that every figure experiences them in scripture.

| Study | Facial / body direction |
| --- | --- |
'''+ '\n'.join(f'| {a} | {b} |' for a,b in emotions)+'''

Generate each core expression at restrained and moderate intensity before attempting a climactic close-up. Keep lens, angle, lighting, age, complexion and hair identical. Neutral must be the same individual as sorrow or anger, not a new face. For animals and serpents translate cues into gaze, ears, neck/hood, wings, tail and body tension. For landscapes use still, turbulent, ominous and radiant atmosphere studies; do not force a human face onto a mountain. For ensembles, distribute emotions among distinct people instead of cloning the same expression.

Suggested four-second silent animation test: start neutral, inhale gently, eyes settle on a meaningful off-screen point, small expression change, return to the opening pose. No lip sync, music or dialogue in this character test. Lock camera, face, hands, props, tail/wing anatomy and costume; avoid permanent cloth motion that prevents a seamless loop. Rendered video is pending.
''')
    write(Path('characters')/sid/'PROMPTS.md',f'''# {d['ml']} — image prompt pack

[Design](DESIGN.md) · [Backlog](BACKLOG.md)

## Identity block — include verbatim in each generation

{BASE}

**Subject:** {key}. {d['design']}

## A. Initial review contact sheet

Use the identity block. Landscape contact sheet with four separated full-body views across the top: front, three-quarter, profile, back. Eight separated facial or species-appropriate posture studies below: neutral, gentle joy, sorrow, anger, fear, surprise, determination, compassion. Same individual and same base state in every panel. Entire feet and hair visible. Tiny English name/view labels only; no decorative text or watermark. Keep expressions large enough to inspect. This is a review sketch, not a final mechanically accurate turnaround.

## B. Mobile identity portrait

Use the identity block and the reviewed reference image as the identity anchor. One subject, vertical 9:16, head-to-toe standing view with natural perspective. Warm-grey studio background, soft neutral light, no story scenery or effects. Centre the silhouette, leave room for later captions, preserve clear hand/foot anatomy and all identifying attributes. No generated text. Separate chest-up composition after full-body review.

## C. Full turnaround

Use the identity block and reviewed reference image. Six separate matched neutral views according to TURNAROUND.md: front, left 45°, left profile, back, right profile, right 45°. Same camera height and scale. Do not mirror asymmetric props or marks. Generate views individually if a dense sheet loses fidelity. For ensembles run per member ID; for environments use matched scale/silhouette views.

## D. Expressions

Use the identity block and reviewed reference image. Generate an eight-panel face study with neutral, joy, sorrow, anger, fear, surprise, determination and compassion. Consistent three-quarter camera, neutral studio light, same face, age, clothes and hair. Only expression changes. Consult EXPRESSIONS.md for subtle acting. For nonhuman subjects use species-appropriate posture and gaze. Produce optional awe, exhaustion, doubt and relief as a separate sheet.

## E. Props and state variants

Use the identity block and reference image. One clearly named variant per render; states: {', '.join(variants)}. Separate garments and prop close-ups on neutral grey. No silent restoration of lost objects, injuries or donated armour. No new divine symbols invented for visual excitement. Changes to supernatural anatomy need a dedicated reviewed sheet.

## F. Silent animation direction

Four seconds, vertical 9:16 scene composition based on the approved portrait. Subtle breathing, one blink and one controlled gaze movement. Camera locked; preserve exact face, proportions, garment, marks and props. Return to matching start/end pose for a loop. No mouth movements, extra limbs, morphing jewellery, changing hands, new objects, audio or soundtrack. This is a prompt only; no animation rendered.

## Generation record

Tool for actual images: built-in imagegen. Save exact submitted prompts in previews/*.prompt.txt, output paths and inspection findings in BACKLOG.md. This pack itself does not represent an executed generation. On revision, use the existing rendered sheet as reference instead of starting from text alone.
''')
    write(Path('characters')/sid/'BACKLOG.md',f'''# {d['ml']} — work log and backlog

**ID:** CH-{i:03}. **Created:** {NOW}. **Approval:** pending user review.

| Task | Status | Reason / next evidence |
| --- | --- | --- |
| Reconcile source registry and aliases | Done | Prevent duplicate identities and homonym collisions |
| Write individual draft design | Done | Character-specific silhouette, materials and behaviour |
| Specify states, angles and emotions | Done as documentation | State plan is not a set of rendered assets |
| Generate base review sheet | {'Generated draft' if preview_files else 'Pending'} | Save actual image and exact submitted prompt |
| Inspect anatomy / continuity | {'See generation entry below' if preview_files else 'Pending image'} | Check hands, feet, attributes, face and state |
| User review | Pending | No approval inferred from generation |
| Complete missing views and expressions | Pending | Six-view and twelve-study specification exceeds the first contact sheet |
| Render all required variants and props | Pending | Follow state list in DESIGN.md |
| Episode appearance audit | Pending | Source registry inclusion does not prove an on-screen appearance |

## Work entry

- When: {NOW}; no elapsed duration measured.
- What: created linked design, angle, expression and prompt documents; retained any matching original draft as SOURCE_DRAFT.md.
- Why: make all four seasons reviewable as a shared character library before scripts.
- How: explicit individual design seed combined with common production standards; no approval status generated automatically.
- Tools: local Python 3 document builder, filesystem tools; research sources in the project ledger. Image generation is a separate operation.
- Next: render / inspect base identity, record user feedback, then finish missing assets.

## Revision log

No user-requested changes recorded yet.
''')
    items.append({'id':f'CH-{i:03}','slug':sid,**d,'type':typ,'variants':variants,'approval':'pending','review_sheet_files':[str(p.relative_to(ROOT)) for p in preview_files]})

write(Path('characters')/'registry.json',json.dumps({'created_at':NOW,'status':'draft','characters':items,'future_provisional_roster':future},ensure_ascii=False,indent=2))
master=['# കഥാപാത്രങ്ങൾ — Character master library','',f'{len(items)} unique Seasons 1–4 subjects. All designs are proposals; no approvals recorded. Ensembles and environments are explicitly marked.','', '[Start here](../README.md) · [Visual standard](../planning/DECISIONS.md) · [Research](../planning/RESEARCH.md) · [Review gallery](REVIEW.md) · [Machine-readable registry](registry.json)','', 'Each entry below gives the proposed look and links to the complete brief. Rendered previews appear only where actual files exist. A missing image means pending, not failed or approved.','']
for d in items:
    master += [f'## {d["id"]} — {d["ml"]}', '',f'**{d["name"]}** · {d["type"]} · Seasons: '+', '.join(map(str,d['seasons'])), '',d['design'],'',f'[Full brief]({d["slug"]}/DESIGN.md) · [Prompts]({d["slug"]}/PROMPTS.md) · [Backlog]({d["slug"]}/BACKLOG.md)','']
    if d['review_sheet_files']:
        master += [f'![{d["ml"]}]({d["slug"]}/previews/{Path(d["review_sheet_files"][0]).name})','']
    else: master += ['**Preview:** not generated yet.','']
write(Path('characters')/'README.md','\n'.join(master))
write(Path('characters')/'FUTURE_ROSTER.md','# Provisional Seasons 5–8 roster\n\nPreserved planning scope; these are not completed designs or verified episode casts. Shared identities already in the current library must be reused. No Season 8 roster exists yet.\n\n'+ '\n'.join('- '+n for n in future))

review=['# കഥാപാത്രരൂപങ്ങൾ — review gallery','','Review version 1 as a visual proposal. No user approvals recorded. The first sheets establish face, material realism and acting range; remaining assets stay in the backlog.','','[Complete master list](README.md) · [Project backlog](../BACKLOG.md)','','For feedback use: **character → keep/change → face / hair / complexion / costume / symbols / age / emotion / scale → desired change**. A comment about style does not approve every individual character.','']
review += ['## Inspection priorities','', 'The first batch is a style proposal. Some male lead faces converge too closely, especially Ekalavya, Shiva and Rama; differentiate them before identity lock. Karna\'s rigid shoulder armour needs a more restrained design. Krishna and Rama\'s complexion treatment needs a deliberate decision rather than accidental desaturation. Exact prop handedness, serpent anatomy and Vanara tail attachment need close checks. Individual findings are in previews/GENERATION_LOG.md. None of these sheets is approved or motion-ready.','']
for d in items:
    if not d['review_sheet_files']: continue
    review += [f'## {d["ml"]}','',f'[Design]({d["slug"]}/DESIGN.md) · [Generation log]({d["slug"]}/BACKLOG.md)','',f'![{d["ml"]}]({d["slug"]}/previews/{Path(d["review_sheet_files"][0]).name})','']
review += ['## Remaining previews','',f'{sum(not d["review_sheet_files"] for d in items)} subjects do not yet have rendered review sheets. See the master list and per-character backlog; no placeholder is presented as a generated preview.','']
write(Path('characters')/'REVIEW.md','\n'.join(review))
print(json.dumps({'characters':len(items),'rendered_review_sheets':sum(bool(d['review_sheet_files']) for d in items),'future_provisional_entries':len(future)},indent=2))

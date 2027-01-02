#!/usr/bin/env python3
"""Build v0.3 deep-storytelling multipart packages for Seasons 2–8 from planning/writing/expanded/.

Preserves:
- Season 1 packages and batch production files untouched.
- archive/originals/ and archive/pre-detail-rewrite/ untouched.
- characters/registry.json, characters/ASSETS.json, characters/EXPANSION_REGISTRY.json, and all media untouched.

Updates:
- seasons/season-02/ through seasons/season-08/ (all 68 episodes, 219+ named parts, season docs).
- planning/WRITING_MANIFEST.json, planning/WRITING_DASHBOARD.md, planning/AUDIO_INDEX.md.
"""
from pathlib import Path
import datetime
import importlib.util
import json
import math
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'planning/writing'
EXPANDED_DIR = DATA / 'expanded'
ARCHIVE_V01 = ROOT / 'archive/pre-detail-rewrite'

sys.path.insert(0, str(ROOT / 'tools'))
from build_episode_packages import NAMES, source_rows as base_source_rows, write

ARCS_V02 = {
    2: 'Deep v0.3 multipart anthology (8 episodes, 27 parts). Full immersive Malayalam storytelling with parental origins, divine-boon setup, generational links, and natural source boundaries: Markandeya’s parents → Vrikasura (Bhagavata, distinct from Bhasmasura/Mohini) → ocean churning & Parvati’s witness → Sagara–Amshuman–Dilipa–Bhagiratha & Jahnu → Arjuna’s exile & Kirata → Ravana at Kailasa & Nandi’s curse → Andhaka’s birth, error & repentance → Jalandhara, Shukra & Vrinda’s perspective.',
    3: 'Deep v0.3 multipart arc (8 episodes, 30 parts). Full immersive storytelling from Mathura prison to Kuchela: birth & Gokula/Vrindavana → Kaliya’s Garuda backstory & Naga wives → Indra-puja debate, Govardhana & Gopis’ devotion → Akrura’s mission & Kamsa’s court → Uddhava & Bhramaragita → Dwaraka, Satyabhama, Mura & Narakasura → Rajasuya, Jarasandha, Shishupala & Pandava context → Sandipani’s ashram & Sudama/Kuchela’s friendship.',
    4: 'Deep v0.3 multipart narrative (17 episodes, 59 parts). Full Valmiki Ramayana arc plus separately framed Uttara Kanda: Ayodhya/Vishvamitra/Ahalya → Janaka/four weddings/Parashurama → Manthara/exile/Dasharatha’s curse → Bharata’s refusal & paduka rule → Dandaka/Shurpanakha/Maricha/Jatayu → Kabandha/Shabari/Pampa → Rishyamuka/Sugriva/cave misunderstanding → Vali’s challenge & monsoon delay → Sampati/Mainaka/Surasa/Simhika/Lankini → Trijata/Ashokavana/proofs → Akshakumara/Indrajit/Vibhishana → Lanka council & refuge → sea/Nala’s bridge/Angada → Kumbhakarna/Indrajit/Nikumbhila/medicine mountain → Ravana’s final battle & Mandodari → Agni testimony → Pushpaka/coronation & Uttara Kanda (Lava-Kusha, earth refuge, Lakshmana & Sarayu).',
    5: 'Deep v0.3 multipart anthology (8 episodes, 28 parts). Full Devi Mahatmya framing (Suratha, Samadhi & Medhas) and three-charita sweep before switching transparently to Shaiva sources: Mahisha’s full war → return to first charita (Madhu-Kaitabha) → Raktabija in context → Shumbha-Nishumbha & Narayani Stuti → Kali’s emergence (distinct from stepping-on-Shiva motif) → Chanda-Munda & Chamunda name → Sati & Daksha (Shaiva) → Parvati, Kamadeva, Rati & marriage.',
    6: 'Deep v0.3 multipart collection (9 episodes, 28 parts). Separates Sanskrit Puranic motifs from Tamil devotional/Palani traditions: Ganesha’s creation, conflict & restoration → family-circumambulation wisdom (distinct from Palani) → Kubera’s pride & hospitality → Chandra’s mockery & Syamantaka link → Vyasa’s scribe appendix (Parts A–C) plus separate Brahmanda Purana Parashurama/Ekadanta broken-tusk tradition (Part D) → Kartikeya’s multi-tradition origins & Krittikas → Taraka’s boon & mission → Tamil Kanda Puranam Surapadman, Virabahu, peacock & rooster → Palani’s fruit-of-wisdom motif, Valli & Devasena.',
    7: 'Deep v0.3 multipart collection (10 episodes, 36 parts). Full backstories, lineages and cross-season links without claiming a universal Dashavatara canon: Matsya & Hayagriva/Saptarshis → Kurma & Durvasa’s garland curse → Varaha & Jaya–Vijaya’s three-birth curse → Narasimha, Kayadhu & Prahlada’s resilience → Vamana, Aditi’s Payovrata, Vindhyavali, Prahlada & Kerala Onam distinction → Gajendra’s Indradyumna & Huhu backstories → Mohini, Swarbhanu (Rahu–Ketu) & Shasta boundary → Dhruva, Suruchi, Uttama, Yakshas & Manu’s restraint → Ambarisha, Ekadashi timing & year-long wait → Kalki’s Bhagavata 12.2 framing (no dates or modern targets; separate from later Kalki Purana).',
    8: 'Deep v0.3 multipart anthology (8 episodes, 28 parts). Full Upanishadic dialogues, epic genealogies, Kerala Panthirukulam context and Periya Puranam characters: Nachiketas, Vajashravasa, three boons & chariot metaphor → Satyakama, Jabala, 400 cattle & four natural teachers → Dadhichi, Vishvarupa, Tvashta, Vritra & brahmahatya cost → Sukanya, Chyavana, Ashvins & Indra’s Soma conflict → Ruru (Chyavana’s grandson), Pramadvara & Dundubha/Sahasrapad → Astika, Kadru–Vinata, Parikshit, Janamejaya & Vaishampayana’s Mahabharata recital → Naranath Bhranthan & Parayi Petta Panthirukulam → Kannappa (Thinnan), Nagan, Nanan, Kadan, Sivagochariar & eight-season series close.',
}

EXTRA_MENTIONS = {
    (2, 4): ['Amshuman (അംശുമാൻ)', 'Dilipa (ദിലീപൻ)', 'Jahnu (ജഹ്നുമഹർഷി)', 'Kapila (കപിലമഹർഷി)'],
    (2, 5): ['Muka-boar (മൂകൻ)'],
    (2, 6): ['Nandi (നന്ദി)'],
    (2, 8): ['Shukracharya (ശുക്രാചാര്യർ)'],
    (3, 1): ['Yogamaya (യോഗമായ)', 'Gargamuni (ഗർഗമുനി)', 'Nalakuvara & Manigriva (നളകൂബരനും മണിഗ്രീവനും)', 'Upananda (ഉപനന്ദൻ)', 'Shakata & Trinavarta (ശകടം, തൃണാവർത്തൻ)'],
    (3, 2): ['Saubhari Muni (സൗഭരിമുനി)'],
    (3, 4): ['Chanura & Mushtika (ചാണൂരൻ, മുഷ്ടികൻ)', 'Kuvalayapida (കുവലയാപീഡം)', 'Ugrasena (ഉഗ്രസേനൻ)'],
    (3, 6): ['Bhagadatta (ഭഗദത്തൻ)', 'Satrajit (സത്രാജിത്ത്)', 'Jambavati (ജാംബവതി)', 'Kalayavana (കാലയവനൻ)'],
    (3, 7): ['Jarasandha (ജരാസന്ധൻ)'],
    (4, 1): ['Shatananda (ശതാനന്ദൻ)', 'Rishyashringa (ഋശ്യശൃംഗൻ)', 'Tataka & Subahu (താടക, സുബാഹു)'],
    (4, 2): ['Kushadhvaja (കുശധ്വജൻ)', 'Mandavi & Shrutakirti (മണ്ഡവി, ശ്രുതകീർത്തി)'],
    (4, 3): ['Sumantra (സുമന്ത്രൻ)'],
    (4, 4): ['Jabali (ജാബാലി)', 'Atri & Anasuya (അത്രി, അനസൂയ)'],
    (4, 5): ['Viradha (വിരാധൻ)', 'Sharabhanga & Sutikshna (ശരഭംഗൻ, സുതീക്ഷ്ണൻ)', 'Agastya (അഗസ്ത്യൻ)'],
    (4, 6): ['Kabandha (കബന്ധൻ)', 'Matanga (മതംഗമുനി)', 'Ayomukhi (അയോമുഖി)'],
    (4, 7): ['Mayavi (മായാവി)', 'Ruma (രുമ)'],
    (4, 8): ['Tara (താര) — political counsel & mediation'],
    (4, 9): ['Swayamprabha (സ്വയംപ്രഭ)', 'Mainaka (മൈനാകപർവതം)', 'Surasa (സുരസ)', 'Simhika (സിംഹിക)', 'Lankini (ലങ്കിനി)'],
    (4, 10): ['Trijata (ത്രിജട)', 'Kakasura (കാകാസുരൻ — remembered context)'],
    (4, 14): ['Dhumraksha, Vajradamshtra, Akampana, Prahasta, Atikaya (ലങ്കാനേതാക്കൾ)', 'Sushena (സുശേണൻ)'],
    (4, 15): ['Matali (മാതലി)', 'Agastya (അഗസ്ത്യൻ — Aditya Hridaya context)'],
    (4, 17): ['Lava & Kusha (ലവകുശന്മാർ)', 'Valmiki (വാല്മീകി)', 'Kaladuta / Durvasa (കാലദൂതൻ, ദുർവാസാവ് — Uttara Kanda)'],
    (5, 1): ['King Suratha (സുരഥൻ)', 'Samadhi (സമാധി)', 'Sage Medhas (മേധസ്സുമഹർഷി)', 'Chikshura & Chamara (ചിക്ഷുരൻ, ചാമരൻ)'],
    (5, 3): ['Messenger Sugriva (ദൂതൻ സുഗ്രീവൻ — distinct from Vanara king)', 'Matrikas (മാതൃകാശക്തികൾ)'],
    (5, 8): ['Rati (രതി)', 'Himavan & Mena (ഹിമവാൻ, മേന)', 'Saptarshis (സപ്തർഷികൾ)'],
    (6, 5): ['Vaishampayana & Sauti (വൈശമ്പായനൻ, സൗതി)', 'Parashurama (പരശുരാമൻ — Ekadanta broken-tusk story, Brahmanda Purana branch in Part D)'],
    (6, 6): ['Krittikas (കൃത്തികമാർ)', 'Agni & Ganga (അഗ്നി, ഗംഗ)'],
    (6, 8): ['Simhamukha (സിംഹമുഖൻ)', 'Virabahu (വീരബാഹു)', 'Maya & Kashyapa (മായ, കശ്യപൻ)'],
    (6, 9): ['Valli & Devasena (വള്ളി, ദേവസേന)'],
    (7, 1): ['Hayagriva (ഹയഗ്രീവൻ)', 'Vasuki (വാസുകി — boat rope context)'],
    (7, 2): ['Durvasa (ദുർവാസാവ്)', 'Airavata (ഐരാവതം)', 'Lakshmi, Dhanvantari & ocean treasures (ലക്ഷ്മി, ധന്വന്തരി, രത്നങ്ങൾ)'],
    (7, 3): ['Jaya & Vijaya (ജയവിജയന്മാർ)', 'Sanatkumaras (സനത്കുമാരന്മാർ)', 'Kashyapa & Diti (കശ്യപൻ, ദിതി)', 'Varuna & Narada (വരുണൻ, നാരദൻ)'],
    (7, 4): ['Kayadhu (കയാധു)', 'Shanda & Amarka (ശണ്ഡൻ, അമർക്കൻ)', 'Narada (നാരദൻ — prenatal counsel)', 'Holika (ഹോളിക — noted as distinct popular motif)'],
    (7, 5): ['Virochana (വിരോചനൻ)', 'Prahlada (പ്രഹ്ലാദൻ)', 'Aditi & Kashyapa (അദിതി, കശ്യപൻ)', 'Vindhyavali (വിന്ധ്യാവലി)'],
    (7, 6): ['Indradyumna (ഇന്ദ്രദ്യുമ്നൻ)', 'Agastya (അഗസ്ത്യൻ)', 'Huhu (ഹൂഹു)', 'Devala (ദേവലമുനി)'],
    (7, 7): ['Swarbhanu / Rahu–Ketu (സ്വർഭാനു / രാഹു–കേതു)', 'Surya & Chandra (സൂര്യൻ, ചന്ദ്രൻ)'],
    (7, 8): ['Uttanapada (ഉത്താനപാദൻ)', 'Suruchi (സുരുചി)', 'Uttama (ഉത്തമൻ)', 'Svayambhuva Manu (സ്വായംഭുവമനു)', 'Kubera (കുബേരൻ)'],
    (7, 9): ['Kritya (കൃത്യ)', 'Brahma & Shiva (ബ്രഹ്മാവ്, ശിവൻ — chase stations)'],
    (7, 10): ['Vishnuyasha (വിഷ്ണുയശസ്സ്)', 'Devapi & Maru (ദേവാപി, മരു)', 'Sumati, Parashurama, Padmavati, Devadatta (distinct later Kalki Purana layer)'],
    (8, 2): ['Vrishabha, Agni, Hamsa & Madgu (കാള, അഗ്നി, ഹംസം, മദ്ഗു — four natural teachers)'],
    (8, 3): ['Tvashta / Vishvakarma (ത്വഷ്ടാവ് / വിശ്വകർമ്മാവ്)', 'Vishvarupa (വിശ്വരൂപൻ)'],
    (8, 4): ['Mada (മദൻ — noted separately as Mahabharata Vana Parva variant)'],
    (8, 5): ['Pramati & Ghritachi (പ്രമതി, ഘൃതാചി)', 'Menaka, Vishvavasu & Sthulakesha (മേനക, വിശ്വാവസു, സ്ഥൂലകേശൻ)', 'Sahasrapad & Khagama (സഹസ്രപാദൻ, ഖഗമൻ)'],
    (8, 6): ['Kadru & Vinata (കദ്രു, വിനത)', 'Vasuki (വാസുകി)', 'Jaratkaru sage & sister (ജരത്കാരു)', 'Shamika & Shringi (ശമീകമുനി, ശൃംഗി)', 'Kashyapa healer (വിഷവൈദ്യൻ കാശ്യപൻ)', 'Vaishampayana (വൈശമ്പായനൻ — Mahabharata recital)'],
    (8, 7): ['Vararuchi & Parayi wife (വരരുചിയും പത്നിയും)', 'Panthirukulam siblings: Agnihotri, Pakkanaar, Perumthachan, Akavoor Chathan, Vayillakunnilappan (പന്തിരുകുലം)'],
    (8, 8): ['Nagan (നാഗൻ — father of Thinnan)', 'Nanan & Kadan (നാണൻ, കാടൻ — hunter companions)', 'Sivagochariar (ശിവഗോചാര്യർ — priest name from Periya Puranam)', 'Sekkizhar (സേക്കിഴാർ — author reference)'],
}

NEW_SOURCE_LEADS = {
    (6, 5): [('Brahmanda Purana — Upodghata Pada 41–42 (Parashurama/Ekadanta)', 'https://www.wisdomlib.org/hinduism/book/the-brahmanda-purana', 'added as standalone Part D kept explicitly distinct from Mahabharata scribe appendix; exact verse audit pending')],
    (7, 3): [('Bhagavata 3.13–19 reference', 'https://vedabase.io/en/library/sb/3/13/', 'deep v0.3 adds Jaya-Vijaya/Diti-Kashyapa context; full verse audit pending')],
    (7, 8): [('Bhagavata 4.10–12 Yaksha conflict', 'https://vedabase.io/en/library/sb/4/10/', 'search summary checked for Uttama, Yaksha battle, Svayambhuva Manu and Kubera; full verse reading pending')],
    (8, 4): [('Bhagavata 9.3 Chyavana/Sukanya/Soma', 'https://vedabase.io/en/library/sb/9/3/', 'search summary checked for Indra arm-paralysis and Soma share; Mada kept explicitly as Mahabharata Vana Parva variant')],
    (8, 5): [('Mahabharata Adi Parva (Pauloma / Ruru)', 'https://www.wisdomlib.org/hinduism/book/the-mahabharata-mohan', 'search summary checked for Sthulakesha, Pramati, Sahasrapad & Khagama; direct verse reading pending')],
    (8, 8): [('Periya Puranam — Kannappa Nayanar', 'https://shaivam.org/', 'search summary checked for Thinnan, Nagan of Uduppur, Nanan, Kadan and Sivagochariar; exact Tamil verse audit pending')],
}

TAG_TO_ML_CUE = {
    'storytelling': 'സ്വാഭാവികമായ കഥാകഥനശൈലിയിൽ, വ്യക്തമായും സാവധാനത്തിലും; പ്രധാന പേരുകൾക്കും ബന്ധങ്ങൾക്കും ചെറിയ ഊന്നൽ.',
    'solemn': 'ഗൗരവത്തോടെ, ശബ്ദം അല്പം താഴ്ത്തി; പ്രധാന ആശയങ്ങൾക്കിടയിൽ ചെറിയ ഇടവേള.',
    'softly': 'മൃദുലമായ സ്വരത്തിൽ, സ്നേഹത്തോടും സംവേദനക്ഷമതയോടും കൂടി; വികാരം അമിതമാക്കാതെ.',
    'whispering': 'അല്പം താഴ്ന്ന, അടക്കിപ്പിടിച്ച രഹസ്യസ്വരത്തിൽ; വ്യക്തമായ ഉച്ചാരണത്തോടെ.',
    'warm': 'ഊഷ്മളവും ശാന്തവുമായ ശബ്ദത്തിൽ; ആശ്വാസവും കരുതലും വ്യക്തമായി അനുഭവിപ്പിക്കുക.',
    'tense': 'ആകാംക്ഷയോടെ, വ്യക്തമായ ഉച്ചാരണത്തിൽ; വേഗം അമിതമായി കൂട്ടരുത്.',
    'reverent': 'ആദരവോടെ, അത്ഭുതഭാവം മിതമായി കാത്ത്; അമിത നാടകീയത ഒഴിവാക്കുക.',
    'reflective': 'ചിന്താപരമായി, അല്പം സാവധാനത്തിൽ; ശ്രോതാവിന് ഓർക്കാനും ബന്ധിപ്പിക്കാനും സമയം നൽകുക.',
    'thoughtful': 'ചിന്തയോടെ, വ്യക്തതയോടെ; ആശയവ്യത്യാസങ്ങൾ തെളിഞ്ഞുകേൾക്കത്തക്കവിധം.',
    'curious': 'കൗതുകത്തോടെ; ചോദ്യത്തിന് ശേഷം അരനിമിഷം നിർത്തുക.',
    'firm': 'ഉറച്ച ശബ്ദത്തിൽ, ശാന്തമായി; തീരുമാനത്തിന്റെ ഗൗരവം കാത്തുവയ്ക്കുക.',
}


def load_season_py(s):
    spec = importlib.util.spec_from_file_location(f'writing_season{s}', DATA / f'season{s:02d}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = {}
    for ep in mod.EPISODES:
        e = dict(ep, s=s, code=f'S{s:02d}E{ep["n"]:02d}')
        out[e['code']] = e
    return out


def parse_expanded_season(s):
    path = EXPANDED_DIR / f'season{s:02d}.txt'
    text = path.read_text(encoding='utf-8')
    eps = {}
    cur = None
    in_para = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            if cur and eps[cur] and eps[cur][-1]['tagged']:
                in_para = False
            continue
        m = re.match(r'^\[(S\d{2}E\d{2})\]$', line)
        if m:
            cur = m.group(1)
            assert cur not in eps, f'Duplicate episode {cur} in {path}'
            eps[cur] = []
            in_para = False
        elif re.match(r'^[A-Z]\|', line):
            assert cur is not None, f'Part header before episode in {path}: {line}'
            letter, title = line.split('|', 1)
            eps[cur].append({'letter': letter.strip(), 'title': title.strip(), 'tagged': ''})
            in_para = False
        else:
            assert cur and eps[cur], f'Text before part header in {path}: {line}'
            prev = eps[cur][-1]['tagged']
            if not prev:
                eps[cur][-1]['tagged'] = line
            elif in_para:
                eps[cur][-1]['tagged'] = prev + ' ' + line
            else:
                eps[cur][-1]['tagged'] = prev + '\n\n' + line
            in_para = True
    for code, parts in eps.items():
        expected = [chr(65 + i) for i in range(len(parts))]
        assert [p['letter'] for p in parts] == expected, (code, [p['letter'] for p in parts])
        for p in parts:
            clean = strip_tags(p['tagged'])
            assert clean, f'Empty text in {code} {p["letter"]}'
            assert not re.search(r'[A-Za-z]', clean), f'Latin outside tags in {code}-{p["letter"]}: {clean}'
            assert not re.search(r'[A-Za-z]', p['title']), f'Latin in title {code}-{p["letter"]}: {p["title"]}'
    return eps


def strip_tags(text):
    # Remove <tag> markers while preserving paragraph breaks (\n\n).
    t = re.sub(r'<[a-z]+>', '', text)
    paras = [re.sub(r'[ \t]+', ' ', p).strip() for p in re.split(r'\n\s*\n', t)]
    return '\n\n'.join(p for p in paras if p)


def lead_tag(tagged):
    m = re.match(r'^<([a-z]+)>', tagged.strip())
    return m.group(1) if m else 'storytelling'


def estimate_seconds(tagged):
    words = len(strip_tags(tagged).split())
    pauses = len(re.findall(r'<pause>', tagged))
    # 120 wpm baseline + 0.8s per pause + 1.0s breath margin (provisional only)
    low = math.ceil(words / 140 * 60 + pauses * 0.5)
    high = math.ceil(words / 105 * 60 + pauses * 1.0 + 1.5)
    board = math.ceil(words * 0.5 + pauses * 0.8 + 1.5)
    return words, low, high, board


def chunk_words(text, size=4):
    ws = text.split()
    return [' '.join(ws[i:i + size]) for i in range(0, len(ws), size)]


def combined_sources(e):
    rows = list(base_source_rows(e))
    extra = NEW_SOURCE_LEADS.get((e['s'], e['n']), [])
    existing_urls = {r[1] for r in rows}
    for row in extra:
        if row[1] not in existing_urls:
            rows.append(row)
    return rows


def render_episode(e, parts, chars, baseline_map, stamp):
    s, n, code = e['s'], e['n'], e['code']
    folder = ROOT / f'seasons/season-{s:02d}/episodes/episode-{n:02d}'
    parts_dir = folder / 'parts'
    parts_dir.mkdir(parents=True, exist_ok=True)
    archive_rel = f'../../../../archive/pre-detail-rewrite/seasons/season-{s:02d}/episodes/episode-{n:02d}'
    old_e = baseline_map[code]
    old_words = sum(len(sc.split(' || ')[0].split()) for sc in old_e['scenes'])

    # Compute per-part stats
    clock = 0
    enriched = []
    for p in parts:
        clean = strip_tags(p['tagged'])
        words, low, high, board = estimate_seconds(p['tagged'])
        tag = lead_tag(p['tagged'])
        pid = f'{code}-{p["letter"]}'
        enriched.append({
            **p,
            'id': pid,
            'clean': clean,
            'words': words,
            'low_s': low,
            'high_s': high,
            'board_s': board,
            'start_s': clock,
            'end_s': clock + board,
            'lead_tag': tag,
            'cue_ml': TAG_TO_ML_CUE.get(tag, TAG_TO_ML_CUE['storytelling']),
        })
        clock += board

    total_words = sum(p['words'] for p in enriched)
    total_low = sum(p['low_s'] for p in enriched)
    total_high = sum(p['high_s'] for p in enriched)
    total_board = clock
    all_clean = '\n\n'.join(p['clean'] for p in enriched)
    all_tagged_plain = '\n\n'.join(p['tagged'] for p in enriched)
    extra_mentions = EXTRA_MENTIONS.get((s, n), [])

    nav_files = ['PARTS', 'STORY', 'SCRIPT', 'AUDIO', 'AUDIO_CLEAN', 'CAST', 'SHOT_LIST', 'VISUALS', 'ANIMATION', 'CAPTIONS', 'PUBLISHING', 'SOURCES', 'BACKLOG']
    nav = ' · '.join(f'[{f}]({f}.md)' for f in nav_files)
    top = (
        f'# {code} — {e["topic"]} (v0.3 Deep Storytelling Multipart Edition)\n\n'
        f'**Status: v0.3 deep storytelling draft ({len(enriched)} named parts, no short-runtime cap).** '
        f'Source verification, native Malayalam read-through, AI Studio recording, and final media remain pending.\n\n'
        f'[Season](../../README.md) · [Series bible](../../../../planning/SERIES_BIBLE.md) · [Archived v0.1 short draft]({archive_rel}/README.md)\n\n'
        f'{nav}\n'
    )

    # README.md
    part_rows = '\n'.join(
        f'| {p["id"]} | [{p["title"]}](parts/part-{p["letter"].lower()}.md) | {p["words"]} | {p["low_s"]}–{p["high_s"]}s | [Tagged TXT](parts/PART_{p["letter"]}_TAGGED.txt) |'
        for p in enriched
    )
    write(folder / 'README.md', top + f'''
## Episode purpose

{e["premise"]}

World: {e["world"]}

Proposed base title: **{e["title"]}** (multipart release titles in [PUBLISHING.md](PUBLISHING.md))

## v0.3 deep storytelling summary

- Preserved episode ID: `{code}` (linked to the original roadmap and character registry)
- Named sub-episode parts: **{len(enriched)} parts** (`Part A`–`Part {enriched[-1]["letter"]}`)
- Spoken Malayalam words: **{total_words} words** (up from **{old_words} words** in [v0.1]({archive_rel}/README.md), {total_words / old_words:.2f}×)
- Runtime policy: **No 1-minute or 2-minute cap** for Season 2 onward; provisional planning range **{total_low}–{total_high}s total** ({total_low/60:.1f}–{total_high/60:.1f} min) at 105–140 wpm before measured audio
- Production order: **Audio before video** — send the tagged Malayalam script for a part (or whole episode) first, record in Google AI Studio, then time visuals and captions to the supplied recording.

## Parts overview

| Part ID | Sub-episode title | Words | Provisional speech | AI Studio copy |
| --- | --- | --- | --- | --- |
{part_rows}

## Immediate research / tradition issue

{e["risk"]}

## Next action

Review each part aloud and verify the expanded subplot claims in [SOURCES.md](SOURCES.md). When ready to record, copy from [PARTS.md](PARTS.md), [AUDIO.md](AUDIO.md), or individual `parts/PART_X_TAGGED.txt` files into Google AI Studio. Previous short draft remains safely preserved in `archive/pre-detail-rewrite/`.''')

    # PARTS.md + standalone parts/part-x.md + parts/PART_X_TAGGED.txt
    parts_md = [
        f'# {code} — named sub-episode parts (v0.3)',
        '',
        f'All {len(enriched)} parts are designed to be recorded and released either as connected sub-episodes (`{code} Part A`, `Part B`, ...) or assembled into one longer episode. Runtime follows the story and measured recording — **no 60s/120s limit applies**.',
        '',
        f'[Episode README](README.md) · [Full combined SCRIPT](SCRIPT.md) · [Full AUDIO sheet](AUDIO.md) · [Archived v0.1]({archive_rel}/SCRIPT.md)',
        '',
        '| Part | Malayalam title | Lead tone | Words | Provisional range | Sheet | Raw tagged |',
        '| --- | --- | --- | --- | --- | --- | --- |',
    ]
    for idx, p in enumerate(enriched):
        ltr = p['letter']
        parts_md.append(
            f'| `{p["id"]}` | {p["title"]} | `{p["lead_tag"]}` | {p["words"]} | {p["low_s"]}–{p["high_s"]}s | [part-{ltr.lower()}.md](parts/part-{ltr.lower()}.md) | [PART_{ltr}_TAGGED.txt](parts/PART_{ltr}_TAGGED.txt) |'
        )
        prev_link = f'[← Part {enriched[idx - 1]["letter"]}](part-{enriched[idx - 1]["letter"].lower()}.md)' if idx > 0 else 'Start of episode'
        next_link = f'[Part {enriched[idx + 1]["letter"]} →](part-{enriched[idx + 1]["letter"].lower()}.md)' if idx < len(enriched) - 1 else 'End of episode'
        chunks = '\n'.join(f'- {c}' for c in chunk_words(p['clean']))
        write(parts_dir / f'PART_{ltr}_TAGGED.txt', p['tagged'])
        write(parts_dir / f'part-{ltr.lower()}.md', f'''# {p["id"]} — {p["title"]}

**Sub-episode of [{code}: {e["topic"]}](../README.md)** · Version: `v0.3-deep-storytelling` · Runtime cap: **none**

{prev_link} · {next_link} · [All parts](../PARTS.md) · [Raw tagged TXT](PART_{ltr}_TAGGED.txt)

## Delivery summary

- Lead expression tag: `{p["lead_tag"]}`
- Malayalam cue: {p["cue_ml"]}
- Spoken Malayalam words: **{p["words"]}** (provisional {p["low_s"]}–{p["high_s"]}s before final measured pauses)
- Audio-first rule: record this tagged script in Google AI Studio before generating part-specific visuals or video.

## 1. AI Studio direction instruction

```text
സ്വാഭാവികമായ കേരള മലയാളത്തിൽ, മുതിർന്ന പൊതുപ്രേക്ഷകർക്കായി കഥ പറയുക. ഒരേയൊരു കഥാകൃത്തിന്റെ ഊഷ്മളവും വ്യക്തവുമായ ശബ്ദം തുടരുക. നൽകിയ മലയാളം മാത്രം വായിക്കുക. <expression> ടാഗുകൾ ഭാവനിർദേശങ്ങളാണ്; അവ ഉറക്കെ വായിക്കരുത്. പുതിയ വാക്കുകളോ സംഗീതമോ ചേർക്കരുത്. വേഗം കൂട്ടി കഥ ഒതുക്കരുത്.
```

## 2. Tagged narration (copy-ready primary script)

```text
{p["tagged"]}
```

## 3. Clean narration (untagged companion / subtitles)

```text
{p["clean"]}
```

## 4. Caption reading chunks (untimed draft)

{chunks}

## Notes

No audio or video has been generated for this part. Do not fabricate SRT timestamps; align chunks after the actual recording is measured.''')
    parts_md += [
        '',
        '## Recording tip',
        '',
        'Record each part individually using the same AI Studio voice and direction instruction so every sub-episode has clean pacing and room for character introductions and transitions. If the selected voice speaks `<tags>` aloud, use the untagged companion block inside each part sheet with the Malayalam direction cue.',
    ]
    write(folder / 'PARTS.md', '\n'.join(parts_md))

    # STORY.md
    story = [
        f'# {code} — expanded story, world and continuity (v0.3)',
        '',
        f'[Episode README](README.md) · [Parts](PARTS.md) · [Archived v0.1 short story]({archive_rel}/STORY.md)',
        '',
        e['premise'],
        '',
        '## Selected narrative basis and tradition discipline',
        '',
        e['source'],
        '',
        'Deep v0.3 dramatizes backstories, side characters, causal links and explicit tradition distinctions directly in narration so a first-time viewer does not need prior familiarity to follow the story. Conflicting regional or later-text variants are signalled aloud rather than silently merged.',
        '',
        '## World and geography',
        '',
        e['world'],
        '',
        '## Complete multipart narrative',
        '',
    ]
    for p in enriched:
        story += [f'### {p["id"]} — {p["title"]}', '', p['clean'], '']
    story += [
        '## Continuity and sensitivity audit',
        '',
        e['risk'],
        '',
        '## Version comparison (v0.1 → v0.3)',
        '',
        f'- v0.1 compressed draft: **6 short beats, {old_words} words** (preserved at [{archive_rel}/STORY.md]({archive_rel}/STORY.md)).',
        f'- v0.3 deep storytelling draft: **{len(enriched)} named parts, {total_words} words** ({total_words / old_words:.2f}×), removing the earlier <1-min / <2-min ceiling.',
    ]
    write(folder / 'STORY.md', '\n'.join(story))

    # SCRIPT.md
    script = [
        f'# {code} — complete expanded Malayalam voice-over (v0.3)',
        '',
        f'**One narrator, narration-led, multipart.** No short-runtime cap applies from Season 2 onward. Provisional total: **{total_words} words** (~{total_low}–{total_high}s / {total_low/60:.1f}–{total_high/60:.1f} min before measured audio).',
        '',
        f'[Parts index](PARTS.md) · [AUDIO copy sheet](AUDIO.md) · [Archived v0.1 script]({archive_rel}/SCRIPT.md)',
        '',
    ]
    for p in enriched:
        script += [
            f'## {p["id"]} — {p["title"]} · {p["low_s"]}–{p["high_s"]}s (estimate, {p["words"]}w)',
            '',
            f'Lead tag: `{p["lead_tag"]}` · മലയാളം ഭാവനിർദേശം: {p["cue_ml"]}',
            '',
            p['clean'],
            '',
            f'Standalone recording sheet: [parts/part-{p["letter"].lower()}.md](parts/part-{p["letter"].lower()}.md)',
            '',
        ]
    write(folder / 'SCRIPT.md', '\n'.join(script))

    # AUDIO.md, AUDIO_TAGGED.txt, AUDIO_CLEAN.md
    audio_parts = []
    for p in enriched:
        audio_parts.append(f'### {p["id"]} — {p["title"]}\n\n{p["tagged"]}')
    audio_joined = '\n\n'.join(audio_parts)
    sound_rows = '\n'.join(
        f'| {p["id"]} | {p["title"]} | {p["cue_ml"]} | {p["low_s"]}–{p["high_s"]}s | Quiet, melodic story-matched background music (lowered & ducked beneath narration; no white-noise ambience) + sparse CC0 one-shot SFX in pauses (per POST_PRODUCTION_STANDARD.md). |'
        for p in enriched
    )
    pron_lines = [f'- {chars[slug]["ml"]} — {chars[slug]["name"]}; audition inside the sentence.' for slug in e['cast']]
    if extra_mentions:
        pron_lines += [f'- {m} — newly foregrounded in v0.3 narration; audition pronunciation before recording.' for m in extra_mentions]
    write(folder / 'AUDIO.md', f'''# {code} — AI Studio audio copy sheet (v0.3 deep storytelling multipart)

**Written audio plan only. No audio generated or auditioned.** Audio-first order applies: record from this sheet (or per-part sheets in [PARTS.md](PARTS.md)) before generating episode visuals/video. Inline English `<expression>` tags follow [planning/AUDIO_EXPRESSION_STANDARD.md](../../../../planning/AUDIO_EXPRESSION_STANDARD.md).

Plain raw tagged whole-episode copy: [AUDIO_TAGGED.txt](AUDIO_TAGGED.txt) · Untagged companion: [AUDIO_CLEAN.md](AUDIO_CLEAN.md) · Per-part sheets: [PARTS.md](PARTS.md)

## 1. Copy into the voice direction/instruction field

```text
സ്വാഭാവികമായ കേരള മലയാളത്തിൽ, മുതിർന്ന പൊതുപ്രേക്ഷകർക്കായി കഥ പറയുക. ശബ്ദം ഊഷ്മളവും വ്യക്തവുമായിരിക്കണം. ഒരേയൊരു കഥാകൃത്തിന്റെ ശബ്ദം തുടരുക. ആദരവും കൗതുകവും ആവശ്യമായിടത്ത് പ്രകടിപ്പിക്കുക; കഥാപാത്രങ്ങളെ കാർട്ടൂൺ ശബ്ദത്തിൽ അനുകരിക്കരുത്. നൽകിയ മലയാളം മാത്രം വായിക്കുക. തലക്കെട്ടുകളും <expression> ടാഗുകളിലുള്ള ഭാവനിർദേശങ്ങളും വായിക്കരുത്. പുതിയ വാക്കുകളോ സംഗീതമോ ചേർക്കരുത്. നഷ്ടവും വേദനയും പറയുമ്പോൾ ശബ്ദം താഴ്ത്തുക; നിർണായക തീരുമാനത്തിനുശേഷം ചെറിയ ഇടവേള നൽകുക. വേഗം കൂട്ടി കഥ ഒതുക്കരുത്.
```

## 2. Complete Malayalam narration with inline `<expression>` tags

For direct copy-paste without headings, open [AUDIO_TAGGED.txt](AUDIO_TAGGED.txt) or each part’s `parts/PART_X_TAGGED.txt`.

```text
{audio_joined}
```

## 3. Part-by-part recording workflow

Record each part (`Part A`–`Part {enriched[-1]["letter"]}`) separately with the same voice and direction field, keeping 0.4–0.8s pauses around key transitions and reversals. Use [AUDIO_CLEAN.md](AUDIO_CLEAN.md) if the voice reads tags aloud.

## Pronunciation audition list

{chr(10).join(pron_lines)}

## Part delivery and sound plan

| Part | Title | Delivery direction | Provisional speech | Post-production audio direction |
| --- | --- | --- | --- | --- |
{sound_rows}

## Mix and validation

Keep Malayalam narration dominant and intelligible on phone speakers; score each scene/act using the approved 4-track epic Mixkit library (`#21`, `#127`, `#587`, `#614` — labeled cues in [MUSIC_LIBRARY.md](../../../../planning/MUSIC_LIBRARY.md), `2.0–2.5 s` crossfades, `-35.0 LUFS` pre-duck, sidechain `ratio=6`; **no white/pink/brown-noise beds, wind hiss, or rejected tracks `#184`/`#205`/`#525`**) plus sparse CC0 one-shot SFX in breath pauses per [POST_PRODUCTION_STANDARD.md](../../../../planning/POST_PRODUCTION_STANDARD.md) (no S01E04 exception here). Measure actual WAV duration and retime visuals/captions to the real recording.

Total spoken words: **{total_words}** (up from {old_words} in v0.1). Provisional speech range: **{total_low}–{total_high}s** ({total_low/60:.1f}–{total_high/60:.1f} min) before additional editorial pauses. Recorded voice/model/date/duration: **pending**.''')
    write(folder / 'AUDIO_TAGGED.txt', all_tagged_plain)
    write(folder / 'AUDIO_CLEAN.md', f'# {code} — narration only (v0.3 deep storytelling)\n\nUntagged Malayalam spoken text across all {len(enriched)} parts ({total_words} words). Copy only the block below into the spoken-text field if needed; tagged copy is in [AUDIO_TAGGED.txt](AUDIO_TAGGED.txt) and [PARTS.md](PARTS.md).\n\n```text\n{all_clean}\n```')

    # CAST.md
    cast_lines = [
        f'# {code} — episode casting and state manifest (v0.3)',
        '',
        'Preserves existing registered CH/EXP identities from v0.1 without modifying the background render queue. v0.2 expanded narration foregrounds additional backstory figures listed below; review and assign permanent character IDs before visual generation.',
        '',
        '| ID | Character | Episode state (from v0.1 baseline) | Notes |',
        '| --- | --- | --- | --- |',
    ]
    for slug, state in e['cast'].items():
        c = chars[slug]
        cast_lines.append(f'| {c["id"]} | [{c["ml"]} / {c["name"]}](../../../../characters/{slug}/DESIGN.md) | {state} | Existing CH/EXP design record |')
    cast_lines += ['', '## Additional characters/figures foregrounded in v0.3 narration (pending registry review)', '']
    if extra_mentions:
        for item in extra_mentions:
            cast_lines.append(f'- {item} — determine on-screen vs narration-only mention after audio lock; do not reuse an unrelated face.')
    else:
        cast_lines.append('- No separate new named figures beyond the base cast table above; expand state variants (ages, emotional states, companions) per part after recording.')
    cast_lines += [
        '',
        '## Character-specific reference anchors',
        '',
    ]
    for slug, state in e['cast'].items():
        c = chars[slug]
        cast_lines += [
            f'### {c["id"]} — {c["ml"]}',
            '',
            c['design'],
            '',
            f'Required state: {state}.',
            '',
            f'[Design](../../../../characters/{slug}/DESIGN.md) · [Angles](../../../../characters/{slug}/TURNAROUND.md) · [Expressions](../../../../characters/{slug}/EXPRESSIONS.md) · [Prompts](../../../../characters/{slug}/PROMPTS.md)',
            '',
        ]
    cast_lines += ['## Lock checklist', '', e['risk'], '', f'Archived v0.1 cast assignment: [{archive_rel}/CAST.md]({archive_rel}/CAST.md).']
    write(folder / 'CAST.md', '\n'.join(cast_lines))

    # SHOT_LIST.md, VISUALS.md, ANIMATION.md
    shot_rows = '\n'.join(
        f'| {p["id"]} | {p["start_s"]}–{p["end_s"]}s (est.) | {p["words"]}w | {p["title"]} | Expand into 3–6 shots after AI Studio WAV is measured |'
        for p in enriched
    )
    write(folder / 'SHOT_LIST.md', f'''# {code} — multipart storyboard framework (v0.3)

**Provisional planning board: {len(enriched)} named parts, ~{total_board}s ({total_board/60:.1f} min) at 120 wpm + pauses.** No short-runtime cap applies. Do not generate final episode stills or video until the AI Studio recording for each part is supplied and measured (audio-first workflow).

| Part ID | Provisional window | Words | Sub-episode focus | Shot breakdown plan |
| --- | --- | --- | --- | --- |
{shot_rows}

## Staging guidance

- Portrait 9:16 master (1080×1920, 24 fps) unless a widescreen cut is later requested.
- Each part introduces its characters clearly before their decisive action, separates cause from consequence, and avoids graphic violence.
- Apply scene-appropriate atmospheric effects, grading, animation, quiet ducked melodic background music (no white-noise ambient beds), and sparse CC0 one-shot SFX per [POST_PRODUCTION_STANDARD.md](../../../../planning/POST_PRODUCTION_STANDARD.md).
- Preserved v0.1 six-shot breakdown for reference: [{archive_rel}/SHOT_LIST.md]({archive_rel}/SHOT_LIST.md).''')

    vis = [
        f'# {code} — visual direction specifications (v0.3 multipart)',
        '',
        '**Planned only — no episode images generated.** Generate supporting stills only after the supplied AI Studio recording establishes each part’s exact duration and shot count. Use realistic cinematic South Asian mythic art direction, natural cloth/materials, restrained gold, and readable faces at phone size.',
        '',
        f'World anchor: {e["world"]}',
        '',
        f'Preserved v0.1 six-scene image prompts for continuity reference: [{archive_rel}/VISUALS.md]({archive_rel}/VISUALS.md).',
        '',
    ]
    ani = [
        f'# {code} — animation and effects plan (v0.3 multipart)',
        '',
        '**Planned only — no video rendered.** Apply subtle character motion, scene-appropriate atmospheric effects (wind, dust, water, fire, divine light, rain only where justified), cinematic grading, quiet ducked melodic background music (no white-noise ambient beds), and sparse CC0 one-shot SFX per [POST_PRODUCTION_STANDARD.md](../../../../planning/POST_PRODUCTION_STANDARD.md).',
        '',
        f'Preserved v0.1 six-scene motion drafts: [{archive_rel}/ANIMATION.md]({archive_rel}/ANIMATION.md).',
        '',
    ]
    for p in enriched:
        vis += [
            f'## {p["id"]} — {p["title"]} (primary keyframe brief)',
            '',
            '```text',
            f'Create portrait 9:16 cinematic stills for {p["id"]} ({e["topic"]} — {p["title"]}). World: {e["world"]} Tone: {p["lead_tag"]}. Story context (translate into discrete non-graphic shots after audio lock): match all registered CH/EXP faces and introduce any newly named v0.3 characters only after design review. Natural lighting, cohesive geography, modest attire, zero baked-in text, zero actor likenesses, zero gore. Keep lower frame clear for Malayalam captions.',
            '```',
            '',
        ]
        ani += [
            f'## {p["id"]} — {p["title"]}',
            '',
            f'Estimated speech window: {p["low_s"]}–{p["high_s"]}s (retime to actual WAV). Split into multiple inspected stills/cuts rather than stretching one 4-second loop over an entire part. Match atmosphere and SFX to the narrative mood (`{p["lead_tag"]}`), keeping Malayalam narration crystal clear.',
            '',
        ]
    write(folder / 'VISUALS.md', '\n'.join(vis))
    write(folder / 'ANIMATION.md', '\n'.join(ani))

    # CAPTIONS.md
    cap = [
        f'# {code} — Malayalam caption draft (v0.3 deep storytelling)',
        '',
        'Untimed reading chunks in exact spoken order (max 4 whitespace-separated words per proposed screen). Align timestamps strictly to the actual AI Studio recording; no SRT times are fabricated.',
        '',
    ]
    for p in enriched:
        cap += [f'## {p["id"]} — {p["title"]}', '']
        for ch in chunk_words(p['clean']):
            cap.append(f'- {ch}')
        cap.append('')
    write(folder / 'CAPTIONS.md', '\n'.join(cap))

    # PUBLISHING.md
    part_titles = '\n'.join(f'- **{p["id"]}**: {e["topic"]} — ഭാഗം {p["letter"]}: {p["title"]}' for p in enriched)
    desc = (
        f'{e["title"]} — കഥാനേരം ({NAMES[s]}). '
        f'വിശദമായ {len(enriched)} ഭാഗങ്ങളുള്ള (v0.3) അവതരണം.\n\n'
        f'{enriched[0]["clean"]}\n\n'
        'വിവിധ ഗ്രന്ഥങ്ങളിലും പ്രാദേശിക പാരമ്പര്യങ്ങളിലും വിശദാംശങ്ങൾ വ്യത്യാസപ്പെടാം; തിരഞ്ഞെടുത്ത പാരമ്പര്യം വിവരണത്തിൽത്തന്നെ വ്യക്തമാക്കിയിരിക്കുന്നു.'
    )
    topic_tag = re.sub(r'[^\u0D00-\u0D7Fa-zA-Z0-9]', '', e['topic'])
    tags = f'#കഥാനേരം #മലയാളംകഥകൾ #ഹിന്ദുപുരാണം #{topic_tag}'
    write(folder / 'PUBLISHING.md', f'''# {code} — Malayalam publishing and cover draft (v0.3 multipart)

**Copy draft only; nothing uploaded or scheduled.**

## Series base title

{e["title"]}

## Suggested multipart release titles

{part_titles}

## Copyable description

```text
{desc}
```

## Hashtags

{tags}

## Pinned discussion prompt

{e["topic"]} എന്ന കഥയിലെ ഏത് ഉപകഥയോ കഥാപാത്രത്തിന്റെ തീരുമാനമോ ആണ് നിങ്ങൾ ആദ്യമായി ശ്രദ്ധിച്ചത്? നിങ്ങൾ കേട്ട പാരമ്പര്യവും പങ്കുവയ്ക്കാം.

## Cover / thumbnail label & spec

**{e["label"]}**

```text
Create an original cinematic portrait 9:16 cover (crop-safe centre for optional 16:9 companion) for {code} ({e["topic"]}). {e["cover"]} Maintain registered character identities, dignified clothing, natural light, zero text baked into the art, zero gore, and space for real Malayalam typography in layout.
```

Preserved v0.1 publishing draft: [{archive_rel}/PUBLISHING.md]({archive_rel}/PUBLISHING.md).''')

    # SOURCES.md
    src_lines = [
        f'# {code} — source decisions and unresolved claims (v0.3 deep storytelling)',
        '',
        '**Draft adaptation — exact edition/verse verification remains open.** Expanded v0.2 adds explicit tradition labels in narration so viewers can distinguish separate textual and regional accounts.',
        '',
        '## Narrative basis',
        '',
        e['source'],
        '',
        '## References and actual checking level',
        '',
        '| Reference | What was actually checked |',
        '| --- | --- |',
    ]
    for title, url, status in combined_sources(e):
        src_lines.append(f'| [{title}]({url}) | {status} |')
    if s == 2:
        src_lines += ['', 'Local reference: [02.md roadmap](../../../../archive/originals/02.md).']
    elif s in [3, 4]:
        src_lines += ['', f'Local reference: [original Season {s} notes](../../../../archive/originals/season{s}.md).']
    elif s == 5:
        src_lines += ['', 'Topic order preserved from [Season 4 future roadmap](../../../../archive/originals/season4.md).']
    else:
        src_lines += ['', 'Episode selection follows the expanded Seasons 5–8 roadmap proposal.']
    src_lines += [
        '',
        '## Specific tradition/continuity issue to resolve',
        '',
        e['risk'],
        '',
        '## Expanded v0.3 subplot check checklist',
        '',
        '- Verify every newly introduced backstory, family link, and name pronunciation across Parts A–' + enriched[-1]['letter'] + '.',
        '- Confirm each spoken tradition qualifier matches the chosen primary edition before locking audio.',
        '- Review all newly foregrounded characters in [CAST.md](CAST.md) before visual generation.',
        '- Complete native Malayalam read-aloud check.',
        '',
        f'Preserved v0.1 sources record: [{archive_rel}/SOURCES.md]({archive_rel}/SOURCES.md).',
    ]
    write(folder / 'SOURCES.md', '\n'.join(src_lines))

    # BACKLOG.md
    write(folder / 'BACKLOG.md', f'''# {code} — work log and production backlog (v0.3)

Updated at {stamp}.

## Version history

| Version | Structure | Spoken words | Status | Archive |
| --- | --- | --- | --- | --- |
| v0.1 | 6 short beats (target <1–2 min) | {old_words} | Superseded, preserved | [archive/pre-detail-rewrite]({archive_rel}/README.md) |
| **v0.3** | **{len(enriched)} named parts (`A`–`{enriched[-1]["letter"]}`), no runtime cap** | **{total_words}** ({total_words / old_words:.2f}× vs v0.1) | **Active draft** | Current folder ([v0.2 backup](../../../../archive/pre-v03-deep-rewrite/season{s:02d}.txt)) |

## Tasks and state

| Task | Current state | Evidence / dependency |
| --- | --- | --- |
| Expand story, subplots, side characters and links | Written draft (v0.3) | [PARTS.md](PARTS.md), [STORY.md](STORY.md), [SCRIPT.md](SCRIPT.md) |
| Split into named recordable parts with inline `<expression>` tags | Written draft (v0.3) | `parts/part-*.md`, `parts/PART_*_TAGGED.txt`, [AUDIO.md](AUDIO.md) |
| Remove <1-min / <2-min runtime limit | Applied (v0.3) | Provisional {total_low}–{total_high}s; final runtime follows audio |
| Preserve v0.1 short draft | Complete | [archive/pre-detail-rewrite]({archive_rel}/README.md) |
| Verify primary verses for all added subplots | Open / partial | [SOURCES.md](SOURCES.md) |
| Native Malayalam read-through & name audition | Pending | Pronunciation list in [AUDIO.md](AUDIO.md) |
| Review new v0.3 character mentions for registry | Pending | [CAST.md](CAST.md) |
| Record AI Studio narration (audio-first) | Pending | Copy from `parts/PART_*_TAGGED.txt` or [AUDIO_TAGGED.txt](AUDIO_TAGGED.txt) |
| Build timed visuals, effects, quiet background music, sparse CC0 SFX & captions | Pending | Depends on supplied recording; follow POST_PRODUCTION_STANDARD.md (no white-noise ambient beds) |
| Approve and publish | Pending | No dates or uploads booked |

## Rationale

User requested full story detail, side characters, subplots, and connections from Season 2 onward, removing the short-runtime ceiling and allowing named multipart episodes while keeping earlier drafts preserved.''')

    return {
        'code': code,
        'season': s,
        'episode': n,
        'topic': e['topic'],
        'version': '0.3-deep-storytelling',
        'words': total_words,
        'v01_words': old_words,
        'board_seconds': total_board,
        'speech_range_seconds': [total_low, total_high],
        'runtime_limit': None,
        'part_count': len(enriched),
        'status': 'deep-storytelling-draft-v0.3',
        'folder': str(folder.relative_to(ROOT)),
        'archive_v01': str((ARCHIVE_V01 / f'seasons/season-{s:02d}/episodes/episode-{n:02d}').relative_to(ROOT)),
        'cast': [chars[k]['id'] for k in e['cast']],
        'extra_v02_mentions': extra_mentions,
        'meta': {
            'title': e['title'],
            'premise': e['premise'],
            'world': e['world'],
            'source': e['source'],
            'risk': e['risk'],
            'cover': e['cover'],
            'label': e['label'],
            'cast_states': dict(e['cast']),
        },
        'parts': [
            {
                'id': p['id'],
                'letter': p['letter'],
                'title': p['title'],
                'lead_tag': p['lead_tag'],
                'cue_ml': p['cue_ml'],
                'tagged': p['tagged'],
                'clean': p['clean'],
                'words': p['words'],
                'start': p['start_s'],
                'end': p['end_s'],
                'speech_range_seconds': [p['low_s'], p['high_s']],
            }
            for p in enriched
        ],
        'shots': [
            {'id': p['id'], 'cast': [chars[x]['id'] for x in e['cast']], 'start': p['start_s'], 'end': p['end_s']}
            for p in enriched
        ],
    }


ROOT_ENGLISH_SUB = {
    2: 'The Mysteries and Legends of Lord Shiva',
    3: 'Krishna — Childhood, Departure, Duty and Friendship',
    4: 'Ramayana — Stories, Decisions and Consequences',
    5: 'Devi — Stories of the Divine Mother',
    6: 'Ganesha and Kartikeya — Wisdom, Duty and Regional Traditions',
    7: 'Vishnu — Forms, Rescue Stories and Lineages',
    8: 'Upanishadic Seekers, Epic Subplots, Kerala Folklore and Tamil Bhakti',
}

ROOT_SEASON_NOTES = {
    2: (
        'Original `season2.md` in `archive/originals/` is 0 bytes; the earlier Season 2 outline was recovered from `02.md`. '
        'The pre-v0.2 root file (45–55s draft) is preserved at [archive/pre-detail-rewrite/root-seasons/season2.md](archive/pre-detail-rewrite/root-seasons/season2.md).'
    ),
    3: (
        'The original reference copy remains locked in [archive/originals/season3.md](archive/originals/season3.md), and the pre-v0.2 root file is backed up at '
        '[archive/pre-detail-rewrite/root-seasons/season3.md](archive/pre-detail-rewrite/root-seasons/season3.md).'
    ),
    4: (
        'The original reference copy remains locked in [archive/originals/season4.md](archive/originals/season4.md), and the pre-v0.2 root file is backed up at '
        '[archive/pre-detail-rewrite/root-seasons/season4.md](archive/pre-detail-rewrite/root-seasons/season4.md).\n\n'
        '### Eight-season series roadmap (updated for v0.2)\n\n'
        '| Season | Subject | Episodes | Parts | Active master |\n'
        '| --- | --- | --- | --- | --- |\n'
        '| 01 | Mahabharata — Stories Behind the War | 12 | 12 (v0.1 preserved) | [season1.md](season1.md) · [seasons/season-01](seasons/season-01/README.md) |\n'
        '| 02 | Shiva — Mysteries and Legends | 8 | 27 (v0.3) | [season2.md](season2.md) · [seasons/season-02](seasons/season-02/README.md) |\n'
        '| 03 | Krishna — Stories and Connections | 8 | 30 (v0.3) | [season3.md](season3.md) · [seasons/season-03](seasons/season-03/README.md) |\n'
        '| 04 | Ramayana — Stories and Decisions | 17 | 59 (v0.3) | [season4.md](season4.md) · [seasons/season-04](seasons/season-04/README.md) |\n'
        '| 05 | Devi — Stories of the Divine Mother | 8 | 28 (v0.3) | [season5.md](season5.md) · [seasons/season-05](seasons/season-05/README.md) |\n'
        '| 06 | Ganesha and Kartikeya | 9 | 28 (v0.3) | [season6.md](season6.md) · [seasons/season-06](seasons/season-06/README.md) |\n'
        '| 07 | Vishnu — Forms and Rescue Stories | 10 | 36 (v0.3) | [season7.md](season7.md) · [seasons/season-07](seasons/season-07/README.md) |\n'
        '| 08 | Upanishads, Epic Subplots, Kerala Folklore & Tamil Bhakti | 8 | 28 (v0.3) | [season8.md](season8.md) · [seasons/season-08](seasons/season-08/README.md) |'
    ),
    5: (
        'Pre-v0.2 root file preserved at [archive/pre-detail-rewrite/root-seasons/season5.md](archive/pre-detail-rewrite/root-seasons/season5.md).\n\n'
        '**Devi Mahatmya chronological reading note (carried forward from prior `season5.md`):** Episode IDs `S05E01`–`S05E08` preserve the supplied release list from Season 4’s roadmap. '
        'Inside *Devi Mahatmya* itself, the three charitas run: **Madhu–Kaitabha** (`S05E02`) → **Mahishasura** (`S05E01`) → **Shumbha–Nishumbha challenge** (`S05E04` setup) → '
        '**Kali’s emergence & Chanda–Munda / Chamunda** (`S05E05`–`S05E06`) → **Raktabija** (`S05E03`) → **final battle with Nishumbha & Shumbha** (`S05E04`). '
        '`S05E07`–`S05E08` (Sati and Parvati) shift transparently to Shaiva Puranic traditions. Narration explicitly signals each shift.'
    ),
    6: (
        'Pre-v0.2 root file (8-episode earlier draft) is preserved at [archive/pre-detail-rewrite/root-seasons/season6.md](archive/pre-detail-rewrite/root-seasons/season6.md).\n\n'
        '**Variant preservation note — Broken Tusk (Ekadanta):** The earlier root `season6.md` drafted an Episode 4 telling the **Parashurama / divine-axe** broken-tusk story (*Brahmanda Purana*, Upodghata Pada 41–42). '
        '**Variant preservation note — Broken Tusk (Ekadanta):** The earlier root `season6.md` drafted an Episode 4 telling the **Parashurama / divine-axe** broken-tusk story (*Brahmanda Purana*, Upodghata Pada 41–42). '
        'In the active v0.3 9-episode lineup below, `S06E05-A` through `S06E05-C` tell the **Mahabharata scribe** tradition (marked as a later manuscript appendix), while **`S06E05-D`** fully dramatizes the separate **Parashurama / Ekadanta** broken-tusk story without blending the two traditions, and `S06E09` keeps **Palani** distinct from `S06E02`.'
    ),
    7: (
        'Newly created root master file matching `seasons/season-07/` (v0.3 deep storytelling multipart). This collection is **not** asserted as one universal Dashavatara enumeration.'
    ),
    8: (
        'Newly created root master file matching `seasons/season-08/` (v0.3 deep storytelling multipart). Upanishadic dialogues, Puranic/epic subplots, Kerala folklore (*Panthirukulam*), and Tamil *Periya Puranam* devotion are explicitly named separately rather than presented as one chronology.'
    ),
}


def render_root_season_md(s, s_entries, roster, meta_eps, extra_roster, chars, stamp):
    s_old = sum(ep['v01_words'] for ep in s_entries)
    s_new = sum(ep['words'] for ep in s_entries)
    s_parts = sum(ep['part_count'] for ep in s_entries)
    s_low = sum(ep['speech_range_seconds'][0] for ep in s_entries)
    s_high = sum(ep['speech_range_seconds'][1] for ep in s_entries)

    lines = [
        f'# KATHAA NERAM (കഥാനേരം) — Season {s:02d}: {NAMES[s]}',
        '',
        f'*{ROOT_ENGLISH_SUB[s]}*',
        '',
        f'- **Version:** `v0.3-deep-storytelling` (updated {stamp})',
        f'- **Episodes / parts:** **{len(s_entries)} preserved episode IDs**, **{s_parts} named sub-episode parts** (`Part A`–`Part E`)',
        f'- **Spoken Malayalam words:** **{s_new} words** (up from {s_old} in v0.1, {s_new / s_old:.2f}×)',
        f'- **Runtime policy:** **No 45–55 second target and no 2-minute ceiling.** Runtime follows the story and measured AI Studio recording (provisional total speech ~{s_low / 60:.1f}–{s_high / 60:.1f} min across all parts).',
        '- **Production order:** Audio-first — record inline `<expression>`-tagged Malayalam scripts in Google AI Studio before generating episode visuals/video.',
        f'- **Navigation:** [Season folder](seasons/season-{s:02d}/README.md) · [Story bible](seasons/season-{s:02d}/STORY_BIBLE.md) · [Audio index](seasons/season-{s:02d}/AUDIO_INDEX.md) · [Cast](seasons/season-{s:02d}/CAST.md) · [Backlog](seasons/season-{s:02d}/BACKLOG.md) · [Series bible](planning/SERIES_BIBLE.md) · [Expanded source](planning/writing/expanded/season{s:02d}.txt)',
        '',
        '## 1. Season concept & narrative arc',
        '',
        ARCS_V02[s],
        '',
        '## 2. Preservation & edition notes',
        '',
        ROOT_SEASON_NOTES[s],
        '',
        '## 3. Episode & named-part roadmap',
        '',
        '| Episode | Malayalam topic | Parts | Words (v0.1 → v0.3) | Part titles | Folder & audio |',
        '| --- | --- | --- | --- | --- | --- |',
    ]
    for ep in s_entries:
        rel_dir = f'seasons/season-{s:02d}/episodes/episode-{ep["episode"]:02d}'
        part_titles = ' · '.join(f'{p["letter"]}: {p["title"]}' for p in ep['parts'])
        lines.append(
            f'| `{ep["code"]}` | **{ep["topic"]}** | {ep["part_count"]} (`A`–`{ep["parts"][-1]["letter"]}`) | {ep["v01_words"]} → **{ep["words"]}** | {part_titles} | [README]({rel_dir}/README.md) · [PARTS]({rel_dir}/PARTS.md) · [AUDIO]({rel_dir}/AUDIO.md) |'
        )

    lines += ['', '---', '', '# Detailed episode-by-episode breakdown & copy-ready scripts', '']
    for ep in s_entries:
        m = ep['meta']
        rel_dir = f'seasons/season-{s:02d}/episodes/episode-{ep["episode"]:02d}'
        lines += [
            f'## {ep["code"]} — {ep["topic"]}: {m["title"]}',
            '',
            f'[Episode package]({rel_dir}/README.md) · [PARTS]({rel_dir}/PARTS.md) · [Full AUDIO]({rel_dir}/AUDIO.md) · [Raw tagged TXT]({rel_dir}/AUDIO_TAGGED.txt) · [Clean TXT]({rel_dir}/AUDIO_CLEAN.md) · [SOURCES]({rel_dir}/SOURCES.md) · [Archived v0.1]({ep["archive_v01"]}/README.md)',
            '',
            f'- **Premise:** {m["premise"]}',
            f'- **Source basis:** {m["source"]}',
            f'- **World & staging:** {m["world"]}',
            f'- **Parts / words:** {ep["part_count"]} parts (`A`–`{ep["parts"][-1]["letter"]}`), **{ep["words"]} words** (v0.1: {ep["v01_words"]}w), provisional speech **{ep["speech_range_seconds"][0]}–{ep["speech_range_seconds"][1]}s** ({ep["speech_range_seconds"][0]/60:.1f}–{ep["speech_range_seconds"][1]/60:.1f} min)',
            f'- **Continuity / research caution:** {m["risk"]}',
            f'- **Cover concept (`{m["label"]}`):** {m["cover"]}',
            '',
            '**Registered cast & states:**',
            '',
        ]
        for slug, state in m['cast_states'].items():
            c = chars[slug]
            lines.append(f'- `{c["id"]}` **{c["ml"]} / {c["name"]}** — {state}')
        if ep['extra_v02_mentions']:
            lines += ['', '**Additional figures foregrounded in v0.3 narration (pending registry review):**', '']
            for item in ep['extra_v02_mentions']:
                lines.append(f'- {item}')
        lines.append('')
        for p in ep['parts']:
            ltr = p['letter']
            lines += [
                f'### {p["id"]} — {p["title"]}',
                '',
                f'*Tone:* `{p["lead_tag"]}` · *Words:* **{p["words"]}** · *Provisional speech:* {p["speech_range_seconds"][0]}–{p["speech_range_seconds"][1]}s · [Standalone sheet]({rel_dir}/parts/part-{ltr.lower()}.md) · [Raw tagged TXT]({rel_dir}/parts/PART_{ltr}_TAGGED.txt)',
                '',
                '```text',
                p['tagged'],
                '```',
                '',
                f'**Clean reading:** {p["clean"]}',
                '',
            ]
        lines += ['---', '']

    lines += [
        f'## Season {s:02d} — character continuity summary',
        '',
        '| ID | Character | Episodes in Season |',
        '| --- | --- | --- |',
    ]
    for k in roster:
        c = chars[k]
        ep_codes = ', '.join(code for code, e_obj in sorted(meta_eps.items()) if k in e_obj['cast'])
        lines.append(f'| {c["id"]} | [{c["ml"]} / {c["name"]}](characters/{k}/DESIGN.md) | {ep_codes} |')
    if extra_roster:
        lines += ['', '### Newly foregrounded v0.3 figures (pending registry review)', '']
        for code, items in extra_roster:
            lines.append(f'- **{code}:** ' + '; '.join(items))
    lines += [
        '',
        '## Production & post-production standard',
        '',
        'Record tagged Malayalam narration in Google AI Studio first (no short-runtime cap). Build and time portrait 9:16 visuals, Malayalam captions, atmospheric effects, cinematic grading, quiet ducked melodic background music (no white-noise ambient beds), and sparse CC0 one-shot SFX strictly around the measured recordings per [planning/POST_PRODUCTION_STANDARD.md](planning/POST_PRODUCTION_STANDARD.md). No media is generated by this document update.',
    ]
    write(ROOT / f'season{s}.md', '\n'.join(lines))


def main():
    stamp = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    base_chars = {c['slug']: c for c in json.loads((ROOT / 'characters/registry.json').read_text(encoding='utf-8'))['characters']}
    exp_chars = {c['slug']: c for c in json.loads((ROOT / 'characters/EXPANSION_REGISTRY.json').read_text(encoding='utf-8'))['characters']}
    chars = {**base_chars, **exp_chars}

    # Load v0.1 baseline for accurate comparison and preservation links
    baseline_list = json.loads((ARCHIVE_V01 / 'baseline.json').read_text(encoding='utf-8'))
    baseline_map = {e['code']: e for e in baseline_list}

    # Build live Season 1 manifest entries from season01.py (v0.2 hooks & cliffhangers)
    old_manifest = json.loads((ARCHIVE_V01 / 'planning/WRITING_MANIFEST.json').read_text(encoding='utf-8'))
    old_s1_map = {x['code']: x for x in old_manifest['episodes'] if x['season'] == 1}
    s1_py = load_season_py(1)
    s1_manifest_entries = []
    s1_total_words = 0
    for n in range(1, 13):
        code = f'S01E{n:02d}'
        ep = s1_py[code]
        old_m = old_s1_map[code]
        beats = [dict(vo=sc.split(' || ')[0].strip(), cast=sc.split(' || ')[2].strip().split(',')) for sc in ep['scenes']]
        counts = [len(b['vo'].split()) for b in beats]
        durations = [max(5, math.ceil(w * 0.5 + 0.7)) for w in counts]
        words = sum(counts)
        total_s = sum(durations)
        s1_total_words += words
        clock = 0
        shots = []
        for i, (b, dur) in enumerate(zip(beats, durations), 1):
            shots.append(dict(id=f'{code}-SH{i:02d}', cast=[chars[x]['id'] for x in b['cast']], start=clock, end=clock + dur))
            clock += dur
        s1_manifest_entries.append({
            **old_m,
            'words': words,
            'board_seconds': total_s,
            'status': 'editorial-draft-v02-hooks',
            'shots': shots,
        })

    new_manifest_eps = list(s1_manifest_entries)
    season_summaries = {}
    dashboard = [
        '# Writing dashboard — eight seasons, 80 episode IDs (hooks & cliffhangers edition)',
        '',
        f'Updated at {stamp}. **Season 1 (v0.2 hooks & cliffhangers: 12 episodes, {s1_total_words} words; prior recorded v0.1 audio scripts preserved as `AUDIO_TAGGED_RECORDED_V01.txt`).** '
        '**Seasons 2–8 are upgraded to v0.3 deep storytelling multipart + hooks & cliffhangers (68 episodes, {TOTAL_PARTS} named parts, {TOTAL_NEW_WORDS} Malayalam words, no short-runtime cap).** '
        'Previous drafts remain preserved in [archive/pre-detail-rewrite](../archive/pre-detail-rewrite/), [archive/pre-v03-deep-rewrite](../archive/pre-v03-deep-rewrite/), [archive/pre-continuation-detail](../archive/pre-continuation-detail/), and [archive/pre-hook-cliffhanger](../archive/pre-hook-cliffhanger/).',
        '',
        '[Series bible](SERIES_BIBLE.md) · [All-episode audio index](AUDIO_INDEX.md) · [Source queue](WRITING_RESEARCH.md) · [Character appearances](../characters/EPISODE_APPEARANCES.md) · [Writing validation](WRITING_VALIDATION.md)',
        '',
        '| Season | Episode | Version / parts | Words (v0.1 → latest) | Parts / Script | AI Studio audio | Cast | Sources |',
        '| --- | --- | --- | --- | --- | --- | --- | --- |',
    ]
    audios = [
        '# AI Studio copy index — all 8 seasons (hooks & cliffhangers edition)',
        '',
        'Season 1 includes upgraded v0.2 hook/cliffhanger scripts (recorded v0.1 scripts preserved beside each WAV as `AUDIO_TAGGED_RECORDED_V01.txt`). '
        'Seasons 2–8 provide **full episode tagged/clean scripts plus standalone per-part copy sheets** (`Part A`–`Part L`), each opening with a starting catch and ending on a cliffhanger. '
        'No short-runtime cap applies from Season 2 onward. Audio-first order applies to all new recordings.',
        '',
        '| Episode | Malayalam topic | Version | Parts | Expressive audio sheet | Raw tagged / Clean |',
        '| --- | --- | --- | --- | --- | --- |',
    ]

    # Season 1 rows (v0.2 hooks & cliffhangers; v0.1 recorded preserved separately)
    for n in range(1, 13):
        code = f'S01E{n:02d}'
        e = s1_py[code]
        m = next(x for x in s1_manifest_entries if x['code'] == code)
        rel = f'../seasons/season-01/episodes/episode-{n:02d}'
        dashboard.append(
            f'| 01 | [{code}: {e["topic"]}]({rel}/README.md) | v0.2 (6 beats) | {m["words"]} | [Script]({rel}/SCRIPT.md) | [AUDIO]({rel}/AUDIO.md) | [Mapped]({rel}/CAST.md) | [Open review]({rel}/SOURCES.md) |'
        )
        audios.append(
            f'| {code} | {e["topic"]} | v0.2 | 1 (6 beats) | [AUDIO]({rel}/AUDIO.md) | [TAGGED]({rel}/AUDIO_TAGGED.txt) · [CLEAN]({rel}/AUDIO_CLEAN.md) |'
        )

    grand_old = 0
    grand_new = 0
    grand_parts = 0

    for s in range(2, 9):
        sf = ROOT / f'seasons/season-{s:02d}'
        meta_eps = load_season_py(s)
        exp_eps = parse_expanded_season(s)
        assert sorted(meta_eps.keys()) == sorted(exp_eps.keys()), (s, set(meta_eps) ^ set(exp_eps))
        s_entries = []
        s_old_words = 0
        s_new_words = 0
        s_parts = 0

        season_page = [
            f'# Season {s:02d} — {NAMES[s]} (v0.3 Deep Storytelling Multipart)',
            '',
            f'**{len(meta_eps)} episode IDs expanded into {{PARTS}} named sub-episode parts ({{NEWW}} Malayalam words, up from {{OLDW}} in v0.1).** '
            'No 1-minute or 2-minute ceiling applies. Earlier short drafts are preserved in '
            f'[archive/pre-detail-rewrite/seasons/season-{s:02d}](../../archive/pre-detail-rewrite/seasons/season-{s:02d}/README.md).',
            '',
            '[Series bible](../../planning/SERIES_BIBLE.md) · [Backlog](BACKLOG.md) · [Story bible](STORY_BIBLE.md) · [Season cast](CAST.md) · [Audio index](AUDIO_INDEX.md)',
            '',
            '## Narrative flow',
            '',
            ARCS_V02[s],
            '',
            '## Expanded episodes and parts',
            '',
            '| Episode | Topic | Parts | Words (v0.1 → v0.3) | Parts index | Script | Audio |',
            '| --- | --- | --- | --- | --- | --- | --- |',
        ]
        season_audio = [
            f'# Season {s:02d} — Malayalam audio copy index (v0.3 deep storytelling multipart)',
            '',
            'Record per part (recommended) or full episode using inline `<expression>` tags in Google AI Studio before generating visuals/video. **No short-runtime cap applies.**',
            '',
            '| Episode | Topic | Full episode | Individual parts (tagged copy sheets) |',
            '| --- | --- | --- | --- |',
        ]
        bible = [
            f'# Season {s:02d} — narrative and production bible (v0.3 deep storytelling)',
            '',
            ARCS_V02[s],
            '',
            '## Episode-by-episode expanded structure',
            '',
        ]

        roster = sorted({k for e in meta_eps.values() for k in e['cast']})
        extra_roster = []

        for code in sorted(meta_eps.keys()):
            e = meta_eps[code]
            ep_m = render_episode(e, exp_eps[code], chars, baseline_map, stamp)
            s_entries.append(ep_m)
            new_manifest_eps.append(ep_m)
            s_old_words += ep_m['v01_words']
            s_new_words += ep_m['words']
            s_parts += ep_m['part_count']
            if ep_m['extra_v02_mentions']:
                extra_roster.append((code, ep_m['extra_v02_mentions']))

            rel = f'episodes/episode-{e["n"]:02d}'
            full = f'../seasons/season-{s:02d}/episodes/episode-{e["n"]:02d}'
            part_range = f'{ep_m["part_count"]} (`A`–`{ep_m["parts"][-1]["letter"]}`)'
            word_cmp = f'{ep_m["v01_words"]} → **{ep_m["words"]}**'
            season_page.append(
                f'| {code} | [{e["topic"]}]({rel}/README.md) | {part_range} | {word_cmp} | [PARTS]({rel}/PARTS.md) | [Script]({rel}/SCRIPT.md) | [Audio]({rel}/AUDIO.md) |'
            )
            part_links = ' · '.join(
                f'[{p["letter"]}]({rel}/parts/part-{p["letter"].lower()}.md)'
                for p in ep_m['parts']
            )
            season_audio.append(
                f'| {code} | {e["topic"]} | [AUDIO]({rel}/AUDIO.md) · [TAGGED]({rel}/AUDIO_TAGGED.txt) · [CLEAN]({rel}/AUDIO_CLEAN.md) | {part_links} |'
            )
            dashboard.append(
                f'| {s:02d} | [{code}: {e["topic"]}]({full}/README.md) | v0.3 · {part_range} | {word_cmp} | [PARTS]({full}/PARTS.md) · [Script]({full}/SCRIPT.md) | [AUDIO]({full}/AUDIO.md) | [Mapped]({full}/CAST.md) | [Open review]({full}/SOURCES.md) |'
            )
            audios.append(
                f'| {code} | {e["topic"]} | v0.3 | {part_range} | [AUDIO]({full}/AUDIO.md) · [PARTS]({full}/PARTS.md) | [TAGGED]({full}/AUDIO_TAGGED.txt) · [CLEAN]({full}/AUDIO_CLEAN.md) |'
            )
            bible += [
                f'### [{code} — {e["topic"]}]({rel}/STORY.md) ({ep_m["part_count"]} parts, {ep_m["words"]}w)',
                '',
                e['premise'],
                '',
                *[f'- **{p["id"]}**: {p["title"]} ({p["words"]}w, ~{p["speech_range_seconds"][0]}–{p["speech_range_seconds"][1]}s)' for p in ep_m['parts']],
                '',
                f'Research/continuity issue: {e["risk"]}',
                '',
            ]

        grand_old += s_old_words
        grand_new += s_new_words
        grand_parts += s_parts
        season_summaries[s] = {'episodes': len(s_entries), 'parts': s_parts, 'v01_words': s_old_words, 'v02_words': s_new_words}

        season_page_text = '\n'.join(season_page).replace('{PARTS}', str(s_parts)).replace('{NEWW}', str(s_new_words)).replace('{OLDW}', str(s_old_words))
        season_page_text += (
            f'\n\n## Character scope\n\n{len(roster)} registered CH/EXP cast records (plus additional newly foregrounded v0.3 figures listed in [CAST.md](CAST.md) pending registry review).\n\n'
            f'## Release planning\n\nAt 3 part-releases/week, these **{s_parts} parts** span roughly **{math.ceil(s_parts / 3)} weeks** (provisional proposal only; no dates booked). Previous v0.1 packages remain preserved under `archive/pre-detail-rewrite/`.'
        )
        write(sf / 'README.md', season_page_text)
        write(sf / 'AUDIO_INDEX.md', '\n'.join(season_audio))

        season_cast = [
            f'# Season {s:02d} — full cast and v0.3 deep storytelling mentions',
            '',
            '| ID | Character | Episodes and states (base CH/EXP registry) |',
            '| --- | --- | --- |',
        ]
        for k in roster:
            c = chars[k]
            uses = ' · '.join(f'[{code}](episodes/episode-{e["n"]:02d}/CAST.md): {e["cast"][k]}' for code, e in sorted(meta_eps.items()) if k in e['cast'])
            season_cast.append(f'| {c["id"]} | [{c["ml"]} / {c["name"]}](../../characters/{k}/DESIGN.md) | {uses} |')
        if extra_roster:
            season_cast += ['', '## Additional characters/figures foregrounded in v0.3 narration (pending registry review)', '']
            for code, items in extra_roster:
                ep_n = int(code[-2:])
                season_cast.append(f'- [{code}](episodes/episode-{ep_n:02d}/CAST.md): ' + '; '.join(items))
        write(sf / 'CAST.md', '\n'.join(season_cast))

        bible += [
            '## Production & post-production standard',
            '',
            'Audio-first workflow (`<expression>`-tagged Malayalam script → AI Studio recording → measured picture/caption timing). Apply scene-appropriate animation, cinematic grading, atmospheric effects, quiet ducked melodic background music (no white-noise ambient beds), and sparse CC0 one-shot SFX per [POST_PRODUCTION_STANDARD.md](../../planning/POST_PRODUCTION_STANDARD.md). No short-runtime ceiling applies from Season 2 onward.',
        ]
        write(sf / 'STORY_BIBLE.md', '\n'.join(bible))

        write(sf / 'BACKLOG.md', f'''# Season {s:02d} — work log and backlog (v0.3 deep storytelling multipart)

Updated at {stamp}.

## Version history

| Version | Episodes | Parts | Spoken words | Status | Archive |
| --- | --- | --- | --- | --- | --- |
| v0.1 | {len(s_entries)} | {len(s_entries)} (6-beat shorts) | {s_old_words} | Superseded, preserved | [archive/pre-detail-rewrite](../../archive/pre-detail-rewrite/seasons/season-{s:02d}/README.md) |
| **v0.3** | **{len(s_entries)}** | **{s_parts} named parts** | **{s_new_words}** ({s_new_words / s_old_words:.2f}× vs v0.1) | **Active draft** | Current folder ([v0.2 backup](../../archive/pre-v03-deep-rewrite/season{s:02d}.txt)) |

## Open gates

- Exact source passage audit for every newly added subplot (`SOURCES.md`).
- Native Malayalam read-aloud and pronunciation audition (`AUDIO_INDEX.md`).
- Registry review for newly foregrounded v0.3 characters (`CAST.md`).
- AI Studio recordings (audio-first) per part, then measured timed visuals, effects, CC0 SFX and captions.
- Final review and release scheduling (no dates booked).''')

    dashboard_text = '\n'.join(dashboard).replace('{TOTAL_PARTS}', str(grand_parts)).replace('{TOTAL_NEW_WORDS}', f'{grand_new:,}')
    write(ROOT / 'planning/WRITING_DASHBOARD.md', dashboard_text)
    write(ROOT / 'planning/AUDIO_INDEX.md', '\n'.join(audios))
    # Keep WRITING_MANIFEST.json lean (do not duplicate full narration strings inside manifest)
    slim_manifest_eps = []
    for ep in new_manifest_eps:
        if ep.get('season', 1) == 1:
            slim_manifest_eps.append(ep)
        else:
            slim = {k: v for k, v in ep.items() if k != 'meta'}
            slim['parts'] = [{k: v for k, v in p.items() if k not in ('tagged', 'clean', 'cue_ml')} for p in ep['parts']]
            slim_manifest_eps.append(slim)
    write(ROOT / 'planning/WRITING_MANIFEST.json', json.dumps({
        'generated_at': stamp,
        'version': '0.3-deep-storytelling',
        'hooks_and_cliffhangers': True,
        'scope': f'eight seasons, 80 episode IDs: S01 v0.2 hooks (12 episodes, {s1_total_words} words; v0.1 recorded preserved) + S02–S08 v0.3 deep storytelling with hooks & cliffhangers (68 episodes, {grand_parts} named parts, {grand_new} words, no short-runtime cap)',
        'media_generated': False,
        'season1_untouched': False,
        'archive_v01': 'archive/pre-detail-rewrite/',
        'archive_pre_hooks': 'archive/pre-hook-cliffhanger/',
        'totals': {
            'seasons': 8,
            'episode_ids': 80,
            's01_episodes': 12,
            's01_words': s1_total_words,
            's02_s08_episodes': 68,
            's02_s08_parts': grand_parts,
            'deliverable_units': 12 + grand_parts,
            's02_s08_v01_words': grand_old,
            's02_s08_v03_words': grand_new,
            'total_series_words': s1_total_words + grand_new,
        },
        'season_summaries': {f'S{k:02d}': v for k, v in season_summaries.items()},
        'episodes': slim_manifest_eps,
    }, ensure_ascii=False, indent=2))

    print(json.dumps({
        'timestamp': stamp,
        's02_s08_episodes': 68,
        's02_s08_parts': grand_parts,
        'v01_words': grand_old,
        'v02_words': grand_new,
        'ratio': round(grand_new / grand_old, 2),
        'seasons': season_summaries,
    }, indent=2))


if __name__ == '__main__':
    main()

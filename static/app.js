/* DealFlow Frontend SPA — Purple-Black Floating UI + Timeframe Records + Profit/Downflow + Pop Sound + 7 Languages + 1-Click Merge */

const state = {
  bootstrap: null,
  currentView: "overview",
  activeMode: "all", // all | buyer | seller | collaborator
  timeframe: "month", // week | month | year
  lang: "en",
  soundEnabled: true,
  currentMatches: null,
  mergedData: null,
  showOverviewMerged: false,
  showDirMerged: false,
  parsedDraft: null,
  activeDemoStep: 1,
  selectedMatchForModal: null,
  benchmarks: null,
  chatHistory: [],
  modeSuggestions: null,
};

/* ---------------- Web Audio UI Pop Sound Synthesizer ---------------- */
let _audioCtx = null;
function playPopSound(kind = "pop") {
  if (!state.soundEnabled) return;
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    if (!_audioCtx) _audioCtx = new AudioCtx();
    if (_audioCtx.state === "suspended") _audioCtx.resume();

    const now = _audioCtx.currentTime;
    const osc = _audioCtx.createOscillator();
    const gain = _audioCtx.createGain();

    if (kind === "success") {
      osc.type = "sine";
      osc.frequency.setValueAtTime(520, now);
      osc.frequency.exponentialRampToValueAtTime(780, now + 0.09);
      gain.gain.setValueAtTime(0.08, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
      osc.connect(gain);
      gain.connect(_audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.15);
    } else if (kind === "merge") {
      osc.type = "triangle";
      osc.frequency.setValueAtTime(400, now);
      osc.frequency.exponentialRampToValueAtTime(660, now + 0.08);
      gain.gain.setValueAtTime(0.075, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
      osc.connect(gain);
      gain.connect(_audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.13);
    } else {
      osc.type = "sine";
      osc.frequency.setValueAtTime(580, now);
      osc.frequency.exponentialRampToValueAtTime(310, now + 0.055);
      gain.gain.setValueAtTime(0.065, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.065);
      osc.connect(gain);
      gain.connect(_audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.07);
    }
  } catch {
    // Ignore audio errors on restricted browsers
  }
}

/* ---------------- Multi-Language Dictionary ---------------- */
const I18N = {
  en: {
    active_business: "Active Business",
    nav_overview: "Overview",
    nav_matches: "Find Matches",
    nav_deals: "Deals",
    nav_workspace: "WORKSPACE & INBOX",
    nav_company: "My Company",
    nav_requests: "Connection Requests",
    nav_settings: "Settings",
    ai_chatbot: "AI Match Chatbot",
    ai_advisor: "AI Advisor",
    reset_demo: "Reset Demo Data",
    block_controls_title: "Workspace Modes, Timeframe & Data Controls",
    block_controls_sub: "Switch buying/selling modes, inspect past week/month/year records, or merge similar data in one click.",
    merge_similar_btn: "Merge Similar Data (1-Click)",
    mode_label: "Operating Mode",
    mode_all: "Balanced",
    mode_buyer: "Buyer",
    mode_seller: "Seller",
    mode_collab: "Collaborator",
    timeframe_label: "Record Period",
    tf_week: "Past Week",
    tf_month: "Past Month",
    tf_year: "Past Year",
    ask_advisor: "Ask AI Advisor",
    block_snapshot_title: "Business Profile & Live Match Snapshot",
    block_snapshot_sub: "Your verified business card, match fit vs trust score comparison, and strict hard-rule compliance.",
    chart_match_score: "Match Score Report",
    chart_compliance: "Compliance & Trust",
    block_profit_title: "Added Profit, Downflow & Past Period Records",
    block_profit_sub: "Track revenue & procurement savings added (green) vs freight/idle capacity downflow (rose) over Past Week, Month, or Year.",
    chart_profit_downflow: "Added Profit vs Downflow Graph",
    chart_net_trend: "Net Profit Curve & Network Capability Mix",
    table_period_records: "Past Period Performance Record",
    block_intake_title: "Plain-Language Need & Capacity Intake",
    block_intake_sub: "Describe what you need in everyday words — review and edit extracted requirements before searching.",
    btn_extract: "Extract Details & Review",
    btn_parse_search: "Parse & Find Matches Now →",
    block_matches_title: "Recommended Matches for",
  },
  hi: {
    active_business: "सक्रिय व्यवसाय",
    nav_overview: "ओवरव्यू",
    nav_matches: "मैच खोजें",
    nav_deals: "डील्स",
    nav_workspace: "कार्यक्षेत्र और इनबॉक्स",
    nav_company: "मेरी कंपनी",
    nav_requests: "कनेक्शन अनुरोध",
    nav_settings: "सेटिंग्स",
    ai_chatbot: "AI मैच चैटबॉट",
    ai_advisor: "AI सलाहकार",
    reset_demo: "डेमो रीसेट करें",
    block_controls_title: "मोड, समय सीमा और डेटा नियंत्रण",
    block_controls_sub: "खरीद/बिक्री मोड बदलें, पिछले सप्ताह/माह/वर्ष का रिकॉर्ड देखें, या एक क्लिक में समान डेटा मर्ज करें।",
    merge_similar_btn: "समान डेटा मर्ज करें (1-क्लिक)",
    mode_label: "मोड चुनें",
    mode_all: "संतुलित",
    mode_buyer: "खरीदार",
    mode_seller: "विक्रेता",
    mode_collab: "सहयोगी",
    timeframe_label: "रिकॉर्ड अवधि",
    tf_week: "पिछला सप्ताह",
    tf_month: "पिछला माह",
    tf_year: "पिछला वर्ष",
    ask_advisor: "AI सलाहकार से पूछें",
    block_snapshot_title: "व्यापार प्रोफ़ाइल और लाइव मैच स्नैपशॉट",
    block_snapshot_sub: "आपकी सत्यापित कंपनी जानकारी, मैच स्कोर और सख्त नियम जांच।",
    chart_match_score: "मैच स्कोर रिपोर्ट",
    chart_compliance: "अनुपालन और भरोसा",
    block_profit_title: "अतिरिक्त लाभ, डाउनफ्लो और पिछला रिकॉर्ड",
    block_profit_sub: "पिछले सप्ताह, माह या वर्ष में हुए लाभ (हरा) बनाम डाउनफ्लो नुकसान (गुलाबी) की तुलना देखें।",
    chart_profit_downflow: "अतिरिक्त लाभ बनाम डाउनफ्लो ग्राफ",
    chart_net_trend: "शुद्ध लाभ ट्रेंड और क्षमता वितरण",
    table_period_records: "पिछली अवधि का प्रदर्शन रिकॉर्ड",
    block_intake_title: "सरल भाषा में अपनी जरूरत लिखें",
    block_intake_sub: "आम भाषा में लिखें — खोजने से पहले निकाली गई जानकारी की समीक्षा करें।",
    btn_extract: "विवरण निकालें और जांचें",
    btn_parse_search: "विवरण जांचें और मैच खोजें →",
    block_matches_title: "सुझाए गए मैच:",
  },
  mr: {
    active_business: "सक्रिय व्यवसाय",
    nav_overview: "आढावा",
    nav_matches: "जुळण्या शोधा",
    nav_deals: "डील्स",
    nav_workspace: "कार्यक्षेत्र आणि इनबॉक्स",
    nav_company: "माझी कंपनी",
    nav_requests: "संपर्क विनंत्या",
    nav_settings: "सेटिंग्ज",
    ai_chatbot: "AI सल्लागार चॅटबॉट",
    ai_advisor: "AI सल्लागार",
    reset_demo: "डेमो रीसेट करा",
    block_controls_title: "मोड, कालावधी आणि डेटा नियंत्रण",
    block_controls_sub: "खरेदी/विक्री मोड बदला, मागील आठवडा/महिना/वर्ष पहा किंवा एका क्लिकवर समान डेटा एकत्र करा.",
    merge_similar_btn: "समान डेटा एकत्र करा (1-क्लिक)",
    mode_label: "मोड निवडा",
    mode_all: "संतुलित",
    mode_buyer: "खरेदीदार",
    mode_seller: "विक्रेता",
    mode_collab: "सहयोगी",
    timeframe_label: "नोंद कालावधी",
    tf_week: "मागील आठवडा",
    tf_month: "मागील महिना",
    tf_year: "मागील वर्ष",
    ask_advisor: "AI ला विचारा",
    block_snapshot_title: "व्यवसाय प्रोफाइल आणि थेट जुळणी",
    block_snapshot_sub: "तुमचे सत्यापित प्रोफाइल, जुळणी गुण आणि अटींची पूर्तता.",
    chart_match_score: "जुळणी गुण अहवाल",
    chart_compliance: "विश्वास आणि पूर्तता",
    block_profit_title: "वाढीव नफा, डाउनफ्लो आणि मागील नोंदी",
    block_profit_sub: "मागील आठवडा, महिना किंवा वर्षातील नफा (हिरवा) आणि तोटा/डाउनफ्लो (गुलाबी) पहा.",
    chart_profit_downflow: "नफा विरुद्ध डाउनफ्लो आलेख",
    chart_net_trend: "निव्वळ नफा आणि क्षमता वितरण",
    table_period_records: "मागील कालावधीची नोंद",
    block_intake_title: "सोप्या भाषेत तुमची गरज लिहा",
    block_intake_sub: "रोजच्या भाषेत आवश्यकता लिहा आणि तपासल्यानंतर शोध घ्या.",
    btn_extract: "माहिती काढा व तपासा",
    btn_parse_search: "तपासा आणि जुळण्या शोधा →",
    block_matches_title: "शिफारस केलेल्या जुळण्या:",
  },
  gu: {
    active_business: "સક્રિય વ્યવસાય",
    nav_overview: "ઝાંખી",
    nav_matches: "મેચ શોધો",
    nav_deals: "ડીલ્સ",
    nav_workspace: "વર્કસ્પેસ અને ઇનબોક્સ",
    nav_company: "મારી કંપની",
    nav_requests: "કનેક્શન વિનંતીઓ",
    nav_settings: "સેટિંગ્સ",
    ai_chatbot: "AI મેચ ચેટબોટ",
    ai_advisor: "AI સલાહકાર",
    reset_demo: "ડેમો રીસેટ કરો",
    block_controls_title: "મોડ, સમયગાળો અને ડેટા નિયંત્રણો",
    block_controls_sub: "ખરીદ/વેચાણ મોડ બદલો, પાછલા અઠવાડિયા/મહિના/વર્ષનો રેકોર્ડ જુઓ અથવા એક ક્લિકમાં સમાન ડેટા મર્જ કરો.",
    merge_similar_btn: "સમાન ડેટા મર્જ કરો (1-ક્લિક)",
    mode_label: "મોડ પસંદ કરો",
    mode_all: "સંતુલિત",
    mode_buyer: "ખરીદનાર",
    mode_seller: "વેચનાર",
    mode_collab: "સહયોગી",
    timeframe_label: "રેકોર્ડ સમયગાળો",
    tf_week: "પાછલું અઠવાડિયું",
    tf_month: "પાછલો મહિનો",
    tf_year: "પાછલું વર્ષ",
    ask_advisor: "AI ને પૂછો",
    block_snapshot_title: "વ્યવસાય પ્રોફાઇલ અને મેચ ઝાંખી",
    block_snapshot_sub: "તમારી ચકાસાયેલ કંપની વિગતો, મેચ સ્કોર અને નિયમ પાલન.",
    chart_match_score: "મેચ સ્કોર રિપોર્ટ",
    chart_compliance: "પાલન અને વિશ્વાસ",
    block_profit_title: "વધારાનો નફો, ડાઉનફ્લો અને પાછલો રેકોર્ડ",
    block_profit_sub: "પાછલા અઠવાડિયા, મહિના કે વર્ષમાં થયેલ નફો (લીલો) અને ડાઉનફ્લો (ગુલાબી) જુઓ.",
    chart_profit_downflow: "નફો વિરુદ્ધ ડાઉનફ્લો ગ્રાફ",
    chart_net_trend: "ચોખ્ખો નફો અને નેટવર્ક ક્ષમતા",
    table_period_records: "પાછલા સમયગાળાનો રેકોર્ડ",
    block_intake_title: "સરળ ભાષામાં જરૂરિયાત લખો",
    block_intake_sub: "રોજિંદા શબ્દોમાં જરૂરિયાત લખો અને શોધતા પહેલા વિગતો તપાસો.",
    btn_extract: "વિગતો કાઢો અને તપાસો",
    btn_parse_search: "તપાસો અને મેચ શોધો →",
    block_matches_title: "ભલામણ કરેલ મેચ:",
  },
  ta: {
    active_business: "செயலில் உள்ள நிறுவனம்",
    nav_overview: "மேலோட்டம்",
    nav_matches: "பொருத்தங்கள்",
    nav_deals: "ஒப்பந்தங்கள்",
    nav_workspace: "பணியிடம் & இன்பாக்ஸ்",
    nav_company: "என் நிறுவனம்",
    nav_requests: "இணைப்பு கோரிக்கைகள்",
    nav_settings: "அமைப்புகள்",
    ai_chatbot: "AI ஆலோசகர்",
    ai_advisor: "AI ஆலோசகர்",
    reset_demo: "டெமோவை மீட்டமை",
    block_controls_title: "முறைகள், கால அளவு & தரவு கட்டுப்பாடுகள்",
    block_controls_sub: "வாங்குபவர்/விற்பனையாளர் முறையை மாற்றவும், வார/மாத/ஆண்டு பதிவுகளை பார்க்கவும்.",
    merge_similar_btn: "ஒத்த தரவை இணைக்கவும் (1-கிளிக்)",
    mode_label: "செயல்பாட்டு முறை",
    mode_all: "சமநிலை",
    mode_buyer: "வாங்குபவர்",
    mode_seller: "விற்பனையாளர்",
    mode_collab: "கூட்டாளர்",
    timeframe_label: "கால அளவு",
    tf_week: "கடந்த வாரம்",
    tf_month: "கடந்த மாதம்",
    tf_year: "கடந்த ஆண்டு",
    ask_advisor: "AI-யிடம் கேளுங்கள்",
    block_snapshot_title: "நிறுவன சுயவிவரம் & பொருத்த சுருக்கம்",
    block_snapshot_sub: "சரிபார்க்கப்பட்ட நிறுவன விவரங்கள் மற்றும் விதி இணக்கம்.",
    chart_match_score: "பொருத்த மதிப்பெண்",
    chart_compliance: "நம்பிக்கை & இணக்கம்",
    block_profit_title: "கூடுதல் லாபம், இழப்பு & கடந்த கால பதிவுகள்",
    block_profit_sub: "கடந்த வாரம், மாதம் அல்லது ஆண்டின் லாபம் (பச்சை) vs இழப்பு (சிவப்பு).",
    chart_profit_downflow: "லாபம் vs இழப்பு வரைபடம்",
    chart_net_trend: "நிகர லாபம் & திறன் பகிர்வு",
    table_period_records: "கடந்த கால செயல்பாட்டு பதிவு",
    block_intake_title: "எளிய மொழியில் தேவையை எழுதுங்கள்",
    block_intake_sub: "தேடும் முன் பிரித்தெடுக்கப்பட்ட விவரங்களை சரிபார்க்கவும்.",
    btn_extract: "விவரங்களை பிரித்தெடுக்கவும்",
    btn_parse_search: "சரிபார்த்து பொருத்தங்களை காண்க →",
    block_matches_title: "பரிந்துரைக்கப்பட்ட பொருத்தங்கள்:",
  },
  es: {
    active_business: "Empresa Activa",
    nav_overview: "Resumen",
    nav_matches: "Buscar Socios",
    nav_deals: "Acuerdos",
    nav_workspace: "ESPACIO Y BANDEJA",
    nav_company: "Mi Empresa",
    nav_requests: "Solicitudes",
    nav_settings: "Ajustes",
    ai_chatbot: "Chatbot AI",
    ai_advisor: "Asesor AI",
    reset_demo: "Reiniciar Demo",
    block_controls_title: "Modos, Período y Control de Datos",
    block_controls_sub: "Cambia el modo de negocio, revisa semana/mes/año o fusiona datos similares en un clic.",
    merge_similar_btn: "Fusionar Similares (1-Clic)",
    mode_label: "Modo",
    mode_all: "Equilibrado",
    mode_buyer: "Comprador",
    mode_seller: "Vendedor",
    mode_collab: "Colaborador",
    timeframe_label: "Período",
    tf_week: "Última Semana",
    tf_month: "Último Mes",
    tf_year: "Último Año",
    ask_advisor: "Preguntar al Asesor AI",
    block_snapshot_title: "Perfil y Resumen de Coincidencias",
    block_snapshot_sub: "Perfil verificado, puntuación de ajuste y cumplimiento estricto.",
    chart_match_score: "Reporte de Coincidencia",
    chart_compliance: "Cumplimiento y Confianza",
    block_profit_title: "Ganancia Agregada, Pérdidas y Registros",
    block_profit_sub: "Compara ganancia agregada (verde) vs pérdidas/fugas (rosa) por semana, mes o año.",
    chart_profit_downflow: "Gráfico Ganancia vs Pérdidas",
    chart_net_trend: "Tendencia Neta y Capacidades",
    table_period_records: "Registro Histórico del Período",
    block_intake_title: "Solicitud en Lenguaje Sencillo",
    block_intake_sub: "Describe lo que necesitas en palabras simples y revisa antes de buscar.",
    btn_extract: "Extraer y Revisar",
    btn_parse_search: "Revisar y Buscar Socios →",
    block_matches_title: "Coincidencias Recomendadas para",
  },
  fr: {
    active_business: "Entreprise Active",
    nav_overview: "Aperçu",
    nav_matches: "Trouver Partenaires",
    nav_deals: "Contrats",
    nav_workspace: "ESPACE & RÉCEPTION",
    nav_company: "Mon Entreprise",
    nav_requests: "Demandes",
    nav_settings: "Paramètres",
    ai_chatbot: "Chatbot IA",
    ai_advisor: "Conseiller IA",
    reset_demo: "Réinitialiser Démo",
    block_controls_title: "Modes, Période et Contrôle des Données",
    block_controls_sub: "Changez de mode, consultez semaine/mois/année ou fusionnez les données similaires en 1 clic.",
    merge_similar_btn: "Fusionner Similaires (1-Clic)",
    mode_label: "Mode",
    mode_all: "Équilibré",
    mode_buyer: "Acheteur",
    mode_seller: "Vendeur",
    mode_collab: "Collaborateur",
    timeframe_label: "Période",
    tf_week: "Semaine Passée",
    tf_month: "Mois Passé",
    tf_year: "Année Passée",
    ask_advisor: "Demander à l'IA",
    block_snapshot_title: "Profil et Aperçu des Correspondances",
    block_snapshot_sub: "Profil vérifié, score de compatibilité et conformité stricte.",
    chart_match_score: "Score de Compatibilité",
    chart_compliance: "Conformité et Confiance",
    block_profit_title: "Profit Ajouté, Pertes et Historique",
    block_profit_sub: "Suivez le profit ajouté (vert) vs les pertes/fuites (rose) sur la semaine, le mois ou l'année.",
    chart_profit_downflow: "Graphique Profit vs Pertes",
    chart_net_trend: "Tendance Nette et Capacités",
    table_period_records: "Historique de la Période",
    block_intake_title: "Demande en Langage Simple",
    block_intake_sub: "Décrivez votre besoin simplement et vérifiez avant de rechercher.",
    btn_extract: "Extraire et Vérifier",
    btn_parse_search: "Vérifier et Rechercher →",
    block_matches_title: "Correspondances Recommandées pour",
  },
};

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
}

function applyLanguage() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const k = el.getAttribute("data-i18n");
    if (k) el.textContent = t(k);
  });
}

const MODE_META = {
  all: { label: "Balanced Mode", direction: "all", desc: "Showing suppliers for your needs, buyers for your spare capacity, and two-way fits." },
  buyer: { label: "Buyer Mode", direction: "suppliers", desc: "Sourcing qualified suppliers that pass 100% of delivery, certification, and MOQ rules." },
  seller: { label: "Seller Mode", direction: "buyers", desc: "Monetizing your products & spare line capacity by matching verified buyers." },
  collaborator: { label: "Collaborator Mode", direction: "two_way", desc: "Highlighting mutual two-way partnerships, co-packing allies, and distribution synergies." },
};

const PRESETS = {
  sharma:
    "We need 20,000 food-safe printed pouches every month, delivered in Madhya Pradesh. Budget ₹2.5 to ₹4 per pouch. We also have 8 tonnes per month spare capacity for contract manufacturing of namkeen and snacks.",
  fleet:
    "Looking for GPS fleet tracking software for 80 vehicles in Madhya Pradesh, budget ₹40,000 to ₹90,000 per month.",
  solar:
    "We need a 500 kW industrial rooftop solar installation in Vadodara, Gujarat. Budget ₹2 to 2.6 crore. Must have ISO 9001.",
};

const DEMO_STEPS = [
  {
    num: 1,
    title: "1. Enter plain-language need",
    run: () => {
      switchView("overview");
      const input = document.getElementById("overviewPlainInput");
      input.value = PRESETS.sharma;
      toast("Loaded Sharma Foods plain-language request & spare capacity.");
    },
  },
  {
    num: 2,
    title: "2. Review structured profile",
    run: async () => {
      switchView("overview");
      const input = document.getElementById("overviewPlainInput");
      if (!input.value.trim()) input.value = PRESETS.sharma;
      await parseOverviewPlainText(false);
    },
  },
  {
    num: 3,
    title: "3. Top pouch suppliers",
    run: async () => {
      await ensureSharmaActive();
      await setMode("buyer", false);
      await runSearchWithPreset("suppliers", "printed_food_pouches");
      document.getElementById("tabQualifiedBtn").click();
      toast("Showing qualified MP + FSSAI pouch suppliers (Narmada Flexipack #1).");
    },
  },
  {
    num: 4,
    title: "4. Excluded hard-rule fails",
    run: async () => {
      await ensureSharmaActive();
      await runSearchWithPreset("suppliers", "printed_food_pouches");
      document.getElementById("tabExcludedBtn").click();
      toast("Coastal Pack Solutions & others excluded for failing hard requirements.");
    },
  },
  {
    num: 5,
    title: "5. Contract mfg buyers",
    run: async () => {
      await ensureSharmaActive();
      await setMode("seller", false);
      await runSearchWithPreset("buyers", "");
      document.getElementById("tabQualifiedBtn").click();
      toast("Found Malwa Crunch, Betwa Bites D2C & others needing snack contract manufacturing.");
    },
  },
  {
    num: 6,
    title: "6. Send editable request",
    run: async () => {
      await ensureSharmaActive();
      await runSearchWithPreset("all", "");
      const matches = state.currentMatches?.qualified_matches || [];
      const target = matches.find((m) => m.company_id === "c002") || matches[0];
      if (target) openConnectModal(target);
    },
  },
  {
    num: 7,
    title: "7. Recipient sees match & accepts",
    run: async () => {
      const allReqs = state.bootstrap?.requests?.all || [];
      const fromSharma = allReqs.find((r) => r.from_company_id === "c001");
      const targetCompanyId = fromSharma ? fromSharma.to_company_id : "c001";
      await switchActiveCompany(targetCompanyId);
      switchView("requests");
      document.getElementById("tabRecvReqBtn").click();
      toast(`Viewing recipient inbox for ${state.bootstrap.active_company.name}.`);
    },
  },
];

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

function esc(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function formatBoldMarkdown(text) {
  return esc(text)
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*(.+?)\*/g, "<em>$1</em>")
    .replace(/\n/g, "<br/>");
}

function initials(name) {
  return (name || "DF")
    .split(/\s+/)
    .slice(0, 2)
    .map((w) => w[0]?.toUpperCase() || "")
    .join("");
}

function toast(msg) {
  const wrap = document.getElementById("toastContainer");
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = msg;
  wrap.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

async function init() {
  const data = await api("/api/bootstrap");
  applyBootstrap(data);
  renderDemoStepsBar();
  bindEvents();
  initChatbotFromBootstrap();
  applyLanguage();
  api("/api/benchmarks").then((b) => {
    state.benchmarks = b;
    renderBenchmarks();
  });
}

function applyBootstrap(data) {
  state.bootstrap = data;
  state.currentMatches = data.initial_matches;
  state.modeSuggestions = data.mode_suggestions;
  populateCompanySwitcher();
  populateFilterDropdowns();
  renderAllViews();
  renderChatbotSuggestions();
}

function populateCompanySwitcher() {
  const sel = document.getElementById("activeCompanySelect");
  const active = state.bootstrap.active_company;
  const companies = state.bootstrap.companies;
  const priorityIds = ["c001", "c002", "c004", "c005", "c006", "c007", "c008", "c015"];
  const sorted = [
    ...priorityIds.map((id) => companies.find((c) => c.id === id)).filter(Boolean),
    ...companies.filter((c) => !priorityIds.includes(c.id)),
  ];
  sel.innerHTML = sorted
    .map((c) => `<option value="${esc(c.id)}" ${c.id === active.id ? "selected" : ""}>${esc(c.name)} (${esc(c.city)})</option>`)
    .join("");

  document.getElementById("activeCompanyMeta").innerHTML = `
    <div>${esc(active.industry)} · ${esc(active.city)}, ${esc(active.state)}</div>
    <div style="margin-top:3px; color:#22D38A;">Trust ${active.trust.score}/100 · ${(active.roles || []).join(", ")}</div>
  `;
  document.getElementById("topbarAvatar").textContent = initials(active.name);
  document.getElementById("recCompanyName").textContent = active.name;

  const qualCount = (state.currentMatches?.qualified_matches || []).length;
  const pendingIn = state.bootstrap.requests.received.filter((r) => r.status === "pending").length;
  document.getElementById("navMatchBadge").textContent = qualCount;
  document.getElementById("navReqBadge").textContent =
    state.bootstrap.requests.sent.length + state.bootstrap.requests.received.length;
  document.getElementById("navDealBadge").textContent = state.bootstrap.deals.length;
  document.getElementById("bellDot").classList.toggle("hidden", pendingIn === 0);
}

function populateFilterDropdowns() {
  const opts = state.bootstrap.filter_options;
  const fillSelect = (id, items, defaultLabel) => {
    const el = document.getElementById(id);
    if (!el) return;
    const prev = el.value;
    el.innerHTML =
      `<option value="${id === "searchDeliveryRegion" ? "" : "all"}">${defaultLabel}</option>` +
      (id === "searchDeliveryRegion" ? `<option value="Pan India">Pan India</option>` : "") +
      items.map((x) => `<option value="${esc(x)}">${esc(x)}</option>`).join("");
    if (prev) el.value = prev;
  };
  fillSelect("searchDeliveryRegion", opts.states, "Any delivery region");
  fillSelect("filterLocation", opts.states, "All States");
  fillSelect("filterIndustry", opts.industries, "All Industries");
  fillSelect("filterSize", opts.sizes, "All Sizes");
  fillSelect("filterCert", opts.certifications, "Any Certification");
}

function renderDemoStepsBar() {
  const bar = document.getElementById("demoStepsBar");
  bar.innerHTML = DEMO_STEPS.map(
    (s) => `
      <button class="demo-step-btn pop-btn ${s.num === state.activeDemoStep ? "active" : ""}" data-demo-step="${s.num}">
        <span class="step-num">STEP ${s.num}</span>
        <span>${esc(s.title.replace(/^\d+\.\s*/, ""))}</span>
      </button>
    `
  ).join("");
  bar.querySelectorAll("[data-demo-step]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      playPopSound("pop");
      const stepNum = Number(btn.dataset.demoStep);
      state.activeDemoStep = stepNum;
      renderDemoStepsBar();
      const step = DEMO_STEPS.find((x) => x.num === stepNum);
      if (step) await step.run();
    });
  });
}

async function setMode(mode, refreshMatches = true) {
  state.activeMode = mode in MODE_META ? mode : "all";
  document.querySelectorAll(".mode-pill").forEach((b) => {
    b.classList.toggle("active", b.dataset.mode === state.activeMode);
  });

  const meta = MODE_META[state.activeMode];
  document.getElementById("activeModeBadge").textContent = meta.label;
  document.getElementById("activeModeDesc").textContent = meta.desc;
  document.getElementById("askBotModeLabel").textContent = meta.label.replace(" Mode", "");
  document.getElementById("chatModeBadge").textContent = meta.label.replace(" Mode", "");
  document.getElementById("filterDirection").value = meta.direction;

  if (state.currentView === "overview") {
    document.getElementById("pageSubtitle").textContent = `${meta.label} · ${meta.desc}`;
  }

  if (refreshMatches) {
    const res = await api("/api/chat/suggestions", {
      method: "POST",
      body: JSON.stringify({ mode: state.activeMode }),
    });
    state.modeSuggestions = res.suggestions;
    state.currentMatches = res.matches;
    state.showOverviewMerged = false;
    renderAllViews();
    renderChatbotSuggestions();
  }
}

async function setTimeframe(tf) {
  state.timeframe = tf in { week: 1, month: 1, year: 1 } ? tf : "month";
  document.querySelectorAll(".tf-pill").forEach((b) => {
    b.classList.toggle("active", b.dataset.timeframe === state.timeframe);
  });
  const data = await api(`/api/analytics?timeframe=${state.timeframe}`);
  state.bootstrap.analytics[state.timeframe] = data;
  renderProfitAndDownflow();
}

function switchView(viewName) {
  state.currentView = viewName;
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  const target = document.getElementById(`view-${viewName}`);
  if (target) target.classList.add("active");

  document.querySelectorAll(".nav-item").forEach((n) => {
    n.classList.toggle("active", n.dataset.view === viewName);
  });

  const meta = MODE_META[state.activeMode];
  const titles = {
    overview: [t("nav_overview"), `${meta.label} · ${meta.desc}`],
    matches: [t("nav_matches"), "Edit structured requirements, enforce strict hard gates, and inspect ranked match explanations."],
    company: [t("nav_company"), "Manage your products, spare capacity, procurement needs, and Trust Score."],
    requests: [t("nav_requests"), "Send editable introductions and view the match rationale shown to recipients."],
    deals: [t("nav_deals"), "Track samples, quotes, active contracts, and recurring reorder reminders."],
    settings: [t("nav_settings"), "Live 20×2 accuracy metrics, DealFlow business model, and 113-company directory."],
  };
  const [title, sub] = titles[viewName] || ["DealFlow", ""];
  document.getElementById("pageTitle").textContent = title;
  document.getElementById("pageSubtitle").textContent = sub;
  document.getElementById("sidebar").classList.remove("open");
}

function renderAllViews() {
  renderOverview();
  renderProfitAndDownflow();
  renderFindMatches();
  renderMyCompany();
  renderRequests();
  renderDeals();
  renderBusinessModel();
  renderDirectory();
}

function renderOverview() {
  const b = state.bootstrap;
  const active = b.active_company;
  const m = state.currentMatches || b.initial_matches;
  const qual = m.qualified_matches || [];
  const excl = m.excluded_candidates || [];
  const suppliers = qual.filter((x) => x.match_direction === "fulfills_need" || x.match_direction === "two_way");
  const buyers = qual.filter((x) => x.match_direction === "needs_your_offer" || x.match_direction === "two_way");
  const respPct = Math.round((active.response_rate || 0.9) * 100);

  document.getElementById("navMatchBadge").textContent = qual.length;

  document.getElementById("bentoProfileCard").innerHTML = `
    <div style="display:flex; justify-content:space-between; align-items:center;">
      <strong style="font-size:13px;">Business Profile</strong>
      <button class="dots-btn pop-btn" id="bentoEditProfileBtn" title="Edit My Company">•••</button>
    </div>
    <div class="profile-center">
      <div class="profile-avatar-lg">${esc(initials(active.name))}</div>
      <h3>${esc(active.name)}</h3>
      <div class="profile-role-link">${esc((active.roles || []).join(" · "))}</div>
    </div>
    <div class="profile-meta-list">
      <div class="profile-meta-item"><div class="lbl">INDUSTRY & SIZE</div><div class="val">${esc(active.industry)} (${active.employees} staff)</div></div>
      <div class="profile-meta-item"><div class="lbl">CERTIFICATIONS</div><div class="val">${active.certifications.length ? esc(active.certifications.join(", ")) : "Standard"}</div></div>
      <div class="profile-meta-item"><div class="lbl">LOCATION</div><div class="val">${esc(active.city)}, ${esc(active.state)}</div></div>
      <div class="profile-meta-item">
        <div class="lbl">PARTNER NETWORK</div>
        <div class="contacts-stack">
          <span class="mini-ava" style="background:#7C3AED;">NF</span>
          <span class="mini-ava" style="background:#E879F9;">MC</span>
          <span class="mini-ava" style="background:#38BDF8;">VL</span>
          <span class="mini-ava more">+${b.companies.length - 3}</span>
        </div>
      </div>
      <div class="profile-meta-item">
        <div class="lbl">ACTIVITY & TRUST</div>
        <div><span class="active-pill">ACTIVE</span></div>
        <div style="display:flex; justify-content:space-between; font-size:11px; margin-top:5px;">
          <span class="muted">${respPct}% response rate</span>
          <strong>${active.trust.score}/100%</strong>
        </div>
        <div class="progress-track" style="margin-top:4px;"><div class="progress-fill" style="width:${active.trust.score}%; background:#22D38A;"></div></div>
      </div>
    </div>
    <div class="bento-profile-foot">
      <div><div class="muted" style="font-size:11px;">Qualified Fits</div><div class="stat-num">${qual.length}</div></div>
      <div><div class="muted" style="font-size:11px;">Requests & Deals</div><div class="stat-num">${b.requests.sent.length + b.requests.received.length + b.deals.length}</div></div>
    </div>
  `;
  document.getElementById("bentoEditProfileBtn").addEventListener("click", () => {
    playPopSound("pop");
    switchView("company");
  });

  const top5 = qual.slice(0, 5);
  const chartItems = top5.length
    ? top5.map((x) => ({ label: x.company_name.split(" ")[0].slice(0, 9), v1: x.match_score, v2: x.trust.score }))
    : [{ label: "No match", v1: 0, v2: 0 }];
  document.getElementById("salesChartModeTag").textContent = MODE_META[state.activeMode].label;
  document.getElementById("overviewDualBarChart").innerHTML = `
    <svg viewBox="0 0 420 170" width="100%" height="170" role="img" aria-label="Match fit vs trust score">
      ${[25, 50, 75, 100]
        .map((pct) => {
          const y = 136 - Math.round((pct / 100) * 112);
          return `<line x1="28" y1="${y}" x2="410" y2="${y}" stroke="rgba(167,139,250,0.09)" stroke-dasharray="3 3"/>
                  <text x="2" y="${y + 4}" fill="#736B94" font-size="10">${pct}</text>`;
        })
        .join("")}
      ${chartItems
        .map((it, idx) => {
          const gx = 48 + idx * 72;
          const h1 = Math.max(6, Math.round((it.v1 / 100) * 112));
          const h2 = Math.max(6, Math.round((it.v2 / 100) * 112));
          return `
            <rect x="${gx}" y="${136 - h1}" width="16" height="${h1}" rx="8" fill="#7C3AED"/>
            <rect x="${gx + 20}" y="${136 - h2}" width="16" height="${h2}" rx="8" fill="#E879F9"/>
            <text x="${gx + 18}" y="158" text-anchor="middle" fill="#A59EC2" font-size="10.5">${esc(it.label)}</text>
          `;
        })
        .join("")}
    </svg>
  `;

  const gaugePct = active.trust.score;
  const r = 60;
  const arcLen = Math.PI * r;
  const dashFill = Math.round((gaugePct / 100) * arcLen);
  document.getElementById("overviewGaugeChart").innerHTML = `
    <svg viewBox="0 0 180 110" width="180" height="110" role="img" aria-label="Trust and compliance gauge">
      <path d="M 30 90 A 60 60 0 0 1 150 90" fill="none" stroke="#29204A" stroke-width="14" stroke-linecap="round"/>
      <path d="M 30 90 A 60 60 0 0 1 150 90" fill="none" stroke="#22D38A" stroke-width="14" stroke-linecap="round"
            stroke-dasharray="${dashFill} ${arcLen}"/>
      <text x="90" y="82" text-anchor="middle" fill="#F5F3FF" font-size="24" font-weight="800">${gaugePct}%</text>
    </svg>
    <div class="muted" style="font-size:11.5px; max-width:200px;">
      Trust Score <strong>${gaugePct}%</strong> · <strong style="color:#22D38A;">100%</strong> strict hard-rule pass.
    </div>
  `;

  document.getElementById("overviewMidKpis").innerHTML = `
    <div class="mini-kpi-card floating-card">
      <div class="mini-kpi-icon indigo">⇄</div>
      <div class="mini-kpi-body"><div class="mini-kpi-val">${suppliers.length}</div><div class="mini-kpi-lbl">Qualified Suppliers</div></div>
      <div class="mini-kpi-trend mint">100% fit</div>
    </div>
    <div class="mini-kpi-card floating-card">
      <div class="mini-kpi-icon mint">◈</div>
      <div class="mini-kpi-body"><div class="mini-kpi-val">${buyers.length}</div><div class="mini-kpi-lbl">Capacity Buyers</div></div>
      <div class="mini-kpi-trend mint">+Two-Way</div>
    </div>
    <div class="mini-kpi-card floating-card">
      <div class="mini-kpi-icon magenta">✕</div>
      <div class="mini-kpi-body"><div class="mini-kpi-val">${excl.length}</div><div class="mini-kpi-lbl">Excluded Gate</div></div>
      <div class="mini-kpi-trend red">-${excl.length} fails</div>
    </div>
  `;

  const recList = [];
  if (suppliers[0]) recList.push(suppliers[0]);
  if (buyers[0] && buyers[0].company_id !== suppliers[0]?.company_id) recList.push(buyers[0]);
  for (const item of qual) {
    if (recList.length >= 4) break;
    if (!recList.some((x) => x.company_id === item.company_id)) recList.push(item);
  }
  const grid = document.getElementById("overviewRecommendedGrid");
  grid.innerHTML =
    recList.length > 0
      ? recList.map((mItem) => renderMatchCard(mItem, true)).join("")
      : `<div class="card muted">No matches in this mode. Switch modes or describe what you need above.</div>`;
  bindMatchCardButtons(grid);
}

function renderProfitAndDownflow() {
  const analyticsMap = state.bootstrap?.analytics || {};
  const data = analyticsMap[state.timeframe] || analyticsMap.month;
  if (!data) return;

  const s = data.summary;
  const series = data.series || [];
  document.getElementById("profitPeriodLabel").textContent = data.period_label;
  document.getElementById("activePeriodBadge").textContent = data.period_label;

  document.getElementById("profitKpiGrid").innerHTML = `
    <div class="kpi-card floating-card">
      <div class="kpi-label">Added Profit (${esc(data.period_label)})</div>
      <div class="kpi-value" style="color:#22D38A;">+₹${s.added_profit_inr.toLocaleString("en-IN")}</div>
      <div class="kpi-foot green">${esc(s.profit_growth_pct)} from matched deals & spare capacity</div>
    </div>
    <div class="kpi-card floating-card">
      <div class="kpi-label">Downflow / Leakage (${esc(data.period_label)})</div>
      <div class="kpi-value" style="color:#F43F5E;">-₹${s.downflow_inr.toLocaleString("en-IN")}</div>
      <div class="kpi-foot red">${esc(s.downflow_reduction_pct)} freight & idle-line waste reduced</div>
    </div>
    <div class="kpi-card floating-card">
      <div class="kpi-label">Net Profit Impact</div>
      <div class="kpi-value" style="color:#C4B5FD;">₹${s.net_profit_inr.toLocaleString("en-IN")}</div>
      <div class="kpi-foot purple">${s.margin_efficiency_pct}% positive profit efficiency</div>
    </div>
  `;

  const maxMag = Math.max(1, ...series.map((x) => Math.max(x.added_profit, x.downflow)));
  const zeroY = 104;
  const maxBarH = 78;
  const stepX = Math.floor(450 / Math.max(1, series.length));
  const netPoints = series
    .map((pt, i) => {
      const cx = 48 + i * stepX + 12;
      const ny = zeroY - Math.round((pt.net_profit / maxMag) * maxBarH);
      return `${cx},${ny}`;
    })
    .join(" ");

  document.getElementById("profitDownflowSvg").innerHTML = `
    <svg viewBox="0 0 520 205" width="100%" height="205" role="img" aria-label="Added profit vs downflow chart">
      <line x1="28" y1="${zeroY}" x2="505" y2="${zeroY}" stroke="rgba(167,139,250,0.35)" stroke-width="1.2"/>
      <line x1="28" y1="${zeroY - 40}" x2="505" y2="${zeroY - 40}" stroke="rgba(255,255,255,0.05)" stroke-dasharray="3 3"/>
      <line x1="28" y1="${zeroY + 40}" x2="505" y2="${zeroY + 40}" stroke="rgba(255,255,255,0.05)" stroke-dasharray="3 3"/>
      <text x="4" y="${zeroY - 68}" fill="#22D38A" font-size="9.5">+Profit</text>
      <text x="4" y="${zeroY + 4}" fill="#A59EC2" font-size="9.5">₹0</text>
      <text x="4" y="${zeroY + 68}" fill="#F43F5E" font-size="9.5">-Down</text>
      ${series
        .map((pt, i) => {
          const x = 44 + i * stepX;
          const hp = Math.max(6, Math.round((pt.added_profit / maxMag) * maxBarH));
          const hd = Math.max(6, Math.round((pt.downflow / maxMag) * maxBarH));
          return `
            <rect x="${x}" y="${zeroY - hp}" width="16" height="${hp}" rx="5" fill="#22D38A" fill-opacity="0.9"/>
            <rect x="${x}" y="${zeroY + 2}" width="16" height="${hd}" rx="5" fill="#F43F5E" fill-opacity="0.86"/>
            <text x="${x + 8}" y="196" text-anchor="middle" fill="#A59EC2" font-size="9.5">${esc(pt.label)}</text>
          `;
        })
        .join("")}
      <polyline fill="none" stroke="#C4B5FD" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" points="${netPoints}"/>
      ${series
        .map((pt, i) => {
          const cx = 48 + i * stepX + 12;
          const ny = zeroY - Math.round((pt.net_profit / maxMag) * maxBarH);
          return `<circle cx="${cx}" cy="${ny}" r="3.4" fill="#7C3AED" stroke="#F5F3FF" stroke-width="1.3"/>`;
        })
        .join("")}
    </svg>
  `;

  const maxNet = Math.max(1, ...series.map((x) => x.net_profit));
  const coords = series.map((pt, i) => {
    const x = 30 + Math.round((i / Math.max(1, series.length - 1)) * 450);
    const y = 74 - Math.round((pt.net_profit / maxNet) * 58);
    return { x, y };
  });
  const linePts = coords.map((c) => `${c.x},${c.y}`).join(" ");
  const areaPts = `30,78 ${linePts} ${coords[coords.length - 1]?.x || 480},78`;
  document.getElementById("netTrendSvg").innerHTML = `
    <svg viewBox="0 0 510 88" width="100%" height="88" role="img" aria-label="Net profit area curve">
      <defs>
        <linearGradient id="purpleArea" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#8B5CF6" stop-opacity="0.45"/>
          <stop offset="100%" stop-color="#8B5CF6" stop-opacity="0.02"/>
        </linearGradient>
      </defs>
      <polygon points="${areaPts}" fill="url(#purpleArea)"/>
      <polyline fill="none" stroke="#8B5CF6" stroke-width="2.5" points="${linePts}"/>
      ${coords.map((c) => `<circle cx="${c.x}" cy="${c.y}" r="3.2" fill="#22D38A"/>`).join("")}
    </svg>
  `;

  const cats = [
    { lbl: "Pouches", s: 6, b: 4, e: 4 },
    { lbl: "Co-Pack", s: 4, b: 7, e: 2 },
    { lbl: "Films", s: 5, b: 3, e: 2 },
    { lbl: "Cartons", s: 8, b: 5, e: 1 },
    { lbl: "Freight", s: 7, b: 6, e: 2 },
    { lbl: "SaaS", s: 4, b: 5, e: 1 },
    { lbl: "ColdChn", s: 4, b: 4, e: 2 },
    { lbl: "FMCG", s: 5, b: 6, e: 3 },
    { lbl: "Spices", s: 6, b: 3, e: 1 },
    { lbl: "Solar", s: 4, b: 4, e: 2 },
  ];
  document.getElementById("overviewStackedChart").innerHTML = `
    <svg viewBox="0 0 540 112" width="100%" height="112" role="img" aria-label="Capability mix">
      ${cats
        .map((c, idx) => {
          const x = 24 + idx * 51;
          const h1 = c.s * 5;
          const h2 = c.b * 5;
          const h3 = c.e * 5;
          const y1 = 92 - h1;
          const y2 = y1 - h2 - 2;
          const y3 = y2 - h3 - 2;
          return `
            <rect x="${x}" y="${y1}" width="8" height="${h1}" rx="4" fill="#7C3AED"/>
            <rect x="${x}" y="${y2}" width="8" height="${h2}" rx="4" fill="#38BDF8"/>
            <rect x="${x}" y="${y3}" width="8" height="${h3}" rx="4" fill="#94A3B8"/>
            <text x="${x + 4}" y="106" text-anchor="middle" fill="#A59EC2" font-size="9">${esc(c.lbl)}</text>
          `;
        })
        .join("")}
    </svg>
  `;

  document.getElementById("periodRecordsBody").innerHTML = series
    .map(
      (row) => `
      <tr>
        <td><strong>${esc(row.label)}</strong></td>
        <td style="color:#22D38A; font-weight:700;">+₹${row.added_profit.toLocaleString("en-IN")}</td>
        <td style="color:#F43F5E; font-weight:600;">-₹${row.downflow.toLocaleString("en-IN")}</td>
        <td><strong>₹${row.net_profit.toLocaleString("en-IN")}</strong></td>
        <td>${row.deals_count}</td>
        <td><span class="badge badge-mint">${row.efficiency_pct}%</span></td>
      </tr>
    `
    )
    .join("");
}

/* ---------------- One-Click Merge Similar Data ---------------- */
async function triggerOneClickMerge(target = "overview") {
  playPopSound("merge");
  const matches = (state.currentMatches || state.bootstrap.initial_matches)?.qualified_matches || [];
  const res = await api("/api/merge-similar", {
    method: "POST",
    body: JSON.stringify({ matches }),
  });
  state.mergedData = res;

  if (target === "overview") {
    state.showOverviewMerged = !state.showOverviewMerged;
    const panel = document.getElementById("overviewMergedPanel");
    if (state.showOverviewMerged) {
      panel.classList.remove("hidden");
      panel.innerHTML = renderMergedClustersHtml(res);
      bindMergedButtons(panel);
      toast(`Merged ${res.original_match_count} matches into ${res.merged_cluster_count} capability clusters in 1 click.`);
    } else {
      panel.classList.add("hidden");
    }
  } else if (target === "matches") {
    document.getElementById("mergedCountBadge").textContent = res.merged_cluster_count;
    document.getElementById("findMatchesMergedBox").innerHTML = renderMergedClustersHtml(res);
    bindMergedButtons(document.getElementById("findMatchesMergedBox"));
    document.getElementById("tabMergedClustersBtn").click();
    toast(`Merged ${res.original_match_count} matches into ${res.merged_cluster_count} clean clusters.`);
  } else if (target === "directory") {
    state.showDirMerged = !state.showDirMerged;
    const box = document.getElementById("directoryMergedBox");
    if (state.showDirMerged) {
      box.classList.remove("hidden");
      box.innerHTML = `
        <div class="rationale-preview" style="margin-bottom:10px;">
          <strong>1-Click Directory Consolidation:</strong> Grouped ${res.directory_original_count} companies into ${res.directory_merged_count} (Category × State) clusters.
        </div>
        <div class="merged-grid">
          ${res.directory_clusters
            .slice(0, 8)
            .map(
              (dc) => `
            <div class="merged-cluster-card">
              <div style="display:flex; justify-content:space-between;">
                <strong>${esc(dc.category)}</strong>
                <span class="badge badge-indigo">${dc.count} companies</span>
              </div>
              <div class="muted">${esc(dc.state)} · ${esc(dc.names.slice(0, 4).join(", "))}${dc.names.length > 4 ? "…" : ""}</div>
            </div>`
            )
            .join("")}
        </div>
      `;
      toast(`Merged ${res.directory_original_count} directory rows into ${res.directory_merged_count} clusters.`);
    } else {
      box.classList.add("hidden");
    }
  }
}

function renderMergedClustersHtml(res) {
  return `
    <div class="card floating-card" style="border-color: var(--mint-border);">
      <div class="card-head compact">
        <div>
          <span class="badge badge-mint">1-Click Merged View</span>
          <h3>Consolidated ${res.original_match_count} Matches → ${res.merged_cluster_count} Similar Capability Clusters</h3>
          <p class="muted">Similar suppliers and buyers offering the same capability are combined into single comparison cards.</p>
        </div>
      </div>
      <div class="merged-grid">
        ${res.clusters
          .map(
            (cl) => `
          <div class="merged-cluster-card">
            <div style="display:flex; justify-content:space-between; gap:8px; align-items:center;">
              <strong>${esc(cl.cluster_title)}</strong>
              <span class="badge badge-mint">${cl.merged_count} merged · Top ${cl.top_score}%</span>
            </div>
            <div class="muted">${esc(cl.summary)}</div>
            <div class="checks-row">
              <span class="check-chip">Best Trust: ${cl.best_trust_score}/100</span>
              <span class="check-chip">States: ${esc(cl.states_covered.join(", "))}</span>
              ${cl.certifications.map((c) => `<span class="check-chip">${esc(c)}</span>`).join("")}
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center; margin-top:4px; gap:8px; flex-wrap:wrap;">
              <span class="muted" style="font-size:11px;">Includes: ${esc(cl.member_names.join(", "))}</span>
              <button class="btn btn-indigo btn-sm pop-btn" data-connect-cluster="${esc(cl.top_company_id)}">Connect Top (${esc(cl.top_company_name)})</button>
            </div>
          </div>`
          )
          .join("")}
      </div>
    </div>
  `;
}

function bindMergedButtons(container) {
  container.querySelectorAll("[data-connect-cluster]").forEach((btn) => {
    btn.addEventListener("click", () => {
      playPopSound("pop");
      const m = findMatchInState(btn.dataset.connectCluster);
      if (m) openConnectModal(m);
    });
  });
}

/* ---------------- Standard Renderers ---------------- */
function directionBadge(dir) {
  if (dir === "two_way") return `<span class="badge badge-indigo">Two-Way Mutual Match</span>`;
  if (dir === "needs_your_offer") return `<span class="badge badge-indigo">Needs Your Capacity</span>`;
  return `<span class="badge badge-mint">Supplier Match</span>`;
}

function renderMatchCard(item, compact = false) {
  const isPurple = item.match_direction !== "fulfills_need";
  const topClass = item.rank === 1 ? "rank-1" : "";
  return `
    <article class="match-card floating-card ${topClass}">
      <div class="match-card-top">
        <div>
          <div class="match-title-row">
            <span class="rank-tag ${item.rank === 1 ? "top" : ""}">#${item.rank}</span>
            <h3 class="match-company-name">${esc(item.company_name)}</h3>
            ${directionBadge(item.match_direction)}
          </div>
          <div class="muted" style="margin-top:3px;">${esc(item.city)}, ${esc(item.state)} · ${esc(item.industry)} · ${item.employees} employees</div>
        </div>
        <div class="score-badge ${isPurple ? "purple" : ""}">
          <strong>${item.match_score}%</strong><span>Match</span>
        </div>
      </div>

      <div class="pair-box">
        ${item.matched_pairs
          .map(
            (p) => `<div class="pair-line"><span class="badge badge-neutral" style="margin-right:6px;">${esc(p.direction)}</span><strong>${esc(p.your_side)}</strong> ↔ ${esc(p.their_side)}</div>`
          )
          .join("")}
      </div>

      <div class="checks-row">${item.requirement_checks.map((c) => `<span class="check-chip">✓ ${esc(c.rule)}: ${esc(c.detail)}</span>`).join("")}</div>
      <ul class="reasons-list">${item.fit_reasons.slice(0, compact ? 2 : 4).map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
      <div class="rank-why">${esc(item.rank_explanation)}</div>

      <div class="match-card-foot">
        <div class="muted">
          Trust Score: <strong style="color:#fff;">${item.trust.score}/100</strong> (${esc(item.trust.tier)}) · Certs: ${
    item.certifications.length ? esc(item.certifications.join(", ")) : "Standard"
  }
        </div>
        <div style="display:flex; gap:8px;">
          <button class="btn btn-secondary btn-sm pop-btn" data-view-match="${esc(item.company_id)}">View Match</button>
          <button class="btn btn-mint btn-sm pop-btn" data-connect-match="${esc(item.company_id)}">Connect</button>
        </div>
      </div>
    </article>
  `;
}

function bindMatchCardButtons(container) {
  container.querySelectorAll("[data-view-match]").forEach((btn) => {
    btn.addEventListener("click", () => {
      playPopSound("pop");
      const m = findMatchInState(btn.dataset.viewMatch);
      if (m) openMatchDetailModal(m);
    });
  });
  container.querySelectorAll("[data-connect-match]").forEach((btn) => {
    btn.addEventListener("click", () => {
      playPopSound("pop");
      const m = findMatchInState(btn.dataset.connectMatch);
      if (m) openConnectModal(m);
    });
  });
}

function findMatchInState(companyId) {
  return (
    (state.currentMatches?.qualified_matches || []).find((x) => x.company_id === companyId) ||
    (state.bootstrap?.initial_matches?.qualified_matches || []).find((x) => x.company_id === companyId)
  );
}

function renderFindMatches() {
  const m = state.currentMatches || state.bootstrap.initial_matches;
  const qual = m.qualified_matches || [];
  const excl = m.excluded_candidates || [];

  document.getElementById("qualifiedCountBadge").textContent = qual.length;
  document.getElementById("excludedCountBadge").textContent = excl.length;
  document.getElementById("matchSpeedPill").textContent = `${qual.length} qualified · ${excl.length} excluded · ${m.stats.elapsed_ms} ms`;

  const listEl = document.getElementById("findMatchesList");
  listEl.innerHTML = qual.length
    ? qual.map((item) => renderMatchCard(item, false)).join("")
    : `<div class="card muted">No companies passed all filters and strict hard requirements.</div>`;
  bindMatchCardButtons(listEl);

  document.getElementById("excludedTableBody").innerHTML = excl.length
    ? excl
        .map(
          (e) => `
      <tr>
        <td><strong>${esc(e.company_name)}</strong><div class="muted">${esc(e.industry)}</div></td>
        <td>${esc(e.city)}, ${esc(e.state)}</td>
        <td>${e.certifications.length ? esc(e.certifications.join(", ")) : '<span class="muted">None</span>'}</td>
        <td>${esc(e.attempted_pair)}</td>
        <td><div style="display:flex; flex-direction:column; gap:5px;">
          ${e.failed_checks.map((fc) => `<span class="check-chip fail">✕ ${esc(fc.rule)}: ${esc(fc.detail)}</span>`).join("")}
        </div></td>
      </tr>`
        )
        .join("")
    : `<tr><td colspan="5" class="muted">No candidates failed hard requirements for this search.</td></tr>`;
}

function renderMyCompany() {
  const c = state.bootstrap.active_company;
  document.getElementById("compName").value = c.name || "";
  document.getElementById("compIndustry").value = c.industry || "";
  document.getElementById("compCity").value = c.city || "";
  document.getElementById("compState").value = c.state || "";
  document.getElementById("compEmployees").value = c.employees || 1;
  document.getElementById("compYears").value = c.years_active || 0;
  document.getElementById("compCerts").value = (c.certifications || []).join(", ");
  document.getElementById("compSummary").value = c.summary || "";
  document.querySelectorAll("#compRolesGroup input[type=checkbox]").forEach((cb) => {
    cb.checked = (c.roles || []).includes(cb.value);
  });

  document.getElementById("myCompanyTrustRing").textContent = c.trust.score;
  document.getElementById("myCompanyTrustDesc").textContent = c.trust.summary;
  document.getElementById("myCompanyTrustSignals").innerHTML = c.trust.signals
    .map(
      (s) => `
      <div class="trust-signal-row">
        <div class="trust-signal-top"><span>${esc(s.label)}</span><strong>${s.score}/${s.max}</strong></div>
        <div class="progress-track"><div class="progress-fill" style="width:${Math.round((s.score / s.max) * 100)}%"></div></div>
        <div class="muted" style="font-size:11px;">${esc(s.detail)}</div>
      </div>`
    )
    .join("");

  document.getElementById("myCompanyNeedsList").innerHTML = (c.needs || []).length
    ? c.needs
        .map(
          (n) => `
        <div class="sub-item-card">
          <div style="display:flex; justify-content:space-between;"><strong>${esc(n.title)}</strong><span class="badge badge-mint">Need</span></div>
          <p class="muted" style="margin:5px 0;">${esc(n.description)}</p>
          <div class="checks-row">
            ${n.quantity ? `<span class="check-chip">Qty: ${esc(n.quantity)}</span>` : ""}
            ${n.delivery_region ? `<span class="check-chip">Region: ${esc(n.delivery_region)}</span>` : ""}
            ${(n.required_certifications || []).map((rc) => `<span class="check-chip">Cert: ${esc(rc)}</span>`).join("")}
          </div>
        </div>`
        )
        .join("")
    : `<div class="muted">No active procurement needs listed.</div>`;

  document.getElementById("myCompanyOffersList").innerHTML = (c.offers || []).length
    ? c.offers
        .map(
          (o) => `
        <div class="sub-item-card">
          <div style="display:flex; justify-content:space-between;"><strong>${esc(o.title)}</strong><span class="badge badge-indigo">Offer</span></div>
          <p class="muted" style="margin:5px 0;">${esc(o.description)}</p>
          <div class="checks-row">
            ${o.min_order ? `<span class="check-chip">MOQ: ${esc(o.min_order)}</span>` : ""}
            ${(o.regions_served || []).length ? `<span class="check-chip">Serves: ${esc(o.regions_served.join(", "))}</span>` : ""}
          </div>
        </div>`
        )
        .join("")
    : `<div class="muted">No offers listed yet.</div>`;
}

function renderRequests() {
  const sent = state.bootstrap.requests.sent || [];
  const recv = state.bootstrap.requests.received || [];
  document.getElementById("sentReqCount").textContent = sent.length;
  document.getElementById("recvReqCount").textContent = recv.length;

  const statusBadge = (st) =>
    st === "accepted"
      ? `<span class="badge badge-mint">Accepted → Moved to Deals</span>`
      : st === "declined"
      ? `<span class="badge badge-red">Declined</span>`
      : `<span class="badge badge-indigo">Pending Recipient Review</span>`;

  document.getElementById("sentRequestsPane").innerHTML = sent.length
    ? sent
        .map(
          (r) => `
      <div class="req-card floating-card">
        <div style="display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap;">
          <div><strong>To: ${esc(r.to_company_name)}</strong> <span class="muted">(${esc(r.to_city)})</span><div class="muted">Score: ${r.match_score}% · ${esc(r.matched_summary)}</div></div>
          <div style="display:flex; gap:8px; align-items:center;">
            ${statusBadge(r.status)}
            <button class="btn btn-indigo btn-sm pop-btn" data-preview-recipient="${esc(r.to_company_id)}">Preview Recipient Inbox →</button>
          </div>
        </div>
        <div class="rationale-preview">
          <strong>Why DealFlow Suggested This Match:</strong> ${esc(r.why_matched)}
          <div class="checks-row" style="margin-top:6px;">${(r.passed_requirements || []).map((p) => `<span class="check-chip">✓ ${esc(p)}</span>`).join("")}</div>
        </div>
        <div class="req-message-box">${esc(r.message)}</div>
        ${r.reply_note ? `<div class="muted">Recipient reply: "${esc(r.reply_note)}"</div>` : ""}
      </div>`
        )
        .join("")
    : `<div class="card muted">No sent requests yet. Click "Connect" on any match.</div>`;

  document.getElementById("recvRequestsPane").innerHTML = recv.length
    ? recv
        .map(
          (r) => `
      <div class="req-card floating-card">
        <div style="display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap;">
          <div><strong>From: ${esc(r.from_company_name)}</strong> <span class="muted">(${esc(r.from_city)})</span><div class="muted">Score: ${r.match_score}% · ${esc(r.matched_summary)}</div></div>
          ${statusBadge(r.status)}
        </div>
        <div class="rationale-preview">
          <strong>Why DealFlow Matched Your Companies:</strong> ${esc(r.why_matched)}
          <div class="checks-row" style="margin-top:6px;">${(r.passed_requirements || []).map((p) => `<span class="check-chip">✓ ${esc(p)}</span>`).join("")}</div>
        </div>
        <div class="req-message-box">${esc(r.message)}</div>
        ${
          r.status === "pending"
            ? `<div style="display:flex; gap:8px; flex-wrap:wrap; align-items:center;">
                <input type="text" placeholder="Optional quick reply..." id="replyInput_${esc(r.id)}" style="max-width:340px;" />
                <button class="btn btn-mint btn-sm pop-btn" data-respond-req="${esc(r.id)}" data-action="accept">Accept & Open Deal Room</button>
                <button class="btn btn-danger btn-sm pop-btn" data-respond-req="${esc(r.id)}" data-action="decline">Decline</button>
              </div>`
            : r.reply_note
            ? `<div class="muted">Your reply: "${esc(r.reply_note)}"</div>`
            : ""
        }
      </div>`
        )
        .join("")
    : `<div class="card muted">No incoming requests for ${esc(state.bootstrap.active_company.name)} right now.</div>`;

  document.querySelectorAll("[data-preview-recipient]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      playPopSound("pop");
      await switchActiveCompany(btn.dataset.previewRecipient);
      document.getElementById("tabRecvReqBtn").click();
      toast(`Switched view to ${state.bootstrap.active_company.name}'s incoming inbox.`);
    });
  });

  document.querySelectorAll("[data-respond-req]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const reqId = btn.dataset.respondReq;
      const action = btn.dataset.action;
      playPopSound(action === "accept" ? "success" : "pop");
      const replyInput = document.getElementById(`replyInput_${reqId}`);
      const res = await api(`/api/requests/${reqId}/respond`, {
        method: "POST",
        body: JSON.stringify({ action, reply_note: replyInput ? replyInput.value : "" }),
      });
      applyBootstrap(res.bootstrap);
      toast(action === "accept" ? "Connection accepted! Deal Room created in Deals." : "Request declined.");
      if (action === "accept") switchView("deals");
    });
  });
}

function renderDeals() {
  const deals = state.bootstrap.deals || [];
  const active = state.bootstrap.active_company;
  const totalVal = deals.reduce((s, d) => s + (Number(d.monthly_value_inr) || 0), 0);

  document.getElementById("dealsKpis").innerHTML = `
    <div class="kpi-card floating-card"><div class="kpi-label">Active Deal Rooms</div><div class="kpi-value">${deals.length}</div><div class="kpi-foot green">Ongoing buyer-supplier workflows</div></div>
    <div class="kpi-card floating-card"><div class="kpi-label">Est. Monthly Trade Volume</div><div class="kpi-value">₹${totalVal.toLocaleString("en-IN")}</div><div class="kpi-foot purple">Tracked reorder & capacity pipeline</div></div>
    <div class="kpi-card floating-card"><div class="kpi-label">Retention Automation</div><div class="kpi-value">Monthly</div><div class="kpi-foot">Auto-reminders & post-deal reviews</div></div>
  `;

  const stages = ["Sample & Quote", "Negotiation", "Active Contract", "Completed"];
  document.getElementById("dealsTableBody").innerHTML = deals.length
    ? deals
        .map((d) => {
          const counterparty = d.company_a_id === active.id ? d.company_b_name : d.company_a_name;
          return `
          <tr>
            <td><strong>${esc(counterparty)}</strong></td>
            <td>${esc(d.title)}<div class="muted">${esc(d.category)}</div></td>
            <td><select class="deal-stage-select" data-deal-id="${esc(d.id)}" style="min-width:145px;">
              ${stages.map((st) => `<option value="${st}" ${st === d.stage ? "selected" : ""}>${st}</option>`).join("")}
            </select></td>
            <td>₹${(Number(d.monthly_value_inr) || 0).toLocaleString("en-IN")}/mo</td>
            <td><div>${esc(d.next_milestone)}</div><div class="muted">Cycle: ${esc(d.reorder_cycle || "Monthly")}</div></td>
            <td><button class="btn btn-secondary btn-sm pop-btn" data-deal-review="${esc(d.id)}">Log Reorder Check</button></td>
          </tr>`;
        })
        .join("")
    : `<tr><td colspan="6" class="muted">No active deals yet.</td></tr>`;

  document.querySelectorAll(".deal-stage-select").forEach((sel) => {
    sel.addEventListener("change", async () => {
      playPopSound("pop");
      const res = await api(`/api/deals/${sel.dataset.dealId}/stage`, { method: "POST", body: JSON.stringify({ stage: sel.value }) });
      applyBootstrap(res.bootstrap);
      toast(`Deal stage updated to "${sel.value}".`);
    });
  });

  document.querySelectorAll("[data-deal-review]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      playPopSound("success");
      const res = await api(`/api/deals/${btn.dataset.dealReview}/stage`, {
        method: "POST",
        body: JSON.stringify({ stage: "Active Contract", next_milestone: "Verified delivery logged — Trust Score review submitted" }),
      });
      applyBootstrap(res.bootstrap);
      toast("Reorder & verified review milestone logged.");
    });
  });
}

function renderBenchmarks() {
  const b = state.benchmarks;
  if (!b) return;
  const s = b.summary;
  document.getElementById("benchmarkKpis").innerHTML = `
    <div class="kpi-card floating-card"><div class="kpi-label">Top-5 Match Accuracy</div><div class="kpi-value">${s.top_five_match_accuracy_pct}%</div><div class="kpi-foot green">${esc(s.top_five_hits)} searches accurate</div></div>
    <div class="kpi-card floating-card"><div class="kpi-label">Hard-Requirement Accuracy</div><div class="kpi-value">${s.hard_requirement_accuracy_pct}%</div><div class="kpi-foot green">${esc(s.hard_requirement_hits)} compliant</div></div>
    <div class="kpi-card floating-card"><div class="kpi-label">Time to First Match</div><div class="kpi-value">${s.avg_time_to_first_match_ms} ms</div><div class="kpi-foot purple">${s.dataset_size} company profiles</div></div>
    <div class="kpi-card floating-card"><div class="kpi-label">Intake Accuracy</div><div class="kpi-value">${s.intake_field_accuracy_pct}%</div><div class="kpi-foot green">${esc(s.intake_field_hits)} fields (${esc(s.intake_perfect_requests)} perfect)</div></div>
  `;

  document.getElementById("benchSearchBody").innerHTML = b.search_details
    .map((r) => `<tr><td>${esc(r.label)}</td><td>${esc(r.top_match)}</td><td>${r.top_score}%</td><td>${r.latency_ms} ms</td><td>${r.true_fit ? '<span class="badge badge-mint">PASS</span>' : '<span class="badge badge-red">MISS</span>'}</td></tr>`)
    .join("");
  document.getElementById("benchIntakeBody").innerHTML = b.intake_details
    .map((r) => `<tr><td>${esc(r.id)}</td><td>${esc(r.extracted_category)}</td><td>${esc(r.extracted_region || "—")}</td><td>${r.passed_fields}/${r.total_fields} ${r.perfect ? '<span class="badge badge-mint">OK</span>' : ""}</td></tr>`)
    .join("");
}

function renderBusinessModel() {
  const bm = state.bootstrap.business_model;
  document.getElementById("businessModelContent").innerHTML = `
    <div class="bm-tiers-grid">
      ${bm.pricing_tiers
        .map(
          (tItem, i) => `
        <div class="bm-tier ${i === 1 ? "highlight" : ""}">
          <div style="display:flex; justify-content:space-between; align-items:center;">
            <strong>${esc(tItem.name)}</strong>
            ${i === 0 ? '<span class="badge badge-mint">Free</span>' : i === 1 ? '<span class="badge badge-indigo">Most Popular</span>' : ""}
          </div>
          <div class="bm-price">${esc(tItem.price)}</div>
          <div class="muted" style="margin-bottom:8px;">${esc(tItem.target)}</div>
          <ul class="reasons-list">${tItem.features.map((f) => `<li>${esc(f)}</li>`).join("")}</ul>
        </div>`
        )
        .join("")}
    </div>
    <div class="two-col-cards">
      <div class="sub-item-card">
        <strong>Who Pays (Buyers, Sellers, or Both)?</strong>
        <p class="muted" style="margin-top:5px;">${esc(bm.who_pays)}</p>
        <strong style="display:block; margin-top:10px;">Post-Introduction Retention</strong>
        <ul class="reasons-list" style="margin-top:5px;">${bm.retention_hooks.map((h) => `<li>${esc(h)}</li>`).join("")}</ul>
      </div>
      <div class="sub-item-card">
        <strong>How DealFlow Attracts Its First 500 Businesses</strong>
        <ul class="reasons-list" style="margin-top:5px;">${bm.first_500_gtm.map((g) => `<li>${esc(g)}</li>`).join("")}</ul>
      </div>
    </div>
  `;
}

function renderDirectory(filterText = "") {
  const q = filterText.trim().toLowerCase();
  const list = state.bootstrap.companies.filter((c) => {
    if (!q) return true;
    return c.name.toLowerCase().includes(q) || c.city.toLowerCase().includes(q) || c.state.toLowerCase().includes(q) || c.industry.toLowerCase().includes(q);
  });
  document.getElementById("directoryTableBody").innerHTML = list
    .slice(0, 120)
    .map(
      (c) => `
      <tr>
        <td><strong>${esc(c.name)}</strong></td>
        <td>${esc(c.industry)}</td>
        <td>${esc(c.city)}, ${esc(c.state)}</td>
        <td>${esc(c.size_tier)}</td>
        <td>${c.certifications.length ? esc(c.certifications.join(", ")) : "—"}</td>
        <td><span class="badge badge-mint">${c.trust.score}/100</span></td>
      </tr>`
    )
    .join("");
}

/* ---------------- Chatbot Logic ---------------- */
function initChatbotFromBootstrap() {
  state.chatHistory = [
    {
      sender: "bot",
      text: `Hi **${state.bootstrap.active_company.name}**! I'm your **DealFlow AI Advisor**. Switch modes (**Balanced**, **Buyer**, **Seller**, **Collaborator**), inspect **Past Week / Month / Year** profit & downflow, or tap any suggestion below.`,
      actions: [],
      matches: [],
    },
  ];
  renderChatMessages();
  renderChatbotSuggestions();
}

function renderChatbotSuggestions() {
  const sugg = state.modeSuggestions;
  if (!sugg) return;
  document.getElementById("chatProactiveTip").innerHTML = `<strong>${esc(sugg.mode_label)} Tip:</strong> ${esc(sugg.proactive_tip)}`;
  const chipsEl = document.getElementById("chatSuggestionChips");
  chipsEl.innerHTML = (sugg.chips || [])
    .map((ch) => `<button type="button" class="suggest-chip pop-btn" data-chat-chip="${esc(ch)}">${esc(ch)}</button>`)
    .join("");
  chipsEl.querySelectorAll("[data-chat-chip]").forEach((btn) => {
    btn.addEventListener("click", () => {
      playPopSound("pop");
      sendChatMessage(btn.dataset.chatChip);
    });
  });
}

function renderChatMessages() {
  const box = document.getElementById("chatMessages");
  box.innerHTML = state.chatHistory
    .map((msg, idx) => {
      if (msg.sender === "user") return `<div class="chat-bubble user">${esc(msg.text)}</div>`;
      const matchHtml = (msg.matches || [])
        .map(
          (m) => `
        <div class="chat-mini-match">
          <div style="display:flex; justify-content:space-between;"><strong>#${m.rank} ${esc(m.company_name)}</strong><span style="color:#22D38A; font-weight:700;">${m.match_score}%</span></div>
          <div class="muted" style="font-size:11px;">${esc(m.city)}, ${esc(m.state)}</div>
        </div>`
        )
        .join("");
      const actionsHtml = (msg.actions || []).length
        ? `<div class="chat-actions-row">${msg.actions.map((a, aIdx) => `<button type="button" class="btn btn-secondary btn-sm pop-btn" data-chat-msg="${idx}" data-chat-act="${aIdx}">${esc(a.label)}</button>`).join("")}</div>`
        : "";
      return `<div class="chat-bubble bot">${formatBoldMarkdown(msg.text)}${matchHtml}${actionsHtml}</div>`;
    })
    .join("");

  box.querySelectorAll("[data-chat-act]").forEach((btn) => {
    btn.addEventListener("click", () => {
      playPopSound("pop");
      const act = state.chatHistory[Number(btn.dataset.chatMsg)]?.actions?.[Number(btn.dataset.chatAct)];
      if (act) executeChatAction(act);
    });
  });
  box.scrollTop = box.scrollHeight;
}

async function sendChatMessage(text) {
  const trimmed = (text || "").trim();
  if (!trimmed) return;
  document.getElementById("chatbotDrawer").classList.remove("collapsed");
  state.chatHistory.push({ sender: "user", text: trimmed });
  renderChatMessages();

  const res = await api("/api/chat", {
    method: "POST",
    body: JSON.stringify({ message: trimmed, mode: state.activeMode }),
  });
  playPopSound("success");
  if (res.switch_mode) await setMode(res.switch_mode, true);

  state.chatHistory.push({
    sender: "bot",
    text: res.reply,
    matches: res.matches || [],
    actions: res.suggested_actions || [],
  });
  renderChatMessages();

  if (res.followup_chips?.length) {
    state.modeSuggestions = { ...(state.modeSuggestions || {}), chips: res.followup_chips };
    renderChatbotSuggestions();
  }
}

async function executeChatAction(act) {
  if (act.action === "navigate") switchView(act.target || "matches");
  else if (act.action === "show_excluded") {
    switchView("matches");
    document.getElementById("tabExcludedBtn").click();
  } else if (act.action === "filter_direction") {
    await setMode(act.direction === "buyers" ? "seller" : "buyer", true);
    switchView("matches");
  } else if (act.action === "switch_mode") await setMode(act.mode || "all", true);
  else if (act.action === "view_match") {
    const m = findMatchInState(act.company_id);
    if (m) openMatchDetailModal(m);
  } else if (act.action === "connect") {
    const m = findMatchInState(act.company_id);
    if (m) openConnectModal(m);
  } else if (act.action === "apply_parsed") {
    state.parsedDraft = act.parsed;
    syncParsedToSearchForm(act.parsed);
    state.currentMatches = act.search_result;
    renderAllViews();
    switchView("matches");
    document.getElementById("tabQualifiedBtn").click();
  }
}

/* ---------------- Intake & Matching Helpers ---------------- */
async function parseOverviewPlainText(goToMatches = false) {
  const text = document.getElementById("overviewPlainInput").value.trim();
  if (!text) return toast("Please describe what your company needs or offers first.");
  playPopSound("pop");
  const parsed = await api("/api/intake/parse", { method: "POST", body: JSON.stringify({ text }) });
  state.parsedDraft = parsed;
  renderParsedReview(parsed);
  syncParsedToSearchForm(parsed);
  if (goToMatches) {
    await executeStructuredSearch();
    switchView("matches");
  }
}

function renderParsedReview(parsed) {
  const box = document.getElementById("overviewParsedReview");
  box.classList.remove("hidden");
  const need = parsed.need || {};
  const offer = parsed.offer;
  box.innerHTML = `
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
      <div><span class="badge badge-mint">Extracted (${Math.round((parsed.confidence || 0) * 100)}% confidence)</span> <strong style="margin-left:8px;">Review and edit any field</strong></div>
      <button class="btn btn-mint btn-sm pop-btn" id="reviewConfirmSearchBtn">Search with These Requirements →</button>
    </div>
    <div class="parsed-grid">
      <div class="field"><label>Need Title</label><input id="revNeedTitle" type="text" value="${esc(need.title || "")}" /></div>
      <div class="field"><label>Quantity (${esc(need.quantity_unit || "units")})</label><input id="revQty" type="number" value="${esc(need.quantity_value ?? "")}" /></div>
      <div class="field"><label>Delivery Region (Strict)</label><input id="revRegion" type="text" value="${esc(need.delivery_region || "")}" /></div>
      <div class="field"><label>Required Certifications (Strict)</label><input id="revCerts" type="text" value="${esc((need.required_certifications || []).join(", "))}" /></div>
      <div class="field"><label>Min Budget (₹)</label><input id="revBMin" type="number" step="0.1" value="${esc(need.budget_min ?? "")}" /></div>
      <div class="field"><label>Max Budget (₹)</label><input id="revBMax" type="number" step="0.1" value="${esc(need.budget_max ?? "")}" /></div>
    </div>
    ${offer ? `<div class="rationale-preview" style="margin-top:10px;"><strong>Detected Spare Capacity / Offer:</strong> ${esc(offer.title)} (${esc(offer.description)})</div>` : ""}
    <div class="parsed-notes">${(parsed.notes || []).map((n) => `<div>• ${esc(n)}</div>`).join("")}</div>
  `;

  document.getElementById("reviewConfirmSearchBtn").addEventListener("click", async () => {
    playPopSound("success");
    if (state.parsedDraft?.need) {
      state.parsedDraft.need.title = document.getElementById("revNeedTitle").value.trim();
      const qv = Number(document.getElementById("revQty").value);
      state.parsedDraft.need.quantity_value = Number.isFinite(qv) && qv > 0 ? qv : null;
      state.parsedDraft.need.delivery_region = document.getElementById("revRegion").value.trim();
      state.parsedDraft.need.required_certifications = document.getElementById("revCerts").value.split(",").map((x) => x.trim()).filter(Boolean);
      const bmin = document.getElementById("revBMin").value;
      const bmax = document.getElementById("revBMax").value;
      state.parsedDraft.need.budget_min = bmin ? Number(bmin) : null;
      state.parsedDraft.need.budget_max = bmax ? Number(bmax) : null;
      syncParsedToSearchForm(state.parsedDraft);
    }
    await executeStructuredSearch();
    switchView("matches");
  });
}

function syncParsedToSearchForm(parsed) {
  const n = parsed?.need;
  if (!n) return;
  document.getElementById("searchNeedTitle").value = n.title || "";
  document.getElementById("searchNeedCategory").value = n.category || "";
  document.getElementById("searchQtyValue").value = n.quantity_value ?? "";
  document.getElementById("searchQtyUnit").value = n.quantity_unit || "units";
  document.getElementById("searchDeliveryRegion").value = n.delivery_region || "";
  document.getElementById("searchReqCerts").value = (n.required_certifications || []).join(", ");
  document.getElementById("searchBudgetMin").value = n.budget_min ?? "";
  document.getElementById("searchBudgetMax").value = n.budget_max ?? "";
}

async function executeStructuredSearch() {
  const cat = document.getElementById("searchNeedCategory").value;
  const title = document.getElementById("searchNeedTitle").value.trim();
  const qvRaw = document.getElementById("searchQtyValue").value;
  const qv = qvRaw ? Number(qvRaw) : null;
  const bmin = document.getElementById("searchBudgetMin").value;
  const bmax = document.getElementById("searchBudgetMax").value;
  const certs = document.getElementById("searchReqCerts").value.split(",").map((x) => x.trim()).filter(Boolean);

  let overrideNeed = null;
  if (cat || title) {
    overrideNeed = {
      title: title || cat.replace(/_/g, " "),
      category: cat || "general_b2b",
      quantity_value: qv,
      quantity_unit: document.getElementById("searchQtyUnit").value,
      quantity: qv ? `${qv} ${document.getElementById("searchQtyUnit").value}` : "",
      delivery_region: document.getElementById("searchDeliveryRegion").value,
      required_certifications: certs,
      budget_min: bmin ? Number(bmin) : null,
      budget_max: bmax ? Number(bmax) : null,
    };
  }

  const filters = {
    direction: document.getElementById("filterDirection").value,
    location: document.getElementById("filterLocation").value,
    industry: document.getElementById("filterIndustry").value,
    size: document.getElementById("filterSize").value,
    certification: document.getElementById("filterCert").value,
    budget_max: bmax || null,
  };

  const res = await api("/api/matches", {
    method: "POST",
    body: JSON.stringify({ need: overrideNeed, offer: state.parsedDraft?.offer || null, filters, include_company_needs: true }),
  });
  state.currentMatches = res;
  renderFindMatches();
  renderOverview();
}

async function ensureSharmaActive() {
  if (state.bootstrap.active_company.id !== "c001") await switchActiveCompany("c001");
}

async function runSearchWithPreset(direction, category) {
  switchView("matches");
  document.getElementById("filterDirection").value = direction;
  if (category === "printed_food_pouches") {
    document.getElementById("searchNeedTitle").value = "Food-grade printed pouches";
    document.getElementById("searchNeedCategory").value = "printed_food_pouches";
    document.getElementById("searchQtyValue").value = 20000;
    document.getElementById("searchQtyUnit").value = "units";
    document.getElementById("searchDeliveryRegion").value = "Madhya Pradesh";
    document.getElementById("searchReqCerts").value = "FSSAI";
    document.getElementById("searchBudgetMin").value = 2.5;
    document.getElementById("searchBudgetMax").value = 4.0;
  } else if (!category) {
    document.getElementById("searchNeedCategory").value = "";
    document.getElementById("searchNeedTitle").value = "";
  }
  await executeStructuredSearch();
}

async function switchActiveCompany(companyId) {
  const data = await api("/api/company/switch", { method: "POST", body: JSON.stringify({ company_id: companyId }) });
  applyBootstrap(data);
  await setMode(state.activeMode, true);
  initChatbotFromBootstrap();
}

function openMatchDetailModal(m) {
  state.selectedMatchForModal = m;
  document.getElementById("mdDirectionBadge").textContent =
    m.match_direction === "two_way" ? "Two-Way Mutual Match" : m.match_direction === "needs_your_offer" ? "Needs Your Capacity" : "Qualified Supplier Match";
  document.getElementById("mdCompanyName").textContent = `${m.company_name} — ${m.match_score}% Match (#${m.rank})`;
  document.getElementById("mdCompanySub").textContent = `${m.city}, ${m.state} · ${m.industry} · ${m.employees} employees`;

  const bd = m.score_breakdown;
  document.getElementById("mdBody").innerHTML = `
    <div class="rank-why">${esc(m.rank_explanation)}</div>
    <div><h4 style="margin-bottom:6px;">Matched Need ↔ Capability</h4><div class="pair-box">
      ${m.matched_pairs.map((p) => `<div class="pair-line"><strong>${esc(p.direction)}:</strong> ${esc(p.your_side)} ↔ ${esc(p.their_side)} <span class="muted">(${esc(p.detail)})</span></div>`).join("")}
    </div></div>
    <div><h4 style="margin-bottom:6px;">Hard Requirements Passed (100%)</h4><div class="checks-row">${m.requirement_checks.map((c) => `<span class="check-chip">✓ ${esc(c.rule)}: ${esc(c.detail)}</span>`).join("")}</div></div>
    <div><h4 style="margin-bottom:6px;">Score Breakdown</h4><div class="parsed-grid">
      <div class="sub-item-card"><div class="muted">Capability Fit</div><strong>${bd.capability_fit}/38</strong></div>
      <div class="sub-item-card"><div class="muted">Pricing Overlap</div><strong>${bd.commercial_fit}/20</strong></div>
      <div class="sub-item-card"><div class="muted">Hard Rules Margin</div><strong>${bd.hard_requirements}/18</strong></div>
      <div class="sub-item-card"><div class="muted">Trust Contribution</div><strong>${bd.trust_score}/14</strong></div>
      <div class="sub-item-card"><div class="muted">Proximity / Freight</div><strong>${bd.logistics_proximity}/10</strong></div>
      <div class="sub-item-card"><div class="muted">Two-Way Synergy</div><strong>+${bd.two_way_bonus} pts</strong></div>
    </div></div>
    <div><h4 style="margin-bottom:6px;">Verifiable Trust Score (${m.trust.score}/100)</h4><div class="trust-bars-wrap">
      ${m.trust.signals.map((s) => `<div class="trust-signal-row"><div class="trust-signal-top"><span>${esc(s.label)}</span><strong>${s.score}/${s.max}</strong></div><div class="progress-track"><div class="progress-fill" style="width:${Math.round((s.score / s.max) * 100)}%"></div></div><div class="muted" style="font-size:11px;">${esc(s.detail)}</div></div>`).join("")}
    </div></div>
  `;
  document.getElementById("matchDetailModal").classList.remove("hidden");
}

function openConnectModal(m) {
  state.selectedMatchForModal = m;
  document.getElementById("matchDetailModal").classList.add("hidden");
  document.getElementById("cmTitle").textContent = `Connect with ${m.company_name}`;
  document.getElementById("cmSub").textContent = `${m.city}, ${m.state} · ${m.match_score}% Match`;
  const pairText = m.matched_pairs.map((p) => `${p.your_side} ↔ ${p.their_side}`).join("; ");
  document.getElementById("cmRationalePreview").innerHTML = `<strong>Shown to ${esc(m.company_name)} automatically:</strong><div style="margin-top:4px;">${esc(m.rank_explanation)}</div><div class="muted" style="margin-top:4px;">Matched pair: ${esc(pairText)}</div>`;
  document.getElementById("cmMessageInput").value = m.suggested_intro;
  document.getElementById("connectModal").classList.remove("hidden");
}

function bindEvents() {
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      playPopSound("pop");
      switchView(btn.dataset.view);
    });
  });

  document.getElementById("mobileMenuBtn").addEventListener("click", () => {
    playPopSound("pop");
    document.getElementById("sidebar").classList.toggle("open");
  });

  document.querySelectorAll(".mode-pill").forEach((btn) => {
    btn.addEventListener("click", async () => {
      playPopSound("pop");
      await setMode(btn.dataset.mode, true);
      toast(`Switched to ${MODE_META[state.activeMode].label}`);
    });
  });

  document.querySelectorAll(".tf-pill").forEach((btn) => {
    btn.addEventListener("click", async () => {
      playPopSound("pop");
      await setTimeframe(btn.dataset.timeframe);
      toast(`Loaded ${btn.textContent} profit & downflow record.`);
    });
  });

  document.getElementById("languageSelect").addEventListener("change", (e) => {
    state.lang = e.target.value;
    playPopSound("pop");
    applyLanguage();
    toast(`Language updated (${e.target.options[e.target.selectedIndex].text}).`);
  });

  document.getElementById("soundToggleBtn").addEventListener("click", () => {
    state.soundEnabled = !state.soundEnabled;
    const btn = document.getElementById("soundToggleBtn");
    btn.classList.toggle("active", state.soundEnabled);
    document.getElementById("soundIcon").textContent = state.soundEnabled ? "🔊" : "🔇";
    document.getElementById("soundLabel").textContent = state.soundEnabled ? "Pop Sound" : "Muted";
    if (state.soundEnabled) playPopSound("success");
  });

  document.getElementById("oneClickMergeOverviewBtn").addEventListener("click", () => triggerOneClickMerge("overview"));
  document.getElementById("oneClickMergeMatchesBtn").addEventListener("click", () => triggerOneClickMerge("matches"));
  document.getElementById("mergeDirectoryBtn").addEventListener("click", () => triggerOneClickMerge("directory"));

  document.getElementById("globalQuickSearch").addEventListener("keydown", async (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      const q = e.target.value.trim();
      if (q) {
        playPopSound("pop");
        await sendChatMessage(q);
      }
    }
  });

  document.getElementById("topbarBellBtn").addEventListener("click", () => {
    playPopSound("pop");
    switchView("requests");
    document.getElementById("tabRecvReqBtn").click();
  });
  document.getElementById("topbarAvatar").addEventListener("click", () => {
    playPopSound("pop");
    switchView("company");
  });

  const toggleDrawer = () => {
    playPopSound("pop");
    document.getElementById("chatbotDrawer").classList.toggle("collapsed");
  };
  document.getElementById("toggleChatbotBtn").addEventListener("click", toggleDrawer);
  document.getElementById("openChatbotSidebarBtn").addEventListener("click", () => {
    playPopSound("pop");
    document.getElementById("chatbotDrawer").classList.remove("collapsed");
  });
  document.getElementById("closeChatbotBtn").addEventListener("click", () => {
    playPopSound("pop");
    document.getElementById("chatbotDrawer").classList.add("collapsed");
  });
  document.getElementById("askBotModeBtn").addEventListener("click", () => {
    playPopSound("pop");
    document.getElementById("chatbotDrawer").classList.remove("collapsed");
    const firstChip = state.modeSuggestions?.chips?.[0];
    if (firstChip) sendChatMessage(firstChip);
  });

  document.getElementById("chatForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const input = document.getElementById("chatInput");
    const val = input.value;
    input.value = "";
    playPopSound("pop");
    await sendChatMessage(val);
  });

  document.getElementById("activeCompanySelect").addEventListener("change", async (e) => {
    playPopSound("pop");
    await switchActiveCompany(e.target.value);
    toast(`Switched active business to ${state.bootstrap.active_company.name}.`);
  });

  document.getElementById("overviewInspectTrustBtn").addEventListener("click", () => {
    playPopSound("pop");
    switchView("company");
  });
  document.getElementById("overviewSeeAllMatchesBtn").addEventListener("click", () => {
    playPopSound("pop");
    switchView("matches");
  });

  document.querySelectorAll("[data-nav-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      playPopSound("pop");
      runSearchWithPreset(btn.dataset.navFilter, "");
    });
  });

  document.querySelectorAll("[data-preset]").forEach((btn) => {
    btn.addEventListener("click", () => {
      playPopSound("pop");
      document.getElementById("overviewPlainInput").value = PRESETS[btn.dataset.preset] || "";
    });
  });

  document.getElementById("overviewParseBtn").addEventListener("click", () => parseOverviewPlainText(false));
  document.getElementById("overviewQuickSearchBtn").addEventListener("click", () => parseOverviewPlainText(true));

  document.getElementById("runMatchSearchBtn").addEventListener("click", async () => {
    playPopSound("success");
    await executeStructuredSearch();
  });
  document.getElementById("resetFiltersBtn").addEventListener("click", async () => {
    playPopSound("pop");
    document.getElementById("searchNeedCategory").value = "";
    document.getElementById("searchNeedTitle").value = "";
    document.getElementById("searchQtyValue").value = "";
    document.getElementById("searchDeliveryRegion").value = "";
    document.getElementById("searchReqCerts").value = "";
    document.getElementById("searchBudgetMin").value = "";
    document.getElementById("searchBudgetMax").value = "";
    document.getElementById("filterDirection").value = "all";
    document.getElementById("filterLocation").value = "all";
    document.getElementById("filterIndustry").value = "all";
    document.getElementById("filterSize").value = "all";
    document.getElementById("filterCert").value = "all";
    state.parsedDraft = null;
    await executeStructuredSearch();
  });

  const setMatchesTab = (activeId, paneId) => {
    playPopSound("pop");
    ["tabQualifiedBtn", "tabMergedClustersBtn", "tabExcludedBtn"].forEach((id) =>
      document.getElementById(id).classList.toggle("active", id === activeId)
    );
    ["qualifiedMatchesPane", "mergedClustersPane", "excludedMatchesPane"].forEach((id) =>
      document.getElementById(id).classList.toggle("hidden", id !== paneId)
    );
  };
  document.getElementById("tabQualifiedBtn").addEventListener("click", () => setMatchesTab("tabQualifiedBtn", "qualifiedMatchesPane"));
  document.getElementById("tabMergedClustersBtn").addEventListener("click", async () => {
    if (!state.mergedData) await triggerOneClickMerge("matches");
    else setMatchesTab("tabMergedClustersBtn", "mergedClustersPane");
  });
  document.getElementById("tabExcludedBtn").addEventListener("click", () => setMatchesTab("tabExcludedBtn", "excludedMatchesPane"));

  document.getElementById("tabSentReqBtn").addEventListener("click", () => {
    playPopSound("pop");
    document.getElementById("tabSentReqBtn").classList.add("active");
    document.getElementById("tabRecvReqBtn").classList.remove("active");
    document.getElementById("sentRequestsPane").classList.remove("hidden");
    document.getElementById("recvRequestsPane").classList.add("hidden");
  });
  document.getElementById("tabRecvReqBtn").addEventListener("click", () => {
    playPopSound("pop");
    document.getElementById("tabRecvReqBtn").classList.add("active");
    document.getElementById("tabSentReqBtn").classList.remove("active");
    document.getElementById("recvRequestsPane").classList.remove("hidden");
    document.getElementById("sentRequestsPane").classList.add("hidden");
  });

  document.querySelectorAll("[data-switch-company]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      playPopSound("pop");
      await switchActiveCompany(btn.dataset.switchCompany);
      toast(`Switched to ${state.bootstrap.active_company.name}.`);
    });
  });

  document.getElementById("saveCompanyProfileBtn").addEventListener("click", async () => {
    playPopSound("success");
    const roles = Array.from(document.querySelectorAll("#compRolesGroup input:checked")).map((c) => c.value);
    const certs = document.getElementById("compCerts").value.split(",").map((x) => x.trim()).filter(Boolean);
    const data = await api("/api/company/update", {
      method: "POST",
      body: JSON.stringify({
        name: document.getElementById("compName").value,
        industry: document.getElementById("compIndustry").value,
        city: document.getElementById("compCity").value,
        state: document.getElementById("compState").value,
        employees: Number(document.getElementById("compEmployees").value),
        years_active: Number(document.getElementById("compYears").value),
        roles,
        certifications: certs,
        summary: document.getElementById("compSummary").value,
      }),
    });
    applyBootstrap(data);
    toast("Company profile & Trust Score updated.");
  });

  document.getElementById("closeMatchModalBtn").addEventListener("click", () => document.getElementById("matchDetailModal").classList.add("hidden"));
  document.getElementById("mdCloseFootBtn").addEventListener("click", () => document.getElementById("matchDetailModal").classList.add("hidden"));
  document.getElementById("mdConnectBtn").addEventListener("click", () => {
    playPopSound("pop");
    if (state.selectedMatchForModal) openConnectModal(state.selectedMatchForModal);
  });

  document.getElementById("closeConnectModalBtn").addEventListener("click", () => document.getElementById("connectModal").classList.add("hidden"));
  document.getElementById("cmCancelBtn").addEventListener("click", () => document.getElementById("connectModal").classList.add("hidden"));
  document.getElementById("cmSendBtn").addEventListener("click", async () => {
    const m = state.selectedMatchForModal;
    if (!m) return;
    playPopSound("success");
    const msg = document.getElementById("cmMessageInput").value.trim();
    const res = await api("/api/requests", {
      method: "POST",
      body: JSON.stringify({
        to_company_id: m.company_id,
        direction: m.match_direction,
        match_score: m.match_score,
        matched_summary: m.matched_pairs.map((p) => `${p.your_side} ↔ ${p.their_side}`).join("; "),
        passed_requirements: m.requirement_checks.map((c) => `${c.rule}: ${c.detail}`),
        why_matched: m.rank_explanation,
        message: msg,
      }),
    });
    document.getElementById("connectModal").classList.add("hidden");
    applyBootstrap(res.bootstrap);
    switchView("requests");
    document.getElementById("tabSentReqBtn").click();
    toast(`Connection request sent to ${m.company_name}!`);
  });

  document.getElementById("runBenchmarksBtn").addEventListener("click", async () => {
    playPopSound("success");
    state.benchmarks = await api("/api/benchmarks");
    renderBenchmarks();
    toast("Re-ran 20 search queries & 20 plain-language intake benchmarks.");
  });

  document.getElementById("directorySearchInput").addEventListener("input", (e) => renderDirectory(e.target.value));
  document.getElementById("closeDemoBannerBtn").addEventListener("click", () => {
    playPopSound("pop");
    document.getElementById("demoBanner").classList.add("hidden");
  });
  document.getElementById("toggleDemoGuideBtn").addEventListener("click", () => {
    playPopSound("pop");
    document.getElementById("demoBanner").classList.toggle("hidden");
  });
  document.getElementById("resetDemoBtn").addEventListener("click", async () => {
    playPopSound("pop");
    const data = await api("/api/demo/reset", { method: "POST", body: "{}" });
    state.parsedDraft = null;
    state.mergedData = null;
    state.showOverviewMerged = false;
    document.getElementById("overviewMergedPanel").classList.add("hidden");
    applyBootstrap(data);
    await setMode("all", true);
    await setTimeframe("month");
    initChatbotFromBootstrap();
    switchView("overview");
    toast("Demo state reset.");
  });
}

document.addEventListener("DOMContentLoaded", init);

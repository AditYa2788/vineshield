// All on-screen text. Marathi first; Hindi and English as options.

export const LANGS = [
  { code: "mr", label: "मराठी" },
  { code: "hi", label: "हिंदी" },
  { code: "en", label: "English" },
];

const LOCALES = { mr: "mr-IN", hi: "hi-IN", en: "en-IN" };

const STRINGS = {
  mr: {
    tagline: "थंडीपासून द्राक्षबागेचे संरक्षण",
    intro: "थंड रात्र येण्याआधी एक-दोन दिवस मराठीत सूचना आणि काय करावे याचे उपाय मिळवा.",
    registerTitle: "नोंदणी करा",
    name: "तुमचे नाव",
    village: "गाव",
    chooseVillage: "गाव निवडा",
    orMap: "किंवा नकाशावर तुमची बाग निवडा",
    mapHint: "नकाशावर बागेच्या ठिकाणी टॅप करा. ठिपके म्हणजे गावे.",
    pickedNear: (place, km) => `नकाशावरील ठिकाण: ${place} पासून सुमारे ${km} किमी`,
    email: "ईमेल पत्ता",
    emailHint: "थंडीची सूचना या ईमेलवर येईल.",
    language: "सूचनेची भाषा",
    submit: "नोंदणी करा",
    submitting: "नोंदणी होत आहे…",
    errName: "कृपया तुमचे नाव लिहा.",
    errEmail: "कृपया योग्य ईमेल पत्ता लिहा.",
    errLocation: "कृपया गाव निवडा किंवा नकाशावर ठिकाण निवडा.",
    errOutside: "हे ठिकाण नाशिक जिल्ह्याबाहेर आहे.",
    errGeneric: "काहीतरी चुकले. कृपया पुन्हा प्रयत्न करा.",
    errNotFound: "ही नोंदणी सापडली नाही.",
    openDashboard: "माझा डॅशबोर्ड उघडा",
    near: (place) => `${place} जवळ`,
    hello: (name) => `नमस्कार, ${name}`,
    upcoming: "पुढील रात्री",
    tonight: "आज रात्री",
    tomorrowNight: "उद्या रात्री",
    forecastLow: "अंदाजे किमान तापमान",
    coldestAt: (time) => `सर्वात कमी तापमान ${time} वाजता`,
    noForecast: "हवामान अंदाज सध्या उपलब्ध नाही. थोड्या वेळाने पुन्हा पाहा.",
    loading: "माहिती येत आहे…",
    levels: { ok: "धोका नाही", watch: "सावधान", warning: "इशारा", severe: "गंभीर धोका" },
    thresholdNote: (t) =>
      `${t.watch_c}°C किंवा कमी: सावधान · ${t.warning_c}°C किंवा कमी: इशारा · ${t.severe_c}°C किंवा कमी: गंभीर. या मर्यादा अंदाजे आहेत; तुमच्या बागेची अवस्था आणि जात लक्षात घ्या.`,
    alerts: "आलेल्या सूचना",
    noAlerts: "अजून कोणतीही सूचना आलेली नाही. थंड रात्र येणार असेल तेव्हा इथे आणि ईमेलवर सूचना दिसेल.",
    simulate: "थंड रात्रीचा डेमो चालवा",
    simulateHint: "खोटा थंड हवामान अंदाज वापरून संपूर्ण सूचना कशी येते ते पाहा.",
    simulating: "सूचना तयार होत आहे…",
    demoTag: "डेमो",
    emailedTag: "ईमेल पाठवला",
    whatToDo: "काय करावे",
    voiceNote: "आवाजातील सूचना (हिंदी)",
    noAudio: "या सूचनेसाठी आवाज उपलब्ध नाही.",
    aiTag: "AI ने लिहिले",
    simDone: (emailed) => `सूचना तयार झाली${emailed ? " आणि ईमेलवर पाठवली" : ""}. खाली पाहा.`,
    howTitle: "हे कसे काम करते",
    how: [
      ["🕕", "रोज संध्याकाळी ६ वाजता", "तुमच्या बागेच्या ठिकाणचा पुढील दोन रात्रींचा हवामान अंदाज तपासला जातो.", "EventBridge Scheduler · AWS Lambda · Open-Meteo"],
      ["🌡️", "धोका ओळखणे", "रात्रीचे सर्वात कमी तापमान मर्यादेखाली गेले तर सूचना तयार होते.", "AWS Lambda · Amazon DynamoDB"],
      ["🍇", "मराठीत सूचना आणि उपाय", "उपाय फक्त तज्ज्ञांनी तपासलेल्या यादीतून; सोबत हिंदी आवाजात सूचना.", "Amazon Bedrock (प्रवेश प्रलंबित) · Amazon Polly · Amazon S3"],
      ["✉️", "ईमेलवर आणि डॅशबोर्डवर", "सूचना तुमच्या ईमेलवर येते आणि इथे इतिहासात दिसते.", "Amazon SES · AWS Amplify"],
    ],
    switchFarmer: "दुसरी नोंदणी करा",
    mockBanner: "डेमो मोड: माहिती फक्त या ब्राउझरमध्ये साठवली आहे.",
    poweredBy: (region) => `AWS Lambda वर चालते · ${region}`,
    alertMessage: ({ place, night, temp, level }) =>
      `${place}: ${night} तापमान ${temp}°C पर्यंत खाली जाण्याची शक्यता आहे (${level}). द्राक्षबागेसाठी खालील उपाय करा.`,
  },
  hi: {
    tagline: "ठंड से अंगूर के बाग की सुरक्षा",
    intro: "ठंडी रात आने से एक-दो दिन पहले चेतावनी और बचाव के उपाय पाएँ।",
    registerTitle: "पंजीकरण करें",
    name: "आपका नाम",
    village: "गाँव",
    chooseVillage: "गाँव चुनें",
    orMap: "या नक्शे पर अपना बाग चुनें",
    mapHint: "नक्शे पर बाग की जगह पर टैप करें। बिंदु गाँव दिखाते हैं।",
    pickedNear: (place, km) => `नक्शे पर चुनी जगह: ${place} से लगभग ${km} किमी`,
    email: "ईमेल पता",
    emailHint: "ठंड की चेतावनी इसी ईमेल पर आएगी।",
    language: "चेतावनी की भाषा",
    submit: "पंजीकरण करें",
    submitting: "पंजीकरण हो रहा है…",
    errName: "कृपया अपना नाम लिखें।",
    errEmail: "कृपया सही ईमेल पता लिखें।",
    errLocation: "कृपया गाँव चुनें या नक्शे पर जगह चुनें।",
    errOutside: "यह जगह नासिक ज़िले से बाहर है।",
    errGeneric: "कुछ गलत हो गया। कृपया फिर से कोशिश करें।",
    errNotFound: "यह पंजीकरण नहीं मिला।",
    openDashboard: "मेरा डैशबोर्ड खोलें",
    near: (place) => `${place} के पास`,
    hello: (name) => `नमस्ते, ${name}`,
    upcoming: "आने वाली रातें",
    tonight: "आज रात",
    tomorrowNight: "कल रात",
    forecastLow: "अनुमानित न्यूनतम तापमान",
    coldestAt: (time) => `सबसे कम तापमान ${time} बजे`,
    noForecast: "मौसम का अनुमान अभी उपलब्ध नहीं है। थोड़ी देर बाद देखें।",
    loading: "जानकारी आ रही है…",
    levels: { ok: "कोई खतरा नहीं", watch: "सावधान", warning: "चेतावनी", severe: "गंभीर खतरा" },
    thresholdNote: (t) =>
      `${t.watch_c}°C या कम: सावधान · ${t.warning_c}°C या कम: चेतावनी · ${t.severe_c}°C या कम: गंभीर। ये सीमाएँ अनुमानित हैं; अपने बाग की अवस्था और किस्म का ध्यान रखें।`,
    alerts: "मिली हुई चेतावनियाँ",
    noAlerts: "अभी तक कोई चेतावनी नहीं। ठंडी रात आने वाली होगी तो यहाँ और ईमेल पर चेतावनी दिखेगी।",
    simulate: "ठंडी रात का डेमो चलाएँ",
    simulateHint: "नकली ठंडे मौसम अनुमान से देखें कि पूरी चेतावनी कैसे आती है।",
    simulating: "चेतावनी तैयार हो रही है…",
    demoTag: "डेमो",
    emailedTag: "ईमेल भेजा गया",
    whatToDo: "क्या करें",
    voiceNote: "आवाज़ में चेतावनी (हिंदी)",
    noAudio: "इस चेतावनी के लिए आवाज़ उपलब्ध नहीं है।",
    aiTag: "AI ने लिखा",
    simDone: (emailed) => `चेतावनी तैयार हुई${emailed ? " और ईमेल पर भेजी गई" : ""}। नीचे देखें।`,
    howTitle: "यह कैसे काम करता है",
    how: [
      ["🕕", "हर शाम 6 बजे", "आपके बाग की जगह का अगली दो रातों का मौसम अनुमान जाँचा जाता है।", "EventBridge Scheduler · AWS Lambda · Open-Meteo"],
      ["🌡️", "खतरा पहचानना", "रात का सबसे कम तापमान सीमा से नीचे गया तो चेतावनी बनती है।", "AWS Lambda · Amazon DynamoDB"],
      ["🍇", "चेतावनी और उपाय", "उपाय सिर्फ़ विशेषज्ञों की जाँची सूची से; साथ में हिंदी में आवाज़ वाली चेतावनी।", "Amazon Bedrock (एक्सेस लंबित) · Amazon Polly · Amazon S3"],
      ["✉️", "ईमेल और डैशबोर्ड पर", "चेतावनी आपके ईमेल पर आती है और यहाँ इतिहास में दिखती है।", "Amazon SES · AWS Amplify"],
    ],
    switchFarmer: "नया पंजीकरण करें",
    mockBanner: "डेमो मोड: जानकारी सिर्फ़ इसी ब्राउज़र में रखी गई है।",
    poweredBy: (region) => `AWS Lambda पर चलता है · ${region}`,
    alertMessage: ({ place, night, temp, level }) =>
      `${place}: ${night} तापमान ${temp}°C तक गिरने की संभावना है (${level})। अंगूर के बाग के लिए नीचे दिए उपाय करें।`,
  },
  en: {
    tagline: "Protecting vineyards from the cold",
    intro: "Get a warning a day or two before a cold night, with steps to protect your grapes.",
    registerTitle: "Register",
    name: "Your name",
    village: "Village",
    chooseVillage: "Choose your village",
    orMap: "or pick your vineyard on the map",
    mapHint: "Tap your vineyard's location on the map. Dots are villages.",
    pickedNear: (place, km) => `Map location: about ${km} km from ${place}`,
    email: "Email address",
    emailHint: "Cold-night alerts will be sent to this email.",
    language: "Alert language",
    submit: "Register",
    submitting: "Registering…",
    errName: "Please enter your name.",
    errEmail: "Please enter a valid email address.",
    errLocation: "Please choose a village or pick a spot on the map.",
    errOutside: "That spot is outside Nashik district.",
    errGeneric: "Something went wrong. Please try again.",
    errNotFound: "This registration was not found.",
    openDashboard: "Open my dashboard",
    near: (place) => `Near ${place}`,
    hello: (name) => `Hello, ${name}`,
    upcoming: "Coming nights",
    tonight: "Tonight",
    tomorrowNight: "Tomorrow night",
    forecastLow: "Forecast low",
    coldestAt: (time) => `Coldest around ${time}`,
    noForecast: "The forecast isn't available right now. Please check again later.",
    loading: "Loading…",
    levels: { ok: "No risk", watch: "Watch", warning: "Warning", severe: "Severe" },
    thresholdNote: (t) =>
      `${t.watch_c}°C or below: Watch · ${t.warning_c}°C or below: Warning · ${t.severe_c}°C or below: Severe. These thresholds are indicative; consider your vines' stage and variety.`,
    alerts: "Alert history",
    noAlerts: "No alerts yet. When a cold night is coming, the alert will appear here and in your email.",
    simulate: "Simulate a cold night",
    simulateHint: "Runs the whole alert with a fake cold forecast, for a demo.",
    simulating: "Preparing the alert…",
    demoTag: "Demo",
    emailedTag: "Emailed",
    whatToDo: "What to do",
    voiceNote: "Voice note (Hindi)",
    noAudio: "No voice note for this alert.",
    aiTag: "Written by AI",
    simDone: (emailed) => `Alert created${emailed ? " and emailed" : ""}. See below.`,
    howTitle: "How it works",
    how: [
      ["🕕", "Every evening at 6 pm", "The forecast for the next two nights at your vineyard is checked.", "EventBridge Scheduler · AWS Lambda · Open-Meteo"],
      ["🌡️", "Spotting the risk", "If a night's lowest temperature crosses a threshold, an alert is made.", "AWS Lambda · Amazon DynamoDB"],
      ["🍇", "Alert and steps", "Steps come only from an expert-vetted list, plus a Hindi voice note.", "Amazon Bedrock (access pending) · Amazon Polly · Amazon S3"],
      ["✉️", "By email and here", "The alert reaches your email and shows in your history here.", "Amazon SES · AWS Amplify"],
    ],
    switchFarmer: "Register someone else",
    mockBanner: "Demo mode: data is stored only in this browser.",
    poweredBy: (region) => `Running on AWS Lambda · ${region}`,
    alertMessage: ({ place, night, temp, level }) =>
      `${place}: the temperature may drop to ${temp}°C ${night.toLowerCase()} (${level}). Take these steps for your vineyard.`,
  },
};

export function strings(lang) {
  return STRINGS[lang] || STRINGS.mr;
}

export function formatDate(dateStr, lang) {
  return new Intl.DateTimeFormat(LOCALES[lang] || LOCALES.mr, {
    weekday: "short",
    day: "numeric",
    month: "short",
    timeZone: "UTC",
  }).format(new Date(`${dateStr}T00:00:00Z`));
}

// How farmers say times of day: "पहाटे ५" (5 at dawn) rather than "5:00 AM".
const DAY_PERIODS = {
  mr: [[4, "रात्री"], [6, "पहाटे"], [12, "सकाळी"], [17, "दुपारी"], [20, "संध्याकाळी"], [24, "रात्री"]],
  hi: [[4, "रात"], [12, "सुबह"], [17, "दोपहर"], [20, "शाम"], [24, "रात"]],
};

export function formatTime(isoLocal, lang, withMinutes = false) {
  // isoLocal is IST wall-clock time without offset, e.g. "2026-12-19T06:00".
  const periods = DAY_PERIODS[lang];
  if (!periods) {
    return new Intl.DateTimeFormat(LOCALES.en, {
      hour: "numeric",
      minute: "2-digit",
      timeZone: "UTC",
    }).format(new Date(`${isoLocal.slice(0, 16)}:00Z`));
  }
  const hour = Number(isoLocal.slice(11, 13));
  const minute = Number(isoLocal.slice(14, 16)) || 0;
  const period = periods.find(([until]) => hour < until)[1];
  const hour12 = hour % 12 === 0 ? 12 : hour % 12;
  const nf = new Intl.NumberFormat(LOCALES[lang]);
  const mm = new Intl.NumberFormat(LOCALES[lang], { minimumIntegerDigits: 2 }).format(minute);
  return withMinutes ? `${period} ${nf.format(hour12)}:${mm}` : `${period} ${nf.format(hour12)}`;
}

export function formatDateTime(isoLocal, lang) {
  const date = new Intl.DateTimeFormat(LOCALES[lang] || LOCALES.mr, {
    day: "numeric",
    month: "short",
    timeZone: "UTC",
  }).format(new Date(`${isoLocal.slice(0, 10)}T00:00:00Z`));
  return `${date}, ${formatTime(isoLocal, lang, true)}`;
}

export function formatTemp(c, lang) {
  return new Intl.NumberFormat(LOCALES[lang] || LOCALES.mr, {
    maximumFractionDigits: 1,
  }).format(c);
}

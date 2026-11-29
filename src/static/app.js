// Winter Smog Assistant - Calm, Motion-Driven Reactive Frontend with Deterministic Impact Toggles

let currentCity = "Kolkata";
let currentPlanData = null;
let currentTelemetry = null;
let currentActionMode = "indoor";
let bulletinLanguage = "en"; // "en", "bn", "hi"

const RING_CIRCUMFERENCE = 565.48; // 2 * PI * 90

document.addEventListener("DOMContentLoaded", () => {
  if (window.lucide) {
    lucide.createIcons();
  }
  updateNowIndicator();
  setInterval(updateNowIndicator, 60000);
  setCity("Kolkata");
});

// Update timeline "Now" indicator pin based on current clock time
function updateNowIndicator() {
  const now = new Date();
  const minutesSinceMidnight = now.getHours() * 60 + now.getMinutes();
  const percent = Math.min(100, Math.max(0, (minutesSinceMidnight / 1440) * 100));
  const pin = document.getElementById("nowIndicator");
  if (pin) {
    pin.style.left = `${percent}%`;
  }
}

// Language Selector for Neighborhood Bulletin (English / Bengali / Hindi)
function setBulletinLang(lang) {
  bulletinLanguage = lang;
  ["en", "bn", "hi"].forEach(l => {
    // Header pills
    const btn = document.getElementById(`lang-${l}`);
    if (btn) {
      if (l === lang) {
        btn.className = "px-1.5 py-0.5 rounded text-teal-400 font-bold transition";
      } else {
        btn.className = "px-1.5 py-0.5 rounded text-slate-400 hover:text-white transition";
      }
    }
    // Main screen segmented pills
    const mainBtn = document.getElementById(`main-lang-${l}`);
    if (mainBtn) {
      if (l === lang) {
        mainBtn.className = "px-2.5 py-1 rounded-lg text-teal-400 font-bold bg-teal-500/10 border border-teal-500/20 transition";
      } else {
        mainBtn.className = "px-2.5 py-1 rounded-lg text-slate-400 hover:text-white transition";
      }
    }
  });
}

// Generate & Copy Multilingual Privacy-Safe WhatsApp Neighborhood Bulletin
function shareNeighborhoodBulletin() {
  const sec1 = currentPlanData?.section_1_smog_status || {};
  const rawPm25 = parseFloat((sec1.pm2_5_concentration || "142").replace(/[^\d.]/g, "")) || 142.0;
  const safeWindow = sec1.safe_outdoor_windows || "12:00 PM – 3:30 PM (Midday Solar Mixing)";

  let text = "";
  if (bulletinLanguage === "bn") {
    // Bengali Bulletin (বাংলা)
    text = `🌬️ *এলাকার বায়ুদূষণ সতর্কতা · ${currentCity}*\n`
      + `⚠️ বর্তমান বাতাসের মান: PM2.5 হলো *${rawPm25} µg/m³* (শীতকালীন ধোঁয়াশা)।\n`
      + `☀️ *নিরাপদ বহিরাঙ্গন সময়:* ${safeWindow}\n`
      + `🌱 *নাগরিক বার্তা:* শুকনো পাতা বা আবর্জনা পোড়াবেন না; একক গাড়ির বদলে মেট্রো বা ইলেকট্রিক বাস ব্যবহার করুন।\n`
      + `🛡️ শিশু ও প্রবীণদের সকাল ও সন্ধ্যায় ঘরের ভেতরে রাখুন।\n`
      + `নিরাপদে থাকুন, পরিচ্ছন্ন শ্বাস নিন! 🌿`;
  } else if (bulletinLanguage === "hi") {
    // Hindi Bulletin (हिंदी)
    text = `🌬️ *पड़ोस वायु गुणवत्ता बुलेटिन · ${currentCity}*\n`
      + `⚠️ वर्तमान वायु गुणवत्ता: PM2.5 स्तर *${rawPm25} µg/m³* (मौसमी स्मॉग)।\n`
      + `☀️ *सुरक्षित बाहरी समय:* ${safeWindow}\n`
      + `🌱 *सामुदायिक कदम:* कचरा या सूखी पत्तियां न जलाएं; निजी वाहन की जगह इलेक्ट्रिक मेट्रो का उपयोग करें।\n`
      + `🛡️ बच्चे और बुजुर्ग सुबह व शाम घर के अंदर रहें।\n`
      + `सुरक्षित रहें, स्वच्छ सांस लें! 🌿`;
  } else {
    // English Bulletin
    text = `🌬️ *Neighborhood Smog Alert · ${currentCity}*\n`
      + `⚠️ Current Air Quality: PM2.5 is *${rawPm25} µg/m³* (Seasonal Inversion Smog).\n`
      + `☀️ *Safe Outdoor Window:* ${safeWindow}\n`
      + `🌱 *Community Action:* Avoid open leaf/waste burning; swap solo vehicle trips to electric metro.\n`
      + `🛡️ Children & seniors should stay indoors during morning & evening inversion hours.\n`
      + `Stay safe & breathe clean! 🌿`;
  }

  // Visual button feedback on main screen
  const mainBtn = document.getElementById("btnShareBulletinMain");
  if (mainBtn) {
    const origHTML = mainBtn.innerHTML;
    mainBtn.innerHTML = `<i data-lucide="check" class="w-3.5 h-3.5 stroke-[2.5]"></i><span>Copied to Clipboard!</span>`;
    mainBtn.classList.remove("from-teal-500", "to-emerald-500");
    mainBtn.classList.add("from-emerald-400", "to-teal-300");
    if (window.lucide) lucide.createIcons();
    setTimeout(() => {
      mainBtn.innerHTML = origHTML;
      mainBtn.classList.remove("from-emerald-400", "to-teal-300");
      mainBtn.classList.add("from-teal-500", "to-emerald-500");
      if (window.lucide) lucide.createIcons();
    }, 2400);
  }

  // Copy to clipboard
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => {
      showToast(
        "Copied to Clipboard!",
        `WhatsApp alert in ${bulletinLanguage.toUpperCase()} is ready to paste into community groups.`
      );
    }).catch(() => fallbackCopy(text));
  } else {
    fallbackCopy(text);
  }
}

function fallbackCopy(text) {
  const textArea = document.createElement("textarea");
  textArea.value = text;
  document.body.appendChild(textArea);
  textArea.select();
  document.execCommand("copy");
  document.body.removeChild(textArea);
  showToast("Copied to Clipboard!", "WhatsApp alert ready to paste.");
}

function showToast(title, msg) {
  const toast = document.getElementById("bulletinToast");
  const tTitle = document.getElementById("toastTitle");
  const tMsg = document.getElementById("toastMessage");
  if (tTitle) tTitle.textContent = title;
  if (tMsg) tMsg.textContent = msg;
  if (toast) {
    toast.classList.add("show");
    setTimeout(() => {
      toast.classList.remove("show");
    }, 3800);
  }
}

// City Switcher
function setCity(cityName) {
  currentCity = cityName;
  
  document.querySelectorAll(".city-btn").forEach(btn => {
    btn.className = "city-btn px-2.5 py-1 rounded-lg text-slate-400 hover:text-white transition font-medium";
  });
  const activeBtn = document.getElementById(`city-${cityName}`);
  if (activeBtn) {
    activeBtn.className = "city-btn px-2.5 py-1 rounded-lg bg-teal-500 text-slate-950 font-bold transition shadow-sm";
  }

  const locLabel = document.getElementById("locationName");
  if (locLabel) {
    locLabel.innerHTML = `<i data-lucide="map-pin" class="w-3.5 h-3.5 text-teal-400"></i><span>${cityName}</span>`;
  }

  loadDataForCity(cityName);
}

// Fetch Plan & Active Reports
async function loadDataForCity(city) {
  const ringProgress = document.getElementById("aqiRingProgress");
  if (ringProgress) {
    ringProgress.style.strokeDashoffset = RING_CIRCUMFERENCE;
  }

  // Skeleton loading pulse
  const aqiNum = document.getElementById("aqiNumber");
  const pm25Num = document.getElementById("pm25Number");
  if (aqiNum) aqiNum.classList.add("animate-pulse");
  if (pm25Num) pm25Num.classList.add("animate-pulse");

  const payload = {
    city: city,
    has_children: true,
    has_elderly: true,
    has_respiratory: true,
    has_purifier: false,
    cooking_fuel: "LPG / Natural Gas",
    heating_fuel: "Electric / None",
    commute_mode: "Motorcycle / Open 2-Wheeler",
    commute_distance_km: 12.0
  };

  try {
    const [planRes, reportsRes] = await Promise.all([
      fetch("/api/generate-plan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      }).catch(() => null),
      fetch(`/api/reports?city=${encodeURIComponent(city)}`).catch(() => null)
    ]);

    let planData = null;
    const offlineBanner = document.getElementById("offlineFallbackBanner");
    if (planRes && planRes.ok) {
      planData = await planRes.json();
      if (offlineBanner) offlineBanner.classList.add("hidden");
    } else {
      planData = getFallbackCityData(city);
      if (offlineBanner) offlineBanner.classList.remove("hidden");
    }

    let reports = [];
    if (reportsRes && reportsRes.ok) {
      const repData = await reportsRes.json();
      reports = repData.reports || [];
    }

    currentPlanData = planData.plan || planData;
    currentTelemetry = planData.telemetry || {};

    renderHotspotBanner(reports);
    renderRing(currentPlanData);
    renderTimeline(currentPlanData);
    renderSmogLidColumn(currentPlanData, currentTelemetry);
    renderActionCard(currentPlanData);
    calculateAndRenderImpacts();
  } catch (err) {
    console.warn("Using offline fallback:", err);
    const fallback = getFallbackCityData(city);
    currentPlanData = fallback.plan;
    currentTelemetry = fallback.telemetry;
    const offlineBanner = document.getElementById("offlineFallbackBanner");
    if (offlineBanner) offlineBanner.classList.remove("hidden");
    renderRing(currentPlanData);
    renderTimeline(currentPlanData);
    renderSmogLidColumn(currentPlanData, currentTelemetry);
    renderActionCard(currentPlanData);
    calculateAndRenderImpacts();
  } finally {
    if (aqiNum) aqiNum.classList.remove("animate-pulse");
    if (pm25Num) pm25Num.classList.remove("animate-pulse");
    if (window.lucide) lucide.createIcons();
  }
}

function dismissOfflineBanner() {
  const banner = document.getElementById("offlineFallbackBanner");
  if (banner) banner.classList.add("hidden");
}

// 1. Render Animated Air Quality Ring
function renderRing(plan) {
  const sec1 = plan.section_1_smog_status || {};
  const rawPm25 = parseFloat((sec1.pm2_5_concentration || "65").replace(/[^\d.]/g, "")) || 65.0;
  const pm10Text = sec1.pm10_concentration || "85 µg/m³";
  const aqiVal = parseInt(sec1.us_aqi) || Math.round(rawPm25 * 1.8);
  const temp = sec1.temperature || "22 °C";
  const wind = sec1.wind_speed || "5 km/h";

  const pm25El = document.getElementById("pm25Val");
  if (pm25El) {
    animateCount(pm25El, 0, Math.round(rawPm25), 900);
  }

  const aqiNum = document.getElementById("aqiNumber");
  if (aqiNum) aqiNum.textContent = aqiVal;

  const pm10El = document.getElementById("pm10Val");
  if (pm10El) pm10El.textContent = pm10Text.includes("µg/m³") ? pm10Text : `${pm10Text} µg/m³`;

  const tempEl = document.getElementById("tempVal");
  if (tempEl) tempEl.textContent = temp.includes("°C") ? temp : `${temp} °C`;

  const windEl = document.getElementById("windVal");
  if (windEl) windEl.textContent = wind.includes("km/h") ? wind : `${wind} km/h`;

  const statusPill = document.getElementById("statusPill");
  const stop1 = document.getElementById("gradStop1");
  const stop2 = document.getElementById("gradStop2");

  let statusLabel = "Moderate Air";
  let pillClass = "mt-2.5 px-3 py-1 rounded-full text-xs font-semibold bg-teal-500/20 text-teal-300 border border-teal-500/30";
  let color1 = "#2dd4bf";
  let color2 = "#14b8a6";

  if (rawPm25 > 250 || aqiVal > 300) {
    statusLabel = "Severe Inversion Hazard";
    pillClass = "mt-2.5 px-3 py-1 rounded-full text-xs font-semibold bg-rose-500/20 text-rose-300 border border-rose-500/40";
    color1 = "#f43f5e";
    color2 = "#be123c";
  } else if (rawPm25 > 120 || aqiVal > 180) {
    statusLabel = "Unhealthy Inversion";
    pillClass = "mt-2.5 px-3 py-1 rounded-full text-xs font-semibold bg-rose-500/15 text-rose-400 border border-rose-500/30";
    color1 = "#fb7185";
    color2 = "#e11d48";
  } else if (rawPm25 > 60 || aqiVal > 100) {
    statusLabel = "Sensitive Groups Hazard";
    pillClass = "mt-2.5 px-3 py-1 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30";
    color1 = "#fbbf24";
    color2 = "#f59e0b";
  } else {
    statusLabel = "Moderate / Fair Air";
    pillClass = "mt-2.5 px-3 py-1 rounded-full text-xs font-semibold bg-teal-500/20 text-teal-300 border border-teal-500/30";
    color1 = "#2dd4bf";
    color2 = "#10b981";
  }

  if (statusPill) {
    statusPill.textContent = statusLabel;
    statusPill.className = pillClass;
  }
  if (stop1) stop1.setAttribute("stop-color", color1);
  if (stop2) stop2.setAttribute("stop-color", color2);

  const ringProgress = document.getElementById("aqiRingProgress");
  if (ringProgress) {
    const fraction = Math.min(1, Math.max(0.08, rawPm25 / 350));
    const offset = RING_CIRCUMFERENCE * (1 - fraction);
    setTimeout(() => {
      ringProgress.style.strokeDashoffset = offset;
    }, 50);
  }

  const badge = document.getElementById("telemetryBadge");
  if (badge) {
    badge.textContent = plan.telemetry_type || "[MODEL ESTIMATE / FORECAST]";
  }
}

// 2. Render Timeline Strip
function renderTimeline(plan) {
  const sec1 = plan.section_1_smog_status || {};
  const safeText = document.getElementById("timelineSafeText");
  if (safeText) {
    safeText.textContent = sec1.safe_outdoor_windows || "12:00 PM – 3:30 PM (Midday Solar Mixing)";
  }

  const hazardText = document.getElementById("timelineHazardText");
  if (hazardText) {
    hazardText.textContent = sec1.hazard_windows || "05:00 AM – 09:30 AM & 05:30 PM – 09:00 PM";
  }
}

// --- 3. Animated 'Smog-Lid' Air Column Visual Component (Canvas + CSS) ---
let smogLidSim = {
  canvas: null,
  ctx: null,
  width: 0,
  height: 0,
  particles: [],
  targetLidRatio: 0.72, // 0.72 from top (bottom 28%)
  currentLidRatio: 0.72,
  isAirClearing: false,
  windSpeed: 4.8,
  temperature: 20.0,
  pm25: 142.0,
  animId: null
};

function initSmogLidCanvas() {
  const canvas = document.getElementById("smogLidCanvas");
  if (!canvas) return;

  smogLidSim.canvas = canvas;
  smogLidSim.ctx = canvas.getContext("2d");

  function resize() {
    if (!canvas || !canvas.parentElement) return;
    const rect = canvas.parentElement.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    smogLidSim.width = rect.width;
    smogLidSim.height = rect.height;
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    smogLidSim.ctx.setTransform(1, 0, 0, 1, 0, 0);
    smogLidSim.ctx.scale(dpr, dpr);
  }

  resize();
  window.addEventListener("resize", resize);

  // Initialize atmospheric particulate pool (55 particles)
  smogLidSim.particles = [];
  const count = 55;
  for (let i = 0; i < count; i++) {
    smogLidSim.particles.push(createSmogParticle(smogLidSim.width, smogLidSim.height, smogLidSim.targetLidRatio, smogLidSim.isAirClearing));
  }

  if (!smogLidSim.animId) {
    runSmogLidLoop();
  }
}

function createSmogParticle(w, h, lidRatio, isClearing) {
  const lidY = h * lidRatio;
  const inTrappedZone = !isClearing || Math.random() < 0.35;
  const y = inTrappedZone
    ? lidY + Math.random() * Math.max(10, h - lidY - 6)
    : Math.random() * Math.max(10, h - 10);

  return {
    x: Math.random() * (w || 300),
    y: y,
    vx: (Math.random() - 0.4) * 0.35,
    vy: isClearing ? -(0.35 + Math.random() * 0.7) : (Math.random() - 0.5) * 0.35,
    size: 1.2 + Math.random() * 2.2,
    alpha: 0.25 + Math.random() * 0.55,
    hue: isClearing ? (Math.random() > 0.4 ? 172 : 198) : (Math.random() > 0.5 ? 350 : 28)
  };
}

function runSmogLidLoop() {
  const sim = smogLidSim;
  if (!sim.ctx) return;

  const ctx = sim.ctx;
  const w = sim.width;
  const h = sim.height;

  if (w > 0 && h > 0) {
    ctx.clearRect(0, 0, w, h);

    // Smoothly interpolate current lid height towards target
    sim.currentLidRatio += (sim.targetLidRatio - sim.currentLidRatio) * 0.05;
    const lidY = h * sim.currentLidRatio;

    // Draw fluid haze gradient below the lid line
    const hazeGrad = ctx.createLinearGradient(0, lidY, 0, h);
    if (sim.isAirClearing) {
      hazeGrad.addColorStop(0, "rgba(45, 212, 191, 0.03)");
      hazeGrad.addColorStop(1, "rgba(20, 184, 166, 0.12)");
    } else {
      const intensity = Math.min(0.42, 0.16 + (sim.pm25 / 450) * 0.24);
      hazeGrad.addColorStop(0, `rgba(244, 63, 94, ${intensity * 0.6})`);
      hazeGrad.addColorStop(0.5, `rgba(251, 146, 60, ${intensity * 0.8})`);
      hazeGrad.addColorStop(1, `rgba(180, 83, 9, ${intensity})`);
    }
    ctx.fillStyle = hazeGrad;
    ctx.fillRect(0, lidY, w, Math.max(0, h - lidY));

    // Draw warm thermal updraft convection streams when Air Clearing
    if (sim.isAirClearing) {
      ctx.strokeStyle = "rgba(45, 212, 191, 0.16)";
      ctx.lineWidth = 1.5;
      const now = performance.now() * 0.0016;
      for (let c = 1; c <= 4; c++) {
        const cx = (w / 5) * c;
        const wave = Math.sin(now + c) * 6;
        ctx.beginPath();
        ctx.moveTo(cx + wave, h - 8);
        ctx.quadraticCurveTo(cx - wave, (lidY + h) / 2, cx + wave * 0.5, lidY * 0.5);
        ctx.stroke();
      }
    }

    // Update and draw particulates
    const windFactor = (sim.windSpeed || 4.0) * 0.035;
    for (let i = 0; i < sim.particles.length; i++) {
      const p = sim.particles[i];

      // Horizontal drift with live wind
      p.x += p.vx + windFactor;
      if (p.x > w + 6) p.x = -6;
      if (p.x < -6) p.x = w + 6;

      // Vertical drift / thermal dynamics
      p.y += p.vy;

      if (sim.isAirClearing) {
        // Solar warmth lifts particulates upward to disperse
        if (p.y < 8) {
          p.y = h - 6 - Math.random() * 20;
          p.x = Math.random() * w;
        }
      } else {
        // Cool morning air traps particulates below the lid boundary
        if (p.y <= lidY + 2) {
          p.y = lidY + 2;
          p.vy = Math.abs(p.vy) || 0.25;
        }
        if (p.y >= h - 6) {
          p.y = h - 6;
          p.vy = -Math.abs(p.vy) || -0.25;
        }
      }

      // Render particle node
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fillStyle = `hsla(${p.hue}, 85%, 60%, ${p.alpha})`;
      ctx.fill();
    }
  }

  sim.animId = requestAnimationFrame(runSmogLidLoop);
}

function renderSmogLidColumn(plan, telemetry = null) {
  const sec1 = plan.section_1_smog_status || {};
  const currentWx = telemetry?.current_weather || {};
  const currentAq = telemetry?.current_air_quality || {};
  const hourlyAq = telemetry?.hourly_air_quality || {};
  const hourlyWx = telemetry?.hourly_weather || {};

  const windVal = currentWx.wind_speed ?? (parseFloat((sec1.wind_speed || "4.8").replace(/[^\d.]/g, "")) || 4.8);
  const tempVal = currentWx.temperature ?? (parseFloat((sec1.temperature || "22.0").replace(/[^\d.]/g, "")) || 22.0);
  const rawPm25 = currentAq.pm2_5 ?? (parseFloat((sec1.pm2_5_concentration || "142").replace(/[^\d.]/g, "")) || 142.0);

  const now = new Date();
  const currentHour = now.getHours();

  // Hourly forecast lookup if available
  let hourPm25 = rawPm25;
  let hourTemp = tempVal;
  let hourWind = windVal;
  if (Array.isArray(hourlyAq.pm2_5) && hourlyAq.pm2_5[currentHour] !== undefined) {
    hourPm25 = hourlyAq.pm2_5[currentHour];
  }
  if (Array.isArray(hourlyWx.temperature_2m) && hourlyWx.temperature_2m[currentHour] !== undefined) {
    hourTemp = hourlyWx.temperature_2m[currentHour];
  }
  if (Array.isArray(hourlyWx.wind_speed_10m) && hourlyWx.wind_speed_10m[currentHour] !== undefined) {
    hourWind = hourlyWx.wind_speed_10m[currentHour];
  }

  // Atmospheric Inversion Boundary Physics:
  // Inversion lifts when afternoon solar warming expands the boundary mixing layer (typically 12:00 PM – 3:30 PM),
  // or when dispersing wind >= 6 km/h combined with lower PM2.5 < 75 µg/m³.
  // Cool morning/evening air with low wind traps the lid near ground level.
  const isSolarMixingHour = currentHour >= 12 && currentHour < 16;
  const isAirClearing = isSolarMixingHour || (hourTemp >= 24.0 && hourWind >= 6.0 && hourPm25 < 75.0);

  const lidLine = document.getElementById("smogLidLine");
  const hazeLayer = document.getElementById("smogHazeLayer");
  const statusBadge = document.getElementById("smogLidStatusBadge");
  const altitudeLabel = document.getElementById("lidAltitudeLabel");
  const windowPill = document.getElementById("smogLidWindowPill");
  const convectionArrows = document.getElementById("convectionArrows");

  // Extract clean safe window hours string (e.g. "12:00 PM – 3:30 PM")
  const rawWindow = sec1.safe_outdoor_windows || plan.diurnal_windows?.safe_outdoor_windows || "12:00 PM – 3:30 PM";
  const safeWindowClean = rawWindow.split("(")[0].trim() || "12:00 PM – 3:30 PM";

  if (windowPill) {
    windowPill.textContent = safeWindowClean;
  }

  // Update Canvas Simulation state
  if (!smogLidSim.canvas) {
    initSmogLidCanvas();
  }
  smogLidSim.isAirClearing = isAirClearing;
  smogLidSim.windSpeed = hourWind;
  smogLidSim.temperature = hourTemp;
  smogLidSim.pm25 = hourPm25;
  smogLidSim.targetLidRatio = isAirClearing ? 0.25 : 0.72; // 0.25 from top (bottom 75%) vs 0.72 (bottom 28%)

  // Minimal Status Badge: strictly 'Lid Trapped' vs 'Air Clearing'
  if (isAirClearing) {
    if (statusBadge) {
      statusBadge.textContent = "Air Clearing";
      statusBadge.className = "px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30 transition shadow-sm";
    }
    if (lidLine) {
      lidLine.style.bottom = "75%";
      lidLine.className = "smog-lid-line smog-lid-lifted pointer-events-none";
    }
    if (hazeLayer) {
      hazeLayer.style.height = "75%";
      hazeLayer.className = "smog-haze-layer smog-haze-lifted pointer-events-none";
    }
    if (altitudeLabel) {
      altitudeLabel.textContent = "Lid · 950m";
      altitudeLabel.className = "absolute right-3 -top-5 text-[9px] font-mono font-bold uppercase tracking-wider text-teal-300 bg-slate-900/90 px-1.5 py-0.5 rounded border border-teal-500/30 shadow-sm";
    }
    if (convectionArrows) {
      convectionArrows.classList.remove("hidden");
    }
  } else {
    if (statusBadge) {
      statusBadge.textContent = "Lid Trapped";
      statusBadge.className = "px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30 transition shadow-sm";
    }
    if (lidLine) {
      lidLine.style.bottom = "28%";
      lidLine.className = "smog-lid-line pointer-events-none";
    }
    if (hazeLayer) {
      hazeLayer.style.height = "28%";
      hazeLayer.className = "smog-haze-layer pointer-events-none";
    }
    if (altitudeLabel) {
      altitudeLabel.textContent = "Lid · 220m";
      altitudeLabel.className = "absolute right-3 -top-5 text-[9px] font-mono font-bold uppercase tracking-wider text-rose-300 bg-slate-900/90 px-1.5 py-0.5 rounded border border-rose-500/30 shadow-sm";
    }
    if (convectionArrows) {
      convectionArrows.classList.add("hidden");
    }
  }
}

// 4. Render Focused Action Card
function renderActionCard(plan) {
  const sec3 = plan.section_3_indoor_air_quality || {};
  const badge = document.getElementById("actionBadge");
  const heading = document.getElementById("actionHeading");
  const desc = document.getElementById("actionDescription");
  const svg = document.getElementById("actionSvgIllustration");

  const btnIndoor = document.getElementById("btnActionIndoor");
  const btnTransit = document.getElementById("btnActionTransit");

  if (currentActionMode === "indoor") {
    if (btnIndoor) btnIndoor.className = "px-2.5 py-1 rounded-md bg-teal-500 text-slate-950 font-bold transition";
    if (btnTransit) btnTransit.className = "px-2.5 py-1 rounded-md text-slate-400 hover:text-white transition";

    if (badge) badge.textContent = "Smart Filtration & Sealing";
    if (heading) heading.textContent = "Seal Windows & Run HEPA / C-R Filter";
    
    const rule = sec3.seal_vs_ventilate_rule || "";
    if (desc) {
      if (rule.includes("CRITICAL HOTSPOT OVERRIDE")) {
        desc.textContent = "Nearby combustion smoke detected! Keep all exterior windows latched. Run bedroom filtration on high.";
      } else if (rule.includes("CROSS-VENTILATION FLUSH")) {
        desc.textContent = "Midday solar mixing is active. Open opposite windows for a brisk 15-minute flush (12:30–2:30 PM), then re-seal.";
      } else {
        desc.textContent = "Keep exterior windows latched through morning and evening inversion traps. Run indoor air filtration in sleeping areas.";
      }
    }

    if (svg) {
      svg.innerHTML = `
        <rect x="55" y="30" width="50" height="70" rx="10" fill="#0f172a" stroke="#2dd4bf" stroke-width="2" />
        <line x1="65" y1="50" x2="95" y2="50" stroke="#334155" stroke-width="2" stroke-linecap="round" />
        <line x1="65" y1="60" x2="95" y2="60" stroke="#334155" stroke-width="2" stroke-linecap="round" />
        <line x1="65" y1="70" x2="95" y2="70" stroke="#334155" stroke-width="2" stroke-linecap="round" />
        <line x1="65" y1="80" x2="95" y2="80" stroke="#334155" stroke-width="2" stroke-linecap="round" />
        <circle cx="20" cy="50" r="3" fill="#fb7185" class="dust-particle" />
        <circle cx="35" cy="70" r="2.5" fill="#f43f5e" class="dust-particle" style="animation-delay: 1.2s;" />
        <circle cx="28" cy="85" r="2" fill="#fb923c" class="dust-particle" style="animation-delay: 2.1s;" />
        <path d="M 110,45 C 130,40 140,55 155,50" fill="none" stroke="#2dd4bf" stroke-width="3" stroke-linecap="round" class="animate-breeze-1" />
        <path d="M 110,65 C 128,60 138,75 155,70" fill="none" stroke="#38bdf8" stroke-width="2.5" stroke-linecap="round" class="animate-breeze-2" />
        <path d="M 110,85 C 125,80 142,90 155,85" fill="none" stroke="#2dd4bf" stroke-width="3" stroke-linecap="round" class="animate-breeze-3" />
        <circle cx="80" cy="40" r="3" fill="#10b981" />
      `;
    }
  } else {
    if (btnIndoor) btnIndoor.className = "px-2.5 py-1 rounded-md text-slate-400 hover:text-white transition";
    if (btnTransit) btnTransit.className = "px-2.5 py-1 rounded-md bg-teal-500 text-slate-950 font-bold transition";

    if (badge) badge.textContent = "Commute & Exposure Shield";
    if (heading) heading.textContent = "Shift to Electric Metro / Rail";
    if (desc) {
      desc.textContent = "Avoid trapped roadside diesel exhaust plumes by substituting open 2-wheelers or solo car trips with enclosed electric transit.";
    }

    if (svg) {
      svg.innerHTML = `
        <rect x="25" y="45" width="110" height="42" rx="12" fill="#0f172a" stroke="#2dd4bf" stroke-width="2" />
        <rect x="35" y="55" width="22" height="18" rx="4" fill="#1e293b" />
        <rect x="68" y="55" width="22" height="18" rx="4" fill="#1e293b" />
        <rect x="101" y="55" width="22" height="18" rx="4" fill="#38bdf8" opacity="0.6" />
        <circle cx="128" cy="76" r="3" fill="#facc15" />
        <path d="M 15,60 L 5,60" stroke="#2dd4bf" stroke-width="2" stroke-linecap="round" class="animate-breeze-1" />
        <path d="M 20,72 L 2,72" stroke="#38bdf8" stroke-width="2" stroke-linecap="round" class="animate-breeze-2" />
        <line x1="0" y1="95" x2="160" y2="95" stroke="#334155" stroke-width="3" />
        <line x1="20" y1="95" x2="15" y2="105" stroke="#475569" stroke-width="2" />
        <line x1="60" y1="95" x2="55" y2="105" stroke="#475569" stroke-width="2" />
        <line x1="100" y1="95" x2="95" y2="105" stroke="#475569" stroke-width="2" />
        <line x1="140" y1="95" x2="135" y2="105" stroke="#475569" stroke-width="2" />
      `;
    }
  }

  const careKids = document.getElementById("careKids");
  if (careKids) careKids.textContent = "Indoor play; airtight pediatric N95 if outdoors";

  const careElderly = document.getElementById("careElderly");
  if (careElderly) careElderly.textContent = "Midday walks only; hydrate & monitor BP";

  const careAsthma = document.getElementById("careAsthma");
  if (careAsthma) careAsthma.textContent = "Keep rescue inhaler close; haven < 15 µg/m³";
}

function switchActionMode(mode) {
  currentActionMode = mode;
  if (currentPlanData) {
    renderActionCard(currentPlanData);
  }
}

// 5. Interactive Habit Toggles with Deterministic Calculations
function getActiveHabitToggles() {
  return {
    delay_walk: document.getElementById("toggleDelayWalk")?.checked ?? true,
    wear_n95: document.getElementById("toggleN95")?.checked ?? true,
    seal_bedroom: document.getElementById("toggleSealBedroom")?.checked ?? true,
    metro_transit: document.getElementById("toggleMetro")?.checked ?? true
  };
}

function handleHabitToggle() {
  calculateAndRenderImpacts();
}

function calculateAndRenderImpacts() {
  const sec1 = currentPlanData?.section_1_smog_status || {};
  const rawPm25 = parseFloat((sec1.pm2_5_concentration || "142").replace(/[^\d.]/g, "")) || 142.0;
  const toggles = getActiveHabitToggles();

  // Deterministic Mathematical Formula matching impact-quantifier:
  // 1. Walk: Inversion peak ~1.4x vs midday ~0.45x (or indoor 15 µg/m3 if vulnerable)
  const isVulnerable = true;
  const cMorning = rawPm25 * 1.4;
  const cMidday = isVulnerable && rawPm25 > 60 ? 15.0 : rawPm25 * 0.45;
  const deltaWalk = toggles.delay_walk ? Math.max(0, (cMorning - cMidday) * 1.0 * 1.0) : 0;

  // 2. N95 Mask: 95% efficiency on 1h commute
  const deltaN95 = toggles.wear_n95 ? rawPm25 * 1.0 * 1.0 * 0.95 : 0;

  // 3. Bedroom Safe Haven: 8 hours sleep at 0.45 m3/hr (unfiltered 0.7*pm25 vs filtered <=12)
  const cUnfiltered = rawPm25 * 0.70;
  const cFiltered = Math.min(12.0, rawPm25 * 0.15);
  const deltaBedroom = toggles.seal_bedroom ? Math.max(0, (cUnfiltered - cFiltered) * 3.6) : 0;

  // 4. Metro Transit: Avoids roadside plume (~25% pm25) + cuts tailpipe CO2e
  const deltaTransitPm25 = toggles.metro_transit ? Math.min(40.0, rawPm25 * 0.25) : 0;
  const deltaCo2 = toggles.metro_transit ? 2.2 : 0.0;

  const totalPm25Saved = Math.round(deltaWalk + deltaN95 + deltaBedroom + deltaTransitPm25);
  const cigarettesAvoided = (totalPm25Saved / 22.0).toFixed(1);

  // Baseline estimation
  const baselineDose = Math.max(totalPm25Saved + 15, Math.round((0.7 * rawPm25 * 0.5 * 14) + (cMorning * 1.0) + (rawPm25 * 1.0) + (cUnfiltered * 3.6)));
  const reductionPercent = Math.min(95, Math.round((totalPm25Saved / baselineDose) * 100));

  // Animate counters smoothly from current displayed value
  const pm25SavedEl = document.getElementById("impactPm25Saved");
  const startPm25 = parseFloat(pm25SavedEl?.textContent || "0") || 0;
  if (pm25SavedEl) animateCount(pm25SavedEl, startPm25, totalPm25Saved, 550);

  const cigsEl = document.getElementById("impactCigsSaved");
  const startCigs = parseFloat(cigsEl?.textContent || "0") || 0;
  if (cigsEl) animateCount(cigsEl, startCigs, parseFloat(cigarettesAvoided), 550);

  const co2El = document.getElementById("impactCo2Saved");
  const startCo2 = parseFloat(co2El?.textContent || "0") || 0;
  if (co2El) animateCount(co2El, startCo2, deltaCo2, 550);

  const percentEl = document.getElementById("impactReductionPercent");
  if (percentEl) percentEl.textContent = `${reductionPercent}% dose reduction today`;

  // Update action caption numbers
  const cWalk = document.getElementById("caption-delay-walk");
  if (cWalk) cWalk.textContent = `Avoids morning inversion (+${Math.round(deltaWalk)} µg saved)`;

  const cN95 = document.getElementById("caption-wear-n95");
  if (cN95) cN95.textContent = `95% filtration efficiency (+${Math.round(deltaN95)} µg saved)`;

  const cBed = document.getElementById("caption-seal-bedroom");
  if (cBed) cBed.textContent = `Continuous 8h sleep haven (+${Math.round(deltaBedroom)} µg saved)`;

  const cMetro = document.getElementById("caption-metro-transit");
  if (cMetro) cMetro.textContent = `Bypasses roadside diesel (+${deltaCo2.toFixed(1)} kg CO₂e)`;

  // Async sync with /api/compute-impact for auditing
  fetch("/api/compute-impact", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      pm25: rawPm25,
      commute_mode: "Motorcycle / Open 2-Wheeler",
      commute_distance_km: 12.0,
      has_children: true,
      has_elderly: true,
      has_respiratory: true,
      toggles: toggles
    })
  }).catch(() => null);
}

// Count-up Number Animation Helper
function animateCount(element, start, end, duration, prefix = "", suffix = "") {
  if (!element) return;
  const isFloat = end % 1 !== 0;
  const startTime = performance.now();

  function update(currentTime) {
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const easeOut = 1 - Math.pow(1 - progress, 3);
    const current = start + (end - start) * easeOut;

    element.textContent = prefix + (isFloat ? current.toFixed(1) : Math.round(current)) + suffix;

    if (progress < 1) {
      requestAnimationFrame(update);
    } else {
      element.textContent = prefix + (isFloat ? end.toFixed(1) : end) + suffix;
    }
  }

  requestAnimationFrame(update);
}

// Community Hotspot Banner
function renderHotspotBanner(reports) {
  const banner = document.getElementById("hotspotBanner");
  const text = document.getElementById("hotspotBannerText");
  if (!banner || !text) return;

  if (reports && reports.length > 0) {
    const top = reports[0];
    banner.classList.remove("hidden");
    text.textContent = `${top.incident_type} in ${top.neighborhood} (${top.severity} severity). Keep windows strictly latched!`;
  } else {
    banner.classList.add("hidden");
  }
}

function dismissHotspotBanner() {
  const banner = document.getElementById("hotspotBanner");
  if (banner) banner.classList.add("hidden");
}

// Hotspot Modal
function openReportModal() {
  const reportCity = document.getElementById("reportCity");
  if (reportCity) reportCity.value = currentCity;
  const modal = document.getElementById("reportModal");
  if (modal) modal.classList.remove("hidden");
}

function closeReportModal() {
  const modal = document.getElementById("reportModal");
  if (modal) modal.classList.add("hidden");
}

async function submitHotspotReport(e) {
  e.preventDefault();
  const btn = document.getElementById("btnSubmitReport");
  if (btn) btn.disabled = true;

  const payload = {
    city: document.getElementById("reportCity").value.trim(),
    neighborhood: document.getElementById("reportNeighborhood").value.trim(),
    incident_type: document.getElementById("reportType").value,
    severity: document.getElementById("reportSeverity").value,
    description: document.getElementById("reportDesc").value.trim()
  };

  try {
    const res = await fetch("/api/reports", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    if (res.ok) {
      alert("Hotspot reported! Active for 4 hours to protect neighbors.");
      closeReportModal();
      document.getElementById("reportDesc").value = "";
      document.getElementById("reportNeighborhood").value = "";
      loadDataForCity(payload.city);
    } else {
      const err = await res.json();
      alert(`Could not record report: ${err.detail || "Server error"}`);
    }
  } catch (err) {
    console.error(err);
    alert("Network error reporting hotspot.");
  } finally {
    if (btn) btn.disabled = false;
  }
}

// Fallback City Dataset (Instant load & offline resilience)
function getFallbackCityData(city) {
  const cityConfigs = {
    "Kolkata": { pm25: "142 µg/m³", pm10: "168 µg/m³", aqi: 195, temp: "22 °C", wind: "4.8 km/h" },
    "Delhi": { pm25: "285 µg/m³", pm10: "340 µg/m³", aqi: 335, temp: "18 °C", wind: "2.4 km/h" },
    "Mumbai": { pm25: "88 µg/m³", pm10: "115 µg/m³", aqi: 142, temp: "28 °C", wind: "9.2 km/h" },
    "Bengaluru": { pm25: "52 µg/m³", pm10: "68 µg/m³", aqi: 105, temp: "24 °C", wind: "8.5 km/h" },
    "Lahore": { pm25: "310 µg/m³", pm10: "385 µg/m³", aqi: 360, temp: "17 °C", wind: "2.1 km/h" }
  };
  const cfg = cityConfigs[city] || cityConfigs["Kolkata"];
  const basePm25 = parseFloat(cfg.pm25);
  const baseTemp = parseFloat(cfg.temp);
  const baseWind = parseFloat(cfg.wind);

  // 24-hour diurnal curve multipliers: morning trap vs midday solar mixing
  const hourlyPm25 = [
    basePm25 * 1.2, basePm25 * 1.3, basePm25 * 1.45, basePm25 * 1.6, basePm25 * 1.8, basePm25 * 1.9,
    basePm25 * 1.7, basePm25 * 1.4, basePm25 * 1.1, basePm25 * 0.8, basePm25 * 0.55, basePm25 * 0.4,
    basePm25 * 0.35, basePm25 * 0.38, basePm25 * 0.42, basePm25 * 0.5, basePm25 * 0.7, basePm25 * 0.95,
    basePm25 * 1.25, basePm25 * 1.45, basePm25 * 1.55, basePm25 * 1.5, basePm25 * 1.35, basePm25 * 1.25
  ];
  const hourlyTemp = [
    baseTemp - 4, baseTemp - 4.5, baseTemp - 5, baseTemp - 5.5, baseTemp - 6, baseTemp - 5.8,
    baseTemp - 4.5, baseTemp - 2.5, baseTemp, baseTemp + 2.5, baseTemp + 4.5, baseTemp + 5.5,
    baseTemp + 6, baseTemp + 5.5, baseTemp + 4, baseTemp + 2.5, baseTemp + 1, baseTemp - 0.5,
    baseTemp - 1.5, baseTemp - 2.5, baseTemp - 3, baseTemp - 3.2, baseTemp - 3.5, baseTemp - 3.8
  ];
  const hourlyWind = [
    baseWind * 0.7, baseWind * 0.6, baseWind * 0.5, baseWind * 0.45, baseWind * 0.4, baseWind * 0.45,
    baseWind * 0.6, baseWind * 0.8, baseWind * 1.1, baseWind * 1.4, baseWind * 1.7, baseWind * 1.9,
    baseWind * 2.0, baseWind * 1.8, baseWind * 1.6, baseWind * 1.3, baseWind * 1.0, baseWind * 0.8,
    baseWind * 0.7, baseWind * 0.65, baseWind * 0.6, baseWind * 0.55, baseWind * 0.6, baseWind * 0.65
  ];

  return {
    telemetry: {
      location: { query_name: city },
      current_air_quality: { pm2_5: basePm25, pm10: parseFloat(cfg.pm10), us_aqi: cfg.aqi },
      current_weather: { temperature: baseTemp, wind_speed: baseWind },
      hourly_air_quality: { pm2_5: hourlyPm25 },
      hourly_weather: { temperature_2m: hourlyTemp, wind_speed_10m: hourlyWind }
    },
    plan: {
      telemetry_type: "[MODEL ESTIMATE / FORECAST]",
      section_1_smog_status: {
        us_aqi: cfg.aqi,
        pm2_5_concentration: cfg.pm25,
        pm10_concentration: cfg.pm10,
        temperature: cfg.temp,
        wind_speed: cfg.wind,
        safe_outdoor_windows: "12:00 PM – 3:30 PM (Midday Solar Mixing)",
        hazard_windows: "05:00 AM – 09:30 AM & 05:30 PM – 09:00 PM"
      },
      section_3_indoor_air_quality: {
        seal_vs_ventilate_rule: "KEEP SEALED during dawn, morning, and evening inversion hours. Cross-ventilate for a brief 15-minute window between 12:30 PM and 2:30 PM only."
      }
    }
  };
}

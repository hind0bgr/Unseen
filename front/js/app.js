/**
 * Unseen — University Project — app.js
 * Leaflet.js + Chart.js dynamic dashboard integration
 * Spanish UI / Responsive, modular, and fully documented
 */

// --- 1. MOCK DATA FALLBACKS ---
// Used if API endpoints fail or are not yet implemented
const MOCK_DATA = {
  KEN: {
    type: "FeatureCollection",
    features: [
      {
        type: "Feature",
        properties: {
          name: "Turkana",
          brecha: 78.4,
          pobreza: 82.1,
          ayuda: 15.2,
          population: "926,976",
          ngos: 12,
          notes: "Norte árido. Alta vulnerabilidad climática y pastoril, con desajuste crítico entre necesidades urgentes y cobertura logística."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[34.0, 4.5], [36.5, 4.5], [36.5, 2.0], [34.0, 2.0], [34.0, 4.5]]]
        }
      },
      {
        type: "Feature",
        properties: {
          name: "Marsabit",
          brecha: 69.1,
          pobreza: 75.4,
          ayuda: 18.5,
          population: "459,785",
          ngos: 8,
          notes: "Inseguridad alimentaria persistente. Baja densidad de ONG y fondos dispersos en un territorio vasto."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[36.5, 4.5], [39.0, 4.5], [39.0, 2.0], [36.5, 2.0], [36.5, 4.5]]]
        }
      },
      {
        type: "Feature",
        properties: {
          name: "Wajir",
          brecha: 62.3,
          pobreza: 71.2,
          ayuda: 22.1,
          population: "781,263",
          ngos: 9,
          notes: "Brecha moderada-alta. Respuesta humanitaria intermitente supeditada a crisis estacionales de sequía."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[39.0, 3.5], [41.5, 3.5], [41.5, 1.0], [39.0, 1.0], [39.0, 3.5]]]
        }
      },
      {
        type: "Feature",
        properties: {
          name: "Mandera",
          brecha: 71.8,
          pobreza: 79.8,
          ayuda: 19.3,
          population: "867,457",
          ngos: 7,
          notes: "Zona fronteriza de alto riesgo. Acceso restringido por seguridad, catalogada como desierto de ayuda crítico."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[39.8, 4.2], [41.9, 4.2], [41.9, 3.5], [39.8, 3.5], [39.8, 4.2]]]
        }
      },
      {
        type: "Feature",
        properties: {
          name: "Nairobi",
          brecha: 12.5,
          pobreza: 21.0,
          ayuda: 89.0,
          population: "4,397,073",
          ngos: 54,
          notes: "Imán de ayuda. Centro logístico nacional e internacional con alta concentración de oficinas y proyectos."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[36.6, -1.1], [37.1, -1.1], [37.1, -1.5], [36.6, -1.5], [36.6, -1.1]]]
        }
      },
      {
        type: "Feature",
        properties: {
          name: "Mombasa",
          brecha: 24.1,
          pobreza: 32.5,
          ayuda: 64.2,
          population: "1,208,333",
          ngos: 26,
          notes: "Nodo portuario y urbano con equilibrio relativo y cobertura de ayuda estable."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[39.5, -3.9], [40.0, -3.9], [40.0, -4.3], [39.5, -4.3], [39.5, -3.9]]]
        }
      }
    ]
  },
  SDN: {
    type: "FeatureCollection",
    features: [
      {
        type: "Feature",
        properties: {
          name: "Darfur del Norte",
          indice: 89.2,
          necesidad: 92.4,
          conflicto: 88.0,
          presencia: 14.0,
          population: "2,450,000",
          ngos: 6,
          notes: "Crisis extrema de protección y seguridad alimentaria. Barreras severas de acceso humanitario."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[22.0, 20.0], [26.5, 20.0], [26.5, 13.5], [22.0, 13.5], [22.0, 20.0]]]
        }
      },
      {
        type: "Feature",
        properties: {
          name: "Darfur del Sur",
          indice: 86.5,
          necesidad: 88.1,
          conflicto: 84.5,
          presencia: 16.0,
          population: "3,100,000",
          ngos: 8,
          notes: "Alta tasa de desplazados internos (IDPs) con ayuda muy fragmentada y brecha crítica de suministros."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[23.0, 13.5], [26.5, 13.5], [26.5, 9.5], [23.0, 9.5], [23.0, 13.5]]]
        }
      },
      {
        type: "Feature",
        properties: {
          name: "Kordofán del Sur",
          indice: 78.9,
          necesidad: 81.0,
          conflicto: 79.5,
          presencia: 11.0,
          population: "1,350,000",
          ngos: 5,
          notes: "Zonas en conflicto activo con aislamiento territorial severo y falta de cobertura médica."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[27.0, 12.5], [31.0, 12.5], [31.0, 9.5], [27.0, 9.5], [27.0, 12.5]]]
        }
      },
      {
        type: "Feature",
        properties: {
          name: "Jartum",
          indice: 62.4,
          necesidad: 58.0,
          conflicto: 91.0,
          presencia: 42.0,
          population: "5,800,000",
          ngos: 32,
          notes: "Capital con conflicto de alta intensidad pero mayor concentración histórica de recursos iniciales."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[31.5, 16.5], [33.5, 16.5], [33.5, 14.5], [31.5, 14.5], [31.5, 16.5]]]
        }
      },
      {
        type: "Feature",
        properties: {
          name: "Mar Rojo (Red Sea)",
          indice: 45.1,
          necesidad: 48.3,
          conflicto: 22.0,
          presencia: 24.0,
          population: "1,600,000",
          ngos: 15,
          notes: "Nodo de recepción portuaria en Port Sudan. Nivel de ayuda moderado, menor violencia armada directa."
        },
        geometry: {
          type: "Polygon",
          coordinates: [[[35.0, 22.0], [38.5, 22.0], [38.5, 17.5], [35.0, 17.5], [35.0, 22.0]]]
        }
      }
    ]
  }
};

// --- 2. APPLICATION STATE ---
const state = {
  currentCountry: "KEN", // "KEN" o "SDN"
  activeLayer: "pobreza", // KEN: brecha, pobreza, ayuda | SDN: indice, necesidad, conflicto, presencia
  currentData: null,
  datosReales: false, // true si los datos vienen de la API, false si son los de ejemplo
  selectedFeature: null,
  map: null,
  geoJsonLayer: null,
  chart: null,
  viewpoints: {
    KEN: { center: [1.2921, 37.8219], zoom: 6 },
    SDN: { center: [15.5007, 30.2176], zoom: 5 }
  }
};

// --- 3. MAP INITIALIZATION ---
function initMap() {
  state.map = L.map("map", {
    zoomControl: true,
    minZoom: 4,
    maxZoom: 11,
    attributionControl: false
  }).setView(state.viewpoints.KEN.center, state.viewpoints.KEN.zoom);

  // CartoDB Positron Basemap (Clean light theme)
  L.tileLayer("https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png", {
    subdomains: "abcd",
    maxZoom: 20
  }).addTo(state.map);

  L.control.attribution({
    position: "bottomleft",
    prefix: '<a href="https://leafletjs.com">Leaflet</a> | &copy; CartoDB Positron'
  }).addTo(state.map);
}

// --- 4. COLOR SCALE LOGIC ---
// Colors tailored to context (Red for forgotten/crisis, Blue for aid magnets, Gray for balance)
function getColor(value, layerType) {
  if (layerType === "ayuda" || layerType === "presencia") {
    // For Aid/NGOs: Higher values = More Aid (Blue "Magnet")
    return value > 75 ? "#1d4ed8" :
           value > 50 ? "#3b82f6" :
           value > 30 ? "#60a5fa" :
           value > 15 ? "#93c5fd" :
           value > 5  ? "#cbd5e1" : "#94a3b8";
  } else {
    // For Gaps, Poverty, Conflict, Need: Higher values = More Critical (Red "Forgotten crisis")
    return value > 75 ? "#dc2626" :
           value > 60 ? "#ef4444" :
           value > 45 ? "#f97316" :
           value > 30 ? "#f59e0b" :
           value > 15 ? "#e2e8f0" : "#94a3b8";
  }
}

// null = todavía no tenemos el dato (no es lo mismo que 0)
function tieneDato(valor) {
  return valor !== null && valor !== undefined;
}

function mostrarValor(valor, sufijo = "") {
  return tieneDato(valor) ? `${valor}${sufijo}` : "sin datos";
}

// La pobreza es un rango 0-100 entre regiones, no un porcentaje de personas
function unidadCapa(layerType) {
  return layerType === "pobreza" ? " / 100" : "%";
}

// --- 5. DATA FETCHING & API INTERFACE ---
function updateDataSourceBadge(isLive) {
  const badge = document.getElementById("data-source-badge");
  const dot = document.getElementById("data-source-dot");
  const text = document.getElementById("data-source-text");
  if (!badge || !dot || !text) return;

  if (isLive) {
    badge.className = "inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-semibold rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200/80";
    dot.className = "w-2 h-2 rounded-full bg-emerald-500";
    text.textContent = "API en vivo";
  } else {
    badge.className = "inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-semibold rounded-full bg-amber-50 text-amber-700 border border-amber-200/80";
    dot.className = "w-2 h-2 rounded-full bg-amber-500";
    text.textContent = "Datos de ejemplo";
  }
}

async function fetchCountryData(countryCode) {
  const url = `/api/gap?country=${countryCode}`;
  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
    const data = await response.json();
    state.datosReales = true;
    updateDataSourceBadge(true);
    return data;
  } catch (err) {
    console.warn(`API /api/gap indisponible para ${countryCode}, usando datos locales de respaldo:`, err);
    state.datosReales = false;
    updateDataSourceBadge(false);
    // Fallback directly to simulated mock payload
    return MOCK_DATA[countryCode];
  }
}

// --- 6. KPI UPDATE LOGIC ---
function updateKPIs(data, countryCode) {
  const features = data.features;
  if (!features || features.length === 0) return;

  if (countryCode === "KEN") {
    // Solo contamos las regiones que tienen el dato; si ninguna lo tiene, "sin datos"
    const conBrecha = features.filter(f => tieneDato(f.properties.brecha));
    const conOngs = features.filter(f => tieneDato(f.properties.ngos));
    const avgGap = conBrecha.length ? (conBrecha.reduce((sum, f) => sum + f.properties.brecha, 0) / conBrecha.length).toFixed(1) : null;
    const affectedPop = state.datosReales ? null : "3.8M"; // 3.8M es un valor de ejemplo
    const criticalCount = conBrecha.length ? `${conBrecha.filter(f => f.properties.brecha > 60).length} / ${features.length}` : null;
    const totalNGOs = conOngs.length ? conOngs.reduce((sum, f) => sum + f.properties.ngos, 0) : null;

    setKPI(1, "Brecha Promedio", mostrarValor(avgGap, "%"), "Prioridad alta", "text-red-600");
    setKPI(2, "Población Afectada", mostrarValor(affectedPop), "En zonas críticas", "text-slate-500");
    setKPI(3, "Regiones Críticas", mostrarValor(criticalCount), "Desiertos de ayuda", "text-amber-600");
    setKPI(4, "ONGs Activas", mostrarValor(totalNGOs), "Registradas en mapa", "text-indigo-600");
  } else if (countryCode === "SDN") {
    const avgCrisis = (features.reduce((sum, f) => sum + (f.properties.indice || 0), 0) / features.length).toFixed(1);
    const totalPop = "14.3M"; // Personas en necesidad (PIN) est.
    const criticalCount = features.filter(f => f.properties.indice > 75).length;
    const totalNGOs = features.reduce((sum, f) => sum + (f.properties.ngos || 0), 0);

    setKPI(1, "Índice Crisis", `${avgCrisis}/100`, "Severidad crítica", "text-red-600");
    setKPI(2, "Necesidad (PIN)", totalPop, "Población objetivo", "text-amber-600");
    setKPI(3, "Estados Críticos", `${criticalCount} / ${features.length}`, "Conflicto severo", "text-red-500");
    setKPI(4, "ONGs Reportadas", `${totalNGOs}`, "Capacidad de respuesta", "text-blue-600");
  }
}

function setKPI(id, label, value, sub, subColorClass) {
  document.getElementById(`kpi-label-${id}`).textContent = label;
  document.getElementById(`kpi-value-${id}`).textContent = value;
  const subEl = document.getElementById(`kpi-sub-${id}`);
  subEl.textContent = sub;
  subEl.className = `text-[10px] font-medium mt-0.5 ${subColorClass}`;
}

// --- 7. CHART.JS SUMMARY RENDER ---
function renderSummaryChart(data, countryCode, activeLayer) {
  const ctx = document.getElementById("chart-summary").getContext("2d");
  
  if (state.chart) {
    state.chart.destroy();
  }

  const features = data.features;

  if (countryCode === "KEN") {
    // Kenia: Comparativa Pobreza vs Ayuda por región
    document.getElementById("chart-title").textContent = "Pobreza vs Ayuda (% Regional)";
    const labels = features.map(f => f.properties.name);
    const povertyData = features.map(f => f.properties.pobreza);
    const aidData = features.map(f => f.properties.ayuda);

    state.chart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: labels,
        datasets: [
          {
            label: "Pobreza / Vulnerabilidad",
            data: povertyData,
            backgroundColor: "rgba(239, 68, 68, 0.75)",
            borderColor: "rgb(220, 38, 38)",
            borderWidth: 1,
            borderRadius: 4
          },
          {
            label: "Ayuda Recibida",
            data: aidData,
            backgroundColor: "rgba(59, 130, 246, 0.75)",
            borderColor: "rgb(37, 99, 235)",
            borderWidth: 1,
            borderRadius: 4
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: "top",
            labels: { boxWidth: 10, font: { size: 9, family: "Inter" } }
          },
          tooltip: {
            callbacks: { label: (ctx) => `${ctx.dataset.label}: ${ctx.raw}%` }
          }
        },
        scales: {
          x: { grid: { display: false }, ticks: { font: { size: 9, family: "Inter" } } },
          y: { beginAtZero: true, max: 100, ticks: { font: { size: 8, family: "Inter" } } }
        }
      }
    });

  } else if (countryCode === "SDN") {
    // Sudán: Top Regiones Olvidadas (Mayor Índice de Crisis)
    document.getElementById("chart-title").textContent = "Estados más Afectados (Índice)";
    
    // Ordenar de mayor a menor según el indicador activo
    const sortedFeatures = [...features].sort((a, b) => {
      const valA = a.properties[activeLayer] || a.properties.indice || 0;
      const valB = b.properties[activeLayer] || b.properties.indice || 0;
      return valB - valA;
    }).slice(0, 5);

    const labels = sortedFeatures.map(f => f.properties.name);
    const values = sortedFeatures.map(f => f.properties[activeLayer] || f.properties.indice || 0);

    state.chart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: labels,
        datasets: [{
          label: "Severidad / Índice",
          data: values,
          backgroundColor: "rgba(220, 38, 38, 0.75)",
          borderColor: "rgb(185, 28, 28)",
          borderWidth: 1,
          borderRadius: 4
        }]
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: { label: (ctx) => `Índice: ${ctx.raw}` }
          }
        },
        scales: {
          x: { beginAtZero: true, max: 100, ticks: { font: { size: 8, family: "Inter" } } },
          y: { grid: { display: false }, ticks: { font: { size: 9, family: "Inter" } } }
        }
      }
    });
  }
}

// --- 8. REGION DETAIL BOX UPDATE ---
function showRegionDetail(properties, layerType) {
  document.getElementById("detail-placeholder").classList.add("hidden");
  const content = document.getElementById("detail-content");
  content.classList.remove("hidden");

  document.getElementById("detail-region-name").textContent = properties.name;

  let val = properties[layerType];
  let labelText = layerType.charAt(0).toUpperCase() + layerType.slice(1);
  let badgeText = "Normal";
  let badgeClass = "bg-slate-100 text-slate-700";

  // Determinar severidad de la zona
  if (!tieneDato(val)) {
    badgeText = "Sin datos";
  } else if (layerType === "ayuda" || layerType === "presencia") {
    if (val > 60) {
      badgeText = "Imán de ayuda";
      badgeClass = "bg-blue-100 text-blue-700 font-bold";
    } else if (val < 25) {
      badgeText = "Déficit crítico";
      badgeClass = "bg-red-100 text-red-700 font-bold";
    }
  } else {
    if (val > 70) {
      badgeText = "Crítico / Desierto";
      badgeClass = "bg-red-100 text-red-700 font-bold";
    } else if (val > 45) {
      badgeText = "Severidad media";
      badgeClass = "bg-amber-100 text-amber-700 font-bold";
    }
  }

  const badgeEl = document.getElementById("detail-badge");
  badgeEl.textContent = badgeText;
  badgeEl.className = `text-[10px] font-semibold px-2 py-0.5 rounded-full ${badgeClass}`;

  // Rellenar indicadores
  document.getElementById("detail-indicator").textContent = mostrarValor(val, unidadCapa(layerType));
  document.getElementById("detail-population").textContent = mostrarValor(properties.population);

  // Sudán (ejemplo) usa "indice"; Kenia usa "brecha"
  const gapValue = tieneDato(properties.indice) ? `${properties.indice}% (Crisis)` : mostrarValor(properties.brecha, "%");
  document.getElementById("detail-gap").textContent = gapValue;
  document.getElementById("detail-ngos").textContent = tieneDato(properties.ngos) ? `${properties.ngos} registradas` : "sin datos";
  document.getElementById("detail-notes").textContent = properties.notes || "Sin observaciones específicas registradas.";
}

function clearRegionDetail() {
  document.getElementById("detail-placeholder").classList.remove("hidden");
  document.getElementById("detail-content").classList.add("hidden");
  document.getElementById("detail-region-name").textContent = "Selecciona una región";
  const badgeEl = document.getElementById("detail-badge");
  badgeEl.textContent = "Ninguna";
  badgeEl.className = "text-[10px] font-semibold px-2 py-0.5 rounded-full bg-slate-200 text-slate-600";
}

// --- 9. GEOMETRY / MAP RENDER ---
function styleFeature(feature) {
  const val = feature.properties[state.activeLayer];
  // Sin dato: relleno casi blanco con borde discontinuo, para no confundirlo con un valor bajo
  if (!tieneDato(val)) {
    return { fillColor: "#f8fafc", weight: 1, opacity: 1, color: "#94a3b8", dashArray: "4", fillOpacity: 0.6 };
  }
  return {
    fillColor: getColor(val, state.activeLayer),
    weight: 1.5,
    opacity: 1,
    color: "#ffffff",
    fillOpacity: 0.75
  };
}

function renderGeoJson(data) {
  if (state.geoJsonLayer) {
    state.map.removeLayer(state.geoJsonLayer);
  }

  state.geoJsonLayer = L.geoJSON(data, {
    style: styleFeature,
    onEachFeature: (feature, layer) => {
      // Hover event
      layer.on({
        mouseover: (e) => {
          const l = e.target;
          l.setStyle({
            weight: 3,
            color: "#1e1b4b",
            fillOpacity: 0.9
          });
          l.bringToFront();
          
          const val = feature.properties[state.activeLayer];
          l.bindTooltip(`<strong>${feature.properties.name}</strong><br/>${state.activeLayer}: ${mostrarValor(val, unidadCapa(state.activeLayer))}`, {
            direction: "top",
            sticky: true,
            className: "text-xs font-sans rounded shadow px-2 py-1 bg-slate-900 text-white border-0"
          }).openTooltip();
        },
        mouseout: (e) => {
          state.geoJsonLayer.resetStyle(e.target);
        },
        click: (e) => {
          state.selectedFeature = feature;
          showRegionDetail(feature.properties, state.activeLayer);
          state.map.fitBounds(e.target.getBounds(), { padding: [20, 20] });
        }
      });
    }
  }).addTo(state.map);
}

// --- 10. COUNTRY SWITCHING & LAYER ACTIONS ---
async function switchCountry(countryCode) {
  state.currentCountry = countryCode;
  state.selectedFeature = null;
  clearRegionDetail();

  const badge = document.getElementById("layer-badge-country");
  const btnKenia = document.getElementById("btn-country-kenia");
  const btnSudan = document.getElementById("btn-country-sudan");
  const containerKenia = document.getElementById("layers-kenia");
  const containerSudan = document.getElementById("layers-sudan");

  if (countryCode === "KEN") {
    // Pobreza por defecto: es la única capa de Kenia con datos reales por ahora
    state.activeLayer = "pobreza";
    badge.textContent = "Kenia";

    // Visual buttons classes
    btnKenia.className = "px-3 py-1.5 text-sm font-semibold rounded-lg bg-indigo-600 text-white shadow-sm transition-all flex items-center gap-1.5 focus:outline-none focus:ring-2 focus:ring-indigo-500";
    btnSudan.className = "px-3 py-1.5 text-sm font-medium rounded-lg text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition-all flex items-center gap-1.5 focus:outline-none focus:ring-2 focus:ring-slate-300";

    containerKenia.classList.remove("hidden");
    containerSudan.classList.add("hidden");

    resetActiveLayerStyles("layers-kenia", "layer-ke-pobreza");
  } else {
    state.activeLayer = "indice";
    badge.textContent = "Sudán";

    btnSudan.className = "px-3 py-1.5 text-sm font-semibold rounded-lg bg-indigo-600 text-white shadow-sm transition-all flex items-center gap-1.5 focus:outline-none focus:ring-2 focus:ring-indigo-500";
    btnKenia.className = "px-3 py-1.5 text-sm font-medium rounded-lg text-slate-600 hover:text-slate-900 hover:bg-slate-100 transition-all flex items-center gap-1.5 focus:outline-none focus:ring-2 focus:ring-slate-300";

    containerSudan.classList.remove("hidden");
    containerKenia.classList.add("hidden");

    resetActiveLayerStyles("layers-sudan", "layer-sd-indice");
  }

  // Centrar mapa
  state.map.setView(state.viewpoints[countryCode].center, state.viewpoints[countryCode].zoom);

  // Cargar datos
  state.currentData = await fetchCountryData(countryCode);
  updateKPIs(state.currentData, countryCode);
  renderGeoJson(state.currentData);
  renderSummaryChart(state.currentData, countryCode, state.activeLayer);
}

function resetActiveLayerStyles(containerId, activeBtnId) {
  const container = document.getElementById(containerId);
  const buttons = container.querySelectorAll("button");
  buttons.forEach(btn => {
    if (btn.id === activeBtnId) {
      btn.className = "w-full text-left px-3 py-2 text-xs font-medium rounded-lg bg-white border border-indigo-200 text-indigo-900 shadow-sm transition-all flex items-center justify-between group active-layer";
      let statusSpan = btn.querySelector(".status-span");
      if (!statusSpan) {
        statusSpan = document.createElement("span");
        statusSpan.className = "status-span text-[10px] text-indigo-600 bg-indigo-50 px-1.5 py-0.5 rounded font-semibold";
        statusSpan.textContent = "Activa";
        btn.appendChild(statusSpan);
      }
    } else {
      btn.className = "w-full text-left px-3 py-2 text-xs font-medium rounded-lg bg-white border border-slate-200 text-slate-600 hover:bg-slate-50 transition-all flex items-center justify-between";
      const statusSpan = btn.querySelector(".status-span");
      if (statusSpan) statusSpan.remove();
    }
  });
}

function handleLayerChange(layerId, layerKey) {
  state.activeLayer = layerKey;
  const containerId = state.currentCountry === "KEN" ? "layers-kenia" : "layers-sudan";
  resetActiveLayerStyles(containerId, layerId);

  if (state.currentData) {
    renderGeoJson(state.currentData);
    renderSummaryChart(state.currentData, state.currentCountry, state.activeLayer);
    if (state.selectedFeature) {
      showRegionDetail(state.selectedFeature.properties, state.activeLayer);
    }
  }
}

// --- 11. EVENT LISTENERS SETUP ---
function setupEventListeners() {
  // Reset Zoom
  const resetZoomBtn = document.getElementById("btn-reset-zoom");
  if (resetZoomBtn) {
    resetZoomBtn.addEventListener("click", () => {
      const vp = state.viewpoints[state.currentCountry];
      if (state.map && vp) {
        state.map.setView(vp.center, vp.zoom, { animate: true });
      }
    });
  }

  // Country Switches
  document.getElementById("btn-country-kenia").addEventListener("click", () => switchCountry("KEN"));
  document.getElementById("btn-country-sudan").addEventListener("click", () => switchCountry("SDN"));

  // Kenia Layers
  document.getElementById("layer-ke-brecha").addEventListener("click", () => handleLayerChange("layer-ke-brecha", "brecha"));
  document.getElementById("layer-ke-pobreza").addEventListener("click", () => handleLayerChange("layer-ke-pobreza", "pobreza"));
  document.getElementById("layer-ke-ayuda").addEventListener("click", () => handleLayerChange("layer-ke-ayuda", "ayuda"));

  // Sudán Layers
  document.getElementById("layer-sd-indice").addEventListener("click", () => handleLayerChange("layer-sd-indice", "indice"));
  document.getElementById("layer-sd-necesidad").addEventListener("click", () => handleLayerChange("layer-sd-necesidad", "necesidad"));
  document.getElementById("layer-sd-conflicto").addEventListener("click", () => handleLayerChange("layer-sd-conflicto", "conflicto"));
  document.getElementById("layer-sd-presencia").addEventListener("click", () => handleLayerChange("layer-sd-presencia", "presencia"));
}

// --- 12. INITIALIZATION ON LOAD ---
document.addEventListener("DOMContentLoaded", async () => {
  initMap();
  setupEventListeners();
  // Inicializar por defecto con Kenia
  await switchCountry("KEN");
});

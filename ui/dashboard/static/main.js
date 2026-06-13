// ui/dashboard/static/main.js
// Dashboard Cognitivo — frontend con polling a /api/state

const POLL_INTERVAL = 1000; // 1 segundo

const ACCIONES_ABREV = [
    'UP', 'DN', 'LF', 'RT', 'EAT', 'DRK', 'RST', 'CRY', 'EXP',
    '->FD', '->BD', '->WTR', '<-DNG'
];

const COLOR_NODOS = {
    'resource': '#66bb6a',
    'need': '#ef5350',
    'danger': '#ff7043',
    'identity': '#42a5f5',
    'action': '#ab47bc',
    'communication': '#ffca28',
    'learning': '#26c6da',
};

const COLOR_RELACIONES = {
    'satisfies': '#66bb6a',
    'seeks': '#42a5f5',
    'restores': '#26c6da',
    'harms': '#ef5350',
    'avoids': '#ff7043',
    'signals': '#ffca28',
    'enables': '#ab47bc',
    'is_a': '#78909c',
};

let animFrameId = null;

// --- DOM refs ---
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

const statusIndicator = $('#status-indicator');
const statusText = $('#status-text');
const tickCounter = $('#tick-counter');
const metricaEntradasQ = $('#metrica-entradas-q');
const metricaConceptos = $('#metrica-conceptos');
const metricaRelaciones = $('#metrica-relaciones');
const qTableBody = $('#q-table-body');
const grafoCanvas = $('#grafo-canvas');
const grafoLeyenda = $('#grafo-leyenda');

// --- Grafo layout ---
let nodosLayout = [];
let aristasLayout = [];
let grafoAnim = { offsetX: 0, offsetY: 0, scale: 1 };
let isDragging = false;
let dragStart = { x: 0, y: 0 };

// --- Formateo ---
function formatearQ(valor) {
    if (valor === undefined || valor === null) return '-';
    const num = Number(valor);
    return num.toFixed(4);
}

function claseQ(valor, esMaximo) {
    if (esMaximo) return 'q-value alto';
    if (valor > 0.5) return 'q-value positivo';
    if (valor < -0.2) return 'q-value negativo';
    return 'q-value';
}

// --- Render: Tabla Q ---
function renderQTable(data) {
    if (!data || data.length === 0) {
        qTableBody.innerHTML = '<tr><td colspan="16" class="loading">Sin datos</td></tr>';
        return;
    }

    qTableBody.innerHTML = data.map(fila => {
        const valores = fila.valores || [];
        const mejorAccion = fila.mejor_accion || '';
        const mejorIdx = valores.indexOf(Math.max(...valores));

        const celdasQ = valores.map((v, i) => {
            const esMejor = (i === mejorIdx);
            return `<td class="${claseQ(v, esMejor)}">${formatearQ(v)}</td>`;
        }).join('');

        return `<tr>
            <td class="estado-key" title="${fila.estado}">${fila.estado}</td>
            <td class="descripcion" title="${fila.descripcion}">${fila.descripcion}</td>
            ${celdasQ}
            <td class="mejor-accion">${mejorAccion}</td>
            <td class="max-q">${fila.max_q}</td>
        </tr>`;
    }).join('');
}

// --- Render: Grafo Semantico ---
function layoutGrafo(nodos, aristas) {
    // Layout radial simple desde el centro
    const cx = grafoCanvas.width / 2;
    const cy = grafoCanvas.height / 2;
    const radio = Math.min(cx, cy) * 0.65;

    const mapa = {};
    nodos.forEach((n, i) => {
        const angulo = (2 * Math.PI * i) / nodos.length - Math.PI / 2;
        mapa[n.id] = {
            id: n.id,
            x: cx + radio * Math.cos(angulo),
            y: cy + radio * Math.sin(angulo),
            activacion: n.activacion,
            categoria: (n.propiedades && n.propiedades.category) || 'unknown',
            color: COLOR_NODOS[(n.propiedades && n.propiedades.category)] || '#78909c',
        };
    });

    // Nodo 'self' siempre al centro
    if (mapa['self']) {
        mapa['self'].x = cx;
        mapa['self'].y = cy;
    }

    nodosLayout = Object.values(mapa);

    aristasLayout = aristas.map(a => ({
        origen: mapa[a.origen],
        destino: mapa[a.destino],
        relacion: a.relacion,
        fuerza: a.fuerza,
        color: COLOR_RELACIONES[a.relacion] || '#555',
    })).filter(a => a.origen && a.destino);
}

function dibujarGrafo() {
    const ctx = grafoCanvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const rect = grafoCanvas.getBoundingClientRect();

    grafoCanvas.width = rect.width * dpr;
    grafoCanvas.height = rect.height * dpr;
    ctx.scale(dpr, dpr);

    const w = rect.width;
    const h = rect.height;

    ctx.clearRect(0, 0, w, h);

    if (aristasLayout.length === 0) {
        ctx.fillStyle = '#555';
        ctx.font = '14px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('Esperando datos del grafo...', w / 2, h / 2);
        return;
    }

    const { offsetX, offsetY, scale } = grafoAnim;

    // Dibujar aristas
    aristasLayout.forEach(a => {
        const ox = a.origen.x + offsetX;
        const oy = a.origen.y + offsetY;
        const dx = a.destino.x + offsetX;
        const dy = a.destino.y + offsetY;

        ctx.beginPath();
        ctx.moveTo(ox, oy);
        ctx.lineTo(dx, dy);
        ctx.strokeStyle = a.color;
        ctx.globalAlpha = 0.3 + a.fuerza * 0.5;
        ctx.lineWidth = 0.5 + a.fuerza * 2;
        ctx.stroke();
        ctx.globalAlpha = 1;

        // Etiqueta de relacion en el punto medio
        const mx = (ox + dx) / 2;
        const my = (oy + dy) / 2;
        ctx.font = '9px sans-serif';
        ctx.fillStyle = '#777';
        ctx.textAlign = 'center';
        ctx.fillText(a.relacion, mx, my - 4);
    });

    // Dibujar nodos
    nodosLayout.forEach(n => {
        const nx = n.x + offsetX;
        const ny = n.y + offsetY;
        const radioNodo = 8 + n.activacion * 14;

        // Sombra
        ctx.beginPath();
        ctx.arc(nx + 1, ny + 1, radioNodo, 0, Math.PI * 2);
        ctx.fillStyle = 'rgba(0,0,0,0.3)';
        ctx.fill();

        // Circulo
        ctx.beginPath();
        ctx.arc(nx, ny, radioNodo, 0, Math.PI * 2);
        ctx.fillStyle = n.color;
        ctx.globalAlpha = 0.3 + n.activacion * 0.7;
        ctx.fill();
        ctx.globalAlpha = 1;

        // Borde
        ctx.strokeStyle = 'rgba(255,255,255,0.3)';
        ctx.lineWidth = 1;
        ctx.stroke();

        // Etiqueta
        ctx.font = 'bold 10px sans-serif';
        ctx.fillStyle = '#eee';
        ctx.textAlign = 'center';
        ctx.fillText(n.id, nx, ny + radioNodo + 14);
    });
}

function renderGrafo(nodos, aristas) {
    layoutGrafo(nodos, aristas);
    dibujarGrafo();
}

// --- Leyenda de categorias ---
function renderLeyenda() {
    const categorias = [
        { label: 'Resource', color: '#66bb6a' },
        { label: 'Need', color: '#ef5350' },
        { label: 'Danger', color: '#ff7043' },
        { label: 'Identity', color: '#42a5f5' },
        { label: 'Action', color: '#ab47bc' },
        { label: 'Communication', color: '#ffca28' },
        { label: 'Learning', color: '#26c6da' },
    ];

    const relaciones = [
        { label: 'satisfies', color: '#66bb6a' },
        { label: 'seeks', color: '#42a5f5' },
        { label: 'restores', color: '#26c6da' },
        { label: 'harms', color: '#ef5350' },
        { label: 'avoids', color: '#ff7043' },
        { label: 'signals', color: '#ffca28' },
        { label: 'enables', color: '#ab47bc' },
        { label: 'is_a', color: '#78909c' },
    ];

    const itemsLeyenda = [
        ...categorias.map(c => `<div class="leyenda-item">
            <span class="leyenda-color" style="background:${c.color}"></span>
            <span class="leyenda-etiqueta">${c.label}</span>
        </div>`),
        ...relaciones.map(r => `<div class="leyenda-item">
            <span class="leyenda-color" style="background:${r.color};width:8px;height:3px;border-radius:2px"></span>
            <span class="leyenda-etiqueta">${r.relacion}</span>
        </div>`),
    ];

    grafoLeyenda.innerHTML = itemsLeyenda.join('');
}

// --- Metricas ---
function renderMetricas(data) {
    metricaEntradasQ.textContent = data.total_entradas_q || 0;
    metricaConceptos.textContent = data.total_conceptos || 0;
    metricaRelaciones.textContent = data.total_relaciones || 0;
    tickCounter.textContent = data.tick || '—';
}

// --- Polling ---
async function fetchState() {
    try {
        const resp = await fetch('/api/state');
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();

        statusIndicator.className = 'status-indicator online';
        statusText.textContent = 'Online';

        renderQTable(data.q_table);
        renderGrafo(data.grafo_semantico.nodos, data.grafo_semantico.aristas);
        renderMetricas(data.metricas);
    } catch (err) {
        statusIndicator.className = 'status-indicator offline';
        statusText.textContent = 'Offline — ' + err.message;
    }
}

function startPolling() {
    fetchState();
    setInterval(fetchState, POLL_INTERVAL);
}

// --- Canvas interaccion (pan & zoom) ---
function setupCanvasInteraccion() {
    grafoCanvas.addEventListener('wheel', (e) => {
        e.preventDefault();
        const delta = e.deltaY > 0 ? 0.9 : 1.1;
        grafoAnim.scale = Math.max(0.2, Math.min(5, grafoAnim.scale * delta));
        dibujarGrafo();
    });

    grafoCanvas.addEventListener('mousedown', (e) => {
        isDragging = true;
        dragStart.x = e.clientX - grafoAnim.offsetX;
        dragStart.y = e.clientY - grafoAnim.offsetY;
    });

    window.addEventListener('mousemove', (e) => {
        if (!isDragging) return;
        grafoAnim.offsetX = e.clientX - dragStart.x;
        grafoAnim.offsetY = e.clientY - dragStart.y;
        dibujarGrafo();
    });

    window.addEventListener('mouseup', () => {
        isDragging = false;
    });

    // Resize observer
    const resizeObserver = new ResizeObserver(() => {
        if (nodosLayout.length > 0) dibujarGrafo();
    });
    resizeObserver.observe(grafoCanvas.parentElement);
}

// --- Init ---
document.addEventListener('DOMContentLoaded', () => {
    renderLeyenda();
    setupCanvasInteraccion();
    startPolling();
});

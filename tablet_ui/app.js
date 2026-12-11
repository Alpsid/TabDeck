const wsProto = location.protocol === "https:" ? "wss:" : "ws:";
let socket;
let layout = null;
let currentPageIdx = 0;
let editMode = false;
let selectedWidgetId = null;
let isSliding = false;

let latestStats = { cpu: 0, ram: 0, gpu: 0, gpu_temp: null, net_dl: 0, net_ul: 0, disks: [] };
let latestAudio = { master_vol: 50, master_muted: false, mic_muted: false, sessions: [] };

let pomoSec = 25 * 60, pomoTimer = null;
let swSec = 0, swTimer = null;

const getCols = () => layout?.cols || 8;
const getRows = () => layout?.rows || 3;

// GRUPLANDIRILMIŞ 50+ WİDGET & ARAÇ KATALOĞU
const PRESET_GROUPS = [
    {
        group: "📊 Sistem & Donanım Widget'ları",
        items: [
            { type: "sys_monitor", title: "Sistem (2x2)", icon: "📊", w: 2, h: 2 },
            { type: "cpu_gauge", title: "CPU Göstergesi", icon: "🧠", w: 1, h: 1 },
            { type: "gpu_gauge", title: "GPU & Isı", icon: "🎮", w: 1, h: 1 },
            { type: "ram_gauge", title: "RAM Kullanımı", icon: "💾", w: 1, h: 1 },
            { type: "net_disk", title: "İnternet Hızı", icon: "🌐", w: 2, h: 1 },
            { type: "disk_widget", title: "Disk Doluluk", icon: "💽", w: 2, h: 1 }
        ]
    },
    {
        group: "⏰ Saat & Zaman Araçları",
        items: [
            { type: "clock", title: "Saat (1x1)", icon: "🕒", w: 1, h: 1 },
            { type: "date_clock", title: "Saat & Tarih (2x1)", icon: "📅", w: 2, h: 1 },
            { type: "pomodoro", title: "Pomodoro (2x1)", icon: "🍅", w: 2, h: 1 },
            { type: "stopwatch", title: "Kronometre (2x1)", icon: "⏱️", w: 2, h: 1 }
        ]
    },
    {
        group: "🔊 Ses & Medya Widget'ları",
        items: [
            { type: "app_mixer", title: "Ses Karıştırıcı", icon: "🎚️", w: 4, h: 3 },
            { type: "master_vol", title: "Ana Ses Fader", icon: "🔊", w: 1, h: 2 },
            { type: "media_player", title: "Medya Paneli", icon: "🎵", w: 3, h: 1 },
            { type: "mic_mute", title: "Mikrofon Sustur", icon: "🎙️", w: 1, h: 1 },
            { type: "master_mute", title: "Ana Sesi Sustur", icon: "🔇", w: 1, h: 1 },
            { type: "button", title: "Ses Ayarları", icon: "🎧", kind: "app", target: "ms-settings:sound", w: 1, h: 1, color: "#30363d" },
            { type: "button", title: "Ses %25", icon: "🔈", kind: "vol_set", target: "25", w: 1, h: 1, color: "#238636" },
            { type: "button", title: "Ses %50", icon: "🔉", kind: "vol_set", target: "50", w: 1, h: 1, color: "#238636" },
            { type: "button", title: "Ses %100", icon: "🔊", kind: "vol_set", target: "100", w: 1, h: 1, color: "#238636" },
            { type: "button", title: "Ses Artır (+)", icon: "🔼", kind: "vol_step", target: "1", w: 1, h: 1, color: "#1f6feb" },
            { type: "button", title: "Ses Azalt (-)", icon: "🔽", kind: "vol_step", target: "-1", w: 1, h: 1, color: "#1f6feb" },
            { type: "button", title: "Oynat / Durdur", icon: "⏯️", kind: "media", target: "playpause", w: 1, h: 1, color: "#8957e5" },
            { type: "button", title: "Önceki Şarkı", icon: "⏮️", kind: "media", target: "prevtrack", w: 1, h: 1, color: "#8957e5" },
            { type: "button", title: "Sonraki Şarkı", icon: "⏭️", kind: "media", target: "nexttrack", w: 1, h: 1, color: "#8957e5" }
        ]
    },
    {
        group: "🖥️ Masaüstü & Pencere Araçları",
        items: [
            { type: "button", title: "Masaüstü", icon: "🖥️", kind: "hotkey", target: "win+d", w: 1, h: 1 },
            { type: "button", title: "Görev Yön.", icon: "📈", kind: "hotkey", target: "ctrl+shift+esc", w: 1, h: 1 },
            { type: "button", title: "Ekran Alıntısı", icon: "📸", kind: "hotkey", target: "win+shift+s", w: 1, h: 1 },
            { type: "button", title: "Pano Geçmişi", icon: "📋", kind: "hotkey", target: "win+v", w: 1, h: 1 },
            { type: "button", title: "Yeni Masaüstü", icon: "🆕", kind: "hotkey", target: "ctrl+win+d", w: 1, h: 1 },
            { type: "button", title: "Sol Masaüstü", icon: "◀️", kind: "hotkey", target: "ctrl+win+left", w: 1, h: 1 },
            { type: "button", title: "Sağ Masaüstü", icon: "▶️", kind: "hotkey", target: "ctrl+win+right", w: 1, h: 1 },
            { type: "button", title: "Pencere Küçült", icon: "➖", kind: "hotkey", target: "win+down", w: 1, h: 1 },
            { type: "button", title: "Tam Ekran", icon: "⬜", kind: "hotkey", target: "win+up", w: 1, h: 1 },
            { type: "button", title: "Alt+Tab", icon: "🔀", kind: "hotkey", target: "alt+tab", w: 1, h: 1 },
            { type: "button", title: "Çalıştır", icon: "⚡", kind: "hotkey", target: "win+r", w: 1, h: 1 },
            { type: "button", title: "Win Ayarları", icon: "⚙️", kind: "app", target: "ms-settings:", w: 1, h: 1 },
            { type: "button", title: "Arama Aç", icon: "🔍", kind: "hotkey", target: "win+s", w: 1, h: 1 }
        ]
    },
    {
        group: "✂️ Klavye & Düzenleme Araçları",
        items: [
            { type: "button", title: "Kopyala", icon: "📄", kind: "hotkey", target: "ctrl+c", w: 1, h: 1 },
            { type: "button", title: "Yapıştır", icon: "📌", kind: "hotkey", target: "ctrl+v", w: 1, h: 1 },
            { type: "button", title: "Kes", icon: "✂️", kind: "hotkey", target: "ctrl+x", w: 1, h: 1 },
            { type: "button", title: "Geri Al", icon: "↩️", kind: "hotkey", target: "ctrl+z", w: 1, h: 1 },
            { type: "button", title: "Yinele", icon: "↪️", kind: "hotkey", target: "ctrl+y", w: 1, h: 1 },
            { type: "button", title: "Kaydet", icon: "💾", kind: "hotkey", target: "ctrl+s", w: 1, h: 1 },
            { type: "button", title: "Bul (Ctrl+F)", icon: "🔎", kind: "hotkey", target: "ctrl+f", w: 1, h: 1 },
            { type: "button", title: "Tümünü Seç", icon: "☑️", kind: "hotkey", target: "ctrl+a", w: 1, h: 1 }
        ]
    },
    {
        group: "⏻ Güç & Ekran Yönetimi",
        items: [
            { type: "button", title: "PC Kilitle", icon: "🔒", kind: "power", target: "lock", w: 1, h: 1, color: "#da3633" },
            { type: "button", title: "Monitör Kapat", icon: "🖤", kind: "power", target: "monitor_off", w: 1, h: 1, color: "#30363d" },
            { type: "button", title: "Uyku Modu", icon: "💤", kind: "power", target: "sleep", w: 1, h: 1, color: "#8957e5" },
            { type: "button", title: "Yeniden Başlat", icon: "🔄", kind: "power", target: "restart", w: 1, h: 1, color: "#d29922" },
            { type: "button", title: "PC Kapat", icon: "⏻", kind: "power", target: "shutdown", w: 1, h: 1, color: "#da3633" }
        ]
    },
    {
        group: "📱 Uygulama & Web Kısayolları",
        items: [
            { type: "button", title: "Tarayıcı", icon: "🌐", kind: "url", target: "https://www.google.com", w: 1, h: 1 },
            { type: "button", title: "YouTube", icon: "▶️", kind: "url", target: "https://www.youtube.com", w: 1, h: 1 },
            { type: "button", title: "ChatGPT", icon: "🤖", kind: "url", target: "https://chatgpt.com", w: 1, h: 1 },
            { type: "button", title: "GitHub", icon: "🐙", kind: "url", target: "https://github.com", w: 1, h: 1 },
            { type: "button", title: "Hesap Mak.", icon: "🧮", kind: "app", target: "calc.exe", w: 1, h: 1 },
            { type: "button", title: "Not Defteri", icon: "📝", kind: "app", target: "notepad.exe", w: 1, h: 1 },
            { type: "button", title: "Dosya Gezgini", icon: "📁", kind: "app", target: "explorer.exe", w: 1, h: 1 },
            { type: "button", title: "Discord Web", icon: "💬", kind: "url", target: "https://discord.com/app", w: 1, h: 1 },
            { type: "button", title: "Spotify Web", icon: "🎧", kind: "url", target: "https://open.spotify.com", w: 1, h: 1 }
        ]
    }
];

function connect() {
    socket = new WebSocket(`${wsProto}//${location.host}/ws`);
    socket.onopen = () => document.getElementById("conn-badge").textContent = "🟢";
    socket.onclose = () => { document.getElementById("conn-badge").textContent = "🔴"; setTimeout(connect, 2000); };
    socket.onmessage = (e) => {
        const msg = JSON.parse(e.data);
        if (msg.type === "init") { layout = msg.layout; renderPages(); renderGrid(); }
        else if (msg.type === "stats") { latestStats = msg; updateLiveStats(); }
        else if (msg.type === "audio_state") { latestAudio = msg; updateLiveAudio(); }
        else if (msg.type === "apps_list") { renderAppsDrawer(msg.apps); }
        else if (msg.type === "files_list") { renderFilesDrawer(msg.path, msg.items); }
    };
}

function send(obj) {
    if (socket && socket.readyState === WebSocket.OPEN) socket.send(JSON.stringify(obj));
}

function renderPages() {
    const dots = document.getElementById("page-dots");
    dots.innerHTML = "";
    layout.pages.forEach((p, idx) => {
        const btn = document.createElement("button");
        btn.className = "page-dot" + (idx === currentPageIdx ? " active" : "");
        btn.textContent = idx + 1;
        btn.onclick = () => { currentPageIdx = idx; selectedWidgetId = null; renderPages(); renderGrid(); };
        dots.appendChild(btn);
    });
    document.getElementById("page-title").textContent = layout.pages[currentPageIdx].name;
}

function addPage() {
    const name = prompt("Yeni sayfa adı:", `Sayfa ${layout.pages.length + 1}`);
    if (!name) return;
    layout.pages.push({ id: "p" + Date.now(), name, widgets: [] });
    currentPageIdx = layout.pages.length - 1;
    send({ type: "save_layout", layout });
    renderPages();
    renderGrid();
}

function getCollisions(x, y, w, h, ignoreId) {
    return layout.pages[currentPageIdx].widgets.filter(item =>
        item.id !== ignoreId &&
        x < item.x + item.w && x + w > item.x &&
        y < item.y + item.h && y + h > item.y
    );
}

function renderGrid() {
    const container = document.getElementById("grid-container");
    const cols = getCols(), rows = getRows();
    container.style.gridTemplateColumns = `repeat(${cols}, minmax(0, 1fr))`;
    container.style.gridTemplateRows = `repeat(${rows}, minmax(0, 1fr))`;
    container.innerHTML = "";
    const page = layout.pages[currentPageIdx];

    const selCtrl = document.getElementById("selected-controls");
    const hint = document.getElementById("edit-hint");
    if (editMode && selectedWidgetId) {
        selCtrl.classList.remove("hidden");
        hint.classList.add("hidden");
    } else {
        selCtrl.classList.add("hidden");
        hint.classList.remove("hidden");
    }

    if (editMode) {
        for (let y = 1; y <= rows; y++) {
            for (let x = 1; x <= cols; x++) {
                if (getCollisions(x, y, 1, 1, null).length === 0) {
                    const slot = document.createElement("div");
                    slot.className = "empty-slot";
                    slot.style.gridColumn = `${x}`;
                    slot.style.gridRow = `${y}`;
                    container.appendChild(slot);
                }
            }
        }
    }

    page.widgets.forEach(w => {
        const el = document.createElement("div");
        const isClick = ["button", "mic_mute", "master_mute"].includes(w.type);
        el.className = "widget"
            + (editMode ? " edit-mode" : "")
            + (selectedWidgetId === w.id ? " selected-move" : "")
            + (isClick ? " clickable" : "")
            + (w.type === "mic_mute" && latestAudio.mic_muted ? " mic-active-mute" : "");
        el.style.gridColumn = `${w.x} / span ${w.w}`;
        el.style.gridRow = `${w.y} / span ${w.h}`;
        if (w.color && w.type === "button") el.style.borderColor = w.color;

        const body = document.createElement("div");
        body.className = "w-body";

        if (w.type === "button") {
            body.innerHTML = `<div class="w-icon">${w.icon || "⚡"}</div><div class="w-title">${w.title}</div>`;
        } else if (w.type === "sys_monitor") {
            body.innerHTML = `
                <div class="sys-grid">
                    <div class="sys-box"><div class="sys-val v-cpu">--%</div><div class="sys-lbl">CPU</div></div>
                    <div class="sys-box"><div class="sys-val v-gpu">--%</div><div class="sys-lbl">GPU</div></div>
                    <div class="sys-box"><div class="sys-val v-ram">--%</div><div class="sys-lbl">RAM</div></div>
                    <div class="sys-box"><div class="sys-val v-temp">--°C</div><div class="sys-lbl">GPU ISI</div></div>
                </div>`;
        } else if (w.type === "cpu_gauge") {
            body.innerHTML = `<div class="sys-val v-cpu">--%</div><div class="sys-lbl">🧠 CPU</div>`;
        } else if (w.type === "gpu_gauge") {
            body.innerHTML = `<div class="sys-val v-gpu">--%</div><div class="sys-lbl">🎮 GPU (<span class="v-temp">--</span>)</div>`;
        } else if (w.type === "ram_gauge") {
            body.innerHTML = `<div class="sys-val v-ram">--%</div><div class="sys-lbl">💾 RAM</div>`;
        } else if (w.type === "net_disk") {
            body.innerHTML = `
                <div class="sys-grid">
                    <div class="sys-box"><div class="sys-val v-dl">0</div><div class="sys-lbl">↓ MB/s</div></div>
                    <div class="sys-box"><div class="sys-val v-ul">0</div><div class="sys-lbl">↑ MB/s</div></div>
                </div>`;
        } else if (w.type === "disk_widget") {
            body.innerHTML = `<div class="disk-list v-disks">Yükleniyor...</div>`;
        } else if (w.type === "pomodoro") {
            body.innerHTML = `
                <div class="pomo-row">
                    <div class="sys-val v-pomo">${formatTime(pomoSec)}</div>
                    <button class="pomo-btn" onclick="togglePomo(event)">${pomoTimer ? "⏸" : "▶"}</button>
                    <button class="pomo-btn" style="background:#30363d" onclick="resetPomo(event)">↺</button>
                </div>`;
        } else if (w.type === "stopwatch") {
            body.innerHTML = `
                <div class="pomo-row">
                    <div class="sys-val v-sw">${formatTime(swSec)}</div>
                    <button class="pomo-btn" onclick="toggleSw(event)">${swTimer ? "⏸" : "▶"}</button>
                    <button class="pomo-btn" style="background:#30363d" onclick="resetSw(event)">↺</button>
                </div>`;
        } else if (w.type === "media_player") {
            body.innerHTML = `
                <div class="media-row">
                    <button class="media-btn" onclick="send({type:'media', action:'prev'})">⏮️</button>
                    <button class="media-btn" onclick="send({type:'media', action:'playpause'})">⏯️</button>
                    <button class="media-btn" onclick="send({type:'media', action:'next'})">⏭️</button>
                </div>`;
        } else if (w.type === "master_vol") {
            body.innerHTML = `
                <div class="w-title v-mvol">${latestAudio.master_vol}%</div>
                <input type="range" min="0" max="100" value="${latestAudio.master_vol}" class="v-slider v-mvol-slider"
                    onpointerdown="isSliding=true" onpointerup="isSliding=false" onpointercancel="isSliding=false"
                    oninput="send({type:'set_master_vol', value:this.value}); document.querySelectorAll('.v-mvol').forEach(x=>x.textContent=this.value+'%')">
                <button style="background:none;border:none;color:white;font-size:1.1rem" onclick="send({type:'toggle_master_mute'})">${latestAudio.master_muted ? "🔇" : "🔊"}</button>`;
        } else if (w.type === "mic_mute") {
            body.innerHTML = `<div class="w-icon">${latestAudio.mic_muted ? "🚫" : "🎙️"}</div><div class="w-title">${latestAudio.mic_muted ? "MİK. KAPALI" : "Mik. Açık"}</div>`;
        } else if (w.type === "master_mute") {
            body.innerHTML = `<div class="w-icon">${latestAudio.master_muted ? "🔇" : "🔊"}</div><div class="w-title">${latestAudio.master_muted ? "Ses Kapalı" : "Sesi Sustur"}</div>`;
        } else if (w.type === "clock") {
            body.innerHTML = `<div class="sys-val v-clock">--:--</div><div class="sys-lbl">SAAT</div>`;
        } else if (w.type === "date_clock") {
            body.innerHTML = `<div class="sys-val v-clock" style="font-size:1.4rem">--:--</div><div class="sys-lbl v-date">Tarih</div>`;
        } else if (w.type === "app_mixer") {
            body.innerHTML = `<div class="mixer-list v-mixer"></div>`;
        }

        el.appendChild(body);

        if (editMode) {
            const del = document.createElement("button");
            del.className = "del-badge";
            del.textContent = "✖";
            del.onpointerdown = (ev) => ev.stopPropagation();
            del.onclick = (ev) => { ev.stopPropagation(); deleteWidget(w.id); };
            el.appendChild(del);
            setupDragAndSelect(el, w, container);
        } else {
            if (w.type === "button") el.onclick = () => send({ type: "action", kind: w.kind, target: w.target });
            else if (w.type === "mic_mute") el.onclick = () => send({ type: "toggle_mic_mute" });
            else if (w.type === "master_mute") el.onclick = () => send({ type: "toggle_master_mute" });
        }

        container.appendChild(el);
    });

    updateLiveStats();
    updateLiveAudio(true);
}

function setupDragAndSelect(el, w, container) {
    const cols = getCols(), rows = getRows();
    el.onpointerdown = (e) => {
        if (e.target.classList.contains("del-badge")) return;
        e.preventDefault();

        const startX = e.clientX, startY = e.clientY;
        let isDragging = false, ghost = null, preview = null;
        let targetX = w.x, targetY = w.y, canDrop = false, swapTarget = null;
        const rect = el.getBoundingClientRect();

        const onMove = (ev) => {
            if (!isDragging && Math.hypot(ev.clientX - startX, ev.clientY - startY) > 10) {
                isDragging = true;
                el.style.opacity = "0.25";
                ghost = el.cloneNode(true);
                ghost.classList.add("drag-ghost");
                ghost.style.width = rect.width + "px";
                ghost.style.height = rect.height + "px";
                document.body.appendChild(ghost);

                preview = document.createElement("div");
                preview.className = "drop-preview";
                container.appendChild(preview);
            }
            if (!isDragging) return;

            ghost.style.left = (ev.clientX - rect.width / 2) + "px";
            ghost.style.top = (ev.clientY - rect.height / 2) + "px";

            const gRect = container.getBoundingClientRect();
            const col = Math.floor((ev.clientX - gRect.left) / (gRect.width / cols)) + 1;
            const row = Math.floor((ev.clientY - gRect.top) / (gRect.height / rows)) + 1;
            targetX = Math.max(1, Math.min(cols + 1 - w.w, col));
            targetY = Math.max(1, Math.min(rows + 1 - w.h, row));

            const hits = getCollisions(targetX, targetY, w.w, w.h, w.id);
            canDrop = false; swapTarget = null;

            if (hits.length === 0) {
                canDrop = true;
            } else if (hits.length === 1) {
                const other = hits[0];
                if (w.x + other.w <= cols + 1 && w.y + other.h <= rows + 1 &&
                    getCollisions(w.x, w.y, other.w, other.h, other.id).filter(x => x.id !== w.id).length === 0) {
                    canDrop = true;
                    swapTarget = other;
                }
            }

            preview.style.gridColumn = `${targetX} / span ${w.w}`;
            preview.style.gridRow = `${targetY} / span ${w.h}`;
            preview.className = "drop-preview " + (canDrop ? "valid" : "invalid");
        };

        const onUp = () => {
            window.removeEventListener("pointermove", onMove);
            window.removeEventListener("pointerup", onUp);
            window.removeEventListener("pointercancel", onUp);
            el.style.opacity = "1";
            if (ghost) ghost.remove();
            if (preview) preview.remove();

            if (!isDragging) {
                selectedWidgetId = (selectedWidgetId === w.id) ? null : w.id;
                renderGrid();
                return;
            }
            if (canDrop) {
                if (swapTarget) { swapTarget.x = w.x; swapTarget.y = w.y; }
                w.x = targetX; w.y = targetY;
                selectedWidgetId = w.id;
                send({ type: "save_layout", layout });
            }
            renderGrid();
        };

        window.addEventListener("pointermove", onMove);
        window.addEventListener("pointerup", onUp);
        window.addEventListener("pointercancel", onUp);
    };
}

function nudgeSelected(dx, dy) {
    const cols = getCols(), rows = getRows();
    const w = layout.pages[currentPageIdx].widgets.find(x => x.id === selectedWidgetId);
    if (!w) return;
    const nx = Math.max(1, Math.min(cols + 1 - w.w, w.x + dx));
    const ny = Math.max(1, Math.min(rows + 1 - w.h, w.y + dy));
    const hits = getCollisions(nx, ny, w.w, w.h, w.id);
    if (hits.length === 0) {
        w.x = nx; w.y = ny;
        send({ type: "save_layout", layout });
        renderGrid();
    } else if (hits.length === 1) {
        const other = hits[0];
        if (w.x + other.w <= cols + 1 && w.y + other.h <= rows + 1) {
            other.x = w.x; other.y = w.y;
            w.x = nx; w.y = ny;
            send({ type: "save_layout", layout });
            renderGrid();
        }
    }
}

function cycleSizeSelected() {
    const cols = getCols(), rows = getRows();
    const w = layout.pages[currentPageIdx].widgets.find(x => x.id === selectedWidgetId);
    if (!w) return;
    const sizes = [[1,1], [2,1], [1,2], [2,2], [3,1], [4,1], [4,3]];
    const idx = sizes.findIndex(s => s[0] === w.w && s[1] === w.h);
    for (let i = 1; i <= sizes.length; i++) {
        const [nw, nh] = sizes[(idx + i) % sizes.length];
        if (w.x + nw <= cols + 1 && w.y + nh <= rows + 1 && getCollisions(w.x, w.y, nw, nh, w.id).length === 0) {
            w.w = nw; w.h = nh;
            send({ type: "save_layout", layout });
            renderGrid();
            return;
        }
    }
}

function deleteSelected() { if (selectedWidgetId) deleteWidget(selectedWidgetId); }

function deleteWidget(id) {
    const page = layout.pages[currentPageIdx];
    page.widgets = page.widgets.filter(w => w.id !== id);
    if (selectedWidgetId === id) selectedWidgetId = null;
    send({ type: "save_layout", layout });
    renderGrid();
}

function updateLiveStats() {
    const setAll = (cls, val) => document.querySelectorAll("." + cls).forEach(el => el.textContent = val);
    setAll("v-cpu", latestStats.cpu + "%");
    setAll("v-gpu", latestStats.gpu + "%");
    setAll("v-ram", latestStats.ram + "%");
    setAll("v-temp", latestStats.gpu_temp ? latestStats.gpu_temp + "°C" : "N/A");
    setAll("v-dl", latestStats.net_dl);
    setAll("v-ul", latestStats.net_ul);

    const now = new Date();
    setAll("v-clock", now.toTimeString().slice(0, 5));
    setAll("v-date", now.toLocaleDateString("tr-TR", { day: "numeric", month: "short", weekday: "short" }));

    document.querySelectorAll(".v-disks").forEach(dBox => {
        if (latestStats.disks) {
            dBox.innerHTML = latestStats.disks.map(d => `
                <div class="disk-row">
                    <span>${d.mount}</span>
                    <div class="disk-bar"><div class="disk-fill" style="width:${d.percent}%"></div></div>
                    <span>%${Math.round(d.percent)}</span>
                </div>`).join("");
        }
    });
}

function updateLiveAudio(forceRebuild = false) {
    if (!isSliding) {
        document.querySelectorAll(".v-mvol").forEach(el => el.textContent = latestAudio.master_vol + "%");
        document.querySelectorAll(".v-mvol-slider").forEach(el => el.value = latestAudio.master_vol);
    }
    if (!editMode) {
        document.querySelectorAll(".v-mixer").forEach(mixer => {
            const names = latestAudio.sessions.map(s => s.name).join(",");
            if (forceRebuild || mixer.dataset.names !== names) {
                mixer.dataset.names = names;
                mixer.innerHTML = "";
                latestAudio.sessions.forEach(s => {
                    const row = document.createElement("div");
                    row.className = "mixer-item";
                    row.dataset.app = s.name;
                    row.innerHTML = `
                        <span>${s.label}</span>
                        <input type="range" min="0" max="100" value="${s.vol}"
                            onpointerdown="isSliding=true" onpointerup="isSliding=false" onpointercancel="isSliding=false"
                            oninput="send({type:'set_app_vol', app:'${s.name}', value:this.value})">
                        <button style="background:none;border:none;color:white" onclick="send({type:'toggle_app_mute', app:'${s.name}'})">${s.muted ? "🔇" : "🔊"}</button>`;
                    mixer.appendChild(row);
                });
            } else if (!isSliding) {
                latestAudio.sessions.forEach(s => {
                    const row = mixer.querySelector(`[data-app="${s.name}"]`);
                    if (row) {
                        row.querySelector("input").value = s.vol;
                        row.querySelector("button").textContent = s.muted ? "🔇" : "🔊";
                    }
                });
            }
        });
    }
}

function formatTime(sec) {
    return `${String(Math.floor(sec / 60)).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")}`;
}
function togglePomo(e) {
    e.stopPropagation();
    if (pomoTimer) { clearInterval(pomoTimer); pomoTimer = null; }
    else { pomoTimer = setInterval(() => { if (pomoSec > 0) pomoSec--; document.querySelectorAll(".v-pomo").forEach(x => x.textContent = formatTime(pomoSec)); }, 1000); }
    renderGrid();
}
function resetPomo(e) { e.stopPropagation(); clearInterval(pomoTimer); pomoTimer = null; pomoSec = 25 * 60; renderGrid(); }
function toggleSw(e) {
    e.stopPropagation();
    if (swTimer) { clearInterval(swTimer); swTimer = null; }
    else { swTimer = setInterval(() => { swSec++; document.querySelectorAll(".v-sw").forEach(x => x.textContent = formatTime(swSec)); }, 1000); }
    renderGrid();
}
function resetSw(e) { e.stopPropagation(); clearInterval(swTimer); swTimer = null; swSec = 0; renderGrid(); }

function toggleEditMode() {
    editMode = !editMode;
    selectedWidgetId = null;
    document.getElementById("edit-btn").classList.toggle("active", editMode);
    document.getElementById("edit-bar").classList.toggle("hidden", !editMode);
    renderGrid();
}

function resetLayout() {
    if (confirm("Menü varsayılan ayarlara sıfırlansın mı?")) send({ type: "reset_layout" });
}

function findFreeSpot(w, h) {
    const cols = getCols(), rows = getRows();
    for (let y = 1; y <= rows + 1 - h; y++) {
        for (let x = 1; x <= cols + 1 - w; x++) {
            if (getCollisions(x, y, w, h, null).length === 0) return { x, y };
        }
    }
    return { x: 1, y: 1 };
}

function openAddModal() {
    const container = document.getElementById("preset-categories");
    container.innerHTML = "";
    PRESET_GROUPS.forEach(g => {
        const title = document.createElement("div");
        title.className = "preset-section-title";
        title.textContent = g.group;
        container.appendChild(title);

        const grid = document.createElement("div");
        grid.className = "preset-grid";
        g.items.forEach(item => {
            const card = document.createElement("div");
            card.className = "preset-card";
            card.innerHTML = `<div>${item.icon}</div><span>${item.title}</span>`;
            card.onclick = () => {
                const pos = findFreeSpot(item.w || 1, item.h || 1);
                layout.pages[currentPageIdx].widgets.push({
                    id: "w" + Date.now(), color: "#1f6feb", ...item, ...pos
                });
                send({ type: "save_layout", layout });
                closeAddModal();
                renderGrid();
            };
            grid.appendChild(card);
        });
        container.appendChild(grid);
    });
    document.getElementById("add-modal").classList.remove("hidden");
}

function closeAddModal() { document.getElementById("add-modal").classList.add("hidden"); }

function addCustomButton() {
    const pos = findFreeSpot(1, 1);
    layout.pages[currentPageIdx].widgets.push({
        id: "w" + Date.now(), type: "button",
        title: document.getElementById("w-title").value || "Özel",
        icon: document.getElementById("w-icon").value || "⚡",
        kind: document.getElementById("w-kind").value,
        target: document.getElementById("w-target").value,
        ...pos, w: 1, h: 1, color: "#1f6feb"
    });
    send({ type: "save_layout", layout });
    closeAddModal();
    renderGrid();
}

function openDrawer(mode) {
    document.getElementById("drawer").classList.remove("hidden");
    const content = document.getElementById("drawer-content");
    content.innerHTML = "Yükleniyor...";
    if (mode === "apps") { document.getElementById("drawer-title").textContent = "📱 Tüm Uygulamalar"; send({ type: "get_apps" }); }
    else if (mode === "files") { document.getElementById("drawer-title").textContent = "📁 PC Dosya Gezgini"; send({ type: "get_files", path: "" }); }
}
function closeDrawer() { document.getElementById("drawer").classList.add("hidden"); }

function renderAppsDrawer(apps) {
    const content = document.getElementById("drawer-content");
    content.innerHTML = `<input class="search-box" placeholder="Uygulama ara..." oninput="filterList(this.value)">`;
    apps.forEach(a => {
        const div = document.createElement("div");
        div.className = "list-row";
        div.dataset.name = a.name.toLowerCase();
        div.innerHTML = `<span>🚀 ${a.name}</span>`;
        div.onclick = () => send({ type: "action", kind: "app", target: a.path });
        content.appendChild(div);
    });
}
function filterList(q) {
    q = q.toLowerCase();
    document.querySelectorAll("#drawer-content .list-row").forEach(el => {
        el.style.display = el.dataset.name.includes(q) ? "flex" : "none";
    });
}
function renderFilesDrawer(path, items) {
    const content = document.getElementById("drawer-content");
    content.innerHTML = `<div style="font-size:0.75rem;color:#8b949e;margin-bottom:6px">${path}</div>`;
    items.forEach(i => {
        const div = document.createElement("div");
        div.className = "list-row";
        div.innerHTML = `<span>${i.is_dir ? "📁" : "📄"} ${i.name}</span>`;
        div.onclick = () => i.is_dir ? send({ type: "get_files", path: i.path }) : send({ type: "open_file", path: i.path });
        content.appendChild(div);
    });
}

connect();
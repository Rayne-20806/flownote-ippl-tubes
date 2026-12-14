/**
 * FlowNote v2.0 - Modul Kalender & Agenda (UC-07)
 * Sinkronisasi Kalender Akademik (Mode Bulan, Minggu, Hari),
 * Seleksi Tanggal, Tambah Jadwal, & Hapus Agenda Terintegrasi
 * Ref Desain: Gambar 5.1
 */

const CAL_BOOT = (typeof window !== 'undefined' && window.FLOWNOTE_CALENDAR_BOOTSTRAP) ? window.FLOWNOTE_CALENDAR_BOOTSTRAP : {};
const TODAY_YEAR = Number(CAL_BOOT.todayYear) || 2026;
const TODAY_MONTH = Number(CAL_BOOT.todayMonth) || 12;
const TODAY_DAY = Number(CAL_BOOT.todayDay) || 8;
const TODAY_KEY = CAL_BOOT.todayKey || `${TODAY_YEAR}-${String(TODAY_MONTH).padStart(2, '0')}-${String(TODAY_DAY).padStart(2, '0')}`;

const MONTH_NAMES_FULL = [
    '', 'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
    'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'
];

const MONTH_NAMES_SHORT = [
    '', 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
    'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'
];

const WEEKDAY_NAMES_FULL = [
    'Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu'
];

const WEEKDAY_NAMES_SHORT = [
    'SEN', 'SEL', 'RAB', 'KAM', 'JUM', 'SAB', 'MIN'
];

const CATEGORY_META = {
    regular: {
        dotColor: '#7B3F4B',
        badgeLabel: 'Akan Datang',
        badgeClass: 'badge-upcoming'
    },
    discussion: {
        dotColor: '#4A5568',
        badgeLabel: 'Akan Datang',
        badgeClass: 'badge-upcoming'
    },
    deadline: {
        dotColor: '#C53030',
        badgeLabel: 'Tenggat',
        badgeClass: 'badge-deadline'
    },
    consultation: {
        dotColor: '#8E7260',
        badgeLabel: 'Akan Datang',
        badgeClass: 'badge-upcoming'
    }
};

let currentViewMode = 'month'; // 'month' | 'week' | 'day'
let viewMonth = TODAY_MONTH;
let viewYear = TODAY_YEAR;
let selectedDateObj = new Date(TODAY_YEAR, TODAY_MONTH - 1, TODAY_DAY);
let agendaSeqCounter = 100;
let editingScheduleId = null;

// Data agenda dari MySQL (JadwalKalender) keyed by ISO date (YYYY-MM-DD)
const AGENDA_DATA_BY_DATE = (CAL_BOOT && CAL_BOOT.agendaByDate && typeof CAL_BOOT.agendaByDate === 'object')
    ? CAL_BOOT.agendaByDate
    : {};

document.addEventListener('DOMContentLoaded', function () {
    updateSummaryMetrics();
    renderCurrentCalendarView();
    renderAgendaForDate(dateToKey(selectedDateObj));

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeModalAddSchedule();
        }
    });
});

// ==============================================================================
// UTILITY TANGGAL
// ==============================================================================

function pad2(num) {
    return String(num).padStart(2, '0');
}

function toDateKey(year, month, day) {
    return `${year}-${pad2(month)}-${pad2(day)}`;
}

function dateToKey(dateObj) {
    return toDateKey(dateObj.getFullYear(), dateObj.getMonth() + 1, dateObj.getDate());
}

function parseDateKey(dateKey) {
    const parts = String(dateKey).split('-').map(Number);
    if (parts.length !== 3 || parts.some(isNaN)) return null;
    return new Date(parts[0], parts[1] - 1, parts[2]);
}

function formatShortDate(dateObj) {
    return `${dateObj.getDate()} ${MONTH_NAMES_SHORT[dateObj.getMonth() + 1]}`;
}

function formatFullDate(dateObj) {
    const dayName = WEEKDAY_NAMES_FULL[dateObj.getDay()];
    return `${dayName}, ${dateObj.getDate()} ${MONTH_NAMES_FULL[dateObj.getMonth() + 1]} ${dateObj.getFullYear()}`;
}

function parseStartMinutes(timeStr) {
    const match = String(timeStr || '').match(/(\d{1,2})[:.](\d{2})/);
    if (!match) return 9999;
    return parseInt(match[1], 10) * 60 + parseInt(match[2], 10);
}

function formatHourSlot(timeStr) {
    const match = String(timeStr || '').match(/(\d{1,2})[:.](\d{2})/);
    if (!match) return '09:00';
    return `${pad2(parseInt(match[1], 10))}:${pad2(parseInt(match[2], 10))}`;
}

function getNowMinutesInfo() {
    const now = new Date();
    const dateKey = toDateKey(now.getFullYear(), now.getMonth() + 1, now.getDate());
    const minutes = now.getHours() * 60 + now.getMinutes();
    return {
        dateKey,
        minutes,
        hhmm: `${pad2(now.getHours())}:${pad2(now.getMinutes())}`,
    };
}

function isDateKeyPast(dateKey) {
    if (!dateKey) return false;
    return dateKey < getNowMinutesInfo().dateKey;
}

function isTimePastOnDate(dateKey, timeStr) {
    const nowInfo = getNowMinutesInfo();
    if (!dateKey || dateKey < nowInfo.dateKey) return true;
    if (dateKey > nowInfo.dateKey) return false;
    return parseStartMinutes(timeStr) < nowInfo.minutes;
}

function suggestNextFutureTimeStr(minMinutesAhead) {
    const nowInfo = getNowMinutesInfo();
    const nextMins = Math.min(23 * 60 + 59, nowInfo.minutes + (minMinutesAhead || 5));
    return `${pad2(Math.floor(nextMins / 60))}:${pad2(nextMins % 60)}`;
}

function sortAgendaItems(items) {
    return [...items].sort((a, b) => parseStartMinutes(a.time) - parseStartMinutes(b.time));
}

// ==============================================================================
// SINKRONISASI SELEKSI TANGGAL & RENDER VIEW (BULAN / MINGGU / HARI)
// ==============================================================================

/**
 * Dipanggil dari atribut onclick sel bulan (compat & selektif)
 */
function selectCalendarDate(day, inMonth) {
    if (!inMonth) return;
    const key = toDateKey(viewYear, viewMonth, day);
    selectCalendarDateByKey(key);
}

/**
 * Memilih tanggal berdasarkan key YYYY-MM-DD dari tampilan Bulan, Minggu, atau Hari
 */
function selectCalendarDateByKey(dateKey) {
    const parsed = parseDateKey(dateKey);
    if (!parsed) return;

    selectedDateObj = parsed;
    viewYear = parsed.getFullYear();
    viewMonth = parsed.getMonth() + 1;

    renderCurrentCalendarView();
    renderAgendaForDate(dateKey);
}

/**
 * Toggle mode tampilan: 'month' | 'week' | 'day'
 */
function setCalendarView(viewMode) {
    if (!['month', 'week', 'day'].includes(viewMode)) return;
    currentViewMode = viewMode;

    // Pastikan bulan tampilan selaras dengan tanggal aktif saat berpindah mode
    viewYear = selectedDateObj.getFullYear();
    viewMonth = selectedDateObj.getMonth() + 1;

    const btnMonth = document.getElementById('btnViewMonth');
    const btnWeek = document.getElementById('btnViewWeek');
    const btnDay = document.getElementById('btnViewDay');

    [btnMonth, btnWeek, btnDay].forEach(btn => {
        if (!btn) return;
        btn.classList.remove('active');
        btn.setAttribute('aria-selected', 'false');
    });

    const activeBtn = viewMode === 'month' ? btnMonth : viewMode === 'week' ? btnWeek : btnDay;
    if (activeBtn) {
        activeBtn.classList.add('active');
        activeBtn.setAttribute('aria-selected', 'true');
    }

    renderCurrentCalendarView();

    const labelMap = { month: 'BULANAN', week: 'MINGGUAN', day: 'HARIAN' };
    if (typeof showToast === 'function') {
        showToast(`Tampilan kalender diubah ke mode ${labelMap[viewMode]}.`);
    }
}

/**
 * Render tampilan aktif (Bulan / Minggu / Hari) sesuai state terkini
 */
function renderCurrentCalendarView() {
    const monthViewEl = document.getElementById('calendarMonthView');
    const weekViewEl = document.getElementById('calendarWeekView');
    const dayViewEl = document.getElementById('calendarDayView');
    const titleEl = document.getElementById('calendarMonthTitle');
    const btnPrev = document.getElementById('btnCalPrev');
    const btnNext = document.getElementById('btnCalNext');
    const hintTextEl = document.getElementById('calendarLegendHintText');

    if (monthViewEl) monthViewEl.style.display = currentViewMode === 'month' ? 'block' : 'none';
    if (weekViewEl) weekViewEl.style.display = currentViewMode === 'week' ? 'block' : 'none';
    if (dayViewEl) dayViewEl.style.display = currentViewMode === 'day' ? 'flex' : 'none';

    if (currentViewMode === 'month') {
        if (titleEl) titleEl.textContent = `${MONTH_NAMES_FULL[viewMonth]} ${viewYear}`;
        if (btnPrev) btnPrev.title = 'Bulan Sebelumnya';
        if (btnNext) btnNext.title = 'Bulan Berikutnya';
        if (hintTextEl) hintTextEl.textContent = 'Klik tanggal untuk melihat rekap detail';
        renderMonthGrid();
    } else if (currentViewMode === 'week') {
        const weekDates = getWeekDates(selectedDateObj);
        if (titleEl) titleEl.textContent = formatWeekRangeTitle(weekDates[0], weekDates[6]);
        if (btnPrev) btnPrev.title = 'Minggu Sebelumnya';
        if (btnNext) btnNext.title = 'Minggu Berikutnya';
        if (hintTextEl) hintTextEl.textContent = 'Klik kolom hari untuk kelola agenda tanggal tersebut';
        renderWeekView(weekDates);
    } else {
        if (titleEl) titleEl.textContent = formatFullDate(selectedDateObj);
        if (btnPrev) btnPrev.title = 'Hari Sebelumnya';
        if (btnNext) btnNext.title = 'Hari Berikutnya';
        if (hintTextEl) hintTextEl.textContent = 'Klik slot waktu kosong untuk tambah jadwal cepat';
        renderDayView();
    }
}

/**
 * Render Grid Bulanan Nyata (28-31 hari per bulan + padding Senin-Minggu)
 */
function renderMonthGrid() {
    const gridEl = document.getElementById('calendarGridDays');
    if (!gridEl) return;

    const firstOfMonth = new Date(viewYear, viewMonth - 1, 1);
    const startOffset = (firstOfMonth.getDay() + 6) % 7; // Senin = 0 .. Minggu = 6
    const daysInMonth = new Date(viewYear, viewMonth, 0).getDate();
    const prevMonthLastDay = new Date(viewYear, viewMonth - 1, 0).getDate();
    const totalCells = Math.ceil((startOffset + daysInMonth) / 7) * 7;
    const activeKey = dateToKey(selectedDateObj);

    gridEl.innerHTML = '';

    for (let i = 0; i < totalCells; i++) {
        const cell = document.createElement('div');

        if (i < startOffset) {
            // Hari akhir bulan sebelumnya
            const prevDay = prevMonthLastDay - startOffset + i + 1;
            cell.className = 'cal-date-cell out-month';
            cell.innerHTML = `<span class="cal-date-num">${prevDay}</span><div class="cal-event-dots"></div>`;
        } else if (i >= startOffset + daysInMonth) {
            // Hari awal bulan berikutnya
            const nextDay = i - (startOffset + daysInMonth) + 1;
            cell.className = 'cal-date-cell out-month';
            cell.innerHTML = `<span class="cal-date-num">${nextDay}</span><div class="cal-event-dots"></div>`;
        } else {
            const dayNum = i - startOffset + 1;
            const dateKey = toDateKey(viewYear, viewMonth, dayNum);
            const events = AGENDA_DATA_BY_DATE[dateKey] || [];

            let cls = 'cal-date-cell';
            if (dateKey === activeKey) cls += ' selected';
            if (dateKey === TODAY_KEY) cls += ' is-today';

            cell.className = cls;
            cell.dataset.day = String(dayNum);
            cell.dataset.dateKey = dateKey;
            cell.onclick = function () {
                selectCalendarDateByKey(dateKey);
            };

            const dots = events.slice(0, 4).map(ev => `<span class="cal-dot ${ev.category || 'regular'}"></span>`).join('');
            const todayMarker = dateKey === TODAY_KEY ? `<span class="cal-today-tag" title="Hari Ini (${TODAY_KEY})"></span>` : '';

            cell.innerHTML = `
                ${todayMarker}
                <span class="cal-date-num">${dayNum}</span>
                <div class="cal-event-dots">${dots}</div>
            `;
        }

        gridEl.appendChild(cell);
    }
}

/**
 * Mengambil 7 tanggal (Senin s.d. Minggu) yang memuat anchorDate
 */
function getWeekDates(anchorDate) {
    const mondayOffset = (anchorDate.getDay() + 6) % 7;
    const monday = new Date(anchorDate.getFullYear(), anchorDate.getMonth(), anchorDate.getDate() - mondayOffset);
    const list = [];
    for (let i = 0; i < 7; i++) {
        list.push(new Date(monday.getFullYear(), monday.getMonth(), monday.getDate() + i));
    }
    return list;
}

function formatWeekRangeTitle(startDate, endDate) {
    const sDay = startDate.getDate();
    const eDay = endDate.getDate();
    const sMonth = MONTH_NAMES_SHORT[startDate.getMonth() + 1];
    const eMonth = MONTH_NAMES_SHORT[endDate.getMonth() + 1];
    const sYear = startDate.getFullYear();
    const eYear = endDate.getFullYear();

    if (sYear === eYear && sMonth === eMonth) {
        return `${sDay} – ${eDay} ${eMonth} ${eYear}`;
    }
    if (sYear === eYear) {
        return `${sDay} ${sMonth} – ${eDay} ${eMonth} ${eYear}`;
    }
    return `${sDay} ${sMonth} ${sYear} – ${eDay} ${eMonth} ${eYear}`;
}

/**
 * Render Tampilan Mingguan (7 Kolom Hari Sen-Min + Kartu Agenda)
 */
function renderWeekView(weekDates) {
    const weekEl = document.getElementById('calendarWeekView');
    if (!weekEl) return;

    const activeKey = dateToKey(selectedDateObj);
    const grid = document.createElement('div');
    grid.className = 'calendar-week-grid';

    weekDates.forEach((dObj, idx) => {
        const key = dateToKey(dObj);
        const events = sortAgendaItems(AGENDA_DATA_BY_DATE[key] || []);
        const isSelected = key === activeKey;
        const isToday = key === TODAY_KEY;

        const col = document.createElement('div');
        col.className = `calendar-week-col${isSelected ? ' selected' : ''}`;
        col.dataset.dateKey = key;
        col.onclick = function () {
            selectCalendarDateByKey(key);
        };

        const chipsHtml = events.length > 0
            ? events.map(ev => `
                <div class="week-event-chip" style="border-left-color: ${ev.dotColor};">
                    <span class="week-event-time">${escapeHtml(ev.time)}</span>
                    <span class="week-event-title">${escapeHtml(ev.title)}</span>
                </div>
            `).join('')
            : '<div class="week-col-empty">Tidak ada agenda</div>';

        const todayPill = isToday ? '<span class="week-col-today-pill">Hari Ini</span>' : '';

        col.innerHTML = `
            <div class="week-col-header">
                <span class="week-col-dayname">${WEEKDAY_NAMES_SHORT[idx]}</span>
                <span class="week-col-datenum">${dObj.getDate()}</span>
                ${todayPill}
            </div>
            <div class="week-col-events">
                ${chipsHtml}
            </div>
        `;
        grid.appendChild(col);
    });

    weekEl.innerHTML = '';
    weekEl.appendChild(grid);
}

/**
 * Render Tampilan Harian (Timeline Jadwal per Jam untuk Tanggal Terpilih)
 */
function renderDayView() {
    const dayEl = document.getElementById('calendarDayView');
    if (!dayEl) return;

    const activeKey = dateToKey(selectedDateObj);
    const events = sortAgendaItems(AGENDA_DATA_BY_DATE[activeKey] || []);
    const isToday = activeKey === TODAY_KEY;
    const countLabel = events.length > 0 ? `${events.length} Agenda Terjadwal` : 'Belum ada agenda terjadwal';

    // Kumpulkan slot jam dasar + jam spesifik agenda pada tanggal ini
    const baselineHours = ['08:00', '10:00', '12:00', '14:00', '16:00', '18:00', '20:00', '23:59'];
    const slotMap = {};
    baselineHours.forEach(h => { slotMap[h] = []; });

    events.forEach(ev => {
        const slotKey = formatHourSlot(ev.time);
        if (!slotMap[slotKey]) {
            slotMap[slotKey] = [];
        }
        slotMap[slotKey].push(ev);
    });

    const sortedSlotKeys = Object.keys(slotMap).sort((a, b) => parseStartMinutes(a) - parseStartMinutes(b));

    const timelineRowsHtml = sortedSlotKeys.map(hourKey => {
        const slotEvents = slotMap[hourKey];
        const slotPast = isTimePastOnDate(activeKey, hourKey);
        const contentHtml = slotEvents.length > 0
            ? slotEvents.map(ev => `
                <div class="day-timeline-event" style="border-left-color: ${ev.dotColor};">
                    <div class="day-timeline-ev-main">
                        <h4 class="day-timeline-ev-title">${escapeHtml(ev.title)}</h4>
                        <span class="day-timeline-ev-meta">${escapeHtml(ev.time)} • ${escapeHtml(ev.desc)}</span>
                    </div>
                    <div class="agenda-top-actions">
                        <span class="agenda-status-pill ${ev.badgeClass}">${escapeHtml(ev.badge)}</span>
                        <button type="button" class="btn-agenda-edit" onclick="openModalEditSchedule('${escapeHtml(ev.id)}')" title="Ubah jadwal ini" aria-label="Ubah agenda ${escapeHtml(ev.title)}">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"></path><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path></svg>
                        </button>
                        <button type="button" class="btn-agenda-delete" onclick="deleteAgendaItem('${escapeHtml(ev.id)}')" title="Hapus agenda ini" aria-label="Hapus agenda ${escapeHtml(ev.title)}">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                        </button>
                    </div>
                </div>
            `).join('')
            : (slotPast
                ? `<span class="day-slot-past-label">Waktu sudah lewat (${hourKey})</span>`
                : `<button type="button" class="day-slot-empty-btn" onclick="openModalAddSchedule('${hourKey}')">+ Tambah jadwal pukul ${hourKey}</button>`);

        return `
            <div class="day-slot-row">
                <div class="day-slot-hour">${hourKey}</div>
                <div class="day-slot-content">${contentHtml}</div>
            </div>
        `;
    }).join('');

    dayEl.innerHTML = `
        <div class="calendar-day-banner">
            <div class="day-banner-left">
                <div class="day-banner-box">
                    <span class="day-banner-num">${selectedDateObj.getDate()}</span>
                    <span class="day-banner-mon">${MONTH_NAMES_SHORT[selectedDateObj.getMonth() + 1]}</span>
                </div>
                <div class="day-banner-meta">
                    <h3 class="day-banner-title">${formatFullDate(selectedDateObj)}${isToday ? ' (Hari Ini)' : ''}</h3>
                    <span class="day-banner-sub">${countLabel}</span>
                </div>
            </div>
            ${isDateKeyPast(activeKey)
                ? '<span class="day-past-lock-pill">Tanggal Sudah Lewat</span>'
                : '<button type="button" class="btn-day-quick-add" onclick="openModalAddSchedule()">+ Tambah di Tanggal Ini</button>'}
        </div>
        <div class="day-timeline-list">
            ${timelineRowsHtml}
        </div>
    `;
}

// ==============================================================================
// PANEL KANAN: AGENDA HARI INI + HAPUS AGENDA
// ==============================================================================

/**
 * Render daftar agenda pada panel kanan sesuai tanggal terpilih
 */
function renderAgendaForDate(dateKey) {
    const container = document.getElementById('agendaItemsList');
    const badgeEl = document.getElementById('selectedAgendaDateBadge');
    const addBtnRight = document.getElementById('btnAddScheduleRight');
    const dateObj = parseDateKey(dateKey) || selectedDateObj;
    const dateIsPast = isDateKeyPast(dateKey);

    if (badgeEl) {
        badgeEl.textContent = formatShortDate(dateObj);
    }
    if (addBtnRight) {
        addBtnRight.disabled = dateIsPast;
        addBtnRight.classList.toggle('is-disabled', dateIsPast);
        addBtnRight.title = dateIsPast
            ? 'Tidak dapat menambah jadwal baru pada tanggal yang sudah lewat.'
            : 'Tambahkan jadwal baru pada tanggal terpilih.';
        addBtnRight.innerHTML = dateIsPast
            ? '<span>Tanggal Sudah Lewat</span>'
            : '<span>+</span><span>Tambah Jadwal</span>';
    }
    if (!container) return;

    const items = sortAgendaItems(AGENDA_DATA_BY_DATE[dateKey] || []);
    container.innerHTML = '';

    if (items.length === 0) {
        const emptyActionHtml = dateIsPast
            ? '<span class="day-past-lock-pill">Tidak dapat menambah jadwal pada tanggal lampau</span>'
            : '<button type="button" class="btn-day-quick-add" onclick="openModalAddSchedule()">+ Tambah Jadwal</button>';
        container.innerHTML = `
            <div class="agenda-empty-state">
                <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>
                <p>Belum ada agenda terjadwal pada <strong>${formatShortDate(dateObj)}</strong>.</p>
                ${emptyActionHtml}
            </div>
        `;
        return;
    }

    items.forEach(item => {
        const article = document.createElement('article');
        article.className = 'agenda-item-card';
        article.id = `agendaCard-${item.id}`;
        article.innerHTML = `
            <div class="agenda-item-top">
                <div class="agenda-time-dot-group">
                    <span class="agenda-time-dot" style="background-color: ${item.dotColor};"></span>
                    <span>${escapeHtml(item.time)}</span>
                </div>
                <div class="agenda-top-actions">
                    <span class="agenda-status-pill ${item.badgeClass}">${escapeHtml(item.badge)}</span>
                    <button type="button" class="btn-agenda-edit" onclick="openModalEditSchedule('${escapeHtml(item.id)}')" title="Ubah jadwal ini" aria-label="Ubah agenda ${escapeHtml(item.title)}">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <path d="M12 20h9"></path>
                            <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
                        </svg>
                    </button>
                    <button type="button" class="btn-agenda-delete" onclick="deleteAgendaItem('${escapeHtml(item.id)}')" title="Hapus agenda ini" aria-label="Hapus agenda ${escapeHtml(item.title)}">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                            <polyline points="3 6 5 6 21 6"></polyline>
                            <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                        </svg>
                    </button>
                </div>
            </div>
            <h3 class="agenda-item-title">${escapeHtml(item.title)}</h3>
            <p class="agenda-item-desc">${escapeHtml(item.desc)}</p>
        `;
        container.appendChild(article);
    });
}

/**
 * Menghapus agenda dari MySQL & menyinkronkan titik/tampilan kalender kiri
 */
async function deleteAgendaItem(agendaId) {
    try {
        const res = await fetch(`/api/calendar/${encodeURIComponent(agendaId)}`, {
            method: 'DELETE'
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            if (typeof showToast === 'function') showToast(payload.message || 'Gagal menghapus agenda.');
            return;
        }
    } catch (err) {
        if (typeof showToast === 'function') showToast('Gagal terhubung ke server.');
        return;
    }

    let removedItem = null;
    let targetKey = null;

    const activeKey = dateToKey(selectedDateObj);
    const searchOrder = [activeKey, ...Object.keys(AGENDA_DATA_BY_DATE).filter(k => k !== activeKey)];

    for (const key of searchOrder) {
        const list = AGENDA_DATA_BY_DATE[key];
        if (!list) continue;
        const idx = list.findIndex(item => item.id === agendaId);
        if (idx !== -1) {
            removedItem = list.splice(idx, 1)[0];
            targetKey = key;
            if (list.length === 0) {
                delete AGENDA_DATA_BY_DATE[key];
            }
            break;
        }
    }

    if (!removedItem) return;

    updateSummaryMetrics();
    renderAgendaForDate(activeKey);
    renderCurrentCalendarView();

    if (typeof showToast === 'function') {
        showToast(`Agenda "${removedItem.title}" (${formatShortDate(parseDateKey(targetKey) || selectedDateObj)}) berhasil dihapus.`);
    }
}

/**
 * Memperbarui metrik ringkasan agenda di bagian bawah langsung dari data MySQL bulan aktif
 */
function updateSummaryMetrics() {
    const monthPrefix = `${viewYear}-${pad2(viewMonth)}-`;
    let total = 0;
    let done = 0;
    let upcoming = 0;
    let critical = 0;
    const catCounts = { regular: 0, discussion: 0, deadline: 0, consultation: 0 };

    Object.entries(AGENDA_DATA_BY_DATE).forEach(([dKey, list]) => {
        if (!dKey.startsWith(monthPrefix)) return;
        list.forEach(item => {
            total++;
            if (item.badgeClass === 'badge-done') done++;
            else upcoming++;
            if (item.category === 'deadline' || item.badgeClass === 'badge-deadline') critical++;
            const cKey = Object.prototype.hasOwnProperty.call(catCounts, item.category) ? item.category : 'regular';
            catCounts[cKey]++;
        });
    });

    const pct = total > 0 ? Math.round((done / total) * 100) : 0;

    const totalEl = document.getElementById('summaryTotalAgendaCount');
    const totalSubEl = document.getElementById('summaryTotalSubtext');
    const ratioEl = document.getElementById('summaryStatusRatio');
    const subEl = document.getElementById('summaryProgressSubtext');
    const critEl = document.getElementById('summaryCriticalCount');
    const critSubEl = document.getElementById('summaryCriticalSubtext');

    if (totalEl) totalEl.textContent = String(total);
    if (totalSubEl) totalSubEl.textContent = `• Data tersimpan bulan ${MONTH_NAMES_FULL[viewMonth]}`;
    if (ratioEl) ratioEl.textContent = `${done} / ${upcoming}`;
    if (subEl) subEl.textContent = `• ${pct}% progres kegiatan bulan ${MONTH_NAMES_FULL[viewMonth]}`;
    if (critEl) critEl.textContent = String(critical);
    if (critSubEl) critSubEl.textContent = `• ${critical} agenda tenggat/evaluasi bulan ini`;

    const badgeUnits = { regular: 'Sesi', discussion: 'Sesi', deadline: 'Jadwal', consultation: 'Sesi' };
    Object.keys(catCounts).forEach(k => {
        const badgeEl = document.getElementById(`catCountBadge-${k}`);
        if (badgeEl) badgeEl.textContent = `${catCounts[k]} ${badgeUnits[k]}`;
    });
}

// ==============================================================================
// NAVIGASI PERIODE (BULAN / MINGGU / HARI) & HARI INI
// ==============================================================================

/**
 * Navigasi periode sesuai mode aktif:
 * - 'month': ±1 bulan (dan memilih tanggal valid pertama/sebelumnya di bulan itu)
 * - 'week' : ±7 hari
 * - 'day'  : ±1 hari
 */
function navigateCalendarPeriod(direction) {
    if (currentViewMode === 'month') {
        viewMonth += direction;
        if (viewMonth > 12) {
            viewMonth = 1;
            viewYear++;
        } else if (viewMonth < 1) {
            viewMonth = 12;
            viewYear--;
        }
        const maxDay = new Date(viewYear, viewMonth, 0).getDate();
        const clampedDay = Math.min(selectedDateObj.getDate(), maxDay);
        selectedDateObj = new Date(viewYear, viewMonth - 1, clampedDay);
    } else if (currentViewMode === 'week') {
        selectedDateObj = new Date(selectedDateObj.getFullYear(), selectedDateObj.getMonth(), selectedDateObj.getDate() + (direction * 7));
        viewYear = selectedDateObj.getFullYear();
        viewMonth = selectedDateObj.getMonth() + 1;
    } else {
        selectedDateObj = new Date(selectedDateObj.getFullYear(), selectedDateObj.getMonth(), selectedDateObj.getDate() + direction);
        viewYear = selectedDateObj.getFullYear();
        viewMonth = selectedDateObj.getMonth() + 1;
    }

    renderCurrentCalendarView();
    renderAgendaForDate(dateToKey(selectedDateObj));

    const titleText = document.getElementById('calendarMonthTitle')?.textContent || '';
    if (typeof showToast === 'function' && titleText) {
        showToast(`Menampilkan kalender: ${titleText}.`);
    }
}

// Alias backward-compatible
function navigateCalendarMonth(direction) {
    navigateCalendarPeriod(direction);
}

/**
 * Reset kalender ke Hari Ini pada mode tampilan apa pun
 */
function resetCalendarToToday() {
    viewYear = TODAY_YEAR;
    viewMonth = TODAY_MONTH;
    selectedDateObj = new Date(TODAY_YEAR, TODAY_MONTH - 1, TODAY_DAY);

    renderCurrentCalendarView();
    renderAgendaForDate(TODAY_KEY);

    if (typeof showToast === 'function') {
        showToast(`Tampilan kalender dikembalikan ke hari ini (${TODAY_KEY}).`);
    }
}

// ==============================================================================
// MODAL TAMBAH JADWAL AGENDA
// ==============================================================================

function syncScheduleTimeConstraint(forceAutoAdjust) {
    const nowInfo = getNowMinutesInfo();
    const inputDate = document.getElementById('inputScheduleDate');
    const inputStart = document.getElementById('inputScheduleStartTime');
    const inputEnd = document.getElementById('inputScheduleEndTime');
    const hintEl = document.getElementById('scheduleTimeHint');
    if (!inputDate || !inputStart) return;

    inputDate.min = nowInfo.dateKey;
    const targetKey = inputDate.value || nowInfo.dateKey;
    const isTodaySelected = targetKey === nowInfo.dateKey;

    if (isTodaySelected) {
        inputStart.min = nowInfo.hhmm;
        if (forceAutoAdjust || isTimePastOnDate(targetKey, inputStart.value)) {
            const suggestedStart = suggestNextFutureTimeStr(5);
            if (!inputStart.value || isTimePastOnDate(targetKey, inputStart.value)) {
                inputStart.value = suggestedStart;
                if (inputEnd) {
                    const endMins = Math.min(23 * 60 + 59, parseStartMinutes(suggestedStart) + 60);
                    inputEnd.value = `${pad2(Math.floor(endMins / 60))}:${pad2(endMins % 60)}`;
                }
            }
        }
        if (hintEl) {
            hintEl.textContent = `Agenda hari ini hanya dapat dijadwalkan mulai pukul ${nowInfo.hhmm} WIB ke atas.`;
            hintEl.style.display = 'block';
        }
    } else {
        inputStart.removeAttribute('min');
        if (hintEl) {
            hintEl.style.display = 'none';
            hintEl.textContent = '';
        }
    }
}

function findScheduleById(agendaId) {
    for (const [dKey, list] of Object.entries(AGENDA_DATA_BY_DATE)) {
        const idx = list.findIndex(item => item.id === agendaId);
        if (idx !== -1) {
            return { dateKey: dKey, index: idx, item: list[idx] };
        }
    }
    return null;
}

function setScheduleModalMode(isEdit) {
    const titleEl = document.getElementById('modalAddScheduleTitle');
    const submitBtn = document.getElementById('btnSubmitSchedule');
    if (titleEl) {
        titleEl.textContent = isEdit ? 'Ubah Jadwal Agenda' : 'Tambah Jadwal Agenda';
    }
    if (submitBtn) {
        submitBtn.textContent = isEdit ? 'Simpan Perubahan' : '+ Simpan Jadwal';
    }
}

function openModalEditSchedule(agendaId) {
    const found = findScheduleById(agendaId);
    if (!found) {
        if (typeof showToast === 'function') showToast('Data jadwal tidak ditemukan.');
        return;
    }
    const item = found.item;
    const nowInfo = getNowMinutesInfo();
    editingScheduleId = item.id;
    setScheduleModalMode(true);

    const modal = document.getElementById('modalAddSchedule');
    if (modal) modal.style.display = 'flex';

    const inputTitle = document.getElementById('inputScheduleTitle');
    const inputDate = document.getElementById('inputScheduleDate');
    const selectCat = document.getElementById('selectScheduleCategory');
    const inputStart = document.getElementById('inputScheduleStartTime');
    const inputEnd = document.getElementById('inputScheduleEndTime');
    const inputDesc = document.getElementById('inputScheduleDesc');

    if (inputTitle) {
        inputTitle.value = item.title || '';
        setTimeout(() => inputTitle.focus(), 50);
    }
    const itemDateKey = item.dateKey || found.dateKey || nowInfo.dateKey;
    const startVal = item.startTime || formatHourSlot(item.time);
    let endVal = item.endTime || '';
    if (!endVal) {
        const endMins = Math.min(23 * 60 + 59, parseStartMinutes(startVal) + 60);
        endVal = `${pad2(Math.floor(endMins / 60))}:${pad2(endMins % 60)}`;
    }

    if (inputDate) {
        inputDate.min = nowInfo.dateKey;
        inputDate.value = isDateKeyPast(itemDateKey) ? nowInfo.dateKey : itemDateKey;
    }
    if (selectCat) {
        selectCat.value = item.category || 'regular';
    }
    if (inputStart) inputStart.value = startVal;
    if (inputEnd) inputEnd.value = endVal;
    if (inputDesc) {
        inputDesc.value = (typeof item.descRaw === 'string') ? item.descRaw : '';
    }

    syncScheduleTimeConstraint(false);
}

function openModalAddSchedule(prefillStartTime) {
    const activeKey = dateToKey(selectedDateObj);
    const nowInfo = getNowMinutesInfo();

    if (isDateKeyPast(activeKey)) {
        if (typeof showToast === 'function') {
            showToast('Tidak dapat menambahkan jadwal pada tanggal yang sudah lewat.');
        }
        return;
    }

    if (prefillStartTime && isTimePastOnDate(activeKey, prefillStartTime)) {
        if (typeof showToast === 'function') {
            showToast(`Pukul ${prefillStartTime} sudah lewat untuk hari ini (sekarang ${nowInfo.hhmm}).`);
        }
        return;
    }

    editingScheduleId = null;
    setScheduleModalMode(false);

    const modal = document.getElementById('modalAddSchedule');
    if (modal) modal.style.display = 'flex';

    const inputDate = document.getElementById('inputScheduleDate');
    if (inputDate) {
        inputDate.min = nowInfo.dateKey;
        inputDate.value = activeKey;
    }

    const selectCat = document.getElementById('selectScheduleCategory');
    if (selectCat) selectCat.value = 'regular';

    const inputStart = document.getElementById('inputScheduleStartTime');
    const inputEnd = document.getElementById('inputScheduleEndTime');
    if (prefillStartTime && inputStart) {
        inputStart.value = prefillStartTime;
        if (inputEnd) {
            const mins = parseStartMinutes(prefillStartTime);
            const endMins = Math.min(23 * 60 + 59, mins + 120);
            inputEnd.value = `${pad2(Math.floor(endMins / 60))}:${pad2(endMins % 60)}`;
        }
    } else if (inputStart) {
        const defaultStart = activeKey === nowInfo.dateKey ? suggestNextFutureTimeStr(5) : '09:00';
        inputStart.value = defaultStart;
        if (inputEnd) {
            const endMins = Math.min(23 * 60 + 59, parseStartMinutes(defaultStart) + 60);
            inputEnd.value = `${pad2(Math.floor(endMins / 60))}:${pad2(endMins % 60)}`;
        }
    }

    syncScheduleTimeConstraint(!prefillStartTime);

    const inputTitle = document.getElementById('inputScheduleTitle');
    if (inputTitle) {
        inputTitle.value = '';
        setTimeout(() => inputTitle.focus(), 50);
    }

    const inputDesc = document.getElementById('inputScheduleDesc');
    if (inputDesc) inputDesc.value = '';
}

function closeModalAddSchedule() {
    editingScheduleId = null;
    setScheduleModalMode(false);
    const modal = document.getElementById('modalAddSchedule');
    if (modal) modal.style.display = 'none';
}

function handleScheduleOverlayClick(event) {
    if (event.target && event.target.id === 'modalAddSchedule') {
        closeModalAddSchedule();
    }
}

async function handleAddScheduleSubmit(event) {
    event.preventDefault();
    const inputTitle = document.getElementById('inputScheduleTitle');
    const inputDate = document.getElementById('inputScheduleDate');
    const selectCat = document.getElementById('selectScheduleCategory');
    const inputStart = document.getElementById('inputScheduleStartTime');
    const inputEnd = document.getElementById('inputScheduleEndTime');
    const inputDesc = document.getElementById('inputScheduleDesc');

    if (!inputTitle || !inputTitle.value.trim()) return;

    const targetDateKey = (inputDate && inputDate.value) ? inputDate.value : dateToKey(selectedDateObj);
    const title = inputTitle.value.trim();
    const categoryVal = (selectCat && selectCat.value) ? selectCat.value : 'regular';
    const startVal = (inputStart && inputStart.value) ? inputStart.value : '09:00';
    const endVal = (inputEnd && inputEnd.value) ? inputEnd.value : '';
    const desc = inputDesc ? inputDesc.value.trim() : '';

    const nowInfo = getNowMinutesInfo();
    if (isDateKeyPast(targetDateKey)) {
        if (typeof showToast === 'function') {
            showToast('Tidak dapat menjadwalkan agenda pada tanggal yang sudah lewat.');
        }
        if (inputDate) inputDate.focus();
        return;
    }
    if (isTimePastOnDate(targetDateKey, startVal)) {
        if (typeof showToast === 'function') {
            showToast(`Jam mulai (${startVal}) sudah melewati waktu sekarang (${nowInfo.hhmm}). Pilih jam setelah pukul sekarang.`);
        }
        if (inputStart) inputStart.focus();
        return;
    }
    if (endVal && parseStartMinutes(endVal) <= parseStartMinutes(startVal)) {
        if (typeof showToast === 'function') {
            showToast(`Jam selesai (${endVal}) harus lebih lambat daripada jam mulai (${startVal}).`);
        }
        if (inputEnd) inputEnd.focus();
        return;
    }

    const isEditing = Boolean(editingScheduleId);
    const endpoint = isEditing
        ? `/api/calendar/${encodeURIComponent(editingScheduleId)}`
        : '/api/calendar';
    const method = isEditing ? 'PUT' : 'POST';

    try {
        const res = await fetch(endpoint, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title: title,
                date: targetDateKey,
                startTime: startVal,
                endTime: endVal,
                category: categoryVal,
                desc: desc,
                pengingatAktif: true
            })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success || !payload.data || !payload.data.event) {
            if (typeof showToast === 'function') showToast(payload.message || 'Gagal menyimpan jadwal.');
            return;
        }

        const savedAgendaItem = payload.data.event;
        const resolvedKey = savedAgendaItem.dateKey || targetDateKey;

        if (isEditing) {
            const prev = findScheduleById(editingScheduleId);
            if (prev) {
                AGENDA_DATA_BY_DATE[prev.dateKey].splice(prev.index, 1);
                if (AGENDA_DATA_BY_DATE[prev.dateKey].length === 0) {
                    delete AGENDA_DATA_BY_DATE[prev.dateKey];
                }
            }
        }

        const parsedTarget = parseDateKey(resolvedKey);
        if (parsedTarget) {
            selectedDateObj = parsedTarget;
            viewYear = parsedTarget.getFullYear();
            viewMonth = parsedTarget.getMonth() + 1;
        }

        if (!AGENDA_DATA_BY_DATE[resolvedKey]) {
            AGENDA_DATA_BY_DATE[resolvedKey] = [];
        }
        AGENDA_DATA_BY_DATE[resolvedKey].push(savedAgendaItem);

        updateSummaryMetrics();
        renderCurrentCalendarView();
        renderAgendaForDate(resolvedKey);

        closeModalAddSchedule();
        if (typeof showToast === 'function') {
            const actionText = isEditing ? 'diperbarui' : 'disimpan';
            showToast(`Jadwal "${title}" (${savedAgendaItem.time}) berhasil ${actionText}!`);
        }
    } catch (err) {
        if (typeof showToast === 'function') showToast('Gagal terhubung ke server saat menyimpan jadwal.');
    }
}

function escapeHtml(text) {
    if (!text) return '';
    return String(text)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

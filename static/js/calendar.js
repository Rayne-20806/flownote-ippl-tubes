/**
 * FlowNote v2.0 - Modul Kalender & Agenda (UC-07)
 * Sinkronisasi Kalender Akademik, Seleksi Tanggal, & Pop-up Tambah Jadwal
 * Ref Desain: Gambar 5.1
 */

let currentCalendarMonth = 10; // Oktober
let currentCalendarYear = 2026;
let currentSelectedDay = 20;

// Data mock agenda per tanggal
const AGENDA_DATA_BY_DAY = {
    20: [
        {
            id: "EVT-001",
            time: "08:00 – 10:00",
            title: "Kuliah IPPL",
            desc: "Implementasi Pola Perancangan Perangkat Lunak • Lab 302",
            badge: "Selesai",
            badgeClass: "badge-done",
            dotColor: "#7B3F4B"
        },
        {
            id: "EVT-002",
            time: "14:00 – 15:30",
            title: "Meeting Kelompok 5",
            desc: "Diskusi Finalisasi Diagram ERD & Arsitektur Cloud",
            badge: "Akan Datang",
            badgeClass: "badge-upcoming",
            dotColor: "#8E7260"
        },
        {
            id: "EVT-003",
            time: "23:59",
            title: "Deadline Laporan SRS",
            desc: "Unggah berkas PDF v1.2 ke portal LMS Kampus",
            badge: "Tenggat",
            badgeClass: "badge-deadline",
            dotColor: "#C53030"
        }
    ],
    5: [
        {
            id: "EVT-005",
            time: "09:30 – 12:00",
            title: "Kuliah Komputasi Terdistribusi",
            desc: "Pengenalan RPC dan Sinkronisasi Jam Logis Lamport • Ruang 204",
            badge: "Selesai",
            badgeClass: "badge-done",
            dotColor: "#7B3F4B"
        }
    ],
    12: [
        {
            id: "EVT-012",
            time: "10:00 – 11:30",
            title: "Sesi Praktikum Basis Data Lanjut",
            desc: "Indexing B-Tree dan Query Optimization di MySQL Workbench • Lab 101",
            badge: "Selesai",
            badgeClass: "badge-done",
            dotColor: "#7B3F4B"
        }
    ],
    22: [
        {
            id: "EVT-022",
            time: "13:00 – 15:00",
            title: "Kuliah Desain & Rekayasa Antarmuka",
            desc: "Heuristic Evaluation Nielsen dan User Journey Mapping • Lab 305",
            badge: "Akan Datang",
            badgeClass: "badge-upcoming",
            dotColor: "#7B3F4B"
        }
    ],
    24: [
        {
            id: "EVT-024",
            time: "23:59",
            title: "Kuis Daring Algoritma Lanjut",
            desc: "Evaluasi bab Dynamic Programming dan Greedy via LMS Kampus",
            badge: "Tenggat",
            badgeClass: "badge-deadline",
            dotColor: "#C53030"
        }
    ]
};

document.addEventListener('DOMContentLoaded', function () {
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeModalAddSchedule();
        }
    });
});

/**
 * Memilih tanggal pada kalender
 */
function selectCalendarDate(day, inMonth, element) {
    if (!inMonth) return;

    currentSelectedDay = day;

    // Update active highlight
    document.querySelectorAll('.cal-date-cell').forEach(cell => cell.classList.remove('selected'));
    if (element) {
        element.classList.add('selected');
    }

    // Update badge tanggal agenda kanan
    const badgeEl = document.getElementById('selectedAgendaDateBadge');
    if (badgeEl) {
        badgeEl.textContent = `${day} Okt`;
    }

    // Render agenda untuk tanggal tersebut
    renderAgendaForDay(day);
}

/**
 * Render agenda kartu di kolom kanan
 */
function renderAgendaForDay(day) {
    const container = document.getElementById('agendaItemsList');
    if (!container) return;

    const items = AGENDA_DATA_BY_DAY[day] || [
        {
            id: `EVT-${day}-DEFAULT`,
            time: "09:00 – 11:00",
            title: "Sesi Belajar & Riset Mandiri",
            desc: "Fokus membaca literatur ilmiah dan pengerjaan modul latihan.",
            badge: "Akan Datang",
            badgeClass: "badge-upcoming",
            dotColor: "#7B3F4B"
        }
    ];

    container.innerHTML = '';
    items.forEach(item => {
        const article = document.createElement('article');
        article.className = 'agenda-item-card';
        article.id = `agendaCard-${item.id}`;
        article.innerHTML = `
            <div class="agenda-item-top">
                <div class="agenda-time-dot-group">
                    <span class="agenda-time-dot" style="background-color: ${item.dotColor};"></span>
                    <span>${item.time}</span>
                </div>
                <span class="agenda-status-pill ${item.badgeClass}">${item.badge}</span>
            </div>
            <h3 class="agenda-item-title">${escapeHtml(item.title)}</h3>
            <p class="agenda-item-desc">${escapeHtml(item.desc)}</p>
        `;
        container.appendChild(article);
    });
}

/**
 * Navigasi bulan kalender
 */
function navigateCalendarMonth(direction) {
    currentCalendarMonth += direction;
    const months = [
        "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
        "Juli", "Agustus", "September", "Oktober", "November", "Desember"
    ];

    if (currentCalendarMonth > 12) {
        currentCalendarMonth = 1;
        currentCalendarYear++;
    } else if (currentCalendarMonth < 1) {
        currentCalendarMonth = 12;
        currentCalendarYear--;
    }

    const titleEl = document.getElementById('calendarMonthTitle');
    if (titleEl) {
        titleEl.textContent = `${months[currentCalendarMonth]} ${currentCalendarYear}`;
    }

    showToast(`Menampilkan kalender ${months[currentCalendarMonth]} ${currentCalendarYear}.`);
}

/**
 * Reset ke hari ini
 */
function resetCalendarToToday() {
    currentCalendarMonth = 10;
    currentCalendarYear = 2026;
    currentSelectedDay = 20;

    const titleEl = document.getElementById('calendarMonthTitle');
    if (titleEl) titleEl.textContent = "Oktober 2026";

    // Pilih kembali sel tanggal 20
    const cell20 = document.querySelector(`.cal-date-cell[data-day="20"]`);
    if (cell20) {
        selectCalendarDate(20, true, cell20);
    }

    showToast('Tampilan kalender dikembalikan ke hari ini (20 Okt 2026).');
}

/**
 * Toggle view mode: Bulan, Minggu, Hari
 */
function setCalendarView(viewMode) {
    document.querySelectorAll('.btn-view-option').forEach(btn => btn.classList.remove('active'));
    if (viewMode === 'month') document.getElementById('btnViewMonth')?.classList.add('active');
    if (viewMode === 'week') document.getElementById('btnViewWeek')?.classList.add('active');
    if (viewMode === 'day') document.getElementById('btnViewDay')?.classList.add('active');

    showToast(`Mode tampilan kalender diubah ke: ${viewMode.toUpperCase()}.`);
}

/**
 * Modal Tambah Jadwal Agenda
 */
function openModalAddSchedule() {
    const modal = document.getElementById('modalAddSchedule');
    if (modal) modal.style.display = 'flex';

    const inputTitle = document.getElementById('inputScheduleTitle');
    if (inputTitle) {
        inputTitle.value = '';
        setTimeout(() => inputTitle.focus(), 50);
    }
}

function closeModalAddSchedule() {
    const modal = document.getElementById('modalAddSchedule');
    if (modal) modal.style.display = 'none';
}

function handleScheduleOverlayClick(event) {
    if (event.target && event.target.id === 'modalAddSchedule') {
        closeModalAddSchedule();
    }
}

/**
 * Simpan jadwal baru
 */
function handleAddScheduleSubmit(event) {
    event.preventDefault();
    const inputTitle = document.getElementById('inputScheduleTitle');
    const inputDate = document.getElementById('inputScheduleDate');
    const selectCat = document.getElementById('selectScheduleCategory');
    const inputStart = document.getElementById('inputScheduleStartTime');
    const inputEnd = document.getElementById('inputScheduleEndTime');
    const inputDesc = document.getElementById('inputScheduleDesc');

    if (!inputTitle || !inputTitle.value.trim()) return;

    const title = inputTitle.value.trim();
    const timeStr = `${inputStart.value || '09:00'} – ${inputEnd.value || '11:00'}`;
    const desc = inputDesc ? (inputDesc.value.trim() || 'Jadwal perkuliahan baru terdaftar.') : 'Jadwal baru.';
    const cat = selectCat ? selectCat.value : 'regular';

    let dotColor = '#7B3F4B';
    let badgeLabel = 'Akan Datang';
    let badgeClass = 'badge-upcoming';

    if (cat === 'deadline') {
        dotColor = '#C53030';
        badgeLabel = 'Tenggat';
        badgeClass = 'badge-deadline';
    } else if (cat === 'discussion') {
        dotColor = '#4A5568';
        badgeLabel = 'Akan Datang';
        badgeClass = 'badge-upcoming';
    }

    const newAgendaItem = {
        id: 'EVT-' + Date.now(),
        time: timeStr,
        title: title,
        desc: desc,
        badge: badgeLabel,
        badgeClass: badgeClass,
        dotColor: dotColor
    };

    if (!AGENDA_DATA_BY_DAY[currentSelectedDay]) {
        AGENDA_DATA_BY_DAY[currentSelectedDay] = [];
    }
    AGENDA_DATA_BY_DAY[currentSelectedDay].unshift(newAgendaItem);

    // Render ulang agenda
    renderAgendaForDay(currentSelectedDay);

    // Tambahkan titik indikator pada tanggal jika belum ada
    const activeCell = document.querySelector(`.cal-date-cell[data-day="${currentSelectedDay}"]`);
    if (activeCell) {
        const dotsWrap = activeCell.querySelector('.cal-event-dots');
        if (dotsWrap) {
            const newDot = document.createElement('span');
            newDot.className = `cal-dot ${cat}`;
            dotsWrap.appendChild(newDot);
        }
    }

    closeModalAddSchedule();
    showToast(`Jadwal "${title}" berhasil disimpan ke kalender!`);
}

function escapeHtml(text) {
    if (!text) return '';
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

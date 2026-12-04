/**
 * FlowNote v2.0 - Modul To-Do List (UC-06)
 * Client-Side Interactive State, Checklist Management, Sub-steps, & Progres Akademik
 * Ref Desain: Gambar 4.1
 */

// Dataset internal client-side untuk interaksi dinamis
let currentTasksData = {
    "TODO-001": {
        id: "TODO-001",
        title: "1. Komputasi Awan Terdistribusi",
        subtitle: "Kuliah Semester Ganjil • Modul 1",
        dueDate: "Besok, 23:59 WIB",
        reminder: "Besok pukul 09:00 WIB",
        repeat: "Jangan ulangi",
        tag: "#Kuliah",
        isStarred: true,
        extraNotes: "Repository tugas: github.com/flownote/distributed-cloud-lab. Batas upload di LMS sebelum tengah malam.",
        createdAt: "Selasa, 15 Okt",
        subSteps: [
            { id: "STEP-1", title: "Review Ulang materi-1", isDone: true },
            { id: "STEP-2", title: "Kerjakan Kuis-1", isDone: true },
            { id: "STEP-3", title: "Kerjakan Tugas-1", isDone: true },
            { id: "STEP-4", title: "Review Materi Pekan-2", isDone: false },
            { id: "STEP-5", title: "Kerjakan Kuis-2", isDone: false },
            { id: "STEP-6", title: "Submit Laporan Lab Praktikum", isDone: false }
        ]
    },
    "TODO-002": {
        id: "TODO-002",
        title: "2. Finalisasi Bab 3 Metodologi Penelitian",
        subtitle: "Tugas Akhir Skripsi • Bab 3",
        dueDate: "28 Des 2026, 17:00 WIB",
        reminder: "27 Des pukul 08:00 WIB",
        repeat: "Jangan ulangi",
        tag: "#Skripsi",
        isStarred: false,
        extraNotes: "Pastikan format sitasi IEEE dan cek similarity Turnitin di bawah 20%.",
        createdAt: "Kamis, 17 Okt",
        subSteps: [
            { id: "STEP-21", title: "Penyusunan instrumen kuesioner", isDone: true },
            { id: "STEP-22", title: "Uji validitas dan reliabilitas instrumen", isDone: false },
            { id: "STEP-23", title: "Konsultasi BAB 3 ke Dosen Pembimbing", isDone: false }
        ]
    },
    "TODO-003": {
        id: "TODO-003",
        title: "3. Beli buku referensi APPL & Software Design",
        subtitle: "Pengembangan Akademik Mandiri",
        dueDate: "30 Des 2026, 21:00 WIB",
        reminder: "29 Des pukul 10:00 WIB",
        repeat: "Jangan ulangi",
        tag: "#APPL",
        isStarred: true,
        extraNotes: "Judul: Clean Architecture oleh Robert C. Martin edisi terbaru.",
        createdAt: "Senin, 19 Okt",
        subSteps: [
            { id: "STEP-31", title: "Cek ketersediaan di Tokopedia/Gramedia", isDone: false },
            { id: "STEP-32", title: "Bandingkan harga e-book vs cetak", isDone: false }
        ]
    }
};

let activeSelectedTaskId = "TODO-001";
let isAccordionCollapsed = false;

document.addEventListener('DOMContentLoaded', function () {
    // Sinkronkan jumlah tugas aktif/selesai dan persentase progres sejak render awal
    updateTasksCounter();
    updateProgressPercentage();

    // Escape key untuk menutup panel jika layar kecil
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeTaskDetailPanel();
        }
    });
});

/**
 * Memilih tugas untuk ditampilkan pada panel detail kanan
 */
function selectTaskDetail(taskId) {
    if (!currentTasksData[taskId]) return;
    activeSelectedTaskId = taskId;
    const task = currentTasksData[taskId];

    // Update active highlight card
    document.querySelectorAll('.task-card-item').forEach(el => el.classList.remove('selected'));
    const cardEl = document.getElementById(`taskCard-${taskId}`);
    if (cardEl) cardEl.classList.add('selected');

    // Render panel kanan
    const titleEl = document.getElementById('detailTaskTitle');
    const subEl = document.getElementById('detailTaskSubtitle');
    const dueEl = document.getElementById('detailMetaDue');
    const remEl = document.getElementById('detailMetaReminder');
    const repEl = document.getElementById('detailMetaRepeat');
    const notesEl = document.getElementById('detailExtraNotes');
    const createdEl = document.getElementById('detailCreatedAt');
    const starBtn = document.getElementById('detailStarBtn');

    if (titleEl) titleEl.textContent = task.title;
    if (subEl) subEl.textContent = task.subtitle;
    if (dueEl) dueEl.textContent = task.dueDate;
    if (remEl) remEl.textContent = task.reminder;
    if (repEl) repEl.textContent = task.repeat;
    if (notesEl) notesEl.textContent = task.extraNotes;
    if (createdEl) createdEl.textContent = `Dibuat pada ${task.createdAt}`;

    // Update star button di detail panel
    if (starBtn) {
        const svg = starBtn.querySelector('svg');
        if (svg) {
            svg.setAttribute('fill', task.isStarred ? '#D98236' : 'none');
            svg.setAttribute('stroke', task.isStarred ? '#D98236' : 'currentColor');
        }
    }

    renderSubsteps(task.subSteps);
}

/**
 * Render daftar sub-langkah pada panel kanan
 */
function renderSubsteps(subSteps) {
    const container = document.getElementById('detailSubstepsContainer');
    if (!container) return;

    container.innerHTML = '';
    subSteps.forEach(step => {
        const row = document.createElement('div');
        row.className = `substep-row ${step.isDone ? 'done' : ''}`;
        row.onclick = () => toggleSubstepDone(step.id);
        row.innerHTML = `
            ${step.isDone ? `
                <span class="completed-check-icon" style="width: 16px; height: 16px;">
                    <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="20 6 9 17 4 12"></polyline></svg>
                </span>
            ` : `
                <span class="task-checkbox-circle" style="width: 16px; height: 16px;"></span>
            `}
            <span class="substep-text">${escapeHtml(step.title)}</span>
        `;
        container.appendChild(row);
    });
}

/**
 * Toggle checklist sub-langkah
 */
function toggleSubstepDone(stepId) {
    const task = currentTasksData[activeSelectedTaskId];
    if (!task) return;

    const step = task.subSteps.find(s => s.id === stepId);
    if (step) {
        step.isDone = !step.isDone;
        renderSubsteps(task.subSteps);

        // Update hitungan langkah pada kartu aktif
        const completedCount = task.subSteps.filter(s => s.isDone).length;
        const totalCount = task.subSteps.length;
        const cardEl = document.getElementById(`taskCard-${task.id}`);
        if (cardEl) {
            const stepsCountEl = cardEl.querySelector('.task-steps-count');
            if (stepsCountEl) {
                stepsCountEl.textContent = `${completedCount} dari ${totalCount} langkah`;
            }
        }
    }
}

/**
 * Tambah sub-langkah baru
 */
function promptAddSubstep() {
    const newStepTitle = prompt('Masukkan langkah tugas berikutnya:');
    if (!newStepTitle || !newStepTitle.trim()) return;

    const task = currentTasksData[activeSelectedTaskId];
    if (!task) return;

    const newId = 'STEP-' + Date.now();
    task.subSteps.push({
        id: newId,
        title: newStepTitle.trim(),
        isDone: false
    });

    renderSubsteps(task.subSteps);

    // Update jumlah pada kartu
    const completedCount = task.subSteps.filter(s => s.isDone).length;
    const totalCount = task.subSteps.length;
    const cardEl = document.getElementById(`taskCard-${task.id}`);
    if (cardEl) {
        const stepsCountEl = cardEl.querySelector('.task-steps-count');
        if (stepsCountEl) {
            stepsCountEl.textContent = `${completedCount} dari ${totalCount} langkah`;
        }
    }

    showToast(`Langkah baru ditambahkan ke "${task.title}".`);
}

/**
 * Tambah tugas baru dari bar quick-input
 */
function handleQuickAddTask(event) {
    event.preventDefault();
    const input = document.getElementById('inputQuickTask');
    if (!input || !input.value.trim()) return;

    const title = input.value.trim();
    const newId = 'TODO-' + String(Math.floor(Math.random() * 900) + 100);

    const newTask = {
        id: newId,
        title: title,
        subtitle: "Akademik Mandiri • Modul Tambahan",
        dueDate: "Besok, 23:59 WIB",
        reminder: "Besok pukul 08:00 WIB",
        repeat: "Jangan ulangi",
        tag: "#Kuliah",
        isStarred: false,
        extraNotes: "Catatan tugas baru dibuat melalui antarmuka to-do list.",
        createdAt: "Hari ini",
        subSteps: [
            { id: `STEP-${newId}-1`, title: "Persiapan materi awal", isDone: false },
            { id: `STEP-${newId}-2`, title: "Eksekusi penyusunan draf", isDone: false }
        ]
    };

    currentTasksData[newId] = newTask;

    // Masukkan ke DOM kartu aktif
    const container = document.getElementById('activeTasksContainer');
    if (container) {
        const card = document.createElement('article');
        card.className = 'task-card-item';
        card.id = `taskCard-${newId}`;
        card.onclick = () => selectTaskDetail(newId);
        card.innerHTML = `
            <div class="task-card-left">
                <button type="button" class="task-checkbox-circle" onclick="toggleTaskComplete(event, '${newId}')" aria-label="Tandai Selesai" title="Tandai Selesai"></button>
                <div class="task-info-block">
                    <span class="task-item-title">${escapeHtml(title)}</span>
                    <div class="task-item-meta">
                        <span>
                            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="vertical-align: -1px; margin-right: 2px;"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>
                            Besok, 23:59
                        </span>
                        <span>•</span>
                        <span class="task-steps-count">0 dari 2 langkah</span>
                        <span>•</span>
                        <span class="task-tag-badge">#Kuliah</span>
                    </div>
                </div>
            </div>
            <button type="button" class="task-star-btn" onclick="toggleTaskStar(event, '${newId}')" aria-label="Tandai Bintang" title="Prioritas Bintang">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
                </svg>
            </button>
        `;
        container.prepend(card);
    }

    input.value = '';
    updateTasksCounter();
    updateProgressPercentage();
    selectTaskDetail(newId);
    showToast(`Tugas "${title}" berhasil ditambahkan!`);
}

/**
 * Tandai tugas selesai
 */
function toggleTaskComplete(event, taskId) {
    if (event) event.stopPropagation();

    const task = currentTasksData[taskId];
    const cardEl = document.getElementById(`taskCard-${taskId}`);
    if (cardEl) {
        cardEl.style.opacity = '0';
        cardEl.style.transform = 'translateX(20px)';
        cardEl.style.transition = 'all 0.25s ease';

        setTimeout(() => {
            cardEl.remove();

            // Tambahkan ke container selesai
            const completedContainer = document.getElementById('completedTasksContainer');
            if (completedContainer && task) {
                const compCard = document.createElement('div');
                compCard.className = 'completed-task-card';
                compCard.innerHTML = `
                    <div class="completed-task-left">
                        <div class="completed-check-icon">
                            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                                <polyline points="20 6 9 17 4 12"></polyline>
                            </svg>
                        </div>
                        <span class="completed-task-title">${escapeHtml(task.title)}</span>
                    </div>
                    <span class="completed-task-time">Baru saja</span>
                `;
                completedContainer.prepend(compCard);
            }

            delete currentTasksData[taskId];
            updateTasksCounter();
            updateProgressPercentage();

            // Pilih tugas tersisa pertama
            const remainingKeys = Object.keys(currentTasksData);
            if (remainingKeys.length > 0) {
                selectTaskDetail(remainingKeys[0]);
            }

            showToast(`Tugas ditandai selesai!`);
        }, 250);
    }
}

function toggleDetailTaskComplete() {
    if (activeSelectedTaskId) {
        toggleTaskComplete(null, activeSelectedTaskId);
    }
}

/**
 * Toggle prioritas bintang tugas
 */
function toggleTaskStar(event, taskId) {
    if (event) event.stopPropagation();

    const task = currentTasksData[taskId];
    if (!task) return;

    task.isStarred = !task.isStarred;

    // Update pada kartu
    const cardEl = document.getElementById(`taskCard-${taskId}`);
    if (cardEl) {
        const starBtn = cardEl.querySelector('.task-star-btn');
        if (starBtn) {
            starBtn.classList.toggle('starred', task.isStarred);
            const svg = starBtn.querySelector('svg');
            if (svg) svg.setAttribute('fill', task.isStarred ? 'currentColor' : 'none');
        }
    }

    // Update jika sedang aktif di detail panel
    if (taskId === activeSelectedTaskId) {
        const detailStarBtn = document.getElementById('detailStarBtn');
        if (detailStarBtn) {
            const svg = detailStarBtn.querySelector('svg');
            if (svg) {
                svg.setAttribute('fill', task.isStarred ? '#D98236' : 'none');
                svg.setAttribute('stroke', task.isStarred ? '#D98236' : 'currentColor');
            }
        }
    }

    showToast(task.isStarred ? 'Ditambahkan ke prioritas bintang.' : 'Dihapus dari prioritas bintang.');
}

function toggleDetailStar() {
    if (activeSelectedTaskId) {
        toggleTaskStar(null, activeSelectedTaskId);
    }
}

/**
 * Toggle accordion daftar tugas selesai
 */
function toggleCompletedAccordion() {
    isAccordionCollapsed = !isAccordionCollapsed;
    const btn = document.getElementById('btnToggleCompleted');
    const container = document.getElementById('completedTasksContainer');

    if (btn) btn.classList.toggle('collapsed', isAccordionCollapsed);
    if (container) container.style.display = isAccordionCollapsed ? 'none' : 'flex';
}

/**
 * Bersihkan daftar tugas selesai
 */
function clearCompletedTasks() {
    const completedContainer = document.getElementById('completedTasksContainer');
    if (!completedContainer) return;

    if (completedContainer.children.length === 0) {
        showToast('Tidak ada tugas selesai yang perlu dihapus.');
        return;
    }

    if (confirm('Hapus seluruh riwayat tugas yang telah selesai?')) {
        completedContainer.innerHTML = '';
        updateTasksCounter();
        updateProgressPercentage();
        showToast('Daftar tugas selesai berhasil dibersihkan.');
    }
}

/**
 * Urutkan daftar tugas
 */
function sortTasksClientSide() {
    const container = document.getElementById('activeTasksContainer');
    if (!container) return;

    const cards = Array.from(container.children);
    cards.reverse();
    cards.forEach(card => container.appendChild(card));
    showToast('Urutan daftar tugas berhasil dibalik.');
}

/**
 * Ekspor daftar tugas
 */
function exportTasksClientSide() {
    showToast('Mengekspor daftar tugas terstruktur ke berkas PDF/Markdown...');
}

/**
 * Hapus tugas aktif saat ini
 */
function deleteActiveTask() {
    if (!activeSelectedTaskId) return;
    const task = currentTasksData[activeSelectedTaskId];
    if (!task) return;

    if (confirm(`Hapus tugas "${task.title}" secara permanen?`)) {
        const cardEl = document.getElementById(`taskCard-${activeSelectedTaskId}`);
        if (cardEl) cardEl.remove();

        delete currentTasksData[activeSelectedTaskId];
        updateTasksCounter();
        updateProgressPercentage();

        const remainingKeys = Object.keys(currentTasksData);
        if (remainingKeys.length > 0) {
            selectTaskDetail(remainingKeys[0]);
        } else {
            closeTaskDetailPanel();
        }

        showToast(`Tugas "${task.title}" berhasil dihapus.`);
    }
}

function closeTaskDetailPanel() {
    const panel = document.getElementById('taskDetailPanel');
    if (panel) {
        panel.style.display = 'none';
    }
}

function openDatePromptForTask() {
    const input = document.getElementById('inputQuickTask');
    const dateStr = prompt('Tenggat waktu untuk tugas baru (contoh: 25 Okt 23:59):', 'Besok, 23:59');
    if (dateStr && input) {
        input.value += ` (Tenggat: ${dateStr})`;
        input.focus();
    }
}

function openReminderPromptForTask() {
    const input = document.getElementById('inputQuickTask');
    const remStr = prompt('Atur waktu pengingat tugas (contoh: 08:00 WIB):', 'Pagi, 08:00 WIB');
    if (remStr && input) {
        input.value += ` [Ingat: ${remStr}]`;
        input.focus();
    }
}

function updateTasksCounter() {
    const activeCount = Object.keys(currentTasksData).length;
    const completedContainer = document.getElementById('completedTasksContainer');
    const doneCount = completedContainer ? completedContainer.children.length : 0;

    const pill = document.getElementById('tasksCountPill');
    if (pill) pill.textContent = `${activeCount} Aktif • ${doneCount} Selesai`;

    const accordionTitle = document.getElementById('completedAccordionTitle');
    if (accordionTitle) accordionTitle.textContent = `Selesai (${doneCount})`;
}

function updateProgressPercentage() {
    const activeCount = Object.keys(currentTasksData).length;
    const completedContainer = document.getElementById('completedTasksContainer');
    const doneCount = completedContainer ? completedContainer.children.length : 0;
    const total = activeCount + doneCount;

    const bar = document.getElementById('semesterProgressBar');
    const text = document.getElementById('semesterProgressText');
    const pct = total > 0 ? Math.round((doneCount / total) * 100) : 0;
    if (bar) bar.style.width = `${pct}%`;
    if (text) text.textContent = `${pct}% Selesai (${doneCount}/${total} Topik)`;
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

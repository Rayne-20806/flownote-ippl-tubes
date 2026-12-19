/**
 * FlowNote v2.0 - Modul To-Do List (UC-06)
 * Full-Stack MySQL Sync via TodoController REST API (/api/todos/*)
 */

let currentTasksData = (typeof window !== 'undefined' && window.INITIAL_TASKS_MAP) ? window.INITIAL_TASKS_MAP : {};
let activeSelectedTaskId = (
    typeof window !== 'undefined' &&
    window.INITIAL_SELECTED_TASK_ID &&
    currentTasksData[window.INITIAL_SELECTED_TASK_ID]
)
    ? window.INITIAL_SELECTED_TASK_ID
    : (Object.keys(currentTasksData)[0] || null);
let isAccordionCollapsed = false;
let quickAddDraftDue = '';
let quickAddDraftReminder = '';

document.addEventListener('DOMContentLoaded', function () {
    updateTasksCounter();
    if (activeSelectedTaskId && currentTasksData[activeSelectedTaskId]) {
        selectTaskDetail(activeSelectedTaskId);
    }

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeTaskDetailPanel();
        }
    });
});

function renderTaskSubsteps(substeps) {
    const listEl = document.getElementById('detailSubstepsList');
    if (!listEl) return;
    listEl.innerHTML = '';
    const arr = Array.isArray(substeps) ? substeps : [];
    arr.forEach((step, idx) => {
        const row = document.createElement('div');
        row.className = 'substep-row' + (step.done ? ' done' : '');
        row.onclick = () => toggleTaskSubstep(idx);
        row.innerHTML = `
            <input type="checkbox" ${step.done ? 'checked' : ''} onclick="event.stopPropagation(); toggleTaskSubstep(${idx})" style="accent-color: var(--color-burgundy); cursor: pointer;">
            <span class="substep-text" style="flex: 1;">${escapeHtml(step.text)}</span>
            <button type="button" onclick="deleteTaskSubstep(event, ${idx})" title="Hapus langkah" style="background:none;border:none;color:var(--color-muted-rose);cursor:pointer;font-size:0.95rem;padding:0 0.25rem;">&times;</button>
        `;
        listEl.appendChild(row);
    });
}

function selectTaskDetail(taskId) {
    if (!currentTasksData[taskId]) return;
    activeSelectedTaskId = taskId;
    const task = currentTasksData[taskId];

    document.querySelectorAll('.task-card-item').forEach(el => el.classList.remove('selected'));
    const cardEl = document.getElementById(`taskCard-${taskId}`);
    if (cardEl) cardEl.classList.add('selected');

    const panel = document.getElementById('taskDetailPanel');
    if (panel) panel.style.display = '';

    const titleEl = document.getElementById('detailTaskTitle');
    const subEl = document.getElementById('detailTaskSubtitle');
    const dueEl = document.getElementById('detailMetaDueText') || document.getElementById('detailMetaDue');
    const remEl = document.getElementById('detailMetaReminderText') || document.getElementById('detailMetaReminder');
    const statusEl = document.getElementById('detailMetaStatus');
    const notesInput = document.getElementById('detailExtraNotesInput');
    const createdEl = document.getElementById('detailCreatedAt');
    const addWrap = document.getElementById('substepAddInlineWrap');

    if (titleEl) titleEl.textContent = task.title;
    if (subEl) subEl.textContent = task.subtitle || 'Tugas Akademik Pengguna';
    if (dueEl) dueEl.textContent = task.tenggat_waktu || 'Belum diatur';
    if (remEl) remEl.textContent = task.pengingat_display || 'Tidak diatur';
    if (statusEl) statusEl.textContent = task.isSelesai ? 'Selesai' : 'Aktif';
    if (notesInput) notesInput.value = task.catatan || '';
    if (createdEl) createdEl.textContent = `Dibuat pada ${task.dibuat_pada || '-'}`;
    if (addWrap) addWrap.style.display = 'none';

    renderTaskSubsteps(task.substeps || []);
}

function updateQuickDraftBadge() {
    const badge = document.getElementById('quickAddDraftMeta');
    if (!badge) return;
    const parts = [];
    if (quickAddDraftDue) parts.push(`Tenggat: ${quickAddDraftDue}`);
    if (quickAddDraftReminder) parts.push(`Ingat: ${quickAddDraftReminder}`);
    if (parts.length > 0) {
        badge.textContent = parts.join(' • ');
        badge.style.display = 'inline';
    } else {
        badge.style.display = 'none';
    }
}

async function handleQuickAddTask(event) {
    event.preventDefault();
    const input = document.getElementById('inputQuickTask');
    if (!input || !input.value.trim()) return;

    const title = input.value.trim();

    try {
        const res = await fetch('/api/todos', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                isiTugas: title,
                tenggat: quickAddDraftDue,
                pengingat: quickAddDraftReminder
            })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success || !payload.data || !payload.data.task) {
            showToast(payload.message || 'Gagal menambah tugas.');
            return;
        }

        const newTask = payload.data.task;
        currentTasksData[newTask.id] = newTask;
        quickAddDraftDue = '';
        quickAddDraftReminder = '';
        updateQuickDraftBadge();

        const emptyMsg = document.getElementById('emptyActiveTasksMsg');
        if (emptyMsg) emptyMsg.remove();

        const container = document.getElementById('activeTasksContainer');
        if (container) {
            const card = document.createElement('article');
            card.className = 'task-card-item';
            card.id = `taskCard-${newTask.id}`;
            card.setAttribute('data-title', newTask.title || '');
            card.setAttribute('data-created', newTask.created_ts || new Date().toISOString().slice(0, 19));
            card.setAttribute('data-due', newTask.due_sort || '9999-12-31T23:59');
            card.onclick = () => selectTaskDetail(newTask.id);
            card.innerHTML = `
                <div class="task-card-left">
                    <button type="button" class="task-checkbox-circle" onclick="toggleTaskComplete(event, '${newTask.id}')" aria-label="Tandai Selesai" title="Tandai Selesai"></button>
                    <div class="task-info-block">
                        <span class="task-item-title">${escapeHtml(newTask.title)}</span>
                        <div class="task-item-meta">
                            <span>
                                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="vertical-align: -1px; margin-right: 2px;"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>
                                ${escapeHtml(newTask.due_date || 'Hari Ini')}
                            </span>
                            <span>•</span>
                            <span class="task-tag-badge">${escapeHtml(newTask.tag || '#Akademik')}</span>
                        </div>
                    </div>
                </div>
                <button type="button" class="task-star-btn" onclick="editTaskPrompt(event, '${newTask.id}')" aria-label="Edit Tugas" title="Ubah Deskripsi Tugas">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 20h9"></path><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
                    </svg>
                </button>
            `;
            container.prepend(card);
            sortTasksClientSide(true);
        }

        input.value = '';
        applyServerStats(payload.data.stats);
        selectTaskDetail(newTask.id);
        showToast(payload.message || `Tugas "${title}" berhasil ditambahkan!`);
    } catch (err) {
        showToast('Gagal terhubung ke server saat menambah tugas.');
    }
}

async function persistActiveTaskPatch(taskId, patchObj, successToastMsg) {
    try {
        const res = await fetch(`/api/todos/${encodeURIComponent(taskId)}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(patchObj)
        });
        const payload = await res.json();
        if (!res.ok || !payload.success || !payload.data || !payload.data.task) {
            showToast(payload.message || 'Gagal memperbarui detail tugas.');
            return null;
        }
        const updatedTask = payload.data.task;
        currentTasksData[taskId] = updatedTask;

        const cardEl = document.getElementById(`taskCard-${taskId}`);
        if (cardEl) {
            cardEl.setAttribute('data-title', updatedTask.title || '');
            cardEl.setAttribute('data-due', updatedTask.due_sort || '9999-12-31T23:59');
            const titleEl = cardEl.querySelector('.task-item-title');
            if (titleEl) titleEl.textContent = updatedTask.title;
            const metaSpans = cardEl.querySelectorAll('.task-item-meta span');
            if (metaSpans && metaSpans.length > 0) {
                const dueSpan = cardEl.querySelector('.task-item-meta > span:not(.priority-danger-badge):not(.task-tag-badge)');
                if (dueSpan) {
                    dueSpan.innerHTML = `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="vertical-align: -1px; margin-right: 2px;"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg> ${escapeHtml(updatedTask.due_date)}`;
                }
            }
            sortTasksClientSide(true);
        }
        if (activeSelectedTaskId === taskId) {
            selectTaskDetail(taskId);
        }
        if (successToastMsg) showToast(successToastMsg);
        return updatedTask;
    } catch (err) {
        showToast('Gagal terhubung ke server saat menyimpan detail tugas.');
        return null;
    }
}

function openAddSubstepInput() {
    const wrap = document.getElementById('substepAddInlineWrap');
    const inp = document.getElementById('inputNewSubstep');
    if (!wrap) return;
    wrap.style.display = 'flex';
    if (inp) {
        inp.value = '';
        setTimeout(() => inp.focus(), 30);
    }
}

async function saveNewSubstep() {
    if (!activeSelectedTaskId) return;
    const task = currentTasksData[activeSelectedTaskId];
    const inp = document.getElementById('inputNewSubstep');
    const wrap = document.getElementById('substepAddInlineWrap');
    const txt = inp ? inp.value.trim() : '';
    if (!task || !txt) {
        if (wrap) wrap.style.display = 'none';
        return;
    }
    const nextSteps = [...(task.substeps || []), { id: 'step-' + Date.now(), text: txt, done: false }];
    await persistActiveTaskPatch(activeSelectedTaskId, { substeps: nextSteps }, 'Langkah baru disimpan.');
    if (inp) inp.value = '';
    if (wrap) wrap.style.display = 'none';
}

async function toggleTaskSubstep(idx) {
    if (!activeSelectedTaskId) return;
    const task = currentTasksData[activeSelectedTaskId];
    if (!task || !Array.isArray(task.substeps) || !task.substeps[idx]) return;
    const nextSteps = task.substeps.map((s, i) => i === idx ? { ...s, done: !s.done } : s);
    await persistActiveTaskPatch(activeSelectedTaskId, { substeps: nextSteps });
}

async function deleteTaskSubstep(event, idx) {
    if (event) event.stopPropagation();
    if (!activeSelectedTaskId) return;
    const task = currentTasksData[activeSelectedTaskId];
    if (!task || !Array.isArray(task.substeps)) return;
    const nextSteps = task.substeps.filter((_, i) => i !== idx);
    await persistActiveTaskPatch(activeSelectedTaskId, { substeps: nextSteps }, 'Langkah dihapus.');
}

async function editActiveTaskDueDate() {
    if (!activeSelectedTaskId) return;
    const task = currentTasksData[activeSelectedTaskId];
    if (!task) return;
    const nextDue = await window.flowDeadlinePrompt({
        title: 'Atur Tenggat Waktu',
        message: 'Pilih cepat preset atau tentukan tanggal & jam tenggat tanpa perlu mengetik:',
        defaultValue: task.tenggat || '',
        allowClear: true,
        clearText: 'Hapus Tenggat',
        confirmText: 'Simpan Tenggat',
    });
    if (nextDue === null) return;
    const msg = nextDue.trim() ? 'Tenggat waktu diperbarui.' : 'Tenggat waktu dihapus.';
    await persistActiveTaskPatch(activeSelectedTaskId, { tenggat: nextDue.trim() }, msg);
}

async function editActiveTaskReminder() {
    if (!activeSelectedTaskId) return;
    const task = currentTasksData[activeSelectedTaskId];
    if (!task) return;
    const nextRem = await window.flowPrompt({
        title: 'Atur Pengingat Tugas',
        message: 'Pilih jadwal pengingat "Ingatkan Saya" dengan 1 klik atau ubah sesuai kebutuhan:',
        label: 'Waktu Pengingat',
        defaultValue: task.pengingat || 'Pagi, 08:00 WIB',
        placeholder: 'Contoh: Besok Pagi, 08:00 WIB',
        suggestions: ['Pagi, 08:00 WIB', '15 Menit Sebelum Tenggat', '1 Jam Sebelum Tenggat', 'Malam, 19:00 WIB'],
        allowClear: true,
        clearText: 'Nonaktifkan',
        confirmText: 'Simpan Pengingat',
    });
    if (nextRem === null) return;
    const msg = nextRem.trim() ? 'Pengingat tugas diperbarui.' : 'Pengingat dinonaktifkan.';
    await persistActiveTaskPatch(activeSelectedTaskId, { pengingat: nextRem.trim() }, msg);
}

async function saveActiveTaskExtraNotes() {
    if (!activeSelectedTaskId) return;
    const task = currentTasksData[activeSelectedTaskId];
    const notesInput = document.getElementById('detailExtraNotesInput');
    if (!task || !notesInput) return;
    const nextNotes = notesInput.value.trim();
    if (nextNotes === (task.catatan || '').trim()) return;
    await persistActiveTaskPatch(activeSelectedTaskId, { catatan: nextNotes }, 'Catatan tambahan disimpan.');
}

async function editTaskPrompt(event, taskId) {
    if (event) event.stopPropagation();
    const task = currentTasksData[taskId];
    if (!task) return;

    const updated = await window.flowPrompt({
        title: 'Ubah Judul Tugas',
        message: 'Perbarui deskripsi judul item To-Do Anda:',
        label: 'Judul Tugas',
        defaultValue: task.title,
        confirmText: 'Simpan Judul',
        validate: (v) => (!v || v.trim().length < 2 ? 'Judul tugas minimal 2 karakter.' : null),
    });
    if (!updated || !updated.trim() || updated.trim() === task.title) return;

    await persistActiveTaskPatch(taskId, { isiTugas: updated.trim() }, 'Judul tugas berhasil diperbarui.');
}

function editActiveTaskTitle() {
    if (activeSelectedTaskId) editTaskPrompt(null, activeSelectedTaskId);
}

async function toggleTaskComplete(event, taskId) {
    if (event) event.stopPropagation();
    const task = currentTasksData[taskId];

    try {
        const res = await fetch(`/api/todos/${encodeURIComponent(taskId)}/toggle`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ isSelesai: true })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal memperbarui status tugas.');
            return;
        }

        const cardEl = document.getElementById(`taskCard-${taskId}`);
        if (cardEl) {
            cardEl.style.opacity = '0';
            cardEl.style.transform = 'translateX(20px)';
            cardEl.style.transition = 'all 0.22s ease';
            setTimeout(() => {
                cardEl.remove();

                const completedContainer = document.getElementById('completedTasksContainer');
                if (completedContainer && task) {
                    const compCard = document.createElement('div');
                    compCard.className = 'completed-task-card';
                    compCard.id = `completedTask-${taskId}`;
                    compCard.innerHTML = `
                        <div class="completed-task-left">
                            <button type="button" class="completed-check-icon" onclick="reopenCompletedTask('${taskId}')" title="Kembalikan ke daftar aktif" style="border: none; cursor: pointer;">
                                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
                                    <polyline points="20 6 9 17 4 12"></polyline>
                                </svg>
                            </button>
                            <span class="completed-task-title">${escapeHtml(task.title)}</span>
                        </div>
                        <span class="completed-task-time">Baru saja</span>
                    `;
                    completedContainer.prepend(compCard);
                }

                delete currentTasksData[taskId];
                applyServerStats(payload.data.stats);

                const remainingKeys = Object.keys(currentTasksData);
                if (remainingKeys.length > 0) {
                    selectTaskDetail(remainingKeys[0]);
                } else {
                    closeTaskDetailPanel();
                }
                showToast('Tugas ditandai selesai!');
            }, 220);
        }
    } catch (err) {
        showToast('Gagal menyimpan status tugas.');
    }
}

async function reopenCompletedTask(taskId) {
    try {
        const res = await fetch(`/api/todos/${encodeURIComponent(taskId)}/toggle`, {
            method: 'PATCH',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ isSelesai: false })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal mengembalikan tugas.');
            return;
        }
        showToast('Tugas dikembalikan ke daftar aktif.');
        setTimeout(() => window.location.reload(), 300);
    } catch (err) {
        showToast('Gagal mengembalikan tugas.');
    }
}

function toggleDetailTaskComplete() {
    if (activeSelectedTaskId) {
        toggleTaskComplete(null, activeSelectedTaskId);
    }
}

function toggleCompletedAccordion() {
    isAccordionCollapsed = !isAccordionCollapsed;
    const btn = document.getElementById('btnToggleCompleted');
    const container = document.getElementById('completedTasksContainer');
    if (btn) btn.classList.toggle('collapsed', isAccordionCollapsed);
    if (container) container.style.display = isAccordionCollapsed ? 'none' : 'flex';
}

async function clearCompletedTasks() {
    const completedContainer = document.getElementById('completedTasksContainer');
    if (!completedContainer || completedContainer.children.length === 0) {
        showToast('Tidak ada tugas selesai yang perlu dihapus.');
        return;
    }
    const ok = await window.flowConfirm({
        title: 'Bersihkan Tugas Selesai',
        message: 'Hapus seluruh riwayat tugas yang telah ditandai selesai secara permanen?',
        confirmText: 'Ya, Bersihkan',
        danger: true,
    });
    if (!ok) return;

    try {
        const res = await fetch('/api/todos/completed', { method: 'DELETE' });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus tugas selesai.');
            return;
        }
        completedContainer.innerHTML = '';
        applyServerStats(payload.data.stats);
        showToast(payload.message || 'Daftar tugas selesai dibersihkan.');
    } catch (err) {
        showToast('Gagal terhubung ke server.');
    }
}

function sortTasksClientSide(silent = false) {
    const container = document.getElementById('activeTasksContainer');
    const select = document.getElementById('selectSortTodo');
    if (!container) return;
    const mode = select ? select.value : 'created-desc';
    const cards = Array.from(container.querySelectorAll('.task-card-item'));

    cards.sort((a, b) => {
        const aTitle = (a.getAttribute('data-title') || '').toLowerCase();
        const bTitle = (b.getAttribute('data-title') || '').toLowerCase();
        const aCreated = a.getAttribute('data-created') || '';
        const bCreated = b.getAttribute('data-created') || '';
        const aDue = a.getAttribute('data-due') || '9999-12-31T23:59';
        const bDue = b.getAttribute('data-due') || '9999-12-31T23:59';

        if (mode === 'title-asc') {
            return aTitle.localeCompare(bTitle, 'id');
        } else if (mode === 'title-desc') {
            return bTitle.localeCompare(aTitle, 'id');
        } else if (mode === 'created-asc') {
            const diff = aCreated.localeCompare(bCreated);
            return diff !== 0 ? diff : aTitle.localeCompare(bTitle, 'id');
        } else if (mode === 'deadline-asc') {
            const diff = aDue.localeCompare(bDue);
            return diff !== 0 ? diff : bCreated.localeCompare(aCreated);
        }
        // Default: created-desc (terbaru dibuat di atas)
        const diff = bCreated.localeCompare(aCreated);
        return diff !== 0 ? diff : aTitle.localeCompare(bTitle, 'id');
    });

    cards.forEach(card => container.appendChild(card));

    if (!silent) {
        const labels = {
            'created-desc': 'Terbaru Dibuat',
            'created-asc': 'Terlama Dibuat',
            'title-asc': 'Judul (A–Z)',
            'title-desc': 'Judul (Z–A)',
            'deadline-asc': 'Tenggat Terdekat',
        };
        showToast(`Daftar tugas diurutkan: ${labels[mode] || 'Terbaru Dibuat'}.`);
    }
}

function exportTasksClientSide() {
    window.location.href = '/api/todos/export';
}

async function deleteActiveTask() {
    if (!activeSelectedTaskId) return;
    const task = currentTasksData[activeSelectedTaskId];
    if (!task) return;
    const ok = await window.flowConfirm({
        title: 'Hapus Tugas',
        message: `Hapus tugas "${task.title}" secara permanen dari To-Do List?`,
        confirmText: 'Ya, Hapus',
        danger: true,
    });
    if (!ok) return;

    try {
        const res = await fetch(`/api/todos/${encodeURIComponent(activeSelectedTaskId)}`, {
            method: 'DELETE'
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal menghapus tugas.');
            return;
        }
        const cardEl = document.getElementById(`taskCard-${activeSelectedTaskId}`);
        if (cardEl) cardEl.remove();

        delete currentTasksData[activeSelectedTaskId];
        applyServerStats(payload.data.stats);

        const remainingKeys = Object.keys(currentTasksData);
        if (remainingKeys.length > 0) {
            selectTaskDetail(remainingKeys[0]);
        } else {
            closeTaskDetailPanel();
        }
        showToast(payload.message || 'Tugas berhasil dihapus.');
    } catch (err) {
        showToast('Gagal menghapus tugas di database.');
    }
}

function closeTaskDetailPanel() {
    const panel = document.getElementById('taskDetailPanel');
    if (panel) panel.style.display = 'none';
}

async function openDatePromptForTask() {
    const dateStr = await window.flowDeadlinePrompt({
        title: 'Tenggat Waktu Tugas Baru',
        message: 'Pilih preset waktu cepat atau atur tanggal & jam pengumpulan tugas baru:',
        defaultValue: quickAddDraftDue || '',
        allowClear: true,
        clearText: 'Tanpa Tenggat',
        confirmText: 'Terapkan',
    });
    if (dateStr !== null) {
        quickAddDraftDue = dateStr.trim();
        updateQuickDraftBadge();
        const input = document.getElementById('inputQuickTask');
        if (input) input.focus();
    }
}

async function openReminderPromptForTask() {
    const remStr = await window.flowPrompt({
        title: 'Pengingat Tugas Baru',
        message: 'Pilih pengingat cepat "Ingatkan Saya" untuk tugas yang akan ditambahkan:',
        label: 'Waktu Pengingat',
        defaultValue: quickAddDraftReminder || 'Pagi, 08:00 WIB',
        placeholder: 'Contoh: Pagi, 08:00 WIB',
        suggestions: ['Pagi, 08:00 WIB', '15 Menit Sebelum Tenggat', '1 Jam Sebelum Tenggat', 'Malam, 19:00 WIB'],
        allowClear: true,
        clearText: 'Nonaktifkan',
        confirmText: 'Terapkan',
    });
    if (remStr !== null) {
        quickAddDraftReminder = remStr.trim();
        updateQuickDraftBadge();
        const input = document.getElementById('inputQuickTask');
        if (input) input.focus();
    }
}

function applyServerStats(stats) {
    if (!stats) {
        updateTasksCounter();
        return;
    }
    const pill = document.getElementById('tasksCountPill');
    if (pill) pill.textContent = `${stats.pending} Aktif • ${stats.done} Selesai`;
    const accordionTitle = document.getElementById('completedAccordionTitle');
    if (accordionTitle) accordionTitle.textContent = `Selesai (${stats.done})`;
    const bar = document.getElementById('semesterProgressBar');
    const text = document.getElementById('semesterProgressText');
    if (bar) bar.style.width = `${stats.pct}%`;
    if (text) text.textContent = `${stats.pct}% Selesai (${stats.done}/${stats.total} Topik)`;
}

function updateTasksCounter() {
    const activeContainer = document.getElementById('activeTasksContainer');
    const completedContainer = document.getElementById('completedTasksContainer');
    const activeCount = activeContainer ? activeContainer.querySelectorAll('.task-card-item').length : 0;
    const doneCount = completedContainer ? completedContainer.querySelectorAll('.completed-task-card').length : 0;
    applyServerStats({
        pending: activeCount,
        done: doneCount,
        total: activeCount + doneCount,
        pct: (activeCount + doneCount) > 0 ? Math.round((doneCount / (activeCount + doneCount)) * 100) : 0
    });
}

function escapeHtml(text) {
    if (!text) return '';
    return String(text)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

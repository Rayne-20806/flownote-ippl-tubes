/**
 * FlowNote v2.0 - Modul To-Do List (UC-06)
 * Full-Stack MySQL Sync via TodoController REST API (/api/todos/*)
 */

let currentTasksData = (typeof window !== 'undefined' && window.INITIAL_TASKS_MAP) ? window.INITIAL_TASKS_MAP : {};
let activeSelectedTaskId = Object.keys(currentTasksData)[0] || null;
let isAccordionCollapsed = false;

document.addEventListener('DOMContentLoaded', function () {
    updateTasksCounter();

    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            closeTaskDetailPanel();
        }
    });
});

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
    const dueEl = document.getElementById('detailMetaDue');
    const notesEl = document.getElementById('detailExtraNotes');
    const createdEl = document.getElementById('detailCreatedAt');

    if (titleEl) titleEl.textContent = task.title;
    if (subEl) subEl.textContent = task.subtitle || 'Tugas Akademik Pengguna • MySQL';
    if (dueEl) dueEl.textContent = task.tenggat_waktu || '-';
    if (notesEl) notesEl.textContent = task.isiTugas || task.title;
    if (createdEl) createdEl.textContent = `Dibuat pada ${task.dibuat_pada || '-'}`;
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
            body: JSON.stringify({ isiTugas: title })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success || !payload.data || !payload.data.task) {
            showToast(payload.message || 'Gagal menambah tugas.');
            return;
        }

        const newTask = payload.data.task;
        currentTasksData[newTask.id] = newTask;

        const emptyMsg = document.getElementById('emptyActiveTasksMsg');
        if (emptyMsg) emptyMsg.remove();

        const container = document.getElementById('activeTasksContainer');
        if (container) {
            const card = document.createElement('article');
            card.className = 'task-card-item';
            card.id = `taskCard-${newTask.id}`;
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
        }

        input.value = '';
        applyServerStats(payload.data.stats);
        selectTaskDetail(newTask.id);
        showToast(payload.message || `Tugas "${title}" berhasil ditambahkan!`);
    } catch (err) {
        showToast('Gagal terhubung ke server saat menambah tugas.');
    }
}

async function editTaskPrompt(event, taskId) {
    if (event) event.stopPropagation();
    const task = currentTasksData[taskId];
    if (!task) return;

    const updated = prompt('Ubah isi tugas:', task.title);
    if (!updated || !updated.trim() || updated.trim() === task.title) return;

    try {
        const res = await fetch(`/api/todos/${encodeURIComponent(taskId)}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ isiTugas: updated.trim() })
        });
        const payload = await res.json();
        if (!res.ok || !payload.success) {
            showToast(payload.message || 'Gagal memperbarui tugas.');
            return;
        }
        task.title = updated.trim();
        task.isiTugas = updated.trim();
        const cardEl = document.getElementById(`taskCard-${taskId}`);
        if (cardEl) {
            const titleEl = cardEl.querySelector('.task-item-title');
            if (titleEl) titleEl.textContent = task.title;
        }
        if (activeSelectedTaskId === taskId) selectTaskDetail(taskId);
        showToast(payload.message);
    } catch (err) {
        showToast('Gagal menyimpan perubahan tugas.');
    }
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
    if (!confirm('Hapus seluruh riwayat tugas yang telah selesai?')) return;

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

function sortTasksClientSide() {
    const container = document.getElementById('activeTasksContainer');
    if (!container) return;
    const cards = Array.from(container.querySelectorAll('.task-card-item'));
    cards.reverse().forEach(card => container.appendChild(card));
    showToast('Urutan daftar tugas dibalik.');
}

function exportTasksClientSide() {
    window.location.href = '/api/todos/export';
}

async function deleteActiveTask() {
    if (!activeSelectedTaskId) return;
    const task = currentTasksData[activeSelectedTaskId];
    if (!task) return;
    if (!confirm(`Hapus tugas "${task.title}" secara permanen?`)) return;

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

function openDatePromptForTask() {
    const input = document.getElementById('inputQuickTask');
    const dateStr = prompt('Tenggat waktu untuk tugas baru (contoh: 25 Des 23:59):', 'Besok, 23:59');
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
    const activeCount = Object.keys(currentTasksData).length;
    const completedContainer = document.getElementById('completedTasksContainer');
    const doneCount = completedContainer ? completedContainer.children.length : 0;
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

/**
 * FlowNote v2.0 - Main Global JavaScript (main.js)
 * Sistem Modal Dialog Resmi FlowNote (Pengganti prompt / confirm / alert browser)
 */

(function () {
    let activeResolver = null;
    let activeMode = 'confirm';
    let activeValidator = null;
    let deadlineSourceMode = 'picker';

    function pad2(n) {
        return String(n).padStart(2, '0');
    }

    function getLiveClockInfo() {
        const now = new Date();
        return {
            now,
            dateKey: `${now.getFullYear()}-${pad2(now.getMonth() + 1)}-${pad2(now.getDate())}`,
            hhmm: `${pad2(now.getHours())}:${pad2(now.getMinutes())}`,
        };
    }

    function ensureDialogDom() {
        let backdrop = document.getElementById('flowGlobalDialogBackdrop');
        if (backdrop) return backdrop;

        backdrop = document.createElement('div');
        backdrop.id = 'flowGlobalDialogBackdrop';
        backdrop.className = 'flow-dialog-backdrop';
        backdrop.setAttribute('role', 'dialog');
        backdrop.setAttribute('aria-modal', 'true');
        backdrop.setAttribute('aria-labelledby', 'flowDialogTitle');
        backdrop.innerHTML = `
            <div class="flow-dialog-card">
                <div class="flow-dialog-header">
                    <h3 class="flow-dialog-title" id="flowDialogTitle">Konfirmasi</h3>
                    <button type="button" class="flow-dialog-close" id="flowDialogCloseBtn" aria-label="Tutup">&times;</button>
                </div>
                <p class="flow-dialog-message" id="flowDialogMessage"></p>
                <div class="flow-dialog-input-wrap" id="flowDialogInputWrap" style="display:none;">
                    <label class="flow-dialog-label" id="flowDialogInputLabel" for="flowDialogInput"></label>
                    <input type="text" class="flow-dialog-input" id="flowDialogInput" autocomplete="off">
                    <div class="flow-dialog-chips" id="flowDialogChips" style="display:none;"></div>
                    <div class="flow-dialog-error" id="flowDialogError"></div>
                </div>
                <div class="flow-dialog-deadline-wrap" id="flowDialogDeadlineWrap" style="display:none;">
                    <div class="flow-dialog-label" style="margin-bottom:0.4rem;">PILIH CEPAT (1 KLIK)</div>
                    <div class="flow-dialog-chips flow-picker-presets" id="flowDeadlinePresets"></div>
                    <div class="flow-picker-grid">
                        <div>
                            <label class="flow-dialog-label" for="flowPickerDate">TANGGAL</label>
                            <input type="date" class="flow-dialog-input" id="flowPickerDate">
                        </div>
                        <div>
                            <label class="flow-dialog-label" for="flowPickerTime">JAM (WIB)</label>
                            <input type="time" class="flow-dialog-input" id="flowPickerTime">
                        </div>
                    </div>
                    <div class="flow-picker-hint" id="flowPickerHint" style="display:none;"></div>
                    <div class="flow-picker-manual-toggle-row">
                        <button type="button" class="flow-picker-manual-toggle" id="flowPickerManualToggle">Atau tulis format manual...</button>
                    </div>
                    <div id="flowPickerManualWrap" style="display:none; margin-top:0.45rem;">
                        <input type="text" class="flow-dialog-input" id="flowPickerManualInput" autocomplete="off" placeholder="Contoh: 2026-12-15 23:59 atau Besok, 23:59 WIB">
                    </div>
                    <div class="flow-dialog-error" id="flowDeadlineError"></div>
                </div>
                <div class="flow-dialog-actions">
                    <button type="button" class="flow-dialog-btn-clear" id="flowDialogClearBtn" style="display:none;">Kosongkan</button>
                    <button type="button" class="flow-dialog-btn-cancel" id="flowDialogCancelBtn">Batal</button>
                    <button type="button" class="flow-dialog-btn-confirm" id="flowDialogConfirmBtn">Simpan</button>
                </div>
            </div>
        `;
        document.body.appendChild(backdrop);

        const closeCancel = () => settleDialog((activeMode === 'prompt' || activeMode === 'deadline') ? null : false);
        backdrop.addEventListener('click', (e) => {
            if (e.target === backdrop) closeCancel();
        });
        document.getElementById('flowDialogCloseBtn').addEventListener('click', closeCancel);
        document.getElementById('flowDialogCancelBtn').addEventListener('click', closeCancel);
        document.getElementById('flowDialogClearBtn').addEventListener('click', () => {
            if (activeMode === 'prompt' || activeMode === 'deadline') {
                settleDialog('');
            }
        });
        document.getElementById('flowDialogConfirmBtn').addEventListener('click', handleConfirm);

        document.getElementById('flowDialogInput').addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                handleConfirm();
            }
        });

        const pickerDateEl = document.getElementById('flowPickerDate');
        const pickerTimeEl = document.getElementById('flowPickerTime');
        const manualWrapEl = document.getElementById('flowPickerManualWrap');
        const manualInputEl = document.getElementById('flowPickerManualInput');
        const manualToggleEl = document.getElementById('flowPickerManualToggle');

        const syncDeadlinePickerConstraints = () => {
            const info = getLiveClockInfo();
            pickerDateEl.min = info.dateKey;
            const hintEl = document.getElementById('flowPickerHint');
            const errEl = document.getElementById('flowDeadlineError');
            if (errEl) {
                errEl.textContent = '';
                errEl.style.display = 'none';
            }
            if (pickerDateEl.value === info.dateKey) {
                pickerTimeEl.min = info.hhmm;
                if (!pickerTimeEl.value) {
                    pickerTimeEl.value = '23:59' >= info.hhmm ? '23:59' : info.hhmm;
                }
                if (hintEl) {
                    hintEl.textContent = `Untuk hari ini, jam tenggat minimal pukul ${info.hhmm} WIB.`;
                    hintEl.style.display = 'block';
                }
            } else {
                pickerTimeEl.removeAttribute('min');
                if (pickerDateEl.value && !pickerTimeEl.value) {
                    pickerTimeEl.value = '23:59';
                }
                if (hintEl) {
                    hintEl.textContent = '';
                    hintEl.style.display = 'none';
                }
            }
        };

        pickerDateEl.addEventListener('change', () => {
            deadlineSourceMode = 'picker';
            manualInputEl.value = '';
            document.querySelectorAll('#flowDeadlinePresets .flow-dialog-chip').forEach((c) => c.classList.remove('active'));
            syncDeadlinePickerConstraints();
        });
        pickerTimeEl.addEventListener('change', () => {
            deadlineSourceMode = 'picker';
            manualInputEl.value = '';
            document.querySelectorAll('#flowDeadlinePresets .flow-dialog-chip').forEach((c) => c.classList.remove('active'));
            syncDeadlinePickerConstraints();
        });
        manualToggleEl.addEventListener('click', () => {
            const open = manualWrapEl.style.display === 'none';
            manualWrapEl.style.display = open ? 'block' : 'none';
            manualToggleEl.textContent = open ? 'Sembunyikan input manual' : 'Atau tulis format manual...';
            if (open) setTimeout(() => manualInputEl.focus(), 20);
        });
        manualInputEl.addEventListener('input', () => {
            deadlineSourceMode = manualInputEl.value.trim() ? 'manual' : 'picker';
            const errEl = document.getElementById('flowDeadlineError');
            if (errEl) {
                errEl.textContent = '';
                errEl.style.display = 'none';
            }
        });
        manualInputEl.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                e.preventDefault();
                handleConfirm();
            }
        });

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && backdrop.classList.contains('show')) {
                e.preventDefault();
                closeCancel();
            }
        });

        return backdrop;
    }

    function settleDialog(value) {
        const backdrop = document.getElementById('flowGlobalDialogBackdrop');
        if (backdrop) backdrop.classList.remove('show');
        const resolver = activeResolver;
        activeResolver = null;
        activeValidator = null;
        if (typeof resolver === 'function') resolver(value);
    }

    function validateStructuredDeadline(val) {
        const info = getLiveClockInfo();
        const m = String(val || '').trim().match(/^(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2}))?$/);
        if (!m) return null;
        const dPart = m[1];
        const tPart = m[2] || '';
        if (dPart < info.dateKey) {
            return 'Tenggat waktu tidak dapat diatur pada tanggal yang sudah lewat.';
        }
        if (dPart === info.dateKey && tPart && tPart < info.hhmm) {
            return `Jam tenggat (${tPart}) sudah melewati waktu sekarang (${info.hhmm} WIB).`;
        }
        return null;
    }

    function handleConfirm() {
        if (activeMode === 'prompt') {
            const inp = document.getElementById('flowDialogInput');
            const errEl = document.getElementById('flowDialogError');
            const rawVal = inp ? inp.value : '';
            if (typeof activeValidator === 'function') {
                const err = activeValidator(rawVal);
                if (err) {
                    if (errEl) {
                        errEl.textContent = err;
                        errEl.style.display = 'block';
                    }
                    if (inp) inp.focus();
                    return;
                }
            }
            settleDialog(rawVal);
            return;
        }

        if (activeMode === 'deadline') {
            const pickerDateEl = document.getElementById('flowPickerDate');
            const pickerTimeEl = document.getElementById('flowPickerTime');
            const manualInputEl = document.getElementById('flowPickerManualInput');
            const errEl = document.getElementById('flowDeadlineError');
            const showErr = (msg, focusEl) => {
                if (errEl) {
                    errEl.textContent = msg;
                    errEl.style.display = 'block';
                }
                if (focusEl) focusEl.focus();
            };

            const manualVal = manualInputEl ? manualInputEl.value.trim() : '';
            if (deadlineSourceMode === 'manual' && manualVal) {
                const normalized = manualVal.replace(/^(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2})$/, '$1T$2');
                const err = validateStructuredDeadline(normalized);
                if (err) {
                    showErr(err, manualInputEl);
                    return;
                }
                settleDialog(normalized);
                return;
            }

            const dVal = pickerDateEl ? pickerDateEl.value.trim() : '';
            const tVal = pickerTimeEl ? pickerTimeEl.value.trim() : '';
            if (!dVal) {
                showErr('Pilih preset atau tanggal tenggat, atau klik Hapus Tenggat.', pickerDateEl);
                return;
            }

            const combined = tVal ? `${dVal}T${tVal}` : dVal;
            const err = validateStructuredDeadline(combined);
            if (err) {
                showErr(err, tVal ? pickerTimeEl : pickerDateEl);
                return;
            }
            settleDialog(combined);
            return;
        }

        settleDialog(true);
    }

    function populateDeadlineModal(cfg) {
        const presetsEl = document.getElementById('flowDeadlinePresets');
        const pickerDateEl = document.getElementById('flowPickerDate');
        const pickerTimeEl = document.getElementById('flowPickerTime');
        const manualWrapEl = document.getElementById('flowPickerManualWrap');
        const manualInputEl = document.getElementById('flowPickerManualInput');
        const manualToggleEl = document.getElementById('flowPickerManualToggle');
        const hintEl = document.getElementById('flowPickerHint');
        const errEl = document.getElementById('flowDeadlineError');

        const info = getLiveClockInfo();
        pickerDateEl.min = info.dateKey;
        pickerDateEl.value = '';
        pickerTimeEl.value = '';
        pickerTimeEl.removeAttribute('min');
        manualInputEl.value = '';
        manualWrapEl.style.display = 'none';
        manualToggleEl.textContent = 'Atau tulis format manual...';
        if (hintEl) {
            hintEl.textContent = '';
            hintEl.style.display = 'none';
        }
        if (errEl) {
            errEl.textContent = '';
            errEl.style.display = 'none';
        }
        deadlineSourceMode = 'picker';

        const defRaw = String(cfg.defaultValue || '').trim();
        const isoMatch = defRaw.match(/^(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2}))?/);
        if (isoMatch) {
            const dStr = isoMatch[1];
            const tStr = isoMatch[2] || '23:59';
            if (dStr >= info.dateKey) {
                pickerDateEl.value = dStr;
                pickerTimeEl.value = tStr;
                if (dStr === info.dateKey) {
                    pickerTimeEl.min = info.hhmm;
                    if (hintEl) {
                        hintEl.textContent = `Untuk hari ini, jam tenggat minimal pukul ${info.hhmm} WIB.`;
                        hintEl.style.display = 'block';
                    }
                }
            }
        } else if (defRaw) {
            manualInputEl.value = defRaw;
            manualWrapEl.style.display = 'block';
            manualToggleEl.textContent = 'Sembunyikan input manual';
            deadlineSourceMode = 'manual';
        }

        const presets = [];
        if ('23:59' >= info.hhmm) {
            presets.push({ label: 'Hari Ini, 23:59', offsetDays: 0, time: '23:59' });
        }
        presets.push(
            { label: 'Besok, 09:00', offsetDays: 1, time: '09:00' },
            { label: 'Besok, 23:59', offsetDays: 1, time: '23:59' },
            { label: '3 Hari Lagi', offsetDays: 3, time: '23:59' },
            { label: '1 Minggu Lagi', offsetDays: 7, time: '23:59' }
        );

        presetsEl.innerHTML = '';
        presets.forEach((p) => {
            const d = new Date(info.now.getFullYear(), info.now.getMonth(), info.now.getDate() + p.offsetDays);
            const targetKey = `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
            const chip = document.createElement('button');
            chip.type = 'button';
            chip.className = 'flow-dialog-chip';
            if (pickerDateEl.value === targetKey && pickerTimeEl.value === p.time) {
                chip.classList.add('active');
            }
            chip.textContent = p.label;
            chip.onclick = () => {
                presetsEl.querySelectorAll('.flow-dialog-chip').forEach((c) => c.classList.remove('active'));
                chip.classList.add('active');
                pickerDateEl.value = targetKey;
                pickerTimeEl.value = p.time;
                manualInputEl.value = '';
                deadlineSourceMode = 'picker';
                if (targetKey === info.dateKey) {
                    pickerTimeEl.min = info.hhmm;
                    if (hintEl) {
                        hintEl.textContent = `Untuk hari ini, jam tenggat minimal pukul ${info.hhmm} WIB.`;
                        hintEl.style.display = 'block';
                    }
                } else {
                    pickerTimeEl.removeAttribute('min');
                    if (hintEl) {
                        hintEl.textContent = '';
                        hintEl.style.display = 'none';
                    }
                }
                if (errEl) {
                    errEl.textContent = '';
                    errEl.style.display = 'none';
                }
            };
            presetsEl.appendChild(chip);
        });
    }

    function openDialog(mode, opts) {
        if (typeof opts === 'string') opts = { message: opts };
        const cfg = opts || {};
        const backdrop = ensureDialogDom();

        if (activeResolver) {
            settleDialog((activeMode === 'prompt' || activeMode === 'deadline') ? null : false);
        }

        activeMode = mode;
        activeValidator = cfg.validate || null;

        const titleEl = document.getElementById('flowDialogTitle');
        const msgEl = document.getElementById('flowDialogMessage');
        const inputWrap = document.getElementById('flowDialogInputWrap');
        const deadlineWrap = document.getElementById('flowDialogDeadlineWrap');
        const inputLabel = document.getElementById('flowDialogInputLabel');
        const inputEl = document.getElementById('flowDialogInput');
        const chipsEl = document.getElementById('flowDialogChips');
        const errEl = document.getElementById('flowDialogError');
        const clearBtn = document.getElementById('flowDialogClearBtn');
        const cancelBtn = document.getElementById('flowDialogCancelBtn');
        const confirmBtn = document.getElementById('flowDialogConfirmBtn');

        if (titleEl) titleEl.textContent = cfg.title || (mode === 'confirm' ? 'Konfirmasi' : mode === 'alert' ? 'Informasi' : mode === 'deadline' ? 'Atur Tenggat Waktu' : 'Input Data');
        if (msgEl) {
            msgEl.textContent = cfg.message || '';
            msgEl.style.display = cfg.message ? 'block' : 'none';
        }
        if (errEl) {
            errEl.textContent = '';
            errEl.style.display = 'none';
        }

        if (inputWrap) inputWrap.style.display = mode === 'prompt' ? 'block' : 'none';
        if (deadlineWrap) deadlineWrap.style.display = mode === 'deadline' ? 'block' : 'none';

        if (mode === 'prompt') {
            inputLabel.textContent = cfg.label || '';
            inputLabel.style.display = cfg.label ? 'block' : 'none';
            inputEl.value = cfg.defaultValue !== undefined ? String(cfg.defaultValue) : '';
            inputEl.placeholder = cfg.placeholder || '';
            inputEl.readOnly = Boolean(cfg.readOnly);

            chipsEl.innerHTML = '';
            if (Array.isArray(cfg.suggestions) && cfg.suggestions.length > 0) {
                chipsEl.style.display = 'flex';
                cfg.suggestions.forEach((txt) => {
                    const chip = document.createElement('button');
                    chip.type = 'button';
                    chip.className = 'flow-dialog-chip';
                    chip.textContent = txt;
                    chip.onclick = () => {
                        inputEl.value = txt;
                        inputEl.focus();
                    };
                    chipsEl.appendChild(chip);
                });
            } else {
                chipsEl.style.display = 'none';
            }
        } else if (mode === 'deadline') {
            populateDeadlineModal(cfg);
        }

        if (clearBtn) {
            const showClear = (mode === 'deadline' || mode === 'prompt') && Boolean(cfg.allowClear);
            clearBtn.style.display = showClear ? 'inline-flex' : 'none';
            clearBtn.textContent = cfg.clearText || (mode === 'deadline' ? 'Hapus Tenggat' : 'Kosongkan');
        }
        if (cancelBtn) {
            cancelBtn.style.display = mode === 'alert' ? 'none' : 'inline-flex';
            cancelBtn.textContent = cfg.cancelText || 'Batal';
        }
        if (confirmBtn) {
            confirmBtn.textContent = cfg.confirmText || (mode === 'confirm' ? (cfg.danger ? 'Ya, Hapus' : 'Lanjutkan') : mode === 'alert' ? 'Mengerti' : 'Simpan');
            confirmBtn.classList.toggle('danger', Boolean(cfg.danger));
        }

        backdrop.classList.add('show');

        setTimeout(() => {
            if (mode === 'prompt' && inputEl) {
                inputEl.focus();
                inputEl.select();
            } else if (mode === 'deadline') {
                const firstPreset = document.querySelector('#flowDeadlinePresets .flow-dialog-chip');
                if (firstPreset) firstPreset.focus();
            } else if (confirmBtn) {
                confirmBtn.focus();
            }
        }, 25);

        return new Promise((resolve) => {
            activeResolver = resolve;
        });
    }

    window.flowConfirm = function (opts) {
        return openDialog('confirm', opts);
    };

    window.flowPrompt = function (opts) {
        return openDialog('prompt', opts);
    };

    window.flowDeadlinePrompt = function (opts) {
        return openDialog('deadline', opts);
    };

    window.flowAlert = function (opts) {
        return openDialog('alert', opts);
    };
})();

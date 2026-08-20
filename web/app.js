function switchTab(tabId, element) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    // Remove active class from dock items
    document.querySelectorAll('.dock-item').forEach(item => {
        item.classList.remove('active');
    });

    // Show selected tab
    document.getElementById(`tab-${tabId}`).classList.add('active');
    // Highlight dock item
    element.classList.add('active');
    
    if (tabId === 'config') {
        loadConfig();
    }
}

function updateTerminal(id, text) {
    const term = document.getElementById(id);
    term.innerHTML += text + "\n";
    term.scrollTop = term.scrollHeight;
}

function clearTerminal(id) {
    document.getElementById(id).innerHTML = "";
}

// ----------------------------------------------------
// Python API Callbacks
// ----------------------------------------------------

async function runEmailOsint() {
    const input = document.getElementById('email-input').value;
    if (!input) return;
    clearTerminal('email-output');
    updateTerminal('email-output', `[+] Initializing EMAIL OSINT for: ${input}\n[*] Querying databases...`);
    
    try {
        const result = await pywebview.api.osint_email(input);
        updateTerminal('email-output', result);
    } catch (e) {
        updateTerminal('email-output', `[-] Error: ${e}`);
    }
}

async function runIgOsint() {
    const input = document.getElementById('ig-input').value;
    if (!input) return;
    clearTerminal('ig-output');
    updateTerminal('ig-output', `[+] Initializing INSTAGRAM OSINT for: ${input}\n[*] Connecting to API...`);
    
    try {
        const result = await pywebview.api.osint_instagram(input);
        updateTerminal('ig-output', result);
    } catch (e) {
        updateTerminal('ig-output', `[-] Error: ${e}`);
    }
}

async function runPhoneOsint() {
    const input = document.getElementById('phone-input').value;
    if (!input) return;
    clearTerminal('phone-output');
    updateTerminal('phone-output', `[+] Initializing PHONE OSINT for: ${input}\n[*] Validating number...`);
    
    try {
        const result = await pywebview.api.osint_phone(input);
        updateTerminal('phone-output', result);
    } catch (e) {
        updateTerminal('phone-output', `[-] Error: ${e}`);
    }
}

async function loadConfig() {
    try {
        const cfg = await pywebview.api.get_config();
        document.getElementById('cfg-ig-user').value = cfg.IG_USERNAME || '';
        document.getElementById('cfg-ig-pass').value = cfg.IG_PASSWORD || '';
        document.getElementById('cfg-hiker').value = cfg.HIKERAPI_TOKEN || '';
        document.getElementById('cfg-neutrino-id').value = cfg.NEUTRINO_ID || '';
        document.getElementById('cfg-neutrino-key').value = cfg.NEUTRINO_KEY || '';
    } catch (e) {
        console.error("Failed to load config", e);
    }
}

async function saveConfig() {
    const cfg = {
        IG_USERNAME: document.getElementById('cfg-ig-user').value,
        IG_PASSWORD: document.getElementById('cfg-ig-pass').value,
        HIKERAPI_TOKEN: document.getElementById('cfg-hiker').value,
        NEUTRINO_ID: document.getElementById('cfg-neutrino-id').value,
        NEUTRINO_KEY: document.getElementById('cfg-neutrino-key').value
    };
    try {
        const res = await pywebview.api.save_config(cfg);
        alert(res);
    } catch (e) {
        alert("Error saving config: " + e);
    }
}

// Load config when pywebview is ready
window.addEventListener('pywebviewready', function() {
    // Automatically load config if we are on config tab, or just load in background
    loadConfig();
});

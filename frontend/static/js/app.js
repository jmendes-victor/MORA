/**
 * MORA Frontend - JavaScript Application
 * Multi-Agent System Interface
 */

// API Base URL
const API_URL = '';

// State
let currentView = 'chat';
let detailsOpen = false;
let currentDetails = null;

// SVG Icons
const icons = {
    check: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg>',
    x: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>',
    alert: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>',
    info: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>',
    message: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>',
    user: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>',
    clock: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline></svg>',
    sparkles: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707"></path></svg>',
    brain: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9.5 2A2.5 2.5 0 0 1 12 4.5v15a2.5 2.5 0 0 1-4.96.44 2.5 2.5 0 0 1-2.96-3.08 3 3 0 0 1-.34-5.58 2.5 2.5 0 0 1 1.32-4.24 2.5 2.5 0 0 1 4.44-1.5"></path></svg>',
    link: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"></path><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"></path></svg>',
    eye: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>'
};

// ============================================
// Initialization
// ============================================

document.addEventListener('DOMContentLoaded', async () => {
    console.log('MORA Frontend initializing...');
    
    // Initialize UI
    initNavigation();
    initChatInput();
    initDetailsPanel();
    initTheme();
    initSettings();
    
    // Load data
    await checkSystemStatus();
    await loadSuggestions();
    
    console.log('MORA Frontend ready');
});

// ============================================
// Navigation
// ============================================

function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const view = item.dataset.view;
            switchView(view);
        });
    });
}

function switchView(viewName) {
    currentView = viewName;
    
    // Update nav items
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.toggle('active', item.dataset.view === viewName);
    });
    
    // Update views
    document.querySelectorAll('.view').forEach(view => {
        view.classList.toggle('active', view.id === `${viewName}-view`);
    });
    
    // Load view-specific data
    if (viewName === 'ontology') {
        loadOntologyData();
    } else if (viewName === 'history') {
        loadHistory();
    } else if (viewName === 'settings') {
        loadSystemInfo();
    }
}

// ============================================
// Chat Functionality
// ============================================

function initChatInput() {
    const chatInput = document.getElementById('chat-input');
    const sendButton = document.getElementById('send-button');
    const clearChat = document.getElementById('clear-chat');
    
    if (!chatInput || !sendButton) return;
    
    // Auto-resize textarea
    chatInput.addEventListener('input', () => {
        chatInput.style.height = 'auto';
        chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + 'px';
        sendButton.disabled = !chatInput.value.trim();
    });
    
    // Send on Enter
    chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            if (chatInput.value.trim()) {
                sendMessage();
            }
        }
    });
    
    // Send button
    sendButton.addEventListener('click', sendMessage);
    
    // Clear chat
    if (clearChat) {
        clearChat.addEventListener('click', clearChatHistory);
    }
}

async function sendMessage() {
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');
    const query = chatInput.value.trim();
    
    if (!query) return;
    
    // Hide welcome message
    const welcomeMessage = chatMessages.querySelector('.welcome-message');
    if (welcomeMessage) {
        welcomeMessage.style.display = 'none';
    }
    
    // Add user message
    addMessage('user', query);
    
    // Clear input
    chatInput.value = '';
    chatInput.style.height = 'auto';
    document.getElementById('send-button').disabled = true;
    
    // Show typing indicator
    const typingEl = showTypingIndicator();
    
    try {
        // Send to API
        const response = await fetch(`${API_URL}/api/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ query })
        });
        
        if (!response.ok) {
            throw new Error('Erro ao processar consulta');
        }
        
        const data = await response.json();
        
        // Remove typing indicator
        typingEl.remove();
        
        // Add assistant message
        addMessage('assistant', data.response, {
            confidence: data.confidence,
            details: data.details,
            timestamp: data.timestamp
        });
        
        // Show details
        if (data.details) {
            showDetails(data.details);
        }
        
    } catch (error) {
        console.error('Error:', error);
        typingEl.remove();
        addMessage('assistant', `Desculpe, ocorreu um erro: ${error.message}`, { isError: true });
        showToast('error', 'Erro ao processar consulta');
    }
}

function addMessage(role, content, meta = {}) {
    const chatMessages = document.getElementById('chat-messages');
    const messageEl = document.createElement('div');
    messageEl.className = `message ${role}`;
    
    const avatarContent = role === 'user' ? icons.user : icons.message;
    
    let actionsHtml = '';
    if (role === 'assistant' && !meta.isError && meta.details) {
        actionsHtml = `
            <div class="message-actions">
                <button class="message-action view-details-btn">
                    ${icons.eye}
                    <span>Ver detalhes</span>
                </button>
            </div>
        `;
    }
    
    messageEl.innerHTML = `
        <div class="message-avatar">${avatarContent}</div>
        <div class="message-content">
            <div class="message-text">${formatMessageContent(content)}</div>
            ${actionsHtml}
        </div>
    `;
    
    // Add click handler for details button
    if (meta.details) {
        messageEl.dataset.details = JSON.stringify(meta.details);
        const detailsBtn = messageEl.querySelector('.view-details-btn');
        if (detailsBtn) {
            detailsBtn.addEventListener('click', () => {
                showDetails(meta.details);
            });
        }
    }
    
    chatMessages.appendChild(messageEl);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function formatMessageContent(content) {
    return content
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/`(.*?)`/g, '<code>$1</code>')
        .replace(/\n/g, '<br>');
}

function showTypingIndicator() {
    const chatMessages = document.getElementById('chat-messages');
    const typingEl = document.createElement('div');
    typingEl.className = 'message assistant';
    typingEl.innerHTML = `
        <div class="message-avatar">${icons.message}</div>
        <div class="message-content">
            <div class="typing-indicator">
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
            </div>
        </div>
    `;
    
    chatMessages.appendChild(typingEl);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    
    return typingEl;
}

function clearChatHistory() {
    const chatMessages = document.getElementById('chat-messages');
    const welcomeMessage = chatMessages.querySelector('.welcome-message');
    
    chatMessages.innerHTML = '';
    
    if (welcomeMessage) {
        welcomeMessage.style.display = '';
        chatMessages.appendChild(welcomeMessage);
    }
    
    closeDetails();
    
    fetch(`${API_URL}/api/history/clear`, { method: 'POST' });
    
    showToast('success', 'Conversa limpa');
}

// ============================================
// Details Panel
// ============================================

function initDetailsPanel() {
    const closeDetails = document.getElementById('close-details');
    
    if (closeDetails) {
        closeDetails.addEventListener('click', () => {
            closeDetailsPanel();
        });
    }
}

function closeDetailsPanel() {
    detailsOpen = false;
    document.getElementById('details-panel')?.classList.remove('open');
}

function closeDetails() {
    closeDetailsPanel();
}

function showDetails(details) {
    currentDetails = details;
    const detailsPanel = document.getElementById('details-panel');
    const detailsContent = document.getElementById('details-content');
    
    if (!detailsPanel || !detailsContent) return;
    
    detailsPanel.classList.add('open');
    detailsOpen = true;
    
    const { nlu_analysis, semantic_translation, ontology_results, citations } = details;
    
    let html = '';
    
    // NLU Analysis
    if (nlu_analysis && Object.keys(nlu_analysis).length > 0) {
        html += `
            <div class="details-section">
                <div class="details-section-title">
                    ${icons.brain}
                    <span>Análise NLU</span>
                </div>
                <div class="details-item">
                    <div class="details-item-label">Intenção</div>
                    <div class="details-item-value">${nlu_analysis.intent || 'N/A'}</div>
                </div>
                <div class="details-item">
                    <div class="details-item-label">Tipo</div>
                    <div class="details-item-value">${nlu_analysis.query_type || 'N/A'}</div>
                </div>
                <div class="details-item">
                    <div class="details-item-label">Confiança</div>
                    <div class="details-item-value">${((nlu_analysis.confidence || 0) * 100).toFixed(0)}%</div>
                </div>
                ${nlu_analysis.entities?.length > 0 ? `
                    <div class="details-item">
                        <div class="details-item-label">Entidades</div>
                        <div class="details-item-value">
                            ${nlu_analysis.entities.map(e => `<span class="browser-item-icon" style="display: inline-flex; margin: 2px;">${e.value}</span>`).join('')}
                        </div>
                    </div>
                ` : ''}
            </div>
        `;
    }
    
    // Semantic Translation
    if (semantic_translation && Object.keys(semantic_translation).length > 0) {
        html += `
            <div class="details-section">
                <div class="details-section-title">
                    ${icons.link}
                    <span>Tradução Semântica</span>
                </div>
                ${semantic_translation.ontology_classes?.length > 0 ? `
                    <div class="details-item">
                        <div class="details-item-label">Classes</div>
                        <div class="details-item-value">
                            ${semantic_translation.ontology_classes.map(c => `<span class="browser-item-icon" style="display: inline-flex; margin: 2px;">${c}</span>`).join('')}
                        </div>
                    </div>
                ` : ''}
            </div>
        `;
    }
    
    // Ontology Results
    if (ontology_results && ontology_results.length > 0) {
        html += `
            <div class="details-section">
                <div class="details-section-title">
                    ${icons.sparkles}
                    <span>Resultados (${ontology_results.length})</span>
                </div>
                <div class="details-item">
                    <div class="details-item-value" style="font-size: 11px; font-family: monospace; white-space: pre; word-break: break-word; overflow-x: auto; max-height: 300px; overflow-y: auto;">
                        ${escapeHtml(JSON.stringify(ontology_results.slice(0, 5), null, 2))}
                    </div>
                </div>
            </div>
        `;
    }
    
    // Citations
    if (citations && citations.length > 0) {
        html += `
            <div class="details-section">
                <div class="details-section-title">
                    ${icons.link}
                    <span>Citações</span>
                </div>
                ${citations.slice(0, 5).map(c => `
                    <div class="details-item">
                        <div class="details-item-value">${c.label || c.iri || 'N/A'}</div>
                    </div>
                `).join('')}
            </div>
        `;
    }
    
    if (!html) {
        html = '<p style="color: var(--text-secondary); text-align: center; padding: 20px;">Nenhum detalhe disponível</p>';
    }
    
    detailsContent.innerHTML = html;
}

// Make global
window.showDetails = showDetails;

// ============================================
// Suggestions
// ============================================

async function loadSuggestions() {
    try {
        const response = await fetch(`${API_URL}/api/suggestions`);
        const data = await response.json();
        
        if (data.suggestions) {
            renderSuggestions(data.suggestions);
        }
    } catch (error) {
        console.error('Error loading suggestions:', error);
    }
}

function renderSuggestions(suggestions) {
    const container = document.getElementById('suggestions');
    if (!container) return;
    
    let html = '';
    
    suggestions.forEach(category => {
        category.queries.forEach(query => {
            html += `
                <button class="suggestion-chip" onclick="useSuggestion('${escapeHtml(query)}')">${query}</button>
            `;
        });
    });
    
    container.innerHTML = html;
}

function useSuggestion(query) {
    const chatInput = document.getElementById('chat-input');
    if (chatInput) {
        chatInput.value = query;
        chatInput.dispatchEvent(new Event('input'));
        chatInput.focus();
    }
}

window.useSuggestion = useSuggestion;

// ============================================
// Ontology View
// ============================================

async function loadOntologyData() {
    try {
        // Load stats
        const statsResponse = await fetch(`${API_URL}/api/ontology/stats`);
        const statsData = await statsResponse.json();
        
        if (statsData.statistics) {
            const classesCount = document.getElementById('classes-count');
            const propertiesCount = document.getElementById('properties-count');
            const individualsCount = document.getElementById('individuals-count');
            
            if (classesCount) classesCount.textContent = statsData.statistics.classes || 0;
            if (propertiesCount) propertiesCount.textContent = statsData.statistics.properties || 0;
            if (individualsCount) individualsCount.textContent = statsData.statistics.individuals || 0;
        }
        
        // Load classes
        const classesResponse = await fetch(`${API_URL}/api/ontology/classes`);
        const classesData = await classesResponse.json();
        
        if (classesData.classes) {
            renderClasses(classesData.classes);
        }
        
        // Load individuals
        const individualsResponse = await fetch(`${API_URL}/api/ontology/individuals`);
        const individualsData = await individualsResponse.json();
        
        if (individualsData.individuals) {
            renderIndividuals(individualsData.individuals);
        }
        
        // Init search
        initOntologySearch();
        
    } catch (error) {
        console.error('Error loading ontology data:', error);
    }
}

function renderClasses(classes) {
    const container = document.getElementById('classes-list');
    if (!container) return;
    
    if (classes.length === 0) {
        container.innerHTML = '<p style="color: var(--text-secondary); padding: 20px; text-align: center;">Nenhuma classe encontrada</p>';
        return;
    }
    
    let html = '';
    classes.forEach(cls => {
        html += `
            <div class="browser-item" data-name="${cls.name.toLowerCase()}">
                <span class="browser-item-icon">C</span>
                <span>${cls.name}</span>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

function renderIndividuals(individuals) {
    const container = document.getElementById('individuals-list');
    if (!container) return;
    
    if (individuals.length === 0) {
        container.innerHTML = '<p style="color: var(--text-secondary); padding: 20px; text-align: center;">Nenhum indivíduo encontrado</p>';
        return;
    }
    
    let html = '';
    individuals.forEach(ind => {
        html += `
            <div class="browser-item" data-name="${ind.name.toLowerCase()}">
                <span class="browser-item-icon">I</span>
                <span>${ind.name}</span>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

function initOntologySearch() {
    const classSearch = document.getElementById('class-search');
    const individualSearch = document.getElementById('individual-search');
    
    if (classSearch) {
        classSearch.addEventListener('input', (e) => {
            filterList('classes-list', e.target.value);
        });
    }
    
    if (individualSearch) {
        individualSearch.addEventListener('input', (e) => {
            filterList('individuals-list', e.target.value);
        });
    }
}

function filterList(containerId, searchTerm) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    const items = container.querySelectorAll('.browser-item');
    const term = searchTerm.toLowerCase();
    
    items.forEach(item => {
        const name = item.dataset.name || '';
        item.style.display = name.includes(term) ? '' : 'none';
    });
}

// ============================================
// History View
// ============================================

async function loadHistory() {
    try {
        const response = await fetch(`${API_URL}/api/history`);
        const data = await response.json();
        
        if (data.history) {
            renderHistory(data.history);
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

function renderHistory(history) {
    const container = document.getElementById('history-list');
    if (!container) return;
    
    if (history.length === 0) {
        container.innerHTML = `
            <div class="history-empty">
                ${icons.clock}
                <p>Nenhuma consulta no histórico</p>
            </div>
        `;
        return;
    }
    
    let html = '';
    history.filter(item => item.role === 'user').forEach(item => {
        const time = item.timestamp ? new Date(item.timestamp).toLocaleString('pt-BR') : '';
        html += `
            <div class="history-item" onclick="useSuggestion('${escapeHtml(item.content)}')">
                <div class="history-icon">${icons.message}</div>
                <div class="history-content">
                    <div class="history-query">${item.content}</div>
                    <div class="history-time">${time}</div>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// ============================================
// Settings View
// ============================================

function initSettings() {
    const temperatureInput = document.getElementById('temperature');
    const temperatureValue = document.getElementById('temperature-value');
    const themeSelect = document.getElementById('theme-select');
    const testConnection = document.getElementById('test-connection');
    const clearHistory = document.getElementById('clear-history');
    const exportHistory = document.getElementById('export-history');
    
    if (temperatureInput && temperatureValue) {
        temperatureInput.addEventListener('input', () => {
            temperatureValue.textContent = temperatureInput.value;
        });
    }
    
    if (themeSelect) {
        themeSelect.addEventListener('change', () => {
            setTheme(themeSelect.value);
        });
    }
    
    if (testConnection) {
        testConnection.addEventListener('click', async () => {
            try {
                await checkSystemStatus();
                showToast('success', 'Conexão estabelecida com sucesso');
            } catch (error) {
                showToast('error', 'Falha na conexão');
            }
        });
    }
    
    if (clearHistory) {
        clearHistory.addEventListener('click', async () => {
            await fetch(`${API_URL}/api/history/clear`, { method: 'POST' });
            loadHistory();
            showToast('success', 'Histórico limpo');
        });
    }
    
    if (exportHistory) {
        exportHistory.addEventListener('click', async () => {
            try {
                const response = await fetch(`${API_URL}/api/history`);
                const data = await response.json();
                
                const blob = new Blob([JSON.stringify(data.history, null, 2)], { type: 'application/json' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'mora-history.json';
                a.click();
                URL.revokeObjectURL(url);
                
                showToast('success', 'Histórico exportado');
            } catch (error) {
                showToast('error', 'Erro ao exportar');
            }
        });
    }
}

async function loadSystemInfo() {
    const systemStatus = document.getElementById('system-status');
    
    try {
        const response = await fetch(`${API_URL}/api/status`);
        const data = await response.json();
        
        if (systemStatus) {
            systemStatus.textContent = data.status === 'online' ? 'Online' : 'Offline';
            systemStatus.className = `status-badge ${data.status === 'online' ? 'online' : 'offline'}`;
        }
    } catch (error) {
        if (systemStatus) {
            systemStatus.textContent = 'Offline';
            systemStatus.className = 'status-badge offline';
        }
    }
}

// ============================================
// Theme
// ============================================

function initTheme() {
    const themeToggle = document.getElementById('theme-toggle');
    const savedTheme = localStorage.getItem('theme') || 'dark';
    
    setTheme(savedTheme);
    
    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            const currentTheme = document.documentElement.dataset.theme || 'dark';
            const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
            setTheme(newTheme);
        });
    }
}

function setTheme(theme) {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem('theme', theme);
    
    const themeSelect = document.getElementById('theme-select');
    if (themeSelect) {
        themeSelect.value = theme;
    }
}

// ============================================
// System Status
// ============================================

async function checkSystemStatus() {
    const statusIndicator = document.getElementById('status-indicator');
    
    try {
        const response = await fetch(`${API_URL}/api/status`);
        const data = await response.json();
        
        if (data.status === 'online') {
            if (statusIndicator) {
                statusIndicator.classList.remove('offline');
                statusIndicator.querySelector('span').textContent = 'Sistema Online';
            }
        } else {
            throw new Error('System offline');
        }
        
    } catch (error) {
        if (statusIndicator) {
            statusIndicator.classList.add('offline');
            statusIndicator.querySelector('span').textContent = 'Sistema Offline';
        }
        showToast('error', 'Sistema não disponível');
    }
}

// ============================================
// Toast Notifications
// ============================================

function showToast(type, message) {
    const toastContainer = document.getElementById('toast-container');
    if (!toastContainer) return;
    
    const toastIcons = {
        success: icons.check,
        error: icons.x,
        warning: icons.alert,
        info: icons.info
    };
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <div class="toast-icon">${toastIcons[type]}</div>
        <span class="toast-message">${message}</span>
        <button class="toast-close" onclick="this.parentElement.remove()">
            ${icons.x}
        </button>
    `;
    
    toastContainer.appendChild(toast);
    
    // Auto remove
    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s ease reverse';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// ============================================
// Utility Functions
// ============================================

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

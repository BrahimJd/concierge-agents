const API_URL = 'http://localhost:8000';
let currentUrl = '';
let currentTitle = '';
let userId = 'browser_user';

// Initialize
document.addEventListener('DOMContentLoaded', async () => {
  // Get current tab
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (tab) {
    currentUrl = tab.url;
    currentTitle = tab.title;
    document.getElementById('current-title').textContent = currentTitle || 'No title';
    document.getElementById('current-url').textContent = currentUrl || 'No URL';
  }

  // Load user ID
  const { userId: storedUserId } = await chrome.storage.local.get(['userId']);
  if (storedUserId) {
    userId = storedUserId;
    document.getElementById('user-id').textContent = userId;
  }

  // Load history
  loadHistory();

  // Tab switching
  document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
      tab.classList.add('active');
      document.getElementById(`${tab.dataset.tab}-tab`).classList.add('active');
    });
  });

  // Save button
  document.getElementById('save-btn').addEventListener('click', saveArticle);

  // Search
  document.getElementById('search-btn').addEventListener('click', performSearch);
  document.getElementById('search-input').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') performSearch();
  });
});

async function saveArticle() {
  if (!currentUrl) {
    showStatus('error', 'No URL found');
    return;
  }

  // Check for duplicates
  const { savedArticles = [] } = await chrome.storage.local.get(['savedArticles']);
  if (savedArticles.some(article => article.url === currentUrl)) {
    showStatus('error', '⚠️ This article is already saved!');
    setTimeout(() => hideStatus(), 3000);
    return;
  }

  const btn = document.getElementById('save-btn');
  btn.disabled = true;
  btn.innerHTML = '<span class="spinner"></span> Processing...';
  showStatus('loading', 'Processing article with AI agents...');

  try {
    const response = await fetch(`${API_URL}/submit_url`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url: currentUrl, user_id: userId })
    });

    const data = await response.json();

    if (data.status === 'success') {
      showStatus('success', '✨ Article saved and analyzed!');
      
      // Save to local storage
      const { savedArticles = [] } = await chrome.storage.local.get(['savedArticles']);
      const newArticle = {
        url: currentUrl,
        title: currentTitle,
        summary: data.summary,
        tags: data.tags,
        savedAt: new Date().toISOString()
      };
      savedArticles.unshift(newArticle);
      await chrome.storage.local.set({ savedArticles: savedArticles.slice(0, 10) });
      
      loadHistory();
      setTimeout(() => hideStatus(), 3000);
    } else {
      throw new Error(data.message || 'Failed to save');
    }
  } catch (error) {
    showStatus('error', `Error: ${error.message}`);
    setTimeout(() => hideStatus(), 3000);
  } finally {
    btn.disabled = false;
    btn.innerHTML = '💾 Save to AI Knowledge Base';
  }
}

async function performSearch() {
  const query = document.getElementById('search-input').value.trim();
  if (!query) return;

  const resultsDiv = document.getElementById('search-results');
  resultsDiv.innerHTML = '<div class="empty-state"><div class="spinner" style="width: 32px; height: 32px; border-width: 3px; border-color: #667eea; border-top-color: transparent;"></div><p style="margin-top: 16px;">Searching...</p></div>';

  try {
    const response = await fetch(`${API_URL}/search?query=${encodeURIComponent(query)}&user_id=${userId}`);
    const data = await response.json();

    if (data.results && data.results.length > 0) {
      resultsDiv.innerHTML = data.results.map(result => `
        <div class="article-item">
          <a href="${result.url}" target="_blank" class="article-title">${result.title}</a>
          <div class="article-summary">${result.summary}</div>
          <div class="article-tags">
            ${result.tags.slice(0, 3).map(tag => `<span class="tag">#${tag}</span>`).join('')}
          </div>
        </div>
      `).join('');
    } else {
      resultsDiv.innerHTML = '<div class="empty-state"><div class="empty-state-icon">😕</div><p>No results found</p></div>';
    }
  } catch (error) {
    resultsDiv.innerHTML = `<div class="empty-state"><div class="empty-state-icon">⚠️</div><p>Error: ${error.message}</p></div>`;
  }
}

async function loadHistory() {
  const { savedArticles = [] } = await chrome.storage.local.get(['savedArticles']);
  const historyDiv = document.getElementById('history-list');

  if (savedArticles.length === 0) {
    historyDiv.innerHTML = '<div class="empty-state"><div class="empty-state-icon">📚</div><p>No saved articles yet.</p></div>';
    return;
  }

  historyDiv.innerHTML = savedArticles.map((article, index) => `
    <div class="article-item" style="position: relative;">
      <button class="delete-btn" data-index="${index}" style="position: absolute; top: 8px; right: 8px; background: #fee2e2; color: #991b1b; border: none; border-radius: 4px; padding: 4px 8px; cursor: pointer; font-size: 11px;">🗑️ Delete</button>
      <a href="${article.url}" target="_blank" class="article-title">${article.title}</a>
      <div class="article-summary">${article.summary || 'No summary'}</div>
      <div class="article-tags">
        <span class="tag">${new Date(article.savedAt).toLocaleDateString()}</span>
        ${(article.tags || []).slice(0, 3).map(tag => `<span class="tag">#${tag}</span>`).join('')}
      </div>
    </div>
  `).join('');
  
  // Add click handlers for delete buttons
  document.querySelectorAll('.delete-btn').forEach(btn => {
    btn.addEventListener('click', async (e) => {
      e.preventDefault();
      const index = parseInt(btn.dataset.index);
      const { savedArticles = [] } = await chrome.storage.local.get(['savedArticles']);
      const articleToDelete = savedArticles[index];
      
      // Delete from backend first
      try {
        const response = await fetch(`${API_URL}/delete_article?url=${encodeURIComponent(articleToDelete.url)}&user_id=${userId}`, {
          method: 'DELETE'
        });
        
        if (response.ok) {
          // Then remove from local storage
          savedArticles.splice(index, 1);
          await chrome.storage.local.set({ savedArticles });
          loadHistory();
        } else {
          console.error('Failed to delete from backend:', await response.text());
          // Still remove from local storage even if backend fails
          savedArticles.splice(index, 1);
          await chrome.storage.local.set({ savedArticles });
          loadHistory();
        }
      } catch (error) {
        console.error('Error deleting article:', error);
        // Remove from local storage even if backend fails
        savedArticles.splice(index, 1);
        await chrome.storage.local.set({ savedArticles });
        loadHistory();
      }
    });
  });
}

function showStatus(type, message) {
  const statusDiv = document.getElementById('status-message');
  statusDiv.className = `status-message show ${type}`;
  const icons = { success: '✅', error: '❌', loading: '⏳' };
  statusDiv.innerHTML = `${icons[type]} ${message}`;
}

function hideStatus() {
  document.getElementById('status-message').classList.remove('show');
}

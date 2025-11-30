# AI Concierge Browser Extension

A Chrome extension that connects to the Multi-Agent AI Concierge backend to save, search, and manage web articles with AI-powered summarization and semantic search.

## 🌟 Features

- **📝 One-Click Article Saving**: Save any webpage with automatic AI summarization and tagging
- **🔍 Semantic Search**: Find articles using natural language queries
- **📚 Article Management**: View history and delete articles you no longer need
- **🚫 Duplicate Prevention**: Automatically prevents saving the same URL twice
- **💜 Beautiful UI**: Purple gradient design with smooth animations
- **🔄 Real-time Sync**: Changes sync between extension and backend immediately

## 📦 Installation

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable **"Developer mode"** in the top right corner
3. Click **"Load unpacked"**
4. Select the `extension/` folder from this project
5. The AI Concierge icon should appear in your browser toolbar

## 🚀 Usage

### Save Tab

1. Navigate to any article or webpage you want to save
2. Click the AI Concierge extension icon
3. Click **"Save & Analyze"** button
4. Wait for the AI to process (scrape → summarize → tag → embed)
5. Success! Article is now saved and searchable

**What happens behind the scenes:**

- Web Scraper Agent extracts clean content
- LLM Agent generates summary and tags
- Embedding Agent creates vector embeddings
- Article is stored with metadata

### Search Tab

1. Click the extension icon
2. Switch to the **Search** tab
3. Enter a natural language query (e.g., "articles about climate change")
4. View results with summaries and tags
5. Click any result to open the original article in a new tab

**Search is powered by:**

- Vector similarity search using embeddings
- Session memory for personalized results
- AI-generated context summaries

### History Tab

1. Click the extension icon
2. Switch to the **History** tab
3. View all your saved articles in chronological order (newest first)
4. Click the **🗑️ Delete** button to remove an article
5. Deletion removes from both local storage and backend database

## 🔧 Requirements

- **Chrome Browser**: Version 88+ (Manifest V3 compatible)
- **Backend Server**: Must be running on `http://localhost:8000`
- **Internet Connection**: Required for AI processing

## 📁 Files

```
extension/
├── popup.html          # Main extension UI with inline CSS
├── popup-script.js     # Extension logic (save, search, history)
├── manifest.json       # Chrome extension configuration
├── icons/              # Extension icons
│   ├── icon16.png     # Toolbar icon
│   ├── icon48.png     # Extension management
│   └── icon128.png    # Chrome Web Store
└── README.md          # This file
```

## 🎨 Technical Details

### Architecture

- **Frontend**: Vanilla JavaScript (no build process needed)
- **Styling**: Inline CSS with purple gradient theme (#667eea → #764ba2)
- **Storage**: Chrome Local Storage API (max 10 articles cached locally)
- **Backend**: REST API calls to FastAPI server

### API Endpoints Used

| Endpoint          | Method | Purpose                         |
| ----------------- | ------ | ------------------------------- |
| `/submit_url`     | POST   | Save article with AI processing |
| `/search`         | GET    | Semantic search across articles |
| `/delete_article` | DELETE | Remove article from database    |

### Key Features Implementation

**Duplicate Prevention:**

```javascript
if (savedArticles.some((article) => article.url === currentUrl)) {
  showStatus("error", "⚠️ This article is already saved!");
  return;
}
```

**Backend Delete:**

```javascript
const response = await fetch(
  `${API_URL}/delete_article?url=${encodeURIComponent(url)}&user_id=${userId}`,
  { method: "DELETE" }
);
```

**Search without fake percentages:**

- Removed similarity scores when API quota exceeded
- Shows only genuine results with tags

## 🔄 Development

The extension uses vanilla JavaScript with no build process required. Simply edit the files and reload:

1. Make your code changes
2. Go to `chrome://extensions/`
3. Click the **refresh icon** on the AI Concierge card
4. Reopen the extension popup to test

### Testing Locally

```bash
# 1. Start the backend
cd "/path/to/Agents Intensive - Capstone Project"
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 2. Load extension in Chrome
# Go to chrome://extensions/ → Load unpacked → Select extension/ folder

# 3. Test the features
# - Save an article
# - Search for it
# - Delete it
# - Try to save duplicate (should show error)
```

## 🐛 Troubleshooting

### Extension won't load

- Check that all required files exist (popup.html, popup-script.js, manifest.json)
- Verify icons folder has all 3 PNG files
- Check Chrome console for errors (`chrome://extensions/` → Details → Errors)

### "No URL found" error

- Extension can only save http:// and https:// pages
- Chrome internal pages (chrome://) cannot be saved
- Try on a regular website

### Backend connection failed

- Verify backend is running: `curl http://localhost:8000/`
- Check host_permissions in manifest.json includes localhost
- Look at browser console for CORS errors

### Articles not appearing in Search

- Make sure article was saved successfully first
- Backend may have API quota limits (check logs)
- Try deleting and re-saving the article

## 📝 User ID

The extension uses a hardcoded user ID: `browser_user`

For multi-user support, you could modify the code to:

- Generate a unique ID per browser
- Allow users to set their own ID
- Sync with browser login

## 🎯 Limitations

- **Local Storage**: Max 10 articles cached (backend has all)
- **API Quotas**: Google Gemini free tier has daily limits
- **Single User**: Hardcoded user_id (no authentication)
- **Localhost Only**: Backend must run on your machine

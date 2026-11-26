# 🤖 PyChat AI

### Your Personal AI Assistant Powered by Google Gemini

PyChat AI is an AI-powered chatbot built using Python, Streamlit, and Google's Gemini API. It provides an interactive environment where users can ask questions, explore ideas, learn programming, and receive AI-generated responses.

Conversations are stored locally using SQLite, allowing users to revisit and manage their chat history.

---

## ✨ Features

- **AI Chat:** Generate intelligent responses using Google Gemini.
- **Conversation History:** Automatically save conversations using SQLite.
- **New Chat:** Start separate conversations whenever needed.
- **Rename Conversations:** Rename saved conversations, including by pressing Enter.
- **Delete Conversations:** Delete unwanted conversations with confirmation.
- **Search Messages:** Find specific messages within the current conversation.
- **Regenerate Response:** Generate a new answer from the AI.
- **Retry Response:** Retry when response generation fails.
- **Download Conversations:** Export conversations as text files.
- **Dark Theme:** Enjoy a customized, modern dark interface.
- **Error Handling:** Handle common API and database errors.

---

## 🛠️ Technologies Used

| Technology        | Purpose                         |
| ----------------- | ------------------------------- |
| Python 3.12       | Main programming language       |
| Streamlit         | Web application interface       |
| Google Gemini API | AI response generation          |
| SQLite            | Conversation storage            |
| python-dotenv     | Environment variable management |

---
## Application Screenshot

![PyChat AI Interface](images/pychat-ai-screenshot.png)

## 📁 Project Structure 

```text
PyChat-AI/
│
├── web_app.py
├── database.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

*Note: The `.venv`, `.env`, and local database files should not be uploaded to a public GitHub repository.*

---

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project directory

```bash
cd PyChat-AI
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure your Gemini API key

Create a `.env` file in the root directory of the project.

Add the following:

```env
GEMINI_API_KEY=YOUR_GOOGLE_GEMINI_API_KEY
```

Get your API key from [Google AI Studio](https://aistudio.google.com/).

**Security:** Never share your API key or upload your `.env` file to GitHub.

### 7. Run the application

```bash
streamlit run web_app.py
```

The application will open in your browser.

---

## 🔐 Security

- Store API keys in environment variables.
- Keep `.env` in `.gitignore`.
- Never expose API keys in source code.
- Do not upload private conversation databases.
- Use your own Gemini API key when running the application.

---

## 🚀 Future Improvements

- User authentication
- Support for multiple AI models
- Conversation organization
- Additional export formats
- Improved mobile responsiveness

---

## 👨‍💻 Developer

**PyChat AI** is a personal project developed to explore Python programming, AI integration, database management, and web application development.

---

### PyChat AI

**Ask. Explore. Learn.** 🤖

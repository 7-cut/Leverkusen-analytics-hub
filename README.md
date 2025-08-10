# ⚽ Bayer 04 Leverkusen Analytics Hub

## 📌 Project Title
**Agentic-RAG for Sports Analytics: A Case Study of Bayer Leverkusen's Invincible 2023/24 Bundesliga Season**

## 👩‍💻 Team Members
- Vismaya Vadana (PES1UG22AM195)
- Sudhanva Chari (PES1UG22AM167)
- Venkat Subramanian (PES1UG22AM188)
- Vishwanath Sridhar (PES1UG22AM194)

## 📝 Overview

This project provides a robust analytics pipeline that performs **natural language query processing** for analyzing football statistics related to Bayer 04 Leverkusen. It utilizes **LangChain + Ollama (Mistral LLM)** for prompt parsing and analysis generation, integrated with **MySQL** and **API-Football** for data retrieval.

The system supports:
- 🔍 Player, Team, and Match-level analyses
- 📊 Automated visualizations (Radar, Bar, Pie charts)
- 🤖 Query understanding via LLM-powered parsing
- ⚙️ Seamless integration of local database + external API sources

---

## 🔧 Technologies Used

| Tool | Description |
|------|-------------|
| Python 3.10+ | Programming language |
| MySQL | Primary data storage for clubs, matches, players |
| API-Football | Live football data source |
| LangChain | LLM orchestration |
| Ollama (Mistral) | Lightweight local language model |
| Matplotlib & NumPy | Data visualization |
| Pydantic | Data validation and parsing |
| FuzzyWuzzy | Fuzzy player/team name matching |

---

## ⚙️ How It Works

1. **Query Understanding**: User inputs a football-related question (e.g., *"Show me a radar chart of Wirtz vs Bremen"*).
2. **ID Matching**: The system uses fuzzy logic + DB search to map names to internal IDs.
3. **Data Retrieval**: Matches, players, and stats are fetched from the DB and/or API-Football.
4. **Visualization & Analysis**: Visuals are generated and analytical commentary is produced using Mistral LLM.

---

## 🔄 Control Flow Diagram

Below is the visual representation of how the system processes your query:

![Control Flow Diagram](approach.png)

---

## 🧠 Supported Query Types

- **Player Analysis**: "How did Florian Wirtz perform vs Bayern?"
- **Team Performance**: "How has Leverkusen played in the last 5 matches?"
- **Match Review**: "Analyze Leverkusen vs Dortmund"
- **Comparisons**: "Compare Wirtz and Musiala"
- **Visuals**: "Show a radar chart of Wirtz's key stats last 5 matches"

---

## 🖥️ Running the Project

### 📌 Prerequisites

- Python 3.10+
- MySQL server with relevant schema (see below)
- [Ollama](https://ollama.com/) installed and running with Mistral model
- API-Football key (free tier works)

### 📁 Setup

1. **Clone the repository**

```bash
git clone https://github.com/VismayaVU/leverkusen-analytics-hub.git
cd leverkusen-analytics-hub
```

2. **Set up environment variables** (use `.env` or set manually)

```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=your_mysql_password
export DB_NEW_NAME=nlp_project_leverkusen2
export FOOTBALL_API_NEW_KEY=your_api_football_key
```

3. **Install required libraries**

```bash
pip install -r requirements.txt
```

If `requirements.txt` is not available, install manually:
```bash
pip install langchain pydantic mysql-connector-python fuzzywuzzy matplotlib numpy requests python-dotenv
```

4. **Run the script**

```bash
python project_final.py
```

---

## 🧱 Database Schema Overview

- **clubs** (club_id, name, country)
- **players** (player_id, name, number, position, club_id)
- **matches** (match_id, utc_date, home_team_id, away_team_id, scores, status)

Populate the tables with historical Bundesliga data or use the API-fetch fallback.

---

## 📈 Sample Output

User Query:
> *"Show me a radar chart of Wirtz vs Bayern"*

System Response:
- Visualization saved to: `visualizations/Wirtz_radar_<timestamp>.png`
- LLM-generated analysis with key stats, strengths, weaknesses

---

## 🧪 Example Queries to Try

```text
- Analyze Florian Wirtz's performance against Bayern Munich
- Show a radar chart of Wirtz in last 5 matches
- Compare Grimaldo and Frimpong vs Stuttgart
- How has Leverkusen performed this season?
- Analyze the Leverkusen vs Dortmund match
```

---

## 📬 Contact

For queries, feedback or enhancements, contact any of the team members via your university credentials.

---

## 📄 License

This project is intended for educational use under PES University 6th-sem final project submissions.

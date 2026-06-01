<!-- Hugging Face Space README - Auto-generated -->

# 📊 Patent Data Pipeline

A complete data engineering project that collects, cleans, stores, and analyzes USPTO patent data. Features an interactive Streamlit dashboard with visualizations.

## 🎯 What This Does

✅ **Downloads** patent data from PatentsView API (with fallback sample data)
✅ **Cleans** messy data using Pandas
✅ **Stores** in SQLite database
✅ **Analyzes** with 7 SQL queries (JOINs, CTEs, Window Functions)
✅ **Visualizes** with interactive charts
✅ **Reports** as CSV and JSON

## 🚀 Quick Start

### Option 1: Auto-Deploy (Easiest)

#### For Windows (PowerShell):
```powershell
# 1. Set your HF token
$env:HF_TOKEN = "your_huggingface_token_here"

# 2. Run deployment script
.\deploy.ps1 -HFUsername "your_username"

# 3. Visit your Space at: https://huggingface.co/spaces/your_username/patent-data-pipeline
```

#### For macOS/Linux (Bash):
```bash
# 1. Set your HF token
export HF_TOKEN="your_huggingface_token_here"

# 2. Run deployment script
chmod +x deploy.sh
./deploy.sh

# 3. Visit your Space at: https://huggingface.co/spaces/your_username/patent-data-pipeline
```

### Option 2: Manual Deploy

1. **Create a Hugging Face account** at https://huggingface.co/join
2. **Create a Space** at https://huggingface.co/spaces
   - Name: `patent-data-pipeline`
   - SDK: Docker
   - License: MIT
3. **Clone the Space** to your computer
4. **Copy files** from this repo to the Space directory
5. **Push** your code

```bash
git add .
git commit -m "Deploy Patent Data Pipeline"
git push
```

## 📊 Dashboard Pages

| Page | What It Shows |
|------|---------------|
| **Overview** | Key statistics and summary metrics |
| **Top Inventors** | Ranking of inventors by patents |
| **Top Companies** | Company patent ownership |
| **Countries** | Geographic patent distribution |
| **Trends** | Patent growth over time |
| **Relationships** | Patent-Inventor-Company links |
| **Advanced** | CTE queries and rankings |

## 📈 SQL Queries Included

- **Q1** - Top 10 inventors
- **Q2** - Top 10 companies
- **Q3** - Patents by country
- **Q4** - Patents per year
- **Q5** - Combined patent-inventor-company data
- **Q6** - Inventor rankings using CTE
- **Q7** - Ranked inventors (window functions)

## 🛠️ Technology Stack

- **Python 3.11** - Programming language
- **Pandas** - Data processing
- **SQLite** - Database
- **Streamlit** - Interactive dashboard
- **Plotly** - Visualizations
- **Docker** - Container

## 📁 Project Structure

```
patent-data-pipeline/
├── app.py                 # Streamlit dashboard
├── run_pipeline.py        # Data pipeline
├── schema.sql            # Database schema
├── queries.sql           # SQL queries
├── Dockerfile            # Container config
├── requirements.txt      # Python packages
├── deploy.ps1            # Windows deployment
├── deploy.sh             # Linux/Mac deployment
└── README.md             # This file
```

## 💾 Generated Outputs

**Clean Data (CSV):**
- clean_patents.csv
- clean_inventors.csv
- clean_companies.csv
- clean_relationships.csv

**Reports (CSV + JSON):**
- top_inventors
- top_companies
- country_trends
- trends_over_time
- join_query
- cte_query
- ranking_query
- summary_report

**Database:**
- patent_data.db (SQLite)

## 🔄 How It Works

```
PatentsView API
    ↓
Python Script (fetch data)
    ↓
Pandas (clean data)
    ↓
SQLite Database (store)
    ↓
SQL Queries (analyze)
    ↓
CSV/JSON Reports (export)
    ↓
Streamlit Dashboard (visualize)
```

## ⏱️ First Load

⚠️ **Important:** The first time the Space starts, it will:
1. Build the Docker image (1-2 minutes)
2. Install dependencies (1-2 minutes)
3. Run the data pipeline (30 seconds)
4. Start Streamlit (30 seconds)

**Total: 3-5 minutes for first load**

Subsequent loads are much faster!

## 🐛 Troubleshooting

### Dashboard shows "no data"
- Wait for the pipeline to complete
- Check the Space logs for errors
- The Space automatically reruns the pipeline on startup

### Space fails to build
- Check Docker build logs
- Ensure requirements.txt has all dependencies
- Verify file paths are correct

### Too many files error
- The Space uploaded old files
- Delete the Space and redeploy
- Add `.gitignore` to exclude unnecessary files

## 📚 Learn More

- [Streamlit Docs](https://docs.streamlit.io/)
- [Hugging Face Spaces](https://huggingface.co/docs/hub/spaces)
- [SQLite Tutorial](https://www.sqlite.org/lang.html)
- [PatentsView API](https://patentsview.org/api/)

## 📝 Files Overview

| File | Purpose |
|------|---------|
| `app.py` | Main Streamlit application |
| `run_pipeline.py` | Data pipeline execution |
| `schema.sql` | SQLite database tables |
| `queries.sql` | All SQL analysis queries |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | Container configuration |

## 🎓 What You'll Learn

- ✅ Data pipeline architecture
- ✅ ETL (Extract, Transform, Load)
- ✅ Data cleaning with Pandas
- ✅ SQL database design
- ✅ Complex SQL queries
- ✅ Data visualization
- ✅ Web dashboards
- ✅ Docker containerization

## 🤝 Contributing

Fork and submit a pull request with improvements!

## 📄 License

MIT - Use freely!

## 👤 Support

Questions? Check the logs in your Space settings or visit the Hugging Face forums.

---

**Made with ❤️ for data engineering enthusiasts**

*Last Updated: May 2026*

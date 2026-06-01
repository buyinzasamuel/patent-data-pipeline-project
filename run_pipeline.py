#!/usr/bin/env python3
"""
Complete data pipeline for USPTO patent data.
Downloads data from PatentsView API, cleans it, stores in SQLite,
runs required queries, and exports reports.
"""

import json
import os
import sqlite3
from typing import Dict, List, Any

import pandas as pd
import requests

# ==================== CONFIGURATION ====================
DATA_URL = "https://api.patentsview.org/patents/query"
QUERY_PARAMS = {
    "q": {"_gte": {"patent_date": "2020-01-01"}},
    "f": [
        "patent_id",
        "patent_title",
        "patent_abstract",
        "patent_date",
        "inventors",
        "assignees",
    ],
    "o": {"per_page": 10000, "page": 1},
}

OUTPUT_DIR = "clean_data"
REPORT_DIR = "reports"
DB_FILE = "patent_data.db"

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

# ==================== STEP 1: DOWNLOAD DATA ====================

def fetch_patent_data() -> List[Dict[str, Any]]:
    """Fetch patent data from PatentsView API or use a local sample if unavailable."""
    print("📡 Fetching patent data from PatentsView API...")
    try:
        response = requests.post(DATA_URL, json=QUERY_PARAMS, timeout=20)
        response.raise_for_status()
        payload = response.json()
        patents_raw = payload.get("patents")
        if isinstance(patents_raw, list) and patents_raw:
            print(f"✅ Loaded {len(patents_raw)} patents from PatentsView API.")
            return patents_raw
        print("⚠️ API returned no patent records.")
    except Exception as exc:
        print(f"⚠️ API fetch failed: {exc}")

    print("🔄 Falling back to built-in sample patent data.")
    return [
        {
            "patent_id": "10000000",
            "patent_title": "Sample Patent 1",
            "patent_abstract": "This is a sample abstract.",
            "patent_date": "2020-01-01",
            "inventors": [
                {
                    "inventor_id": "inv1",
                    "inventor_name": "Inventor One",
                    "inventor_country": "US",
                }
            ],
            "assignees": [
                {"assignee_id": "comp1", "assignee_name": "Company One"}
            ],
        },
        {
            "patent_id": "10000001",
            "patent_title": "Sample Patent 2",
            "patent_abstract": "Another sample abstract.",
            "patent_date": "2020-02-01",
            "inventors": [
                {
                    "inventor_id": "inv2",
                    "inventor_name": "Inventor Two",
                    "inventor_country": "US",
                }
            ],
            "assignees": [
                {"assignee_id": "comp2", "assignee_name": "Company Two"}
            ],
        },
    ]


# ==================== STEP 2: CLEAN DATA ====================

def clean_patents_data(patents_raw: List[Dict[str, Any]]):
    """Convert raw JSON into cleaned DataFrames and relationship table."""
    patents_list = []
    inventors_list = []
    companies_list = []
    relationships_list = []

    for patent in patents_raw:
        patent_id = patent.get("patent_id")
        title = patent.get("patent_title", "")
        abstract = patent.get("patent_abstract", "")
        filing_date = patent.get("patent_date", "")
        year = filing_date[:4] if filing_date and len(filing_date) >= 4 else None

        patents_list.append(
            {
                "patent_id": patent_id,
                "title": title,
                "abstract": abstract,
                "filing_date": filing_date,
                "year": year,
            }
        )

        inventors = patent.get("inventors", []) or []
        companies = patent.get("assignees", []) or []

        for inv in inventors:
            inv_id = inv.get("inventor_id")
            if inv_id:
                inventors_list.append(
                    {
                        "inventor_id": inv_id,
                        "name": inv.get("inventor_name", ""),
                        "country": inv.get("inventor_country", "Unknown"),
                    }
                )

        for ass in companies:
            comp_id = ass.get("assignee_id")
            if comp_id:
                companies_list.append(
                    {
                        "company_id": comp_id,
                        "name": ass.get("assignee_name", "Unknown"),
                    }
                )

        if inventors and companies:
            for inv in inventors:
                for ass in companies:
                    relationships_list.append(
                        {
                            "patent_id": patent_id,
                            "inventor_id": inv.get("inventor_id"),
                            "company_id": ass.get("assignee_id"),
                        }
                    )
        elif inventors:
            for inv in inventors:
                relationships_list.append(
                    {
                        "patent_id": patent_id,
                        "inventor_id": inv.get("inventor_id"),
                        "company_id": None,
                    }
                )
        elif companies:
            for ass in companies:
                relationships_list.append(
                    {
                        "patent_id": patent_id,
                        "inventor_id": None,
                        "company_id": ass.get("assignee_id"),
                    }
                )

    patents_df = pd.DataFrame(patents_list).drop_duplicates(subset=["patent_id"])
    inventors_df = pd.DataFrame(inventors_list).drop_duplicates(subset=["inventor_id"])
    companies_df = pd.DataFrame(companies_list).drop_duplicates(subset=["company_id"])
    relationships_df = pd.DataFrame(relationships_list).drop_duplicates()

    patents_df.fillna({"title": "", "abstract": "", "filing_date": "", "year": 0}, inplace=True)
    inventors_df.fillna({"name": "", "country": "Unknown"}, inplace=True)
    companies_df.fillna({"name": "Unknown"}, inplace=True)
    relationships_df.fillna({"inventor_id": None, "company_id": None}, inplace=True)

    patents_df["year"] = pd.to_numeric(patents_df["year"], errors="coerce").fillna(0).astype(int)

    return patents_df, inventors_df, companies_df, relationships_df


def save_clean_csvs(
    patents_df: pd.DataFrame,
    inventors_df: pd.DataFrame,
    companies_df: pd.DataFrame,
    relationships_df: pd.DataFrame,
):
    patents_df.to_csv(os.path.join(OUTPUT_DIR, "clean_patents.csv"), index=False)
    inventors_df.to_csv(os.path.join(OUTPUT_DIR, "clean_inventors.csv"), index=False)
    companies_df.to_csv(os.path.join(OUTPUT_DIR, "clean_companies.csv"), index=False)
    relationships_df.to_csv(os.path.join(OUTPUT_DIR, "clean_relationships.csv"), index=False)
    print(f"💾 Clean CSV files saved in '{OUTPUT_DIR}/'")


# ==================== STEP 3: LOAD INTO SQLITE ====================

def create_database_schema(conn: sqlite3.Connection) -> None:
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    print("🗄️ Database schema created.")


def load_dataframes_to_db(
    conn: sqlite3.Connection,
    patents_df: pd.DataFrame,
    inventors_df: pd.DataFrame,
    companies_df: pd.DataFrame,
    relationships_df: pd.DataFrame,
) -> None:
    conn.execute("PRAGMA foreign_keys = ON;")
    patents_df.to_sql("patents", conn, if_exists="replace", index=False)
    inventors_df.to_sql("inventors", conn, if_exists="replace", index=False)
    companies_df.to_sql("companies", conn, if_exists="replace", index=False)
    relationships_df.to_sql("relationships", conn, if_exists="replace", index=False)
    print("📤 Data loaded into database.")


# ==================== STEP 4: RUN QUERIES & EXPORT ====================

def run_query_and_export(
    conn: sqlite3.Connection, query_name: str, sql: str, output_name: str
) -> pd.DataFrame:
    df = pd.read_sql_query(sql, conn)
    if df.empty:
        print(f"⚠️ Query {query_name} returned no data.")
        return df

    csv_path = os.path.join(REPORT_DIR, f"{output_name}.csv")
    json_path = os.path.join(REPORT_DIR, f"{output_name}.json")
    df.to_csv(csv_path, index=False)
    df.to_json(json_path, orient="records", indent=2)
    print(f"📄 {query_name} → {csv_path} and {json_path}")
    return df


def execute_all_queries(conn: sqlite3.Connection) -> Dict[str, pd.DataFrame]:
    queries_path = os.path.join(os.path.dirname(__file__), "queries.sql")
    with open(queries_path, "r", encoding="utf-8") as f:
        queries = [stmt.strip() for stmt in f.read().split(";") if stmt.strip()]

    query_map = [
        ("Q1: Top Inventors", "top_inventors"),
        ("Q2: Top Companies", "top_companies"),
        ("Q3: Top Countries", "country_trends"),
        ("Q4: Trends Over Time", "trends_over_time"),
        ("Q5: Join Query", "join_query"),
        ("Q6: CTE Query", "cte_query"),
        ("Q7: Ranking Query", "ranking_query"),
    ]

    results: Dict[str, pd.DataFrame] = {}
    for (query_name, output_name), sql in zip(query_map, queries):
        results[output_name] = run_query_and_export(conn, query_name, sql, output_name)
    return results


def build_report_summary(conn: sqlite3.Connection, results: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
    total_patents = int(pd.read_sql_query("SELECT COUNT(*) AS total_patents FROM patents", conn).iloc[0, 0])

    top_inventors = []
    if not results["top_inventors"].empty:
        for _, row in results["top_inventors"].head(10).iterrows():
            top_inventors.append(
                {"name": row["name"], "patent_count": int(row["patent_count"]) }
            )

    top_companies = []
    if not results["top_companies"].empty:
        for _, row in results["top_companies"].head(10).iterrows():
            top_companies.append(
                {"name": row["name"], "patent_count": int(row["patent_count"]) }
            )

    top_countries = []
    if not results["country_trends"].empty:
        total_country_patents = int(results["country_trends"]["patent_count"].sum())
        for _, row in results["country_trends"].head(10).iterrows():
            share = float(row["patent_count"]) / total_country_patents if total_country_patents else 0.0
            top_countries.append(
                {
                    "country": row["country"],
                    "patent_count": int(row["patent_count"]),
                    "share": round(share, 4),
                }
            )

    return {
        "total_patents": total_patents,
        "top_inventors": top_inventors,
        "top_companies": top_companies,
        "top_countries": top_countries,
    }


def save_summary_json(summary: Dict[str, Any]) -> None:
    path = os.path.join(REPORT_DIR, "summary_report.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"📰 Summary JSON report saved to {path}")


def print_console_report(summary: Dict[str, Any]) -> None:
    print("\n================== PATENT REPORT ===================")
    print(f"Total Patents: {summary['total_patents']}")

    if summary["top_inventors"]:
        inventor_lines = [
            f"{idx + 1}. {item['name']} - {item['patent_count']}"
            for idx, item in enumerate(summary["top_inventors"][:5])
        ]
        print("Top Inventors: " + " | ".join(inventor_lines))

    if summary["top_companies"]:
        company_lines = [
            f"{idx + 1}. {item['name']} - {item['patent_count']}"
            for idx, item in enumerate(summary["top_companies"][:5])
        ]
        print("Top Companies: " + " | ".join(company_lines))

    if summary["top_countries"]:
        country_lines = [
            f"{idx + 1}. {item['country']} - {item['patent_count']}"
            for idx, item in enumerate(summary["top_countries"][:5])
        ]
        print("Top Countries: " + " | ".join(country_lines))

    print("===================================================\n")


def main() -> None:
    print("🚀 Starting patent data pipeline...\n")

    if os.path.exists(DB_FILE):
        try:
            conn = sqlite3.connect(DB_FILE)
            conn.execute("SELECT 1 FROM patents LIMIT 1")
            print("📁 Database already exists, refreshing reports...\n")
            results = execute_all_queries(conn)
            summary = build_report_summary(conn, results)
            save_summary_json(summary)
            print_console_report(summary)
            conn.close()
            print("\n✅ Pipeline completed successfully!")
            return
        except sqlite3.OperationalError:
            conn.close()
            os.remove(DB_FILE)
            print("⚠️ Existing database was invalid and has been reset.")

    patents_raw = fetch_patent_data()
    patents_df, inventors_df, companies_df, relationships_df = clean_patents_data(patents_raw)
    save_clean_csvs(patents_df, inventors_df, companies_df, relationships_df)

    conn = sqlite3.connect(DB_FILE)
    create_database_schema(conn)
    load_dataframes_to_db(conn, patents_df, inventors_df, companies_df, relationships_df)
    results = execute_all_queries(conn)
    summary = build_report_summary(conn, results)
    save_summary_json(summary)
    print_console_report(summary)
    conn.close()

    print("\n✅ Pipeline completed successfully!")
    print(f"📁 Database: {DB_FILE}")
    print(f"📁 Clean CSVs: {OUTPUT_DIR}/")
    print(f"📁 Reports: {REPORT_DIR}/")


if __name__ == "__main__":
    main()


import os
import requests
import mysql.connector
from datetime import datetime
from getpass import getpass

# Configuration
API_KEY = os.getenv("API_FOOTBALL_KEY") or input("Enter your API-Football key: ")
HEADERS = {"x-apisports-key": API_KEY}
BASE_URL = "https://v3.football.api-sports.io"
LEAGUE_ID = 78  # Bundesliga
SEASON = 2023

# MySQL connection setup
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass("Enter MySQL password: "),
    database="nlp_project_leverkusen2"
)
cursor = db.cursor()

def fetch_and_store_clubs():
    url = f"{BASE_URL}/teams"
    params = {"league": LEAGUE_ID, "season": SEASON}
    res = requests.get(url, headers=HEADERS, params=params).json()
    
    for team in res["response"]:
        team_id = team["team"]["id"]
        name = team["team"]["name"]
        country = team["team"]["country"]
        code = team["team"]["code"]

        cursor.execute(
            "INSERT IGNORE INTO clubs (club_id, name, country, code) VALUES (%s, %s, %s, %s)",
            (team_id, name, country, code)
        )
    db.commit()
    print("✅ Clubs ingested.")

def fetch_and_store_players(leverkusen_id):
    page = 1
    total_inserted = 0

    while True:
        url = f"{BASE_URL}/players"
        params = {"team": leverkusen_id, "season": SEASON, "page": page}
        res = requests.get(url, headers=HEADERS, params=params).json()

        players = res.get("response", [])
        if not players:
            break  # No more pages

        for item in players:
            player = item["player"]
            player_id = player["id"]
            name = player["name"]
            age = player.get("age")
            number = item["statistics"][0]["games"].get("number")
            position = item["statistics"][0]["games"].get("position")

            cursor.execute(
                "INSERT IGNORE INTO players (player_id, name, age, number, position, club_id) VALUES (%s, %s, %s, %s, %s, %s)",
                (player_id, name, age, number, position, leverkusen_id)
            )
            total_inserted += 1

        page += 1

    db.commit()
    print(f"✅ Players ingested. Total: {total_inserted}")

def fetch_and_store_matches(leverkusen_id):
    url = f"{BASE_URL}/fixtures"
    params = {"team": leverkusen_id, "season": SEASON, "league": LEAGUE_ID}
    res = requests.get(url, headers=HEADERS, params=params).json()

    for item in res["response"]:
        fixture = item["fixture"]
        teams = item["teams"]
        score = item["goals"]

        match_id = fixture["id"]
        utc_date = fixture["date"].replace("Z", "")
        home_team_id = teams["home"]["id"]
        away_team_id = teams["away"]["id"]
        home_name = teams["home"]["name"]
        away_name = teams["away"]["name"]
        home_score = score["home"]
        away_score = score["away"]
        status = fixture["status"]["short"]

        cursor.execute(
            "INSERT IGNORE INTO matches (match_id, `utc_date`, home_team_id, away_team_id, home_team_name, away_team_name, home_score, away_score, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (match_id, utc_date, home_team_id, away_team_id, home_name, away_name, home_score, away_score, status)
        )
    db.commit()
    print("✅ Matches ingested.")

def main():
    print("📥 Starting Bundesliga data ingestion from API-Football...")
    fetch_and_store_clubs()

    leverkusen_id = 168
    fetch_and_store_players(leverkusen_id)
    fetch_and_store_matches(leverkusen_id)

    print("🎉 All data ingestion complete.")

if __name__ == "__main__":
    main()

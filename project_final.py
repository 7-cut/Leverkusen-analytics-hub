# VISMAYA VADANA PES1UG22AM195
# SUDHANVA CHARI PES1UG22AM167
# VENKAT SUBRAMANIAN PES1UG22AM188
# VISHWANATH SRIDHAR PES1UG22AM194

import os
import json
from typing import Dict, List, Optional, Union
from pydantic import BaseModel
import mysql.connector
from mysql.connector import Error
import requests
from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
import logging
from fuzzywuzzy import process
from datetime import datetime, date
from getpass import getpass
import matplotlib.pyplot as plt
import numpy as np
from io import BytesIO
import base64

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
class Config:
    DB_CONFIG = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'database': os.getenv('DB_NEW_NAME', 'nlp_project_leverkusen2'),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'port': os.getenv('DB_PORT', '3306')
    }
    
    FOOTBALL_API = {
        'base_url': 'https://v3.football.api-sports.io',
        'api_key': os.getenv('FOOTBALL_API_NEW_KEY'),
        'headers': {'x-apisports-key': os.getenv('FOOTBALL_API_NEW_KEY')},
        'league_id': 78,  # Bundesliga ID in API-Football
        'season': 2023    # Current season
    }
    
    LEVERKUSEN_ID = 168  # Bayer 04 Leverkusen club ID in API-Football
    CURRENT_SEASON = '2023'

# Initialize Ollama with Mistral
ollama_llm = Ollama(model="mistral", temperature=0.3)

# Database Models matching your exact schema
class Player(BaseModel):
    player_id: int
    name: Optional[str] = None
    number: Optional[int] = None
    position: Optional[str] = None
    club_id: Optional[int] = None

class Match(BaseModel):
    match_id: int
    utc_date: Optional[datetime] = None
    home_team_id: Optional[int] = None
    away_team_id: Optional[int] = None
    home_team_name: Optional[str] = None
    away_team_name: Optional[str] = None
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: Optional[str] = None

class Club(BaseModel):
    club_id: int
    name: str
    country: Optional[str] = None

class TeamStats(BaseModel):
    wins: int
    draws: int
    losses: int
    goals_for: int
    goals_against: int

class Visualization:
    @staticmethod
    def create_bar_chart(labels: List[str], values: List[float], title: str, xlabel: str, ylabel: str, save_path: str = None) -> str:
        """Create a bar chart showing actual values"""
        plt.figure(figsize=(10, 6))
        bars = plt.bar(labels, values, color='skyblue')
        plt.title(title, pad=20)
        plt.xlabel(xlabel)
        plt.ylabel(ylabel)
        plt.xticks(rotation=45, ha='right')
        
        # Add value labels on top of bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height) if height.is_integer() else round(height, 1)}',
                    ha='center', va='bottom')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, bbox_inches='tight', dpi=300)
            plt.close()
            return save_path
        
        buf = BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight', dpi=300)
        plt.close()
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        return f"data:image/png;base64,{img_base64}"

    @staticmethod
    def create_pie_chart(labels: List[str], sizes: List[float], title: str, save_path: str = None) -> str:
        """Create a pie chart showing distribution of positive values"""
        plt.figure(figsize=(8, 8))
        
        # Use actual values in the labels
        def make_autopct(values):
            def my_autopct(pct):
                total = sum(values)
                val = int(round(pct*total/100.0))
                return f'{val}\n({pct:.1f}%)'
            return my_autopct
        
        wedges, texts, autotexts = plt.pie(
            sizes, 
            labels=labels, 
            autopct=make_autopct(sizes),
            startangle=140,
            textprops={'fontsize': 10}
        )
        
        plt.setp(autotexts, size=10, weight="bold")
        plt.title(title, pad=20)
        plt.axis('equal')
        
        if save_path:
            plt.savefig(save_path, bbox_inches='tight', dpi=300)
            plt.close()
            return save_path
        
        buf = BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight', dpi=300)
        plt.close()
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        return f"data:image/png;base64,{img_base64}"

    @staticmethod
    def create_radar_chart(categories: List[str], values: List[float], title: str, save_path: str = None) -> str:
        """Create a radar chart using actual values"""
        # Filter out None values
        filtered_data = [(cat, val) for cat, val in zip(categories, values) if val is not None]
        if not filtered_data:
            return None
            
        categories, values = zip(*filtered_data)
        
        N = len(categories)
        angles = [n / float(N) * 2 * np.pi for n in range(N)]
        angles += angles[:1]  # Close the loop
        
        fig = plt.figure(figsize=(8, 8))
        ax = fig.add_subplot(111, polar=True)
        
        # Use actual values
        max_val = max(values) * 1.2  # Add 20% padding
        values = list(values) + [values[0]]  # Close the loop
        
        ax.plot(angles, values, linewidth=1, linestyle='solid', color='blue')
        ax.fill(angles, values, 'blue', alpha=0.1)
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, size=10)
        
        ax.set_rlabel_position(30)
        yticks = [max_val * i/4 for i in range(1, 5)]  # 4 ticks at 25%, 50%, 75%, 100% of max
        ax.set_yticks(yticks)
        ax.set_yticklabels([str(round(tick)) for tick in yticks], size=8)
        ax.set_ylim(0, max_val)
        
        plt.title(title, size=14, y=1.1)
        
        if save_path:
            plt.savefig(save_path, bbox_inches='tight', dpi=300)
            plt.close()
            return save_path
        
        buf = BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight', dpi=300)
        plt.close()
        buf.seek(0)
        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
        return f"data:image/png;base64,{img_base64}"

# Agent 1: ID Matcher
class IDMatcher:
    def __init__(self):
        self.db_conn = self._create_db_connection()
        self.team_aliases = self._load_team_aliases()
        
    def _create_db_connection(self):
        max_retries = 3
        for attempt in range(max_retries):
            try:
                password = Config.DB_CONFIG['password']
                if not password:
                    password = getpass("Enter MySQL password: ")
                
                conn = mysql.connector.connect(
                    host=Config.DB_CONFIG['host'],
                    database=Config.DB_CONFIG['database'],
                    user=Config.DB_CONFIG['user'],
                    password=password,
                    port=Config.DB_CONFIG['port']
                )
                logger.info("Database connection established")
                return conn
            except Error as e:
                logger.error(f"Database connection failed (attempt {attempt + 1}): {e}")
                if attempt == max_retries - 1:
                    raise
                continue

    def _load_team_aliases(self) -> Dict[str, List[str]]:
        """Load team aliases from database"""
        try:
            cursor = self.db_conn.cursor(dictionary=True)
            cursor.execute("SELECT club_id, name FROM clubs")
            clubs = cursor.fetchall()
            cursor.close()
            
            aliases = {}
            for club in clubs:
                names = {club['name'].lower()}
                aliases[str(club['club_id'])] = [n for n in names if n]
            return aliases
        except Error as e:
            logger.error(f"Failed to load team aliases: {e}")
            return {}

    def _fuzzy_match_player(self, player_name: str, club_id: int = None) -> Optional[Player]:
        try:
            cursor = self.db_conn.cursor(dictionary=True)
            query = """
                SELECT player_id, name, position, club_id 
                FROM players
            """
            params = []
            
            if club_id:
                query += " WHERE club_id = %s"
                params.append(club_id)
                
            cursor.execute(query, params)
            players = cursor.fetchall()
            cursor.close()
            
            matches = process.extract(
                player_name.lower(),
                [p['name'].lower() for p in players if p['name']],
                limit=3
            )
            
            if matches and matches[0][1] > 75:
                matched_name = matches[0][0]
                player_data = next(p for p in players if p['name'] and p['name'].lower() == matched_name.lower())
                return Player(**player_data)
            return None
        except Error as e:
            logger.error(f"Player matching failed: {e}")
            return None

    def parse_query(self, query: str) -> Dict:
        try:
            prompt = PromptTemplate.from_template("""
            [INST] Analyze this football query and determine the type of analysis requested:
            
            Query: {query}
            
            Return JSON with these fields:
            - analysis_type (string: 'player', 'team', 'match', 'comparison', 'player_comparison', 'visualization')
            - player_name (string or list, optional)
            - team_name (string, default 'Bayer 04 Leverkusen')
            - opponent_name (string, optional)
            - metrics (list of strings, optional)
            - time_period (string, optional)
            - visualization_type (string, optional: 'bar', 'pie', 'radar')
                                                  
            IMPORTANT NOTE: Whenever "Radar chart", "Pie chart" or "Bar chart" is mentioned in the query, the analysis_type should be "visualization".
            Also, if the query says "key stats", make sure to include all the necessary key stats in the metrics field and not just the word "key stats".
            
            For single player visualization requests, set analysis_type to 'visualization' and include:
            - player_name
            - visualization_type
            - metrics (optional)
            - opponent_name (if specific match)
            - time_period (if multiple matches)
            
            Example Output for single player visualization:
            {{
                "analysis_type": "visualization",
                "player_name": "Florian Wirtz",
                "visualization_type": "radar",
                "metrics": ["goals", "assists", "passes"],
                "opponent_name": "Bremen"
            }}
            
            Example Output for player comparison visualization:
            {{
                "analysis_type": "player_comparison",
                "player_name": ["Florian Wirtz", "Alex Grimaldo"],
                "visualization_type": "radar",
                "metrics": ["goals", "assists", "passes"],
                "opponent_name": "Bayern"
            }}
                                                  
            Return ONLY the JSON object, nothing else. [/INST]
            """)
            
            chain = prompt | ollama_llm
            response = chain.invoke({"query": query})
            
            try:
                # Clean and parse the JSON response
                json_str = response.strip()
                if '```json' in json_str:
                    json_str = json_str.split('```json')[1].split('```')[0]
                elif '```' in json_str:
                    json_str = json_str.split('```')[1].split('```')[0]
                
                extracted = json.loads(json_str)
            except json.JSONDecodeError:
                # Fallback: Try to extract JSON from malformed response
                start = response.find('{')
                end = response.rfind('}') + 1
                if start != -1 and end != -1:
                    extracted = json.loads(response[start:end])
                else:
                    raise ValueError("No valid JSON found in response")
            
            context = {
                'original_query': query,
                'team_id': Config.LEVERKUSEN_ID,
                'team_name': 'Bayer 04 Leverkusen'
            }
            
            # Set analysis type
            context['analysis_type'] = extracted.get('analysis_type', 'player')
            
            # Player-specific context
            if 'player_name' in extracted:
                player_names = extracted['player_name']
                if isinstance(player_names, str):
                    player_names = [player_names]
                
                players = []
                for player_name in player_names:
                    player = self._fuzzy_match_player(player_name, Config.LEVERKUSEN_ID)
                    if player:
                        players.append({
                            'player_id': player.player_id,
                            'player_name': player.name,
                            'player_position': player.position,
                            'player_number': player.number
                        })
                    else:
                        return {'error': f"Could not find player: {player_name}"}
                
                if len(players) == 1 and context['analysis_type'] != 'player_comparison':
                    context.update(players[0])
                else:
                    context['players'] = players
            
            # Opponent information
            if 'opponent_name' in extracted:
                opponent_id = self._match_opponent(extracted['opponent_name'])
                if opponent_id:
                    context['opponent_id'] = opponent_id
                    context['opponent_name'] = self._get_club_name(opponent_id)
                else:
                    return {'error': f"Could not identify opponent: {extracted.get('opponent_name')}"}
            
            # Additional context
            context['metrics'] = extracted.get('metrics', [])
            context['time_period'] = extracted.get('time_period', None)
            context['visualization_type'] = extracted.get('visualization_type', None)
            
            return context
            
        except Exception as e:
            logger.error(f"Query parsing failed: {e}")
            return {'error': f"Could not parse query: {str(e)}"}

    def _match_opponent(self, opponent_name: str) -> Optional[int]:
        try:
            opponent_name = opponent_name.lower()
            cursor = self.db_conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT club_id FROM clubs WHERE LOWER(name) = %s",
                (opponent_name,)
            )
            direct_match = cursor.fetchone()
            if direct_match:
                cursor.close()
                return direct_match['club_id']
            
            all_aliases = []
            for club_id, aliases in self.team_aliases.items():
                all_aliases.extend((club_id, alias) for alias in aliases)
            
            matches = process.extract(
                opponent_name,
                [alias for _, alias in all_aliases],
                limit=3
            )
            
            if matches and matches[0][1] > 70:
                matched_alias = matches[0][0]
                club_id = next(cid for cid, alias in all_aliases if alias == matched_alias)
                cursor.close()
                return int(club_id)
            
            cursor.close()
            return None
        except Error as e:
            logger.error(f"Opponent matching failed: {e}")
            return None

    def _get_club_name(self, club_id: int) -> str:
        try:
            cursor = self.db_conn.cursor(dictionary=True)
            cursor.execute("SELECT name FROM clubs WHERE club_id = %s", (club_id,))
            club = cursor.fetchone()
            cursor.close()
            return club['name'] if club else "Unknown Team"
        except Error as e:
            logger.error(f"Failed to get club name: {e}")
            return "Unknown Team"

# Agent 2: Data Retriever with extended capabilities
class DataRetriever:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(Config.FOOTBALL_API['headers'])
        self.db_conn = self._create_db_connection()
    
    def _create_db_connection(self):
        try:
            password = Config.DB_CONFIG['password']
            if not password:
                password = getpass("Enter MySQL password for retriever: ")
            
            return mysql.connector.connect(
                host=Config.DB_CONFIG['host'],
                database=Config.DB_CONFIG['database'],
                user=Config.DB_CONFIG['user'],
                password=password,
                port=Config.DB_CONFIG['port']
            )
        except Error as e:
            logger.error(f"Retriever DB connection failed: {e}")
            raise
    
    def get_matches_by_teams(self, team1_id: int, team2_id: int, season: str = None) -> List[Match]:
        try:
            cursor = self.db_conn.cursor(dictionary=True)
            
            query = """
            SELECT match_id, utc_date, home_team_id, away_team_id, 
                   home_team_name, away_team_name, home_score, away_score, status
            FROM matches 
            WHERE (home_team_id = %s AND away_team_id = %s)
               OR (home_team_id = %s AND away_team_id = %s)
            """
            params = [team1_id, team2_id, team2_id, team1_id]
            
            if season:
                query += " AND YEAR(utc_date) = %s"
                params.append(int(season))
            
            query += " ORDER BY utc_date DESC"
            
            cursor.execute(query, params)
            matches = [Match(**m) for m in cursor.fetchall()]
            cursor.close()
            
            if matches:
                return matches
            
            # If not in database, fetch from API
            url = f"{Config.FOOTBALL_API['base_url']}/fixtures"
            params = {
                'league': Config.FOOTBALL_API['league_id'],
                'season': Config.FOOTBALL_API['season'],
                'team': team1_id,
                'h2h': f"{team1_id}-{team2_id}"
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            matches = []
            for fixture in data.get('response', []):
                match = Match(
                    match_id=fixture['fixture']['id'],
                    utc_date=datetime.strptime(fixture['fixture']['date'], '%Y-%m-%dT%H:%M:%S%z'),
                    home_team_id=fixture['teams']['home']['id'],
                    away_team_id=fixture['teams']['away']['id'],
                    home_team_name=fixture['teams']['home']['name'],
                    away_team_name=fixture['teams']['away']['name'],
                    home_score=fixture['goals']['home'],
                    away_score=fixture['goals']['away'],
                    status=fixture['fixture']['status']['short']
                )
                matches.append(match)
            
            return matches
        except Exception as e:
            logger.error(f"Failed to get matches: {e}")
            return []
    
    def get_player_stats(self, player_id: int, match_id: int) -> Dict:
        try:
            url = f"{Config.FOOTBALL_API['base_url']}/fixtures/players"
            params = {'fixture': match_id}
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            for team in data.get('response', []):
                for player_data in team['players']:
                    if player_data['player']['id'] == player_id:
                        stats = player_data['statistics'][0]
                        return {
                            # Basic info (will be excluded from visualization)
                            'minutes': stats['games']['minutes'],
                            'rating': stats['games']['rating'],
                            
                            # Performance metrics
                            'goals': stats['goals']['total'],
                            'assists': stats['goals']['assists'],
                            'shots': stats['shots']['total'],
                            'shots_on_target': stats['shots']['on'],
                            'passes': stats['passes']['total'],
                            'key_passes': stats['passes']['key'],
                            'pass_accuracy': stats['passes']['accuracy'],
                            'tackles': stats['tackles']['total'],
                            'interceptions': stats['tackles']['interceptions'],
                            'clearances': stats['tackles']['blocks'],
                            'duels_won': stats['duels']['won'],
                            'dribbles': stats['dribbles']['success'],
                            'fouls': stats['fouls']['committed'],
                            'cards_yellow': stats['cards']['yellow'],
                            'cards_red': stats['cards']['red']
                        }
            return {}
        except Exception as e:
            logger.error(f"Failed to get player stats: {e}")
            return {}
    
    def get_player_stats_multiple_matches(self, player_id: int, num_matches: int = 5) -> List[Dict]:
        try:
            cursor = self.db_conn.cursor(dictionary=True)
            
            # Get recent matches for the player's team
            query = """
            SELECT m.match_id, m.utc_date
            FROM matches m
            JOIN players p ON p.club_id = m.home_team_id OR p.club_id = m.away_team_id
            WHERE p.player_id = %s
            ORDER BY m.utc_date DESC
            LIMIT %s
            """
            cursor.execute(query, (player_id, num_matches))
            matches = cursor.fetchall()
            cursor.close()
            
            stats = []
            for match in matches:
                match_stats = self.get_player_stats(player_id, match['match_id'])
                if match_stats:
                    match_stats['date'] = match['utc_date'].strftime('%Y-%m-%d')
                    stats.append(match_stats)
            
            return stats
        except Exception as e:
            logger.error(f"Failed to get player stats for multiple matches: {e}")
            return []
    
    def get_team_stats(self, team_id: int, time_period: str = None) -> TeamStats:
        try:
            cursor = self.db_conn.cursor(dictionary=True)
            
            query = """
            SELECT 
                SUM(CASE WHEN home_team_id = %s AND home_score > away_score THEN 1
                         WHEN away_team_id = %s AND away_score > home_score THEN 1
                         ELSE 0 END) as wins,
                SUM(CASE WHEN home_score = away_score THEN 1 ELSE 0 END) as draws,
                SUM(CASE WHEN home_team_id = %s AND home_score < away_score THEN 1
                         WHEN away_team_id = %s AND away_score < home_score THEN 1
                         ELSE 0 END) as losses,
                SUM(CASE WHEN home_team_id = %s THEN home_score ELSE away_score END) as goals_for,
                SUM(CASE WHEN home_team_id = %s THEN away_score ELSE home_score END) as goals_against
            FROM matches
            WHERE (home_team_id = %s OR away_team_id = %s)
            """
            
            params = [team_id, team_id, team_id, team_id, team_id, team_id, team_id, team_id]
            
            if time_period:
                if "last" in time_period.lower() and "matches" in time_period.lower():
                    try:
                        num_matches = int(time_period.split()[1])
                        query += " ORDER BY utc_date DESC LIMIT %s"
                        params.append(num_matches)
                    except (IndexError, ValueError):
                        pass
            
            cursor.execute(query, params)
            stats = cursor.fetchone()
            cursor.close()
            
            return TeamStats(
                wins=stats['wins'] or 0,
                draws=stats['draws'] or 0,
                losses=stats['losses'] or 0,
                goals_for=stats['goals_for'] or 0,
                goals_against=stats['goals_against'] or 0
            )
        except Error as e:
            logger.error(f"Failed to get team stats: {e}")
            return TeamStats(wins=0, draws=0, losses=0, goals_for=0, goals_against=0)
    
    def get_match_result(self, match: Match) -> str:
        if match.home_score is not None and match.away_score is not None:
            return f"{match.home_score}-{match.away_score}"
        return "N/A"
    
    def get_match_details(self, match_id: int) -> Dict:
        try:
            url = f"{Config.FOOTBALL_API['base_url']}/fixtures"
            params = {
                'id': match_id
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if not data.get('response'):
                return {}

            match_data = data['response'][0]
            
            # Initialize stats dictionary
            stats = {
                'shots': {'total': None, 'on_target': None},
                'possession': None,
                'pass_accuracy': None,
                'fouls': None,
                'cards': {'yellow': None, 'red': None}
            }

            # Get statistics if available
            if 'statistics' in match_data:
                for team_stats in match_data['statistics']:
                    if team_stats['team']['id'] == Config.LEVERKUSEN_ID:
                        for stat in team_stats['statistics']:
                            if stat['type'] == 'Shots on Goal':
                                stats['shots']['on_target'] = stat['value']
                            elif stat['type'] == 'Total Shots':
                                stats['shots']['total'] = stat['value']
                            elif stat['type'] == 'Ball Possession':
                                stats['possession'] = stat['value']
                            elif stat['type'] == 'Passes % Accurate':
                                stats['pass_accuracy'] = stat['value']
                            elif stat['type'] == 'Fouls':
                                stats['fouls'] = stat['value']
                            elif stat['type'] == 'Yellow Cards':
                                stats['cards']['yellow'] = stat['value']
                            elif stat['type'] == 'Red Cards':
                                stats['cards']['red'] = stat['value']

            # Process events to get goal scorers
            goal_scorers = []
            events = match_data.get('events', [])
            
            for event in events:
                if event['type'] == 'Goal':
                    goal_scorers.append({
                        'player': event['player']['name'],
                        'team': event['team']['name'],
                        'time': f"{event['time']['elapsed']}'",
                        'assist': event['assist']['name'] if event['assist'] else None
                    })

            return {
                'stats': stats,
                'events': events,
                'goal_scorers': goal_scorers,
                'result': f"{match_data['goals']['home']}-{match_data['goals']['away']}",
                'teams': {
                    'home': match_data['teams']['home']['name'],
                    'away': match_data['teams']['away']['name']
                }
            }
        except Exception as e:
            logger.error(f"Failed to get match details: {e}")
            return {}

# Agent 3: Response Generator with visualization support
class ResponseGenerator:
    def __init__(self):
        self.llm = ollama_llm
    
    def generate_response(self, context: Dict, data: Union[Dict, TeamStats, List]) -> str:
        try:
            analysis_type = context.get('analysis_type', 'player')
            
            if analysis_type == 'player':
                return self._generate_player_response(context, data)
            elif analysis_type == 'team':
                return self._generate_team_response(context, data)
            elif analysis_type == 'match':
                return self._generate_match_response(context, data)
            elif analysis_type == 'comparison':
                return self._generate_comparison_response(context, data)
            elif analysis_type == 'player_comparison':
                return self._generate_player_comparison_response(context, data)
            elif analysis_type == 'visualization':
                return self._generate_visualization_response(context, data)
            else:
                return "Unknown analysis type requested"
                
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return f"Could not generate analysis: {str(e)}"

    def _generate_player_response(self, context: Dict, stats_data: Dict) -> str:
        prompt = f"""
        [INST] Analyze this football performance:
        
        Player: {context.get('player_name', 'The player')} 
        Position: {context.get('player_position', 'N/A')}
        Number: {context.get('player_number', 'N/A')}
        Match: {context.get('team_name', 'Bayer 04 Leverkusen')} vs {context.get('opponent_name', 'the opponent')}
        Result: {stats_data.get('result', 'N/A')}
        
        Statistics:
        {self._format_stats(stats_data)}
        
        Provide a detailed analysis covering:
        1. Key contributions and standout moments
        2. Notable statistics and performance metrics
        3. Tactical role in this match
        4. Impact on the game outcome [/INST]
        """
        
        response = self.llm.invoke(prompt)
        return response.strip()

    def _generate_team_response(self, context: Dict, team_stats: TeamStats) -> str:
        prompt = f"""
        [INST] Analyze this team performance:
        
        Team: {context.get('team_name', 'Bayer 04 Leverkusen')}
        Time Period: {context.get('time_period', 'all available matches')}
        
        Statistics:
        Wins: {team_stats.wins}
        Draws: {team_stats.draws}
        Losses: {team_stats.losses}
        Goals Scored: {team_stats.goals_for}
        Goals Conceded: {team_stats.goals_against}
        
        Provide a detailed analysis covering:
        1. Statistics
        2. Overall performance assessment
        3. Strengths and weaknesses
        4. Key trends and patterns
        5. Comparison to league averages (if possible) [/INST]
        """
        
        response = self.llm.invoke(prompt)
        return response.strip()

    def _generate_match_response(self, context: Dict, match_data: Dict) -> str:
        # Format goal scorers information
        goal_scorers_text = ""
        if 'goal_scorers' in match_data and match_data['goal_scorers']:
            goal_scorers_text = "\nGoal Scorers:\n"
            for goal in match_data['goal_scorers']:
                assist_text = f" (assist: {goal['assist']})" if goal['assist'] else ""
                goal_scorers_text += f"- {goal['player']} ({goal['team']}) {goal['time']}{assist_text}\n"

        prompt = f"""
        [INST] Analyze this football match:
        
        Match: {match_data.get('teams', {}).get('home', 'Home Team')} vs {match_data.get('teams', {}).get('away', 'Away Team')}
        Result: {match_data.get('result', 'N/A')}
        
        {goal_scorers_text}
        
        Match Statistics:
        {self._format_stats(match_data.get('stats', {}))}
        
        Provide a factual analysis covering:
        1. Match result and goal scorers (only if available)
        2. Key statistical highlights
        3. Tactical observations based on the stats
        4. Overall match significance
        
        Do not invent any information not present in the data. [/INST]
        """
        
        response = self.llm.invoke(prompt)
        return response.strip()

    def _generate_comparison_response(self, context: Dict, comparison_data: Dict) -> str:
        prompt = f"""
        [INST] Compare these football teams:
        
        Teams: {context.get('team_name', 'Bayer 04 Leverkusen')} vs {context.get('opponent_name', 'the opponent')}
        Metrics: {', '.join(context.get('metrics', ['general performance']))}
        
        Comparison Data:
        {self._format_stats(comparison_data)}
        
        Provide a detailed analysis covering:
        1. Head-to-head strengths and weaknesses
        2. Key differentiators between the teams
        3. Historical context of the rivalry
        4. Predictive analysis for future matches [/INST]
        """
        
        response = self.llm.invoke(prompt)
        return response.strip()

    def _generate_player_comparison_response(self, context: Dict, comparison_data: Dict) -> str:
        # Generate visualization for player comparison
        visualization = ""
        if 'players' in context and len(context['players']) >= 2 and 'metrics' in context:
            metrics = context['metrics']
            players = context['players']
            
            # Prepare data for visualization
            labels = [player['player_name'] for player in players]
            metric_data = {}
            
            for metric in metrics:
                metric_values = []
                for player in players:
                    if 'stats' in player and metric in player['stats']:
                        metric_values.append(player['stats'][metric] or 0)  # Replace None with 0
                    else:
                        metric_values.append(0)  # Default if metric not available
                metric_data[metric] = metric_values
            
            # Create visualizations based on requested type
            viz_type = context.get('visualization_type', 'bar')
            
            if viz_type == 'bar':
                # Create one chart per metric
                for metric, values in metric_data.items():
                    img = Visualization.create_bar_chart(
                        labels=labels,
                        values=values,
                        title=f"Comparison of {metric}",
                        xlabel="Players",
                        ylabel=metric.capitalize()
                    )
                    visualization += f"\n[IMAGE: {img[:50]}...]\n"
            elif viz_type == 'radar':
                # Create one radar chart with all metrics
                img = Visualization.create_radar_chart(
                    categories=metrics,
                    values=[sum(vals)/len(vals) for vals in zip(*metric_data.values())],
                    title="Player Comparison Radar Chart"
                )
                visualization = f"\n[IMAGE: {img[:50]}...]\n"
        
        prompt = f"""
        [INST] Compare these football players:
        
        Players: {', '.join([p['player_name'] for p in context.get('players', [])])}
        Match: {context.get('team_name', 'Bayer 04 Leverkusen')} vs {context.get('opponent_name', 'the opponent')}
        Metrics: {', '.join(context.get('metrics', ['general performance']))}
        
        {visualization}
        
        Comparison Data:
        {self._format_stats(comparison_data)}
        
        Provide a detailed analysis covering:
        1. Performance comparison across specified metrics
        2. Strengths and weaknesses of each player
        3. Tactical impact in this match
        4. Overall contribution to the game [/INST]
        """
        
        response = self.llm.invoke(prompt)
        return response.strip()

    def _generate_visualization_response(self, context: Dict, stats_data: Dict) -> str:
        # Define metrics we should always exclude
        EXCLUDED_METRICS = {
            'minutes', 'passes', 'match_date', 'result',
            'cards_yellow', 'cards_red', 'fouls', 'pass_accuracy'
        }
        
        # Comprehensive list of all performance metrics we want to consider
        ALL_PERFORMANCE_METRICS = [
            'goals', 'assists', 'shots', 'shots_on_target',
            'passes', 'key_passes', 'tackles', 'interceptions',
            'clearances', 'duels_won', 'dribbles'
        ]
        
        # Get available metrics (numeric, not excluded, and exists in stats_data)
        available_metrics = [
            m for m in ALL_PERFORMANCE_METRICS
            if (m in stats_data and 
                isinstance(stats_data[m], (int, float)) and 
                stats_data[m] is not None and
                m not in EXCLUDED_METRICS)
        ]
        
        if len(available_metrics) < 5:
            additional_metrics = [
                m for m, v in stats_data.items()
                if (isinstance(v, (int, float)) and 
                    v is not None and 
                    m not in EXCLUDED_METRICS and
                    m not in available_metrics)
            ]
            available_metrics.extend(additional_metrics[:5-len(available_metrics)])
        
        if len(available_metrics) < 3:
            return f"Not enough performance data available. Found: {', '.join(available_metrics)}"
        
        # Get actual values
        values = [stats_data[m] for m in available_metrics]
        
        # Create visualization
        viz_type = context.get('visualization_type', 'radar')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"visualizations/{context.get('player_name', 'player')}_{viz_type}_{timestamp}.png"
        
        if viz_type == 'radar':
            img_path = Visualization.create_radar_chart(
                categories=available_metrics,
                values=values,
                title=f"{context.get('player_name', 'Player')} vs {context.get('opponent_name', 'Opponent')}",
                save_path=filename
            )
        else:
            if viz_type == 'bar':
                img_path = Visualization.create_bar_chart(
                    labels=available_metrics,
                    values=values,
                    title=f"{context.get('player_name', 'Player')} vs {context.get('opponent_name', 'Opponent')}",
                    xlabel="Metrics",
                    ylabel="Count",
                    save_path=filename
                )
            elif viz_type == 'pie':
                # For pie charts, we need to ensure all values are positive
                positive_metrics = [(m, v) for m, v in zip(available_metrics, values) if v > 0]
                if len(positive_metrics) >= 3:  # Need at least 3 positive values for a good pie chart
                    positive_metrics, positive_values = zip(*positive_metrics)
                    img_path = Visualization.create_pie_chart(
                        labels=positive_metrics,
                        sizes=positive_values,
                        title=f"{context.get('player_name', 'Player')} Performance Distribution",
                        save_path=filename
                    )
                else:
                    # Fall back to bar chart if not enough positive values
                    img_path = Visualization.create_bar_chart(
                        labels=available_metrics,
                        values=values,
                        title=f"{context.get('player_name', 'Player')} vs {context.get('opponent_name', 'Opponent')}",
                        xlabel="Metrics",
                        ylabel="Count",
                        save_path=filename.replace('.png', '_bar.png')  # Different filename
                    )
                    viz_type = 'bar'  # Update for the response text
            else:
                # Default to radar if unknown type specified
                img_path = Visualization.create_radar_chart(
                    categories=available_metrics,
                    values=values,
                    title=f"{context.get('player_name', 'Player')} vs {context.get('opponent_name', 'Opponent')}",
                    save_path=filename
                )
                viz_type = 'radar'
        
        if not img_path:
            return "Failed to generate visualization"
        
        # Generate analysis
        prompt = f"""
        [INST] Analyze this football performance using actual match statistics:
        
        Player: {context.get('player_name', 'The player')}
        Opponent: {context.get('opponent_name', 'the opponent')}
        Metrics: {', '.join(f'{m}: {stats_data[m]}' for m in available_metrics)}
        
        Provide a detailed analysis covering:
        1. Performance in each metric (using the actual numbers shown)
        2. Key strengths based on the highest values
        3. Areas for improvement based on the lowest values
        4. Overall assessment of the performance
        
        Visualization saved to: {img_path} [/INST]
        """
        
        response = self.llm.invoke(prompt)
        return response.strip()
    
    def _format_stats(self, stats: Dict) -> str:
        lines = []
        for key, value in stats.items():
            if isinstance(value, dict):
                sub_items = [f"    {k}: {v}" for k, v in value.items()]
                lines.append(f"{key}:")
                lines.extend(sub_items)
            else:
                lines.append(f"{key}: {value}")
        return "\n".join(lines)

# Main Pipeline with extended capabilities
class LeverkusenAnalyticsPipeline:
    def __init__(self):
        self.id_matcher = IDMatcher()
        self.retriever = DataRetriever()
        self.response_gen = ResponseGenerator()
    
    def process_query(self, query: str) -> str:
        logger.info(f"Processing query: {query}")
        
        try:
            context = self.id_matcher.parse_query(query)
            if 'error' in context:
                return context['error']
            
            analysis_type = context.get('analysis_type', 'player')
            
            if analysis_type == 'player':
                return self._process_player_query(context)
            elif analysis_type == 'team':
                return self._process_team_query(context)
            elif analysis_type == 'match':
                return self._process_match_query(context)
            elif analysis_type == 'comparison':
                return self._process_comparison_query(context)
            elif analysis_type == 'player_comparison':
                return self._process_player_comparison_query(context)
            elif analysis_type == 'visualization':
                return self._process_visualization_query(context)
            else:
                return "Unknown analysis type requested"
                
        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            return f"An error occurred: {str(e)}"

    def _process_player_query(self, context: Dict) -> str:
        if 'opponent_id' not in context:
            return "Please specify a valid opponent team in your question."
        
        matches = self.retriever.get_matches_by_teams(
            Config.LEVERKUSEN_ID,
            context['opponent_id'],
            Config.CURRENT_SEASON
        )
        
        if not matches:
            return f"No matches found between Bayer 04 Leverkusen and {context.get('opponent_name', 'the specified team')}"
        
        target_match = matches[0]
        
        if 'player_id' not in context:
            return "No player specified in the query"
        
        stats = self.retriever.get_player_stats(
            context['player_id'],
            target_match.match_id
        )
        stats['result'] = self.retriever.get_match_result(target_match)
        context['match_date'] = target_match.utc_date.strftime('%Y-%m-%d') if target_match.utc_date else None
        
        return self.response_gen.generate_response(context, stats)

    def _process_team_query(self, context: Dict) -> str:
        team_stats = self.retriever.get_team_stats(
            Config.LEVERKUSEN_ID,
            context.get('time_period')
        )
        return self.response_gen.generate_response(context, team_stats)

    def _process_match_query(self, context: Dict) -> str:
        if 'opponent_id' not in context:
            return "Please specify a valid opponent team in your question."
        
        matches = self.retriever.get_matches_by_teams(
            Config.LEVERKUSEN_ID,
            context['opponent_id'],
            Config.CURRENT_SEASON
        )
        
        if not matches:
            return f"No matches found between Bayer 04 Leverkusen and {context.get('opponent_name', 'the specified team')}"
        
        target_match = matches[0]
        match_data = self.retriever.get_match_details(target_match.match_id)
        match_data['result'] = self.retriever.get_match_result(target_match)
        
        return self.response_gen.generate_response(context, match_data)

    def _process_comparison_query(self, context: Dict) -> str:
        if 'opponent_id' not in context:
            return "Please specify a valid opponent team in your question."
        
        # Get team stats for Leverkusen
        leverkusen_stats = self.retriever.get_team_stats(Config.LEVERKUSEN_ID)
        
        # Get team stats for opponent
        opponent_stats = self.retriever.get_team_stats(context['opponent_id'])
        
        # Get head-to-head matches
        matches = self.retriever.get_matches_by_teams(
            Config.LEVERKUSEN_ID,
            context['opponent_id']
        )
        
        comparison_data = {
            'teams': {
                context['team_name']: {
                    'wins': leverkusen_stats.wins,
                    'draws': leverkusen_stats.draws,
                    'losses': leverkusen_stats.losses,
                    'goals_for': leverkusen_stats.goals_for,
                    'goals_against': leverkusen_stats.goals_against
                },
                context['opponent_name']: {
                    'wins': opponent_stats.wins,
                    'draws': opponent_stats.draws,
                    'losses': opponent_stats.losses,
                    'goals_for': opponent_stats.goals_for,
                    'goals_against': opponent_stats.goals_against
                }
            },
            'head_to_head': {
                'total_matches': len(matches),
                'leverkusen_wins': sum(1 for m in matches if 
                    (m.home_team_id == Config.LEVERKUSEN_ID and m.home_score > m.away_score) or
                    (m.away_team_id == Config.LEVERKUSEN_ID and m.away_score > m.home_score)),
                'opponent_wins': sum(1 for m in matches if 
                    (m.home_team_id == context['opponent_id'] and m.home_score > m.away_score) or
                    (m.away_team_id == context['opponent_id'] and m.away_score > m.home_score)),
                'draws': sum(1 for m in matches if m.home_score == m.away_score)
            }
        }
        
        return self.response_gen.generate_response(context, comparison_data)

    def _process_player_comparison_query(self, context: Dict) -> str:
        if 'opponent_id' not in context:
            return "Please specify a valid opponent team in your question."
        
        if 'players' not in context or len(context['players']) < 2:
            return "Please specify at least two players to compare."
        
        matches = self.retriever.get_matches_by_teams(
            Config.LEVERKUSEN_ID,
            context['opponent_id'],
            Config.CURRENT_SEASON
        )
        
        if not matches:
            return f"No matches found between Bayer 04 Leverkusen and {context.get('opponent_name', 'the specified team')}"
        
        target_match = matches[0]
        
        # Get stats for each player
        comparison_data = {'players': []}
        for player in context['players']:
            stats = self.retriever.get_player_stats(
                player['player_id'],
                target_match.match_id
            )
            if stats:
                player['stats'] = stats
                comparison_data['players'].append(player)
        
        comparison_data['result'] = self.retriever.get_match_result(target_match)
        comparison_data['match_date'] = target_match.utc_date.strftime('%Y-%m-%d') if target_match.utc_date else None
        
        return self.response_gen.generate_response(context, comparison_data)

    def _process_visualization_query(self, context: Dict) -> str:
        if 'player_id' not in context and 'players' not in context:
            return "Please specify a player for visualization."
        
        # Handle single player visualization
        if 'player_id' in context:
            # First try to get stats from specific match if opponent specified
            if 'opponent_id' in context:
                matches = self.retriever.get_matches_by_teams(
                    Config.LEVERKUSEN_ID,
                    context['opponent_id'],
                    Config.CURRENT_SEASON
                )
                
                if matches:
                    target_match = matches[0]
                    stats = self.retriever.get_player_stats(
                        context['player_id'],
                        target_match.match_id
                    )
                    if stats:
                        stats['result'] = self.retriever.get_match_result(target_match)
                        context['match_date'] = target_match.utc_date.strftime('%Y-%m-%d') if target_match.utc_date else None
                        return self.response_gen.generate_response(context, stats)
            
            # If no specific match or stats not found, try getting multiple matches
            if context.get('time_period'):
                if "last" in context['time_period'].lower() and "matches" in context['time_period'].lower():
                    try:
                        num_matches = int(context['time_period'].split()[1])
                        stats_list = self.retriever.get_player_stats_multiple_matches(
                            context['player_id'],
                            num_matches
                        )
                        
                        if stats_list:
                            # Aggregate stats across matches
                            aggregated_stats = {}
                            for stat in stats_list:
                                for key, value in stat.items():
                                    if isinstance(value, (int, float)):
                                        if key not in aggregated_stats:
                                            aggregated_stats[key] = []
                                        if value is not None:
                                            aggregated_stats[key].append(value)
                            
                            # Calculate averages
                            final_stats = {}
                            for key, values in aggregated_stats.items():
                                if values:
                                    final_stats[key] = sum(values) / len(values)
                            
                            return self.response_gen.generate_response(context, final_stats)
                    except (ValueError, IndexError):
                        pass
            
            return "Could not find sufficient data to generate visualization"
        
        return "Could not generate visualization with the given parameters."

if __name__ == "__main__":
    # Set up environment variables if not already set
    if not os.getenv('DB_PASSWORD'):
        os.environ['DB_PASSWORD'] = getpass("Enter your MySQL password: ")
    
    print("\nBayer Leverkusen Analytics Hub (Mistral)")
    print("--------------------------------------------")
    print("Available analysis types:")
    print("- Player performance (e.g., 'Analyze Wirtz's performance against Bayern')")
    print("- Team performance (e.g., 'How has Leverkusen performed in the last 5 matches?')")
    print("- Match analysis (e.g., 'Analyze the Leverkusen vs Bayern match')")
    print("- Team comparison (e.g., 'Compare Leverkusen and Bayern Munich')")
    print("- Player comparison (e.g., 'Compare Wirtz and Musiala in their last match')")
    print("- Visualizations (e.g., 'Show me a radar chart of Wirtz's key stats last 5 matches')")
    print("--------------------------------------------")
    
    pipeline = LeverkusenAnalyticsPipeline()
    
    while True:
        try:
            query = input("\nEnter your analysis query (or 'quit' to exit): ").strip()
            if query.lower() in ('quit', 'exit'):
                break
                
            print("\n" + "="*60)
            print(pipeline.process_query(query))
            print("="*60)
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"\nError: {str(e)}")
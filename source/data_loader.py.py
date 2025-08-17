import pandas as pd
import numpy as np

# nba api
from nba_api.stats.static import players
from nba_api.stats.endpoints import shotchartdetail, playercareerstats

# matplotlib
import matplotlib.pyplot as plt
from matplotlib import cm 
from matplotlib.patches import Circle, Rectangle, Arc, ConnectionPatch 
from matplotlib.patches import Polygon 
from matplotlib.collections import PatchCollection 
from matplotlib.colors import LinearSegmentedColormap, ListedColormap, BoundaryNorm 
from matplotlib.patches import PathPatch

def get_player_shotdetail(player_name, season_id):
    """
    Récupère les données de tirs d'un joueur pour une saison donnée
    """
    # Player dictionary
    nba_players = players.get_players()
    player_dict = [player for player in nba_players if player['full_name'] == player_name]
    if not player_dict:
        print(f"Joueur {player_name} non trouvé !")
        return None
    player_id = player_dict[0]['id']

    # Career dataframe
    career = playercareerstats.PlayerCareerStats(player_id=player_id)
    career_df = career.get_data_frames()[0]
    
    # Récupérer la team_id de la saison
    try:
        team_id = career_df[career_df['SEASON_ID'] == season_id]['TEAM_ID'].values[0]
    except IndexError:
        print(f"Saison {season_id} non trouvée pour {player_name}")
        available_seasons = career_df['SEASON_ID'].tolist()
        print(f"Saisons disponibles : {available_seasons}")
        return None
    
    # ShotChartDetail endpoint
    shotchart = shotchartdetail.ShotChartDetail(
        team_id=int(team_id),
        player_id=int(player_id),
        season_type_all_star='Regular Season',
        season_nullable=season_id,
        context_measure_simple="FGA"
    )
    
    df = shotchart.get_data_frames()[0]
    return df

def draw_court(ax=None, color="blue", lw=2, outer_lines=False):
    """
    Dessine un terrain de basket NBA
    """
    if ax is None:
        ax = plt.gca()

    # Basketball Hoop
    hoop = Circle((0, 0), radius=7.5, linewidth=lw, color=color, fill=False)

    # Backboard
    backboard = Rectangle((-30, -12.5), 60, 0, linewidth=lw, color=color)

    # The paint 
    outer_box = Rectangle((-80, -47.5), 160, 190, linewidth=lw, color=color, fill=False)
    inner_box = Rectangle((-60, -47.5), 120, 190, linewidth=lw, color=color, fill=False)

    # Free Throw arcs
    top_free_throw = Arc((0, 142.5), 120, 120, theta1=0, theta2=180, linewidth=lw, color=color, fill=False)
    bottom_free_throw = Arc((0, 142.5), 120, 120, theta1=180, theta2=360, linewidth=lw, color=color, fill=False)

    # Restricted zone
    restricted = Arc((0, 0), 80, 80, theta1=0, theta2=180, linewidth=lw, color=color, fill=False)

    # Three Point Line 
    corner_three_a = Rectangle((-220, -47.5), 0, 140, linewidth=lw, color=color)
    corner_three_b = Rectangle((220, -47.5), 0, 140, linewidth=lw, color=color)
    three_arc = Arc((0, 0), 475, 475, theta1=22, theta2=158, linewidth=lw, color=color, fill=False)

    # Center Court 
    center_outer_arc = Arc((0, 422.5), 120, 120, theta1=180, theta2=0, linewidth=lw, color=color, fill=False)
    center_inner_arc = Arc((0, 422.5), 40, 40, theta1=180, theta2=0, linewidth=lw, color=color, fill=False)

    # Court elements
    court_elements = [
        hoop, backboard, outer_box, inner_box, top_free_throw, bottom_free_throw,
        restricted, corner_three_a, corner_three_b, three_arc, center_outer_arc, center_inner_arc
    ]

    for element in court_elements:
        ax.add_patch(element)
        
    if outer_lines:
        outer = Rectangle((-250, -47.5), 500, 470, linewidth=lw, color=color, fill=False)
        ax.add_patch(outer)

def shot_chart(data, title="", color="b", xlim=(-250,250), ylim=(422.5, -47.5), line_color="blue",
               court_color="white", court_lw=2, outer_lines=False,
               flip_court=False, gridsize=None,
               ax=None, despine=False):
    """
    Crée un graphique des tirs sur un terrain de basket
    """
    if ax is None:
        ax = plt.gca()
    
    # Configuration des limites
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)

    # Configuration de l'affichage
    ax.tick_params(labelbottom=False, labelleft=False)
    ax.set_title(title, fontsize=18)

    # Dessiner le terrain
    draw_court(ax, color=line_color, lw=court_lw, outer_lines=outer_lines)

    # Séparer les couleurs par réussite ou échec
    missed_shots = data[data['EVENT_TYPE'] == 'Missed Shot']
    made_shots = data[data['EVENT_TYPE'] == 'Made Shot']
    
    x_missed = missed_shots['LOC_X']
    y_missed = missed_shots['LOC_Y']

    x_made = made_shots['LOC_X']
    y_made = made_shots['LOC_Y']

    # Tracer les tirs ratés
    ax.scatter(x_missed, y_missed, c='r', marker='x', s=300, linewidths=3, alpha=0.7, label='Ratés')

    # Tracer les tirs réussis
    ax.scatter(x_made, y_made, facecolors='none', edgecolors='g', marker='o', s=100, linewidths=3, alpha=0.7, label='Réussis')
    
    # Ajouter une légende
    ax.legend(loc='upper right', bbox_to_anchor=(1, 1))
    
    # Configuration des bordures
    for spine in ax.spines:
        ax.spines[spine].set_lw(court_lw)
        ax.spines[spine].set_color(court_color)
    
    if despine:
        for spine in ax.spines.values():
            spine.set_visible(False)

    return ax

if __name__ == "__main__":
    # Test du code
    print("Récupération des données de tirs...")
    df = get_player_shotdetail('LeBron James', "2019-20")
    
    if df is not None:
        print(f"Nombre de tirs récupérés : {len(df)}")
        print(df.head())
        
        # Créer le graphique
        fig, ax = plt.subplots(figsize=(12, 11))
        shot_chart(df, title="LeBron James - Tirs 2019-20", ax=ax)
        plt.tight_layout()
        plt.show()
        
        # Statistiques rapides
        total_shots = len(df)
        made_shots = len(df[df['EVENT_TYPE'] == 'Made Shot'])
        shot_percentage = (made_shots / total_shots * 100) if total_shots > 0 else 0
        print(f"\nStatistiques :")
        print(f"Total tirs : {total_shots}")
        print(f"Tirs réussis : {made_shots}")
        print(f"Pourcentage : {shot_percentage:.1f}%")
    else:
        print("Impossible de récupérer les données")
        # Afficher juste le terrain
        fig, ax = plt.subplots(figsize=(12, 11))
        ax.set_xlim((-250, 250))
        ax.set_ylim((422.5, -47.5))
        draw_court(ax)
        ax.set_title("Terrain de basket NBA")
        plt.show()
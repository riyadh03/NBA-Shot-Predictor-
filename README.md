# 🏀 NBA Shot Chart Visualization

## 📌 Objectif
Visualiser les positions de tirs (réussis ou ratés) d’un joueur NBA sur une saison ou un match précis, via l'API `nba_api`.

## 🚀 Stack technique
- Python 3.10
- nba_api, pandas
- matplotlib, seaborn, plotly
- Streamlit (interface interactive)

## 📂 Structure
- `src/data_loader.py` : fonctions pour récupérer les données NBA
- `src/plot_utils.py` : outils de visualisation
- `src/app.py` : interface Streamlit

## 🔧 Installation
```bash
git clone https://github.com/ton-profil/nba_shot_chart.git
cd nba_shot_chart
python -m venv venv
source venv/bin/activate   # ou venv\Scripts\activate sous Windows
pip install -r requirements.txt

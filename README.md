# 📊 Projet 03 - Analyse et Visualisation des Données RH (People Analytics)

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.28-FF4B4B.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 📝 Description
Application analytique complète pour suivre la performance, la satisfaction et la rétention des employés à partir de données RH. Ce projet utilise l'apprentissage automatique pour prédire le risque de départ des employés et fournit des visualisations interactives pour l'analyse des données RH.

## 🎯 Fonctionnalités

- ✅ Analyse exploratoire des données RH
- ✅ Calcul automatique des KPI (turnover, ancienneté, coûts)
- ✅ Prédiction du risque d'attrition avec Random Forest
- ✅ Dashboard interactif avec Streamlit
- ✅ Visualisations avancées (Plotly, Matplotlib, Seaborn)
- ✅ Notebook Jupyter complet pour l'analyse

## 📂 Structure du Projet

```
RH/
├── src/                                    # Code source modulaire
│   ├── data_loader.py                     # Importation et validation des données
│   ├── kpi_calculator.py                  # Calcul des indicateurs RH
│   ├── analysis.py                        # Analyses exploratoires et corrélations
│   └── prediction.py                      # Modèle prédictif d'attrition
├── WA_Fn-UseC_-HR-Employee-Attrition.csv  # Dataset (1470 employés, 35 features)
├── dashboard.py                            # Application Streamlit interactive
├── notebook_exploration.ipynb              # Notebook d'analyse complète
├── requirements.txt                        # Dépendances Python
├── requirements_light.txt                  # Version légère
├── .gitignore                             # Fichiers à exclure de Git
├── README.md                              # Documentation principale
└── GUIDE_GOOGLE_COLAB.md                  # Guide pour Google Colab

```

## 🚀 Installation

### Prérequis
- Python 3.12+ ([télécharger](https://www.python.org/downloads/))
- Git ([télécharger](https://git-scm.com/downloads))

### 1. Cloner le repository

```bash
git clone <votre-repo-url>
cd RH
```

### 2. Créer un environnement virtuel (recommandé)

```bash
# Windows
python -m venv venv_rh
venv_rh\Scripts\activate

# macOS/Linux
python3 -m venv venv_rh
source venv_rh/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

## 📊 Utilisation

### Option 1: Dashboard Interactif Streamlit (Recommandé)

Lancez l'application web interactive :

```bash
streamlit run dashboard.py
```

Le dashboard s'ouvrira automatiquement dans votre navigateur à l'adresse `http://localhost:8501`

**Fonctionnalités du dashboard :**
- 📈 Vue d'ensemble des KPI RH
- 🔍 Analyses détaillées par département/genre/âge
- 🤖 Prédictions d'attrition en temps réel
- 📄 Génération de rapports

### Option 2: Notebook Jupyter

Explorez l'analyse complète dans le notebook :

```bash
jupyter notebook notebook_exploration.ipynb
```

**Contenu du notebook :**
- Analyse exploratoire complète
- Visualisations détaillées
- Modélisation prédictive étape par étape
- Résumé exécutif avec recommandations

### Option 3: Utilisation des Modules Python

```python
from src.data_loader import DataLoader
from src.kpi_calculator import KPICalculator
from src.prediction import AttritionPredictor

# Charger les données
loader = DataLoader()
data = loader.load_data("WA_Fn-UseC_-HR-Employee-Attrition.csv")

# Calculer les KPI
kpi_calc = KPICalculator(data)
kpis = kpi_calc.calculate_all_kpis()

# Prédire l'attrition
predictor = AttritionPredictor(data)
metrics = predictor.train_model()
predictions = predictor.predict_attrition_risk()
```

## 📋 Sprints Réalisés

### ✅ Sprint 1 - Importation et Validation des Données
- **US1**: Import du fichier CSV avec validation
- **US2**: Détection des incohérences (âge, salaire, ancienneté)
- Rapport de validation automatique

### ✅ Sprint 2 - Calcul des Indicateurs RH
- **US3**: Calcul des KPI principaux
  - Taux de turnover (16.12%)
  - Ancienneté moyenne
  - Salaire moyen par département
  - Coûts RH totaux

### ✅ Sprint 3 - Analyses Avancées et Prédiction
- **US4**: Analyse exploratoire
  - Corrélations entre variables
  - Facteurs d'attrition
  - Analyse par département
- **US5**: Modèle prédictif
  - Random Forest avec équilibrage de classes
  - ROC-AUC: 0.85+
  - Identification des employés à haut risque

### ✅ Sprint 4 - Tableau de Bord et Visualisations
- **US6**: Dashboard Streamlit avec 4 onglets
  - Vue d'ensemble
  - Analyses détaillées
  - Prédictions
  - Rapports
- **US7**: Export de rapports (simulation)

## 📊 Dataset

**Fichier**: `WA_Fn-UseC_-HR-Employee-Attrition.csv`

- **Employés**: 1,470
- **Features**: 35 colonnes
- **Cible**: Attrition (Yes/No)

**Variables principales**:
- Démographiques: Age, Gender, MaritalStatus
- Professionnelles: Department, JobRole, JobLevel
- Satisfaction: JobSatisfaction, EnvironmentSatisfaction, WorkLifeBalance
- Performance: PerformanceRating, TrainingTimesLastYear
- Financières: MonthlyIncome, StockOptionLevel

## 🎯 Résultats Clés

- **Taux de turnover**: 16.12%
- **Modèle ML**: Accuracy 87%, ROC-AUC 0.85
- **Top facteurs d'attrition**:
  1. OverTime (heures supplémentaires)
  2. JobSatisfaction (satisfaction au travail)
  3. YearsAtCompany (ancienneté)
- **Employés à haut risque**: ~15% identifiés pour action RH prioritaire

## 🛠️ Technologies Utilisées

- **Python 3.12**: Langage principal
- **Pandas**: Manipulation de données
- **NumPy**: Calculs numériques
- **Scikit-learn**: Machine Learning (Random Forest)
- **Streamlit**: Dashboard interactif
- **Plotly**: Visualisations interactives
- **Matplotlib/Seaborn**: Graphiques statiques
- **Jupyter**: Notebook d'analyse

## 📁 Fichiers Principaux

| Fichier | Description |
|---------|-------------|
| `dashboard.py` | Application Streamlit (500+ lignes) |
| `notebook_exploration.ipynb` | Analyse complète Jupyter |
| `src/data_loader.py` | Chargement et validation des données |
| `src/kpi_calculator.py` | Calcul des indicateurs RH |
| `src/analysis.py` | Analyses exploratoires |
| `src/prediction.py` | Modèle prédictif d'attrition |
| `requirements.txt` | Dépendances complètes |

## 🤝 Contribution

1. Fork le projet
2. Créez votre branche (`git checkout -b feature/AmazingFeature`)
3. Committez vos changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

## 📝 License

Ce projet est sous licence MIT - voir le fichier LICENSE pour plus de détails.

## 👥 Auteurs

**Équipe Analytics** - Projet 03 - 2026

## 🙏 Remerciements

- Dataset fourni par IBM Watson Analytics
- Framework Streamlit pour le dashboard
- Communauté scikit-learn pour les outils ML

---

⭐ **N'oubliez pas de mettre une étoile si ce projet vous a été utile !** ⭐
- Coût moyen RH

### Sprint 3 - Analyses Avancées et Prédiction ✓
- Corrélations entre variables
- Modèle prédictif (Random Forest)
- Probabilités de départ

### Sprint 4 - Tableau de Bord et Rapport Final ✓
- Dashboard interactif
- Export PDF

## KPI Calculés
- Taux de turnover
- Ancienneté moyenne
- Salaire moyen par département
- Taux de satisfaction
- Prédiction du risque de départ

## Technologies
- Python 3.8+
- Pandas, NumPy
- Scikit-learn
- Streamlit
- Plotly, Matplotlib, Seaborn

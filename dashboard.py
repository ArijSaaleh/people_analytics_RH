"""
Tableau de Bord RH Interactif
Sprint 4 - US6
Application Streamlit pour visualiser les KPI et analyses RH
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
import os

# Ajouter le dossier src au path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.data_loader import DataLoader
from src.kpi_calculator import KPICalculator
from src.analysis import HRAnalysis
from src.prediction import AttritionPredictor


# Configuration de la page
st.set_page_config(
    page_title="Tableau de Bord RH - People Analytics",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Style CSS personnalisé
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        font-weight: bold;
        margin-bottom: 2rem;
    }
    .kpi-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-label {
        font-size: 1rem;
        color: #666;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    """Charge et prépare les données"""
    loader = DataLoader()
    data = loader.load_data("WA_Fn-UseC_-HR-Employee-Attrition.csv")
    data = loader.clean_data()
    return data, loader


@st.cache_data
def calculate_kpis(data):
    """Calcule tous les KPI"""
    kpi_calc = KPICalculator(data)
    kpis = kpi_calc.calculate_all_kpis()
    return kpis


def main():
    # Titre principal
    st.markdown('<h1 class="main-header">👥 Tableau de Bord RH - People Analytics</h1>', 
                unsafe_allow_html=True)
    
    # Charger les données
    try:
        data, loader = load_data()
        kpis = calculate_kpis(data)
    except Exception as e:
        st.error(f"Erreur lors du chargement des données : {e}")
        return
    
    # Sidebar - Filtres
    st.sidebar.header("🔍 Filtres")
    
    # Filtre par département
    departments = ['Tous'] + sorted(data['Department'].unique().tolist())
    selected_dept = st.sidebar.selectbox("Département", departments)
    
    # Filtre par genre
    genders = ['Tous'] + sorted(data['Gender'].unique().tolist())
    selected_gender = st.sidebar.selectbox("Genre", genders)
    
    # Filtre par tranche d'âge
    age_ranges = ['Tous', '18-25', '26-35', '36-45', '46-55', '56+']
    selected_age = st.sidebar.selectbox("Tranche d'âge", age_ranges)
    
    # Filtre par ancienneté
    tenure_ranges = ['Tous', '0-2 ans', '3-5 ans', '6-10 ans', '10+ ans']
    selected_tenure = st.sidebar.selectbox("Ancienneté", tenure_ranges)
    
    # Appliquer les filtres
    filtered_data = data.copy()
    
    if selected_dept != 'Tous':
        filtered_data = filtered_data[filtered_data['Department'] == selected_dept]
    
    if selected_gender != 'Tous':
        filtered_data = filtered_data[filtered_data['Gender'] == selected_gender]
    
    if selected_age != 'Tous':
        if selected_age == '18-25':
            filtered_data = filtered_data[(filtered_data['Age'] >= 18) & (filtered_data['Age'] <= 25)]
        elif selected_age == '26-35':
            filtered_data = filtered_data[(filtered_data['Age'] >= 26) & (filtered_data['Age'] <= 35)]
        elif selected_age == '36-45':
            filtered_data = filtered_data[(filtered_data['Age'] >= 36) & (filtered_data['Age'] <= 45)]
        elif selected_age == '46-55':
            filtered_data = filtered_data[(filtered_data['Age'] >= 46) & (filtered_data['Age'] <= 55)]
        elif selected_age == '56+':
            filtered_data = filtered_data[filtered_data['Age'] > 55]
    
    if selected_tenure != 'Tous':
        if selected_tenure == '0-2 ans':
            filtered_data = filtered_data[filtered_data['YearsAtCompany'] <= 2]
        elif selected_tenure == '3-5 ans':
            filtered_data = filtered_data[(filtered_data['YearsAtCompany'] >= 3) & 
                                         (filtered_data['YearsAtCompany'] <= 5)]
        elif selected_tenure == '6-10 ans':
            filtered_data = filtered_data[(filtered_data['YearsAtCompany'] >= 6) & 
                                         (filtered_data['YearsAtCompany'] <= 10)]
        elif selected_tenure == '10+ ans':
            filtered_data = filtered_data[filtered_data['YearsAtCompany'] > 10]
    
    # Recalculer KPI avec données filtrées
    filtered_kpis = calculate_kpis(filtered_data)
    
    st.sidebar.markdown(f"**Employés affichés : {len(filtered_data)}**")
    
    # Tabs principales
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Vue d'Ensemble", 
        "📈 Analyses Détaillées", 
        "🤖 Prédictions", 
        "📄 Rapport"
    ])
    
    # ==================== TAB 1: VUE D'ENSEMBLE ====================
    with tab1:
        st.header("📊 Indicateurs Clés de Performance (KPI)")
        
        # KPI Cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="👥 Total Employés",
                value=len(filtered_data),
                delta=f"{len(filtered_data) - len(data)} vs Total"
            )
        
        with col2:
            turnover = filtered_kpis.get('turnover_rate', 0)
            st.metric(
                label="📉 Taux de Turnover",
                value=f"{turnover}%",
                delta=f"{turnover - kpis.get('turnover_rate', 0):.1f}% vs Global",
                delta_color="inverse"
            )
        
        with col3:
            tenure = filtered_kpis.get('average_tenure', 0)
            st.metric(
                label="📅 Ancienneté Moyenne",
                value=f"{tenure} ans",
                delta=f"{tenure - kpis.get('average_tenure', 0):.1f} vs Global"
            )
        
        with col4:
            salary = filtered_kpis.get('average_salary', 0)
            st.metric(
                label="💰 Salaire Moyen",
                value=f"${salary:,.0f}",
                delta=f"${salary - kpis.get('average_salary', 0):,.0f} vs Global"
            )
        
        st.markdown("---")
        
        # Graphiques
        col1, col2 = st.columns(2)
        
        with col1:
            # Distribution par département
            dept_dist = filtered_data['Department'].value_counts()
            fig = px.pie(
                values=dept_dist.values,
                names=dept_dist.index,
                title="Distribution par Département",
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Attrition par département
            attrition_by_dept = filtered_data.groupby('Department')['Attrition'].apply(
                lambda x: (x == 'Yes').sum() / len(x) * 100
            ).reset_index()
            attrition_by_dept.columns = ['Department', 'Attrition_Rate']
            
            fig = px.bar(
                attrition_by_dept,
                x='Department',
                y='Attrition_Rate',
                title="Taux d'Attrition par Département (%)",
                color='Attrition_Rate',
                color_continuous_scale='Reds'
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Distribution des salaires
            fig = px.histogram(
                filtered_data,
                x='MonthlyIncome',
                nbins=30,
                title="Distribution des Salaires Mensuels",
                color_discrete_sequence=['#1f77b4']
            )
            fig.update_layout(xaxis_title="Salaire Mensuel ($)", yaxis_title="Nombre d'Employés")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Distribution par âge
            fig = px.histogram(
                filtered_data,
                x='Age',
                nbins=20,
                title="Distribution par Âge",
                color_discrete_sequence=['#2ca02c']
            )
            fig.update_layout(xaxis_title="Âge", yaxis_title="Nombre d'Employés")
            st.plotly_chart(fig, use_container_width=True)
    
    # ==================== TAB 2: ANALYSES DÉTAILLÉES ====================
    with tab2:
        st.header("📈 Analyses Détaillées")
        
        analyzer = HRAnalysis(filtered_data)
        
        # Analyse d'attrition
        st.subheader("🔍 Facteurs d'Attrition")
        
        attrition_analysis = analyzer.analyze_attrition_factors()
        
        if 'correlations' in attrition_analysis:
            # Top facteurs
            col1, col2 = st.columns(2)
            
            with col1:
                top_corr = dict(list(attrition_analysis['correlations'].items())[:15])
                df_corr = pd.DataFrame(list(top_corr.items()), columns=['Facteur', 'Corrélation'])
                df_corr['Couleur'] = df_corr['Corrélation'].apply(lambda x: 'Augmente' if x > 0 else 'Diminue')
                
                fig = px.bar(
                    df_corr,
                    y='Facteur',
                    x='Corrélation',
                    color='Couleur',
                    orientation='h',
                    title="Top 15 Facteurs Corrélés à l'Attrition",
                    color_discrete_map={'Augmente': 'red', 'Diminue': 'green'}
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Attrition par genre
                if 'by_gender' in attrition_analysis:
                    df_gender = pd.DataFrame(list(attrition_analysis['by_gender'].items()),
                                            columns=['Genre', 'Taux'])
                    
                    fig = px.bar(
                        df_gender,
                        x='Genre',
                        y='Taux',
                        title="Taux d'Attrition par Genre (%)",
                        color='Taux',
                        color_continuous_scale='OrRd'
                    )
                    st.plotly_chart(fig, use_container_width=True)
        
        # Satisfaction
        st.subheader("😊 Analyse de Satisfaction")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Satisfaction par type
            satisfaction_data = {
                'Type': [],
                'Score': []
            }
            
            sat_metrics = filtered_kpis.get('satisfaction', {})
            for key, value in sat_metrics.items():
                satisfaction_data['Type'].append(key.replace('_', ' ').title())
                satisfaction_data['Score'].append(value)
            
            if satisfaction_data['Type']:
                fig = px.bar(
                    satisfaction_data,
                    x='Type',
                    y='Score',
                    title="Scores de Satisfaction (sur 4)",
                    color='Score',
                    color_continuous_scale='Blues'
                )
                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # WorkLifeBalance vs Attrition
            if 'WorkLifeBalance' in filtered_data.columns:
                wlb_attrition = filtered_data.groupby('WorkLifeBalance')['Attrition'].apply(
                    lambda x: (x == 'Yes').sum() / len(x) * 100
                ).reset_index()
                wlb_attrition.columns = ['WorkLifeBalance', 'Attrition_Rate']
                
                fig = px.line(
                    wlb_attrition,
                    x='WorkLifeBalance',
                    y='Attrition_Rate',
                    title="Impact de l'Équilibre Vie Pro/Perso sur l'Attrition",
                    markers=True
                )
                fig.update_layout(
                    xaxis_title="Score Équilibre Vie Pro/Perso",
                    yaxis_title="Taux d'Attrition (%)"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Matrice de corrélation
        st.subheader("🔗 Matrice de Corrélation")
        
        # Sélectionner variables clés
        key_vars = ['Age', 'MonthlyIncome', 'YearsAtCompany', 'JobSatisfaction',
                   'EnvironmentSatisfaction', 'WorkLifeBalance', 'JobInvolvement',
                   'PerformanceRating', 'TotalWorkingYears']
        
        available_vars = [var for var in key_vars if var in filtered_data.columns]
        
        if len(available_vars) > 1:
            corr_matrix = filtered_data[available_vars].corr()
            
            fig = px.imshow(
                corr_matrix,
                title="Matrice de Corrélation - Variables Clés",
                color_continuous_scale='RdBu_r',
                aspect='auto'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # ==================== TAB 3: PRÉDICTIONS ====================
    with tab3:
        st.header("🤖 Prédiction du Risque d'Attrition")
        
        with st.spinner("Entraînement du modèle de prédiction..."):
            try:
                predictor = AttritionPredictor(filtered_data)
                metrics = predictor.train_model(model_type='random_forest')
                
                # Métriques du modèle
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("🎯 Accuracy", f"{metrics['accuracy']:.3f}")
                
                with col2:
                    st.metric("📊 ROC-AUC", f"{metrics['roc_auc']:.3f}")
                
                with col3:
                    st.metric("✅ CV Score", f"{metrics['cv_roc_auc_mean']:.3f}")
                
                with col4:
                    st.metric("📉 CV Std", f"{metrics['cv_roc_auc_std']:.3f}")
                
                st.markdown("---")
                
                # Prédictions
                predictions = predictor.predict_attrition_risk()
                
                col1, col2 = st.columns(2)
                
                with col1:
                    # Distribution des risques
                    risk_dist = predictions['Risk_Level'].value_counts()
                    
                    fig = px.pie(
                        values=risk_dist.values,
                        names=risk_dist.index,
                        title="Répartition des Niveaux de Risque",
                        color_discrete_sequence=['green', 'orange', 'red']
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Distribution des probabilités
                    fig = px.histogram(
                        predictions,
                        x='Attrition_Probability',
                        nbins=30,
                        title="Distribution des Probabilités d'Attrition",
                        color_discrete_sequence=['steelblue']
                    )
                    fig.update_layout(
                        xaxis_title="Probabilité d'Attrition",
                        yaxis_title="Nombre d'Employés"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                # Feature Importance
                if predictor.feature_importance is not None:
                    st.subheader("⭐ Variables les Plus Importantes")
                    
                    top_features = predictor.feature_importance.head(15)
                    
                    fig = px.bar(
                        top_features,
                        y='feature',
                        x='importance',
                        orientation='h',
                        title="Top 15 Variables Prédictives",
                        color='importance',
                        color_continuous_scale='Viridis'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                # Employés à haut risque
                st.subheader("⚠️ Employés à Haut Risque de Départ")
                
                high_risk = predictor.get_high_risk_employees(threshold=0.7)
                
                if len(high_risk) > 0:
                    st.warning(f"**{len(high_risk)} employés** identifiés avec un risque élevé de départ (>70%)")
                    
                    # Afficher tableau
                    display_cols = ['EmployeeID', 'Attrition_Probability', 'Risk_Level']
                    st.dataframe(
                        high_risk[display_cols].head(20),
                        use_container_width=True
                    )
                else:
                    st.success("Aucun employé à haut risque identifié !")
                
            except Exception as e:
                st.error(f"Erreur lors de la prédiction : {e}")
    
    # ==================== TAB 4: RAPPORT ====================
    with tab4:
        st.header("📄 Rapport Analytique RH")
        
        st.subheader("📋 Résumé Exécutif")
        
        # Rapport textuel
        st.markdown(f"""
        ### Vue d'Ensemble
        
        - **Nombre total d'employés** : {len(filtered_data)}
        - **Taux de turnover** : {filtered_kpis.get('turnover_rate', 0)}%
        - **Ancienneté moyenne** : {filtered_kpis.get('average_tenure', 0)} ans
        - **Salaire moyen** : ${filtered_kpis.get('average_salary', 0):,.2f}
        
        ### Indicateurs Clés
        """)
        
        # Tableau KPI
        kpi_summary = pd.DataFrame({
            'Indicateur': [
                'Total Employés',
                'Taux de Turnover (%)',
                'Ancienneté Moyenne (ans)',
                'Salaire Moyen ($)',
                'Âge Moyen (ans)',
                'Score Satisfaction Moyen'
            ],
            'Valeur': [
                len(filtered_data),
                f"{filtered_kpis.get('turnover_rate', 0)}%",
                filtered_kpis.get('average_tenure', 0),
                f"${filtered_kpis.get('average_salary', 0):,.2f}",
                filtered_kpis.get('demographics', {}).get('average_age', 'N/A'),
                filtered_kpis.get('satisfaction', {}).get('job_satisfaction_avg', 'N/A')
            ]
        })
        
        st.table(kpi_summary)
        
        # Bouton export (simulation)
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col2:
            if st.button("📥 Exporter le Rapport PDF", use_container_width=True):
                st.info("Fonctionnalité d'export PDF disponible. Utiliser ReportLab pour générer le PDF.")
                # Ici vous pouvez ajouter la logique d'export PDF
        
        # Données brutes (optionnel)
        with st.expander("📊 Voir les Données Brutes"):
            st.dataframe(filtered_data, use_container_width=True)


if __name__ == "__main__":
    main()

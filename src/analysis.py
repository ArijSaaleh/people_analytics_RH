"""
Module d'analyse exploratoire et corrélations
Sprint 3 - US4
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Optional


class HRAnalysis:
    """Classe pour l'analyse exploratoire des données RH"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.correlations = {}
        
    def analyze_correlations(self, columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Analyse les corrélations entre variables numériques
        
        Args:
            columns: Liste des colonnes à analyser (None = toutes)
            
        Returns:
            DataFrame de corrélation
        """
        # Sélectionner les colonnes numériques
        if columns is None:
            numeric_data = self.data.select_dtypes(include=[np.number])
        else:
            numeric_data = self.data[columns]
        
        # Calculer la matrice de corrélation
        correlation_matrix = numeric_data.corr()
        
        return correlation_matrix
    
    def plot_correlation_matrix(self, figsize: Tuple[int, int] = (12, 10), 
                                save_path: Optional[str] = None):
        """
        Visualise la matrice de corrélation
        
        Args:
            figsize: Taille de la figure
            save_path: Chemin pour sauvegarder le graphique
        """
        corr_matrix = self.analyze_correlations()
        
        plt.figure(figsize=figsize)
        sns.heatmap(corr_matrix, annot=False, cmap='coolwarm', center=0,
                    square=True, linewidths=0.5, cbar_kws={"shrink": 0.8})
        plt.title('Matrice de Corrélation - Données RH', fontsize=16, fontweight='bold')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.show()
    
    def analyze_attrition_factors(self) -> Dict:
        """
        Analyse les facteurs liés à l'attrition
        
        Returns:
            Dictionnaire avec analyses d'attrition
        """
        if 'Attrition' not in self.data.columns:
            return {}
        
        analysis = {}
        
        # Créer variable numérique pour attrition
        attrition_numeric = (self.data['Attrition'] == 'Yes').astype(int)
        
        # Corrélations avec attrition
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        correlations_with_attrition = {}
        
        for col in numeric_cols:
            corr = attrition_numeric.corr(self.data[col])
            if abs(corr) > 0.05:  # Seuil de pertinence
                correlations_with_attrition[col] = round(corr, 3)
        
        # Trier par valeur absolue décroissante
        analysis['correlations'] = dict(
            sorted(correlations_with_attrition.items(), 
                   key=lambda x: abs(x[1]), reverse=True)
        )
        
        # Attrition par département
        if 'Department' in self.data.columns:
            attrition_by_dept = self.data.groupby('Department')['Attrition'].apply(
                lambda x: (x == 'Yes').sum() / len(x) * 100
            ).round(2).to_dict()
            analysis['by_department'] = attrition_by_dept
        
        # Attrition par genre
        if 'Gender' in self.data.columns:
            attrition_by_gender = self.data.groupby('Gender')['Attrition'].apply(
                lambda x: (x == 'Yes').sum() / len(x) * 100
            ).round(2).to_dict()
            analysis['by_gender'] = attrition_by_gender
        
        # Attrition par tranche d'âge
        if 'Age' in self.data.columns:
            self.data['AgeGroup'] = pd.cut(self.data['Age'], 
                                          bins=[0, 25, 35, 45, 55, 100],
                                          labels=['18-25', '26-35', '36-45', '46-55', '56+'])
            attrition_by_age = self.data.groupby('AgeGroup')['Attrition'].apply(
                lambda x: (x == 'Yes').sum() / len(x) * 100
            ).round(2).to_dict()
            analysis['by_age_group'] = attrition_by_age
        
        # Attrition par ancienneté
        if 'YearsAtCompany' in self.data.columns:
            self.data['TenureGroup'] = pd.cut(self.data['YearsAtCompany'],
                                             bins=[0, 2, 5, 10, 50],
                                             labels=['0-2 ans', '3-5 ans', '6-10 ans', '10+ ans'])
            attrition_by_tenure = self.data.groupby('TenureGroup')['Attrition'].apply(
                lambda x: (x == 'Yes').sum() / len(x) * 100
            ).round(2).to_dict()
            analysis['by_tenure'] = attrition_by_tenure
        
        return analysis
    
    def plot_attrition_analysis(self, save_path: Optional[str] = None):
        """
        Visualise l'analyse d'attrition
        
        Args:
            save_path: Chemin pour sauvegarder le graphique
        """
        analysis = self.analyze_attrition_factors()
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Analyse de l\'Attrition des Employés', fontsize=16, fontweight='bold')
        
        # 1. Top corrélations
        if 'correlations' in analysis:
            top_corr = dict(list(analysis['correlations'].items())[:10])
            ax = axes[0, 0]
            colors = ['red' if v < 0 else 'green' for v in top_corr.values()]
            ax.barh(list(top_corr.keys()), list(top_corr.values()), color=colors, alpha=0.7)
            ax.set_xlabel('Corrélation avec Attrition')
            ax.set_title('Top 10 Facteurs Corrélés à l\'Attrition')
            ax.axvline(x=0, color='black', linestyle='--', linewidth=0.5)
            ax.grid(axis='x', alpha=0.3)
        
        # 2. Attrition par département
        if 'by_department' in analysis:
            ax = axes[0, 1]
            dept_data = analysis['by_department']
            ax.bar(dept_data.keys(), dept_data.values(), color='coral', alpha=0.7)
            ax.set_ylabel('Taux d\'Attrition (%)')
            ax.set_title('Attrition par Département')
            ax.tick_params(axis='x', rotation=45)
            ax.grid(axis='y', alpha=0.3)
        
        # 3. Attrition par tranche d'âge
        if 'by_age_group' in analysis:
            ax = axes[1, 0]
            age_data = analysis['by_age_group']
            ax.plot(list(age_data.keys()), list(age_data.values()), 
                   marker='o', linewidth=2, markersize=8, color='steelblue')
            ax.set_ylabel('Taux d\'Attrition (%)')
            ax.set_xlabel('Tranche d\'Âge')
            ax.set_title('Attrition par Tranche d\'Âge')
            ax.grid(True, alpha=0.3)
        
        # 4. Attrition par ancienneté
        if 'by_tenure' in analysis:
            ax = axes[1, 1]
            tenure_data = analysis['by_tenure']
            ax.bar(tenure_data.keys(), tenure_data.values(), color='mediumpurple', alpha=0.7)
            ax.set_ylabel('Taux d\'Attrition (%)')
            ax.set_xlabel('Ancienneté')
            ax.set_title('Attrition par Ancienneté')
            ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.show()
    
    def analyze_satisfaction_performance(self) -> Dict:
        """
        Analyse la relation entre satisfaction et performance
        
        Returns:
            Dictionnaire avec analyses
        """
        analysis = {}
        
        # Corrélation satisfaction/performance
        if all(col in self.data.columns for col in 
               ['JobSatisfaction', 'PerformanceRating']):
            corr = self.data['JobSatisfaction'].corr(self.data['PerformanceRating'])
            analysis['satisfaction_performance_corr'] = round(corr, 3)
        
        # Satisfaction moyenne par niveau de performance
        if 'PerformanceRating' in self.data.columns:
            satisfaction_cols = ['JobSatisfaction', 'EnvironmentSatisfaction', 
                               'RelationshipSatisfaction', 'WorkLifeBalance']
            
            available_cols = [col for col in satisfaction_cols if col in self.data.columns]
            
            if available_cols:
                satisfaction_by_perf = self.data.groupby('PerformanceRating')[available_cols].mean()
                analysis['satisfaction_by_performance'] = satisfaction_by_perf.to_dict()
        
        # Attrition par satisfaction
        if 'JobSatisfaction' in self.data.columns and 'Attrition' in self.data.columns:
            attrition_by_satisfaction = self.data.groupby('JobSatisfaction')['Attrition'].apply(
                lambda x: (x == 'Yes').sum() / len(x) * 100
            ).round(2).to_dict()
            analysis['attrition_by_satisfaction'] = attrition_by_satisfaction
        
        return analysis
    
    def analyze_training_impact(self) -> Dict:
        """
        Analyse l'impact de la formation sur la rétention
        
        Returns:
            Dictionnaire avec analyses de formation
        """
        analysis = {}
        
        if 'TrainingTimesLastYear' not in self.data.columns:
            return analysis
        
        # Attrition par nombre de formations
        if 'Attrition' in self.data.columns:
            attrition_by_training = self.data.groupby('TrainingTimesLastYear')['Attrition'].apply(
                lambda x: (x == 'Yes').sum() / len(x) * 100
            ).round(2).to_dict()
            analysis['attrition_by_training'] = attrition_by_training
        
        # Performance par nombre de formations
        if 'PerformanceRating' in self.data.columns:
            perf_by_training = self.data.groupby('TrainingTimesLastYear')['PerformanceRating'].mean().round(2).to_dict()
            analysis['performance_by_training'] = perf_by_training
        
        # Corrélation formation/attrition
        if 'Attrition' in self.data.columns:
            attrition_numeric = (self.data['Attrition'] == 'Yes').astype(int)
            corr = attrition_numeric.corr(self.data['TrainingTimesLastYear'])
            analysis['training_attrition_correlation'] = round(corr, 3)
        
        return analysis
    
    def print_analysis_summary(self):
        """Affiche un résumé des analyses"""
        print("\n" + "="*60)
        print("📊 ANALYSE EXPLORATOIRE - DONNÉES RH")
        print("="*60)
        
        # Analyse attrition
        attrition_analysis = self.analyze_attrition_factors()
        
        if 'correlations' in attrition_analysis:
            print("\n🔍 Top 5 Facteurs d'Attrition :")
            for i, (factor, corr) in enumerate(list(attrition_analysis['correlations'].items())[:5], 1):
                direction = "↑ Augmente" if corr > 0 else "↓ Diminue"
                print(f"  {i}. {factor}: {corr:+.3f} ({direction} le risque)")
        
        if 'by_department' in attrition_analysis:
            print("\n📂 Attrition par Département :")
            for dept, rate in attrition_analysis['by_department'].items():
                print(f"  - {dept}: {rate}%")
        
        # Analyse satisfaction/performance
        sat_perf_analysis = self.analyze_satisfaction_performance()
        
        if 'satisfaction_performance_corr' in sat_perf_analysis:
            corr = sat_perf_analysis['satisfaction_performance_corr']
            print(f"\n😊 Corrélation Satisfaction-Performance : {corr}")
        
        # Analyse formation
        training_analysis = self.analyze_training_impact()
        
        if 'training_attrition_correlation' in training_analysis:
            corr = training_analysis['training_attrition_correlation']
            print(f"\n📚 Corrélation Formation-Attrition : {corr}")
            if corr < 0:
                print("  ✓ Plus de formations = Moins d'attrition")
            else:
                print("  ⚠ Plus de formations = Plus d'attrition")
        
        print("\n" + "="*60)


# Exemple d'utilisation
if __name__ == "__main__":
    # Charger les données
    data = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
    
    # Créer analyseur
    analyzer = HRAnalysis(data)
    
    # Afficher résumé
    analyzer.print_analysis_summary()
    
    # Créer visualisations
    # analyzer.plot_correlation_matrix()
    # analyzer.plot_attrition_analysis()

"""
Module de calcul des KPI RH
Sprint 2 - US3
"""

import pandas as pd
import numpy as np
from typing import Dict, Optional


class KPICalculator:
    """Classe pour calculer les indicateurs RH"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data
        self.kpis = {}
    
    def calculate_turnover_rate(self) -> float:
        """
        Calcule le taux de turnover (rotation du personnel)
        
        Returns:
            Taux de turnover en pourcentage
        """
        if 'Attrition' not in self.data.columns:
            return 0.0
        
        total_employees = len(self.data)
        attrition_count = (self.data['Attrition'] == 'Yes').sum()
        turnover_rate = (attrition_count / total_employees) * 100
        
        self.kpis['turnover_rate'] = round(turnover_rate, 2)
        return turnover_rate
    
    def calculate_average_tenure(self) -> float:
        """
        Calcule l'ancienneté moyenne dans l'entreprise
        
        Returns:
            Ancienneté moyenne en années
        """
        if 'YearsAtCompany' not in self.data.columns:
            return 0.0
        
        avg_tenure = self.data['YearsAtCompany'].mean()
        self.kpis['average_tenure'] = round(avg_tenure, 2)
        return avg_tenure
    
    def calculate_average_salary(self, by_department: bool = False) -> Dict:
        """
        Calcule le salaire moyen
        
        Args:
            by_department: Si True, calcule par département
            
        Returns:
            Dictionnaire avec salaire moyen (global ou par département)
        """
        if 'MonthlyIncome' not in self.data.columns:
            return {}
        
        if by_department and 'Department' in self.data.columns:
            avg_salary = self.data.groupby('Department')['MonthlyIncome'].mean().round(2).to_dict()
            self.kpis['average_salary_by_dept'] = avg_salary
        else:
            avg_salary = {'Overall': round(self.data['MonthlyIncome'].mean(), 2)}
            self.kpis['average_salary'] = avg_salary['Overall']
        
        return avg_salary
    
    def calculate_hr_cost(self) -> Dict:
        """
        Calcule les coûts RH totaux et moyens
        
        Returns:
            Dictionnaire avec coûts RH
        """
        if 'MonthlyIncome' not in self.data.columns:
            return {}
        
        total_monthly_cost = self.data['MonthlyIncome'].sum()
        total_annual_cost = total_monthly_cost * 12
        average_cost_per_employee = self.data['MonthlyIncome'].mean()
        
        hr_costs = {
            'total_monthly_cost': round(total_monthly_cost, 2),
            'total_annual_cost': round(total_annual_cost, 2),
            'average_cost_per_employee': round(average_cost_per_employee, 2)
        }
        
        self.kpis['hr_costs'] = hr_costs
        return hr_costs
    
    def calculate_satisfaction_rate(self) -> Dict:
        """
        Calcule les taux de satisfaction
        
        Returns:
            Dictionnaire avec indicateurs de satisfaction
        """
        satisfaction_metrics = {}
        
        if 'JobSatisfaction' in self.data.columns:
            satisfaction_metrics['job_satisfaction_avg'] = round(
                self.data['JobSatisfaction'].mean(), 2
            )
        
        if 'EnvironmentSatisfaction' in self.data.columns:
            satisfaction_metrics['environment_satisfaction_avg'] = round(
                self.data['EnvironmentSatisfaction'].mean(), 2
            )
        
        if 'RelationshipSatisfaction' in self.data.columns:
            satisfaction_metrics['relationship_satisfaction_avg'] = round(
                self.data['RelationshipSatisfaction'].mean(), 2
            )
        
        if 'WorkLifeBalance' in self.data.columns:
            satisfaction_metrics['work_life_balance_avg'] = round(
                self.data['WorkLifeBalance'].mean(), 2
            )
        
        self.kpis['satisfaction'] = satisfaction_metrics
        return satisfaction_metrics
    
    def calculate_performance_metrics(self) -> Dict:
        """
        Calcule les métriques de performance
        
        Returns:
            Dictionnaire avec indicateurs de performance
        """
        performance_metrics = {}
        
        if 'PerformanceRating' in self.data.columns:
            performance_metrics['average_performance'] = round(
                self.data['PerformanceRating'].mean(), 2
            )
            performance_metrics['high_performers'] = (
                self.data['PerformanceRating'] >= 4
            ).sum()
        
        if 'JobInvolvement' in self.data.columns:
            performance_metrics['average_involvement'] = round(
                self.data['JobInvolvement'].mean(), 2
            )
        
        self.kpis['performance'] = performance_metrics
        return performance_metrics
    
    def calculate_demographics(self) -> Dict:
        """
        Calcule les statistiques démographiques
        
        Returns:
            Dictionnaire avec données démographiques
        """
        demographics = {}
        
        if 'Age' in self.data.columns:
            demographics['average_age'] = round(self.data['Age'].mean(), 2)
            demographics['age_distribution'] = {
                '18-25': ((self.data['Age'] >= 18) & (self.data['Age'] <= 25)).sum(),
                '26-35': ((self.data['Age'] >= 26) & (self.data['Age'] <= 35)).sum(),
                '36-45': ((self.data['Age'] >= 36) & (self.data['Age'] <= 45)).sum(),
                '46-55': ((self.data['Age'] >= 46) & (self.data['Age'] <= 55)).sum(),
                '56+': (self.data['Age'] > 55).sum()
            }
        
        if 'Gender' in self.data.columns:
            demographics['gender_distribution'] = self.data['Gender'].value_counts().to_dict()
        
        if 'Department' in self.data.columns:
            demographics['department_distribution'] = self.data['Department'].value_counts().to_dict()
        
        if 'MaritalStatus' in self.data.columns:
            demographics['marital_status'] = self.data['MaritalStatus'].value_counts().to_dict()
        
        self.kpis['demographics'] = demographics
        return demographics
    
    def calculate_all_kpis(self) -> Dict:
        """
        Calcule tous les KPI RH
        
        Returns:
            Dictionnaire complet avec tous les KPI
        """
        self.calculate_turnover_rate()
        self.calculate_average_tenure()
        self.calculate_average_salary(by_department=True)
        self.calculate_hr_cost()
        self.calculate_satisfaction_rate()
        self.calculate_performance_metrics()
        self.calculate_demographics()
        
        return self.kpis
    
    def print_kpi_summary(self):
        """Affiche un résumé des KPI de manière formatée"""
        if not self.kpis:
            self.calculate_all_kpis()
        
        print("\n" + "="*60)
        print("📊 INDICATEURS CLÉS RH (KPI)")
        print("="*60)
        
        # Turnover
        if 'turnover_rate' in self.kpis:
            print(f"\n📉 Taux de Turnover : {self.kpis['turnover_rate']}%")
        
        # Ancienneté
        if 'average_tenure' in self.kpis:
            print(f"📅 Ancienneté Moyenne : {self.kpis['average_tenure']} ans")
        
        # Salaire
        if 'average_salary' in self.kpis:
            print(f"💰 Salaire Moyen : ${self.kpis['average_salary']:,.2f}")
        
        # Coûts RH
        if 'hr_costs' in self.kpis:
            costs = self.kpis['hr_costs']
            print(f"\n💼 Coûts RH :")
            print(f"  - Coût mensuel total : ${costs['total_monthly_cost']:,.2f}")
            print(f"  - Coût annuel total : ${costs['total_annual_cost']:,.2f}")
            print(f"  - Coût moyen par employé : ${costs['average_cost_per_employee']:,.2f}")
        
        # Satisfaction
        if 'satisfaction' in self.kpis:
            print(f"\n😊 Satisfaction :")
            for key, value in self.kpis['satisfaction'].items():
                print(f"  - {key}: {value}/4")
        
        # Performance
        if 'performance' in self.kpis:
            print(f"\n⭐ Performance :")
            for key, value in self.kpis['performance'].items():
                print(f"  - {key}: {value}")
        
        # Démographie
        if 'demographics' in self.kpis:
            demo = self.kpis['demographics']
            if 'average_age' in demo:
                print(f"\n👥 Démographie :")
                print(f"  - Âge moyen : {demo['average_age']} ans")
            
            if 'gender_distribution' in demo:
                print(f"  - Distribution par genre : {demo['gender_distribution']}")
            
            if 'department_distribution' in demo:
                print(f"  - Distribution par département : {demo['department_distribution']}")
        
        print("\n" + "="*60)


# Exemple d'utilisation
if __name__ == "__main__":
    # Charger les données
    data = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
    
    # Créer calculateur KPI
    kpi_calc = KPICalculator(data)
    
    # Calculer et afficher tous les KPI
    kpi_calc.calculate_all_kpis()
    kpi_calc.print_kpi_summary()

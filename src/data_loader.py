"""
Module d'importation et validation des données RH
Sprint 1 - US1 & US2
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple


class DataLoader:
    """Classe pour charger et valider les données RH"""
    
    def __init__(self):
        self.data = None
        self.validation_report = {}
        
    def load_data(self, filepath: str) -> pd.DataFrame:
        """
        Charge les données RH depuis un fichier CSV
        
        Args:
            filepath: Chemin vers le fichier CSV
            
        Returns:
            DataFrame contenant les données
        """
        try:
            self.data = pd.read_csv(filepath)
            print(f"✓ Fichier chargé avec succès : {len(self.data)} lignes")
            return self.data
        except Exception as e:
            print(f"✗ Erreur lors du chargement : {e}")
            raise
    
    def validate_data(self) -> Dict:
        """
        Valide la cohérence des données RH
        
        Returns:
            Dictionnaire contenant le rapport de validation
        """
        if self.data is None:
            raise ValueError("Aucune donnée chargée. Utilisez load_data() d'abord.")
        
        self.validation_report = {
            'total_rows': len(self.data),
            'total_columns': len(self.data.columns),
            'missing_values': {},
            'inconsistencies': [],
            'duplicates': 0,
            'data_types': {},
        }
        
        # Vérifier les valeurs manquantes
        missing = self.data.isnull().sum()
        self.validation_report['missing_values'] = missing[missing > 0].to_dict()
        
        # Vérifier les doublons
        self.validation_report['duplicates'] = self.data.duplicated().sum()
        
        # Vérifier les types de données
        self.validation_report['data_types'] = self.data.dtypes.astype(str).to_dict()
        
        # Vérifications spécifiques RH
        inconsistencies = []
        
        # 1. Âge cohérent (18-100 ans)
        if 'Age' in self.data.columns:
            invalid_age = self.data[(self.data['Age'] < 18) | (self.data['Age'] > 100)]
            if len(invalid_age) > 0:
                inconsistencies.append(f"Âges incohérents : {len(invalid_age)} employés")
        
        # 2. Salaire positif
        if 'MonthlyIncome' in self.data.columns:
            invalid_salary = self.data[self.data['MonthlyIncome'] <= 0]
            if len(invalid_salary) > 0:
                inconsistencies.append(f"Salaires invalides : {len(invalid_salary)} employés")
        
        # 3. Ancienneté cohérente avec l'âge
        if 'Age' in self.data.columns and 'TotalWorkingYears' in self.data.columns:
            invalid_experience = self.data[self.data['TotalWorkingYears'] > (self.data['Age'] - 18)]
            if len(invalid_experience) > 0:
                inconsistencies.append(f"Ancienneté > (Âge - 18) : {len(invalid_experience)} employés")
        
        # 4. Années dans l'entreprise <= Total années d'expérience
        if 'YearsAtCompany' in self.data.columns and 'TotalWorkingYears' in self.data.columns:
            invalid_tenure = self.data[self.data['YearsAtCompany'] > self.data['TotalWorkingYears']]
            if len(invalid_tenure) > 0:
                inconsistencies.append(f"Années entreprise > Total expérience : {len(invalid_tenure)} employés")
        
        self.validation_report['inconsistencies'] = inconsistencies
        
        return self.validation_report
    
    def print_validation_report(self):
        """Affiche le rapport de validation de manière formatée"""
        if not self.validation_report:
            print("Aucun rapport de validation disponible.")
            return
        
        print("\n" + "="*60)
        print("📊 RAPPORT DE VALIDATION DES DONNÉES RH")
        print("="*60)
        
        print(f"\n✓ Total lignes : {self.validation_report['total_rows']}")
        print(f"✓ Total colonnes : {self.validation_report['total_columns']}")
        print(f"✓ Doublons : {self.validation_report['duplicates']}")
        
        if self.validation_report['missing_values']:
            print("\n⚠ Valeurs manquantes :")
            for col, count in self.validation_report['missing_values'].items():
                print(f"  - {col}: {count}")
        else:
            print("\n✓ Aucune valeur manquante")
        
        if self.validation_report['inconsistencies']:
            print("\n⚠ Incohérences détectées :")
            for inc in self.validation_report['inconsistencies']:
                print(f"  - {inc}")
        else:
            print("\n✓ Aucune incohérence détectée")
        
        print("\n" + "="*60)
    
    def clean_data(self) -> pd.DataFrame:
        """
        Nettoie les données en corrigeant les incohérences
        
        Returns:
            DataFrame nettoyé
        """
        if self.data is None:
            raise ValueError("Aucune donnée chargée.")
        
        cleaned_data = self.data.copy()
        
        # Supprimer les doublons
        cleaned_data = cleaned_data.drop_duplicates()
        
        # Convertir Attrition en valeur numérique
        if 'Attrition' in cleaned_data.columns:
            cleaned_data['Attrition_Numeric'] = cleaned_data['Attrition'].apply(
                lambda x: 1 if x == 'Yes' else 0
            )
        
        # Encoder OverTime
        if 'OverTime' in cleaned_data.columns:
            cleaned_data['OverTime_Numeric'] = cleaned_data['OverTime'].apply(
                lambda x: 1 if x == 'Yes' else 0
            )
        
        print(f"✓ Données nettoyées : {len(cleaned_data)} lignes")
        
        self.data = cleaned_data
        return cleaned_data
    
    def get_data_summary(self) -> pd.DataFrame:
        """
        Retourne un résumé statistique des données
        
        Returns:
            DataFrame avec statistiques descriptives
        """
        if self.data is None:
            raise ValueError("Aucune donnée chargée.")
        
        return self.data.describe()
    
    def get_categorical_summary(self) -> Dict:
        """
        Retourne un résumé des variables catégorielles
        
        Returns:
            Dictionnaire avec les distributions
        """
        if self.data is None:
            raise ValueError("Aucune donnée chargée.")
        
        categorical_cols = self.data.select_dtypes(include=['object']).columns
        summary = {}
        
        for col in categorical_cols:
            summary[col] = self.data[col].value_counts().to_dict()
        
        return summary


# Exemple d'utilisation
if __name__ == "__main__":
    loader = DataLoader()
    
    # Charger les données
    data = loader.load_data("WA_Fn-UseC_-HR-Employee-Attrition.csv")
    
    # Valider les données
    report = loader.validate_data()
    loader.print_validation_report()
    
    # Nettoyer les données
    clean_data = loader.clean_data()
    
    # Afficher résumé
    print("\n📈 Résumé statistique :")
    print(loader.get_data_summary())

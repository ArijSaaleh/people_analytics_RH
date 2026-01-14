"""
Module de prédiction du turnover
Sprint 3 - US5
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import (classification_report, confusion_matrix, 
                            roc_auc_score, roc_curve, accuracy_score)
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Tuple, Optional, List
import pickle


class AttritionPredictor:
    """Classe pour prédire le risque de départ des employés"""
    
    def __init__(self, data: pd.DataFrame):
        self.data = data.copy()
        self.model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_importance = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        
    def prepare_data(self) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prépare les données pour la modélisation
        
        Returns:
            Tuple (features, target)
        """
        # Copie des données
        df = self.data.copy()
        
        # Target variable
        if 'Attrition' not in df.columns:
            raise ValueError("Colonne 'Attrition' manquante")
        
        # Encoder la variable cible
        y = (df['Attrition'] == 'Yes').astype(int)
        
        # Supprimer les colonnes non pertinentes
        columns_to_drop = ['Attrition', 'EmployeeNumber', 'EmployeeCount', 
                          'Over18', 'StandardHours']
        
        # Supprimer seulement les colonnes qui existent
        columns_to_drop = [col for col in columns_to_drop if col in df.columns]
        X = df.drop(columns=columns_to_drop)
        
        # Encoder les variables catégorielles
        categorical_cols = X.select_dtypes(include=['object', 'category']).columns
        
        for col in categorical_cols:
            le = LabelEncoder()
            X[col] = le.fit_transform(X[col].astype(str))
            self.label_encoders[col] = le
        
        # Convertir toutes les colonnes en type numérique pour éviter les erreurs avec le scaler
        X = X.apply(pd.to_numeric, errors='coerce')
        
        # Gérer les valeurs manquantes
        if X.isnull().sum().sum() > 0:
            X = X.fillna(X.median())
        
        return X, y
    
    def train_model(self, model_type: str = 'random_forest', 
                   test_size: float = 0.2) -> Dict:
        """
        Entraîne le modèle de prédiction
        
        Args:
            model_type: Type de modèle ('random_forest' ou 'logistic_regression')
            test_size: Proportion des données de test
            
        Returns:
            Dictionnaire avec métriques de performance
        """
        # Préparer les données
        X, y = self.prepare_data()
        
        # Split train/test
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Normaliser les features
        self.X_train = pd.DataFrame(
            self.scaler.fit_transform(self.X_train),
            columns=self.X_train.columns
        )
        self.X_test = pd.DataFrame(
            self.scaler.transform(self.X_test),
            columns=self.X_test.columns
        )
        
        # Choisir et entraîner le modèle
        if model_type == 'random_forest':
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                random_state=42,
                class_weight='balanced'
            )
        elif model_type == 'logistic_regression':
            self.model = LogisticRegression(
                random_state=42,
                max_iter=1000,
                class_weight='balanced'
            )
        else:
            raise ValueError("Type de modèle non supporté")
        
        # Entraînement
        self.model.fit(self.X_train, self.y_train)
        
        # Prédictions
        y_pred = self.model.predict(self.X_test)
        y_pred_proba = self.model.predict_proba(self.X_test)[:, 1]
        
        # Métriques
        metrics = {
            'accuracy': accuracy_score(self.y_test, y_pred),
            'roc_auc': roc_auc_score(self.y_test, y_pred_proba),
            'classification_report': classification_report(self.y_test, y_pred),
            'confusion_matrix': confusion_matrix(self.y_test, y_pred)
        }
        
        # Feature importance (pour Random Forest)
        if model_type == 'random_forest':
            self.feature_importance = pd.DataFrame({
                'feature': self.X_train.columns,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
        
        # Cross-validation
        cv_scores = cross_val_score(self.model, self.X_train, self.y_train, 
                                   cv=5, scoring='roc_auc')
        metrics['cv_roc_auc_mean'] = cv_scores.mean()
        metrics['cv_roc_auc_std'] = cv_scores.std()
        
        return metrics
    
    def predict_attrition_risk(self, employee_data: Optional[pd.DataFrame] = None) -> pd.DataFrame:
        """
        Prédit le risque d'attrition pour des employés
        
        Args:
            employee_data: DataFrame avec données des employés (None = toutes les données)
            
        Returns:
            DataFrame avec prédictions et probabilités
        """
        if self.model is None:
            raise ValueError("Le modèle doit être entraîné d'abord")
        
        if employee_data is None:
            X, _ = self.prepare_data()
        else:
            # Préparer les nouvelles données de la même manière
            X = employee_data.copy()
            
            # Encoder les variables catégorielles
            for col, le in self.label_encoders.items():
                if col in X.columns:
                    X[col] = le.transform(X[col].astype(str))
            
            X = X.fillna(X.median())
        
        # Normaliser
        X_scaled = pd.DataFrame(
            self.scaler.transform(X),
            columns=X.columns,
            index=X.index
        )
        
        # Prédire
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)[:, 1]
        
        # Créer DataFrame de résultats
        results = pd.DataFrame({
            'EmployeeID': X.index,
            'Attrition_Prediction': ['Yes' if p == 1 else 'No' for p in predictions],
            'Attrition_Probability': probabilities,
            'Risk_Level': pd.cut(probabilities, 
                                bins=[0, 0.3, 0.7, 1.0],
                                labels=['Faible', 'Moyen', 'Élevé'])
        })
        
        return results
    
    def plot_model_performance(self, save_path: Optional[str] = None):
        """
        Visualise les performances du modèle
        
        Args:
            save_path: Chemin pour sauvegarder le graphique
        """
        if self.model is None:
            raise ValueError("Le modèle doit être entraîné d'abord")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Performance du Modèle de Prédiction d\'Attrition', 
                    fontsize=16, fontweight='bold')
        
        # 1. Matrice de confusion
        ax = axes[0, 0]
        y_pred = self.model.predict(self.X_test)
        cm = confusion_matrix(self.y_test, y_pred)
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax, cbar=False)
        ax.set_xlabel('Prédiction')
        ax.set_ylabel('Réalité')
        ax.set_title('Matrice de Confusion')
        ax.set_xticklabels(['Reste', 'Quitte'])
        ax.set_yticklabels(['Reste', 'Quitte'])
        
        # 2. Courbe ROC
        ax = axes[0, 1]
        y_pred_proba = self.model.predict_proba(self.X_test)[:, 1]
        fpr, tpr, _ = roc_curve(self.y_test, y_pred_proba)
        roc_auc = roc_auc_score(self.y_test, y_pred_proba)
        
        ax.plot(fpr, tpr, linewidth=2, label=f'ROC (AUC = {roc_auc:.3f})')
        ax.plot([0, 1], [0, 1], 'k--', linewidth=1, label='Aléatoire')
        ax.set_xlabel('Taux de Faux Positifs')
        ax.set_ylabel('Taux de Vrais Positifs')
        ax.set_title('Courbe ROC')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 3. Feature Importance (si disponible)
        if self.feature_importance is not None:
            ax = axes[1, 0]
            top_features = self.feature_importance.head(15)
            ax.barh(top_features['feature'], top_features['importance'], color='steelblue', alpha=0.7)
            ax.set_xlabel('Importance')
            ax.set_title('Top 15 Variables Importantes')
            ax.grid(axis='x', alpha=0.3)
        
        # 4. Distribution des probabilités
        ax = axes[1, 1]
        predictions = self.predict_attrition_risk()
        
        # Histogrammes séparés pour chaque classe
        attrition_yes = predictions[predictions['Attrition_Prediction'] == 'Yes']['Attrition_Probability']
        attrition_no = predictions[predictions['Attrition_Prediction'] == 'No']['Attrition_Probability']
        
        ax.hist(attrition_no, bins=30, alpha=0.7, label='Reste', color='green', edgecolor='black')
        ax.hist(attrition_yes, bins=30, alpha=0.7, label='Quitte', color='red', edgecolor='black')
        ax.set_xlabel('Probabilité d\'Attrition')
        ax.set_ylabel('Nombre d\'Employés')
        ax.set_title('Distribution des Probabilités de Départ')
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.show()
    
    def get_high_risk_employees(self, threshold: float = 0.7) -> pd.DataFrame:
        """
        Identifie les employés à haut risque de départ
        
        Args:
            threshold: Seuil de probabilité pour considérer comme haut risque
            
        Returns:
            DataFrame des employés à haut risque
        """
        predictions = self.predict_attrition_risk()
        high_risk = predictions[predictions['Attrition_Probability'] >= threshold]
        
        return high_risk.sort_values('Attrition_Probability', ascending=False)
    
    def save_model(self, filepath: str):
        """Sauvegarde le modèle entraîné"""
        if self.model is None:
            raise ValueError("Aucun modèle à sauvegarder")
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_importance': self.feature_importance
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"✓ Modèle sauvegardé : {filepath}")
    
    def load_model(self, filepath: str):
        """Charge un modèle sauvegardé"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.label_encoders = model_data['label_encoders']
        self.feature_importance = model_data.get('feature_importance')
        
        print(f"✓ Modèle chargé : {filepath}")
    
    def print_performance_report(self, metrics: Dict):
        """Affiche un rapport de performance du modèle"""
        print("\n" + "="*60)
        print("🤖 RAPPORT DE PERFORMANCE DU MODÈLE")
        print("="*60)
        
        print(f"\n📊 Accuracy : {metrics['accuracy']:.3f}")
        print(f"📊 ROC-AUC Score : {metrics['roc_auc']:.3f}")
        print(f"📊 Cross-Validation ROC-AUC : {metrics['cv_roc_auc_mean']:.3f} (+/- {metrics['cv_roc_auc_std']:.3f})")
        
        print("\n📋 Rapport de Classification :")
        print(metrics['classification_report'])
        
        print("\n🎯 Matrice de Confusion :")
        print(metrics['confusion_matrix'])
        
        if self.feature_importance is not None:
            print("\n⭐ Top 10 Variables Importantes :")
            for idx, row in self.feature_importance.head(10).iterrows():
                print(f"  {row['feature']}: {row['importance']:.4f}")
        
        # Statistiques sur les prédictions
        predictions = self.predict_attrition_risk()
        high_risk = len(predictions[predictions['Risk_Level'] == 'Élevé'])
        medium_risk = len(predictions[predictions['Risk_Level'] == 'Moyen'])
        low_risk = len(predictions[predictions['Risk_Level'] == 'Faible'])
        
        print("\n🚨 Répartition des Risques :")
        print(f"  - Risque Élevé : {high_risk} employés ({high_risk/len(predictions)*100:.1f}%)")
        print(f"  - Risque Moyen : {medium_risk} employés ({medium_risk/len(predictions)*100:.1f}%)")
        print(f"  - Risque Faible : {low_risk} employés ({low_risk/len(predictions)*100:.1f}%)")
        
        print("\n" + "="*60)


# Exemple d'utilisation
if __name__ == "__main__":
    # Charger les données
    data = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")
    
    # Créer prédicteur
    predictor = AttritionPredictor(data)
    
    # Entraîner le modèle
    metrics = predictor.train_model(model_type='random_forest')
    
    # Afficher rapport
    predictor.print_performance_report(metrics)
    
    # Identifier employés à haut risque
    high_risk_employees = predictor.get_high_risk_employees(threshold=0.7)
    print(f"\n⚠️ {len(high_risk_employees)} employés à haut risque de départ")

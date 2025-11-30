import numpy as np
import pandas as pd
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import joblib
import os
import logging
import config

logger = logging.getLogger(__name__)

class FootballPredictionModel:
    """Modèle de prédiction de résultats de football avec Deep Learning"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.model_version = "1.0.0"
        self.is_trained = False
        
    def build_model(self, input_dim: int):
        """Construit l'architecture du réseau de neurones"""
        model = keras.Sequential([
            # Couche d'entrée
            layers.Dense(128, activation='relu', input_shape=(input_dim,)),
            layers.Dropout(config.ML_PARAMS['dropout_rate']),
            layers.BatchNormalization(),
            
            # Couches cachées
            layers.Dense(256, activation='relu'),
            layers.Dropout(config.ML_PARAMS['dropout_rate']),
            layers.BatchNormalization(),
            
            layers.Dense(128, activation='relu'),
            layers.Dropout(config.ML_PARAMS['dropout_rate']),
            layers.BatchNormalization(),
            
            layers.Dense(64, activation='relu'),
            layers.Dropout(config.ML_PARAMS['dropout_rate']),
            
            # Couches de sortie (3 neurones pour H/D/A)
            layers.Dense(3, activation='softmax', name='result_output')
        ])
        
        # Compilation du modèle
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=config.ML_PARAMS['learning_rate']),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        self.model = model
        logger.info("✅ Modèle construit avec succès")
        return model
    
    def prepare_features(self, home_stats: dict, away_stats: dict, 
                        h2h_stats: dict = None) -> np.ndarray:
        """Prépare les features à partir des statistiques"""
        features = []
        
        # Features équipe domicile (6 features)
        home_form_score = self._calculate_form_score(home_stats.get('recent_form', ''))
        features.append(home_form_score)
        features.append(home_stats.get('home_goals_scored', 0) / max(home_stats.get('home_matches', 1), 1))
        features.append(home_stats.get('home_goals_conceded', 0) / max(home_stats.get('home_matches', 1), 1))
        features.append(home_stats.get('home_wins', 0) / max(home_stats.get('home_matches', 1), 1))
        features.append(home_stats.get('position', 10))
        features.append(home_stats.get('points', 0))
        
        # Features équipe extérieur (6 features)
        away_form_score = self._calculate_form_score(away_stats.get('recent_form', ''))
        features.append(away_form_score)
        features.append(away_stats.get('away_goals_scored', 0) / max(away_stats.get('away_matches', 1), 1))
        features.append(away_stats.get('away_goals_conceded', 0) / max(away_stats.get('away_matches', 1), 1))
        features.append(away_stats.get('away_wins', 0) / max(away_stats.get('away_matches', 1), 1))
        features.append(away_stats.get('position', 10))
        features.append(away_stats.get('points', 0))
        
        # Features dérivées (2 features) - TOTAL = 14 features
        features.append(home_form_score - away_form_score)  # Différence de forme
        features.append(abs(home_stats.get('position', 10) - away_stats.get('position', 10)))  # Différence classement
        
        return np.array(features).reshape(1, -1)
    
    def _calculate_form_score(self, form_string: str) -> float:
        """Calcule un score de forme normalisé entre 0 et 1"""
        if not form_string:
            return 0.5
        
        points_map = {'W': 1.0, 'D': 0.5, 'L': 0.0}
        scores = [points_map.get(char, 0.5) for char in form_string]
        return np.mean(scores) if scores else 0.5
    
    def train(self, training_data: pd.DataFrame):
        """Entraîne le modèle sur les données historiques"""
        logger.info("🚀 Début de l'entraînement du modèle...")
        
        if len(training_data) < config.MIN_TRAINING_SAMPLES:
            logger.warning(f"⚠️ Pas assez de données d'entraînement ({len(training_data)} < {config.MIN_TRAINING_SAMPLES})")
            return False
        
        # Séparer features et labels
        X = training_data.drop(['result'], axis=1).values
        y = training_data['result'].values
        
        # Encoder les résultats (H, D, A) en one-hot
        y_encoded = self._encode_results(y)
        
        # Split train/validation
        X_train, X_val, y_train, y_val = train_test_split(
            X, y_encoded, 
            test_size=config.ML_PARAMS['validation_split'],
            random_state=42
        )
        
        # Normalisation
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_val_scaled = self.scaler.transform(X_val)
        
        # Construction du modèle
        self.build_model(input_dim=X_train.shape[1])
        
        # Callbacks
        early_stopping = keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True
        )
        
        reduce_lr = keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=0.00001
        )
        
        # Entraînement
        history = self.model.fit(
            X_train_scaled, y_train,
            validation_data=(X_val_scaled, y_val),
            epochs=config.ML_PARAMS['epochs'],
            batch_size=config.ML_PARAMS['batch_size'],
            callbacks=[early_stopping, reduce_lr],
            verbose=1
        )
        
        # Évaluation
        val_loss, val_accuracy = self.model.evaluate(X_val_scaled, y_val, verbose=0)
        logger.info(f"✅ Entraînement terminé - Accuracy: {val_accuracy:.2%}")
        
        self.is_trained = True
        return True
    
    def _encode_results(self, results: np.ndarray) -> np.ndarray:
        """Encode les résultats en format one-hot"""
        mapping = {'H': [1, 0, 0], 'D': [0, 1, 0], 'A': [0, 0, 1]}
        return np.array([mapping.get(r, [0.33, 0.33, 0.34]) for r in results])
    
    def _decode_result(self, prediction: np.ndarray) -> str:
        """Décode une prédiction en résultat (H/D/A)"""
        classes = ['H', 'D', 'A']
        return classes[np.argmax(prediction)]
    
    def predict(self, home_stats: dict, away_stats: dict, h2h_stats: dict = None) -> dict:
        """Fait une prédiction pour un match"""
        if not self.is_trained:
            logger.warning("⚠️ Le modèle n'est pas entraîné!")
            # Retourner une prédiction par défaut
            return {
                'predicted_result': 'D',
                'home_win_probability': 0.33,
                'draw_probability': 0.34,
                'away_win_probability': 0.33,
                'confidence': 0.34,
                'predicted_home_score': 1.5,
                'predicted_away_score': 1.5
            }
        
        # Préparer les features
        features = self.prepare_features(home_stats, away_stats, h2h_stats)
        features_scaled = self.scaler.transform(features)
        
        # Prédiction
        prediction = self.model.predict(features_scaled, verbose=0)[0]
        
        # Résultat
        result = self._decode_result(prediction)
        confidence = float(np.max(prediction))
        
        # Prédiction de scores (basée sur les moyennes de buts)
        home_avg_scored = home_stats.get('home_goals_scored', 0) / max(home_stats.get('home_matches', 1), 1)
        away_avg_scored = away_stats.get('away_goals_scored', 0) / max(away_stats.get('away_matches', 1), 1)
        home_avg_conceded = home_stats.get('home_goals_conceded', 0) / max(home_stats.get('home_matches', 1), 1)
        away_avg_conceded = away_stats.get('away_goals_conceded', 0) / max(away_stats.get('away_matches', 1), 1)
        
        predicted_home_score = (home_avg_scored + away_avg_conceded) / 2
        predicted_away_score = (away_avg_scored + home_avg_conceded) / 2
        
        # Ajuster selon la prédiction
        if result == 'H':
            predicted_home_score *= 1.2
            predicted_away_score *= 0.8
        elif result == 'A':
            predicted_home_score *= 0.8
            predicted_away_score *= 1.2
        
        return {
            'predicted_result': result,
            'home_win_probability': float(prediction[0]),
            'draw_probability': float(prediction[1]),
            'away_win_probability': float(prediction[2]),
            'confidence': confidence,
            'predicted_home_score': round(predicted_home_score, 1),
            'predicted_away_score': round(predicted_away_score, 1),
            'model_version': self.model_version
        }
    
    def save_model(self, filepath: str = None):
        """Sauvegarde le modèle"""
        if filepath is None:
            filepath = config.MODEL_PATH
        
        # Créer le dossier si nécessaire
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # Sauvegarder le modèle
        self.model.save(filepath)
        
        # Sauvegarder le scaler
        scaler_path = filepath.replace('.h5', '_scaler.pkl')
        joblib.dump(self.scaler, scaler_path)
        
        logger.info(f"✅ Modèle sauvegardé: {filepath}")
    
    def load_model(self, filepath: str = None):
        """Charge un modèle sauvegardé"""
        if filepath is None:
            filepath = config.MODEL_PATH
        
        if not os.path.exists(filepath):
            logger.warning(f"⚠️ Modèle non trouvé: {filepath}")
            return False
        
        try:
            # Charger le modèle
            self.model = keras.models.load_model(filepath)
            
            # Charger le scaler
            scaler_path = filepath.replace('.h5', '_scaler.pkl')
            if os.path.exists(scaler_path):
                self.scaler = joblib.load(scaler_path)
            
            self.is_trained = True
            logger.info(f"✅ Modèle chargé: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur lors du chargement du modèle: {e}")
            return False

if __name__ == '__main__':
    # Test du modèle
    model = FootballPredictionModel()
    
    # Exemple de prédiction avec données fictives
    home_stats = {
        'recent_form': 'WWDWW',
        'home_matches': 10,
        'home_wins': 7,
        'home_goals_scored': 22,
        'home_goals_conceded': 8,
        'position': 2,
        'points': 45
    }
    
    away_stats = {
        'recent_form': 'LDLWD',
        'away_matches': 10,
        'away_wins': 3,
        'away_goals_scored': 12,
        'away_goals_conceded': 15,
        'position': 12,
        'points': 25
    }
    
    h2h_stats = {
        'home_wins': 5,
        'draws': 2,
        'away_wins': 3
    }
    
    prediction = model.predict(home_stats, away_stats, h2h_stats)
    print("\n🎯 Prédiction:")
    print(f"Résultat prédit: {prediction['predicted_result']}")
    print(f"Victoire domicile: {prediction['home_win_probability']:.2%}")
    print(f"Match nul: {prediction['draw_probability']:.2%}")
    print(f"Victoire extérieur: {prediction['away_win_probability']:.2%}")
    print(f"Confiance: {prediction['confidence']:.2%}")
    print(f"Score prédit: {prediction['predicted_home_score']} - {prediction['predicted_away_score']}")
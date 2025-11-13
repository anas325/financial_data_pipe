import pandas as pd
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import IsolationForest
import numpy as np


class Predictor(BaseEstimator, RegressorMixin):
	def __init__(self, values=['achat_clientèle', 'vente_clientèle'], 
				feature='devises', date_col='date', contamination=0.001, random_state=42):
		self.values = values
		self.feature = feature
		self.date_col = date_col
		self.contamination = contamination
		self.random_state = random_state
		self.models = {}

	def fit(self, X, y=None):
		X = pd.DataFrame(X).copy()
		X[self.date_col] = pd.to_datetime(X[self.date_col])
		X.set_index(self.date_col, inplace=True)

		self.models = {}
		for currency in X[self.feature].unique():
			filtered_df = X[X[self.feature] == currency]
			values = filtered_df[self.values].values
			iso = IsolationForest(
				contamination=self.contamination, 
				random_state=self.random_state
			)
			iso.fit(values)
			self.models[currency] = iso

		return self

	def predict(self, X):
		X = pd.DataFrame(X).copy()

		if self.date_col in X.columns:
			X[self.date_col] = pd.to_datetime(X[self.date_col])
			X.set_index(self.date_col, inplace=True)

		scores = np.full(len(X), np.nan)  # initialize with NaN

		for currency, model in self.models.items():
			mask = (X[self.feature] == currency)
			if mask.any():
				values = X.loc[mask, self.values].values
				scores[mask] = model.decision_function(values)  # 1 = normal, -1 = anomaly

		X['score'] = scores

		# bring back date column for plotting
		X = X.reset_index()

		return X

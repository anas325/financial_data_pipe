import pandas as pd
from sqlalchemy import create_engine
from model import Predictor




engine = create_engine(
    "mssql+pyodbc://userX:pass@localhost/exp_db?driver=ODBC+Driver+17+for+SQL+Server"
)
X = pd.read_sql("SELECT * FROM currencies where devises is not null", engine)
X['date'] = pd.to_datetime(X['date'], dayfirst=True)
X = X.sort_values(['devises', 'date'])
#df = df.set_index('date')
X['rolling_mean_buy'] = X.groupby('devises')['achat_clientèle'].transform(lambda x: x.rolling(window=20, min_periods=1).mean())
X['certainty_buy'] = 1 - abs(X['achat_clientèle'] - X['rolling_mean_buy']) / X['rolling_mean_buy']
X['rolling_mean_sell'] = X.groupby('devises')['vente_clientèle'].transform(lambda x: x.rolling(window=20, min_periods=1).mean())
X['certainty_sell'] = 1 - abs(X['vente_clientèle'] - X['rolling_mean_sell']) / X['rolling_mean_sell']

model = Predictor()
model.fit(X)
pred = model.predict(X)
pred.to_sql(
            'ods_currencies',
            con=engine,
            if_exists='append',
            index=False
        )
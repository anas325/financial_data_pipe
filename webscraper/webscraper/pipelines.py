import pandas as pd
from sqlalchemy import create_engine
import currencies
class BatchSQLPipeline:
    def __init__(self, batch_size=1000):
        self.batch_size = batch_size

    def open_spider(self, spider):
        self.items = []
        self.engine = create_engine(
            "mssql+pyodbc://userX:pass@localhost/exp_db?driver=ODBC+Driver+17+for+SQL+Server"
        )
        
        self.shorthand_dict = currencies.shorthand
        

    def process_item(self, item, spider):
        self.items.append(item)
        if len(self.items) >= self.batch_size:
            self._insert_batch()
        return item

    def close_spider(self, spider):
        # insert any remaining items
        if self.items:
            self._insert_batch()

    def _insert_batch(self):
        df = pd.DataFrame(self.items)
        if 'devises' in df.columns:
            df['devises'] = df['devises'].map(self.shorthand_dict)
        
        with open('devises.txt', 'w', encoding='utf-8') as f:
            for val in df['devises'].unique():
                f.write(f"{val}\n")

        df['date'] = pd.to_datetime(df['date'], dayfirst=True)
        expected_cols = ["date", "devises", "achat_clientèle", "vente_clientèle"]
        df = df[expected_cols]
        df.to_sql(
            'ods_currencies',
            con=self.engine,
            if_exists='append',
            index=False
        )
        # clear the batch
        self.items = []

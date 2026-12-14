from integration_platform.pipelines.base import Pipeline
from integration_platform.connectors.sftp import SFTP
from integration_platform.transform.five9_call_log import Transform
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from typing import Literal


class Five9CallLog(Pipeline):
    def __init__(self, function: str, load_window: Literal['24hr', '7d'] = '24hr', env: str='prod'):
        # function = 'consignment_reclassifications'
        super().__init__(pipeline_name='Five9CallLog', function=function, env=env)
        self.transformer = Transform(self)
        self.sftp = SFTP(self)
        self.load_window: Literal['24hr', '7d'] = load_window

    def extract(self):
        now = datetime.now(ZoneInfo('America/New_York')).strftime('%Y-%m-%d')
        # path = f'/apps/five9/reports/CallLogHistoric_1209.csv'
        # path = f'/apps/five9/reports/CallLogHistoric_1210_1.csv'
        # path = f'/apps/five9/reports/CallLogHistoric_1210_2.csv'
        path = f'/apps/five9/reports/InboundCallLog{now}.csv' if self.load_window == '24hr' else f'/apps/five9/reports/InboundCallLog{now}_7day.csv'

        five9_extract = self.sftp.get_file_as_dataframe(type='csv', path=path)
        db_extract = self.centralstore.query_db(f"""select * from Five9CallSegments f where f.Timestamp >= getdate()-1""")
        data_extract = {
            'five9_extract': five9_extract,
            'db_extract': db_extract
        }
        return data_extract

    def transform(self, data_extract):
        data_transformed = self.transformer.transform(data_extract)
        return data_transformed
    
    def load(self, data_transformed):
        self.centralstore.merge_table_paginated('Five9CallLog', data_transformed)
        data_loaded = data_transformed
        return data_loaded
    
    def log_results(self, data_loaded):
        pass
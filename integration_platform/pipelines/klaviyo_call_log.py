from integration_platform.pipelines.base import Pipeline
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from integration_platform.connectors.klaviyo import KlaviyoAPI
from integration_platform.connectors.hubspot_api import HubSpotAPI
from integration_platform.transform.klaviyo_call_log import Transform
from integration_platform.load.klaviyo_call_log import Load
# from integration_platform.load.klaviyo_data_push_post_load import PostLoad
import polars as pl

class KlaviyoCallLog(Pipeline):    
    def __init__(self, function: str):
        super().__init__('KlaviyoDataPush', function)
        self.klaviyo = KlaviyoAPI(self)
        self.transformer = Transform(self)
        self.loader = Load(self)
        # self.post_loader = PostLoad(self)

    def extract(self):
        self.ts_extract_s = datetime.now(ZoneInfo('America/New_York'))
        data_extract = self.centralstore.query_to_dataframe(query=self.centralstore.queries.KlaviyoCallLog).to_dicts()
        self.ts_extract_f = datetime.now(ZoneInfo('America/New_York'))
        return data_extract

    def transform(self, data_extract: list[dict]):
        if len(data_extract) == 0:
            return []
        data_transformed = self.transformer.landing(data_extract=data_extract)
        return data_transformed

    def load(self, data_transformed):
        if data_transformed == []:
            return []
        # self.post_loader.landing(data_transformed=data_transformed)
        loaded_to_klaviyo = self.loader.landing(data_transformed=data_transformed)
        self.centralstore.reconnect()
        self.centralstore.merge_table_paginated(table_name='klaviyo.DataPushLog', data=loaded_to_klaviyo)
        return data_transformed

    def log_results(self, data_loaded):
        pass





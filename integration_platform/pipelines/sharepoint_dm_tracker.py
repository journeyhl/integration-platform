from datetime import datetime
from zoneinfo import ZoneInfo


from integration_platform.pipelines.base import Pipeline
from integration_platform.connectors import Sharepoint
from integration_platform.transform.sharepoint_dm_tracker import Transform



class SharepointDmTracker(Pipeline):
    def __init__(self, function: str):
        super().__init__('sharepoint-dm-tracker', function)
        self.sharepoint = Sharepoint(pipeline=self)
        self.transformer = Transform(pipeline=self)

    def extract(self) -> bytes:
        self.logger.info('Fetching Ad Plan 2026.xlsx from SharePoint')
        return self.sharepoint.get_file('Shared Documents/Ad PLanning/Ad Plan 2026.xlsx')

    def transform(self, data_extract: bytes) -> list[dict]:
        data_transformed = self.transformer.landing(data_extract=data_extract)
        
        return data_transformed
    
    def load(self, data_transformed: list[dict]) -> int:
        self.centralstore.merge_table_paginated(table_name='src_dm_tracker', data=data_transformed, page_size=5)
        return len(data_transformed)

    def log_results(self, data_loaded: int) -> None:
        self.logger.info(f'Loaded {data_loaded} rows to dbo.src_dm_tracker')
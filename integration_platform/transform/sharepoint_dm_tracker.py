from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from integration_platform.pipelines.sharepoint_dm_tracker import SharepointDmTracker
import logging
import polars as pl
import pandas as pd
from io import BytesIO
from datetime import datetime
from zoneinfo import ZoneInfo

class Transform:
    def __init__(self, pipeline: SharepointDmTracker):
        self.pipeline = pipeline
        self.logger = logging.getLogger(f'{pipeline.pipeline_name}.TransformPhase3')
        pass

    #MARK: landing
    def landing(self, data_extract):
        data_transformed = {}
        df = pd.read_excel(BytesIO(data_extract), sheet_name='DMTracker ', header=1)
        df = df.iloc[44:].reset_index(drop=True)
        df = df[
            df['Mail Name'].notna() &
            df['Campaign'].notna() &
            df['TFN'].notna()
        ].copy()

        df['SpendMonth'] = (
            pd.to_datetime(df['Month'].astype(str) + ' 1 2026', format='%b %d %Y', errors='coerce')
            + pd.offsets.MonthEnd(0)
        )
        df = df[df['SpendMonth'].notna()].copy()

        grouped = (
            df.groupby(['SpendMonth', 'In-Home Start Date', 'Mail Name', 'Campaign', 'TFN'])
            .agg(TotalSpend=('Print Totals', 'sum'))
            .reset_index()
        )

        grouped['ProductGroup'] = grouped['Campaign'].apply(self._classify_product)
        grouped['LoadTimestamp'] = datetime.now(ZoneInfo('America/New_York'))
        grouped = grouped.rename(columns={
            'In-Home Start Date': 'InHomeStartDate',
            'Mail Name': 'MailName',
        })
        cols = ['SpendMonth', 'InHomeStartDate', 'MailName', 'Campaign', 'TFN',
                'TotalSpend', 'ProductGroup', 'LoadTimestamp']
        records = grouped[cols].to_dict('records')
        for row in records:
            row['TFN'] = self._format_phone_(row['TFN'])
            if pd.isnull(row['InHomeStartDate']):
                row['InHomeStartDate'] = None
        return records

    def _format_phone_(self, tfn):
        if not isinstance(tfn, str):
            tfn = str(tfn)
        if tfn[:2] == '1-':
            tfn = tfn[2:]
            bp = 'here'
        tfn = tfn.replace('-', '')
        return tfn



    def _classify_product(self, campaign: str) -> str:
        c = str(campaign).upper()
        if 'AIR' in c:
            return 'Air'
        if 'PSC' in c:
            return 'PSC'
        if 'SO LITE' in c or 'SOLITE' in c:
            return 'So Lite Scooter'
        if 'ZOOMER' in c:
            return 'Zoomer'
        if 'UPBED' in c:
            return 'Upbed'
        if 'UPWALKER' in c:
            return 'Upwalker'
        return 'Generic-Brand Page'


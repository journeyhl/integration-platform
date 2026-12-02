from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from integration_platform.pipelines.five9_call_log import Five9CallLog
import logging
import polars as pl

class Transform:
    def __init__(self, pipeline: Five9CallLog):
        self.pipeline = pipeline
        self.logger = logging.getLogger(f'{pipeline.pipeline_name}.Transform')
        pass
    
    def transform(self, data_extract: dict[str, pl.DataFrame]):
        five9_extract = data_extract['five9_extract']
        db_extract = data_extract['db_extract']
        formatted = five9_extract.with_columns(
            pl.col('CALL ID').cast(pl.String).alias('CallID'),
            pl.col('DATE').str.to_date('%Y/%m/%d').alias('Date'),
            pl.col('TIMESTAMP').str.to_datetime('%a, %d %b %Y %H:%M:%S').alias('Timestamp'),
            pl.col('CAMPAIGN').alias('Campaign'),
            pl.col('SKILL').alias('Skill'),
            pl.col('AGENT').alias('Agent'),
            pl.col('AGENT NAME').alias('AgentName'),
            pl.col('DISPOSITION').alias('Disposition'),
            pl.col('ANI').cast(pl.String).alias('ANI'),
            pl.col('CUSTOMER NAME').alias('CustomerName'),
            pl.col('CALL TIME').alias('CallDuration'),
            pl.col(name='BILL TIME (ROUNDED)').alias(name='BillDuration'),
            pl.col('IVR TIME').alias('IVRDuration'),
            pl.col('IVR PATH').alias('IVRPath'),
            pl.col('QUEUE WAIT TIME').alias('QueueWaitDuration'),
            pl.col('RING TIME').alias('RingDuration'),
            pl.col('TALK TIME').alias('TalkDuration'),
            pl.col('HOLD TIME').alias('HoldDuration'),
            pl.col('PARK TIME').alias('ParkDuration'),
            pl.col('AFTER CALL WORK TIME').alias('AfterCallWorkDuration'),
            pl.col('TRANSFERS').cast(pl.Int32()).alias('Transfers'),
            pl.col('CONFERENCES').cast(pl.Int32()).alias('Conferences'),
            pl.col('HOLDS').cast(pl.Int32()).alias('Holds'),
            pl.col('ABANDONED').cast(pl.Int32()).alias('Abandoned'),
            pl.col('RECORDINGS').cast(pl.String).alias('Recordings'),
        ).drop([
            'CALL ID',
            'DATE',
            'TIMESTAMP',
            'CAMPAIGN',
            'SKILL',
            'AGENT',
            'AGENT NAME',
            'DISPOSITION',
            # 'ANI',
            'CUSTOMER NAME',
            'CALL TIME',
            'BILL TIME (ROUNDED)',
            'IVR TIME',
            'IVR PATH',
            'QUEUE WAIT TIME',
            'RING TIME',
            'TALK TIME',
            'HOLD TIME',
            'PARK TIME',
            'AFTER CALL WORK TIME',
            'TRANSFERS',
            'CONFERENCES',
            'HOLDS',
            'ABANDONED',
            'RECORDINGS',
        ])
        bp = 'here'
        five9_transformed = formatted.to_dicts()
        return five9_transformed


    def filter(self, five9_transformed: list[dict], db_extract: list[dict]):
        bp = 'here'




















import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from integration_platform.pipelines import UCMI_HubspotCustomers, KlaviyoNewsletter, KlaviyoDataPush, KlaviyoWritebackHubspot
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


def run(function: str, interval_mins: int):
    interval_hours = interval_mins / 60
    hubspot = UCMI_HubspotCustomers(function=function, rapid_fire=True, rapid_fire_frequency_mins=interval_mins)
    hubspot.run()

    #contacts added to newsletter in last `interval_mins`
    klaviyo_to_db = KlaviyoNewsletter(function=function, is_newsletter=True)
    klaviyo_to_db.run()
    cutoff = (datetime.now(ZoneInfo('America/New_York')) - timedelta(hours=interval_hours)).strftime('%Y-%m-%dT%H:%M:%SZ')
    klaviyo_to_db.is_newsletter = False

    #contacts updated in last `interval_mins`
    klaviyo_to_db.filter_if_not_newsletter = f"filter=greater-than(updated,{cutoff})"
    klaviyo_to_db.ts_pipeline_start = datetime.now(ZoneInfo('America/New_York'))
    klaviyo_to_db._init_logging_()
    klaviyo_to_db.run()

    #contacts created in last `interval_mins`
    klaviyo_to_db.filter_if_not_newsletter = f"filter=greater-than(created,{cutoff})"
    klaviyo_to_db.ts_pipeline_start = datetime.now(ZoneInfo('America/New_York'))
    klaviyo_to_db._init_logging_()
    klaviyo_to_db.run()


    db_to_klaviyo = KlaviyoDataPush(function=function)
    db_to_klaviyo.run()

    hubspot_writeback = KlaviyoWritebackHubspot(function=function)
    hubspot_writeback.run()


def run_24h():
    fn = '.debug-klaviyo_hubspot_data_feed'
    hubspot = UCMI_HubspotCustomers(function=fn, rapid_fire=True, rapid_fire_frequency_mins=1440)
    hubspot.run()

    klaviyo_to_db = KlaviyoNewsletter(function=fn, is_newsletter=True)
    klaviyo_to_db.run()
    cutoff = (datetime.now(ZoneInfo('America/New_York')) - timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M:%SZ')
    klaviyo_to_db.is_newsletter = False
    klaviyo_to_db.filter_if_not_newsletter = f"filter=greater-than(updated,{cutoff})"
    klaviyo_to_db.ts_pipeline_start = datetime.now(ZoneInfo('America/New_York'))
    klaviyo_to_db._init_logging_()
    klaviyo_to_db.run()


    db_to_klaviyo = KlaviyoDataPush(function=fn)
    db_to_klaviyo.run()

    hubspot_writeback = KlaviyoWritebackHubspot(function='fn')
    hubspot_writeback.run()



run(function='debug', interval_mins=35)
# run_24h()
bp = 'here'

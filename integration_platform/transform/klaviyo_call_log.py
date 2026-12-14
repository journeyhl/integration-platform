from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from integration_platform.pipelines.klaviyo_call_log import KlaviyoCallLog
import logging
import polars as pl
from datetime import datetime
from datetime import date
from zoneinfo import ZoneInfo
import json
from typing import Literal
import copy
from urllib.parse import quote
from decimal import Decimal
class Transform:
    def __init__(self, pipeline: KlaviyoCallLog):
        self.pipeline = pipeline
        self.default_transformer = pipeline.default_transformer
        self.logger = logging.getLogger(f'{pipeline.pipeline_name}.Transform')
        self.date_formats = {}
        pass

    #MARK: landing
    def landing(self, data_extract: list[dict]):
        profiles = self._search_ids_(data_extract=data_extract)
        data_transformed = self._consolidate_duplicates_(customer_records=data_extract)
        return data_transformed

    def _search_ids_(self, data_extract):        
        ids = list(dict.fromkeys(row['ID'] for row in data_extract if id))
        filter_chunks = [
            'filter=' + quote('any(id,[' + ','.join(f'"{e}"' for e in ids[i:i+100]) + '])', safe='')
            for i in range(0, len(ids), 100)
        ]
        bp = 'here'
        self.pipeline.klaviyo


    #MARK: _consolidate_duplicates_
    def _consolidate_duplicates_(self, customer_records: list[dict]) -> list[dict]:
        emails = {}
        for record in customer_records:
            email = record.get('Email')
            if not email:
                continue
            if emails.get(email):
                bp = 'here'
                if record['CallOrder_RecentFirst'] == 1:
                    emails[email] = record
            else:
                emails[email] = record
        customer_records = [value for k, value in emails.items()]
        return customer_records
        # test = pl.DataFrame(payloads, infer_schema_length=None)

    #MARK: _get_klaviyo_profiles_
    def _get_klaviyo_profiles_(self, data_extract: list[dict], filter_chunks: list):
        total = len(data_extract)
        profile_extract = []
        profiles_by_email = {}
        self.logger.info('Beginning profile extraction')
        not_found = 0
        for n, chunk in enumerate(filter_chunks):
            profiles = self.pipeline.klaviyo.get_profiles(filter=chunk, log_prefix=f'chunk {n+1}/{len(filter_chunks)}: ')
            for p in profiles:
                email = (p.get('attributes') or {}).get('email')
                if email:
                    profiles_by_email.setdefault(email.lower(), p)
        for customer in data_extract:
            profile = profiles_by_email.get((customer['Email'] or '').lower())
            if profile:
                customer['Action'] = 'Update'
                customer['klaviyo_profile'] = copy.deepcopy(profile)
            else:
                customer['Action'] = 'Create'
                customer['klaviyo_profile'] = {}
                not_found += 1
            profile_extract.append(customer)
        self.logger.warning(f"{not_found} profiles weren't found and are set to be created.")
        return profile_extract


    #MARK: _format_payloads_
    def _format_payloads_(self, extract_w_profiles: list[dict]):
        ''':class:`~integration_platform.transform.klaviyo_data_push.Transform`.:meth:`~integration_platform.transform.klaviyo_data_push.Transform._format_payloads_`
        ---
        
        Formats the header level structure for the payload depending on if the profile should be created or updated, then passes to :meth:`~integration_platform.transform.klaviyo_data_push.Transform.__format_payload__` 
        
        Parameters
        ---
        :param (*list[dict]*) `extract_w_profiles`: list of dicts that was returned from :class:`~integration_platform.transform.klaviyo_data_push.Transform`.:meth:`~integration_platform.transform.klaviyo_data_push.Transform._get_klaviyo_profiles_`.
        
        Returns
        ---
        :return `customer_records` (list[dict]): list of dicts of customer data. Each dict contains **`action`**, **`payload`**, **`db`**, **`fields_added`** and **`fields_changed`**
        
        <hr>
        
        Sets
        ---
        - #### self.:attr:`~integration_platform.transform.klaviyo_data_push.Transform.current_customer_email`
        - #### self.:attr:`~integration_platform.transform.klaviyo_data_push.Transform.current_prefix`

        <hr>
        
        ## Upstream Calls (Methods/Functions Called by)
        
         ### :class:`~integration_platform.transform.klaviyo_data_push.Transform`.:meth:`~integration_platform.transform.klaviyo_data_push.Transform.landing`
        
          - Called **second** from :class:`~integration_platform.transform.klaviyo_data_push.Transform`.:meth:`~integration_platform.transform.klaviyo_data_push.Transform.landing`,  after look up of klaviyo profile
        
        ## Downstream Calls (Methods/Functions called)
        
         ### :class:`~integration_platform.transform.klaviyo_data_push.Transform`.:meth:`~integration_platform.transform.klaviyo_data_push.Transform.__format_payload__`
        
          - Does all the work of formatting the payload, determining what values should be sent and so on
        '''        
        customer_records = []
        total = len(extract_w_profiles)
        for i, customer in enumerate(extract_w_profiles):
            self.current_customer_email = customer['Email']
            self.current_prefix = f'{i+1}/{total}, {self.current_customer_email}: '
            if customer['Action'] == 'Create':
                payload = {
                    'data': {
                        'type': 'profile',
                        'attributes': {
                            'email': None,
                            'phone_number': None,
                            'location': {},
                            'properties': {}
                        }
                    }
                }
            else:
                payload = {'data': customer['klaviyo_profile']}
            customer_record = self.__format_payload__(action=customer['Action'], customer=customer, payload=payload)
            # customer_record['hubspot_response'] = customer['hubspot_profile']
            customer_records.append(customer_record)
        return customer_records

    #MARK: __format_payload__
    def __format_payload__(self, action: Literal['Update', 'Create'], customer: dict, payload: dict) -> dict:
        return {}



    #MARK: _add_profile_datapoint_
    def _add_profile_datapoint_(self, payload: dict, attr_or_prop: Literal['attributes', 'properties'], was_list: bool,  key: str, db_value, old_value):
        ''':class:`~integration_platform.transform.klaviyo_data_push.Transform`.:meth:`~integration_platform.transform.klaviyo_data_push.Transform._add_profile_datapoint_`
        ---
        
        Given the klaviyo profile payload, **`payload`**, the subdict within the payload that will be 
        updated ,**`attr_or_prop`**, whether or not the value is a list, **`was_list`**, the key, **`key`**, and the actual value to
        change to, **`db_value`**, add the key and new value to payload
        
        Parameters
        ---
        :param (*dict*) `payload`: payload to be sent to klaviyo
        :param (*Literal['attributes', 'properties']*) `attr_or_prop`: `attributes` or `properties` portion of profile payload
        :param (*bool*) `was_list`: was this value a list in the data pull from klaviyo? If yes, we'll need to make sure its a list when we send again
        :param (*str*) `key`: the property's id in klaviyo
        :param  `db_value`: value from db that we will be sending to klaviyo
        :param  `old_value`: value changing from. Only used for logging output and tracking
        
        Returns
        ---
        :return `variablename` (dict): `payload` with added key and value
        
        <hr>
        
        ## Upstream Calls (Methods/Functions Called by)
        
         ### :class:`~integration_platform.transform.klaviyo_data_push.Transform`.:meth:`~integration_platform.transform.klaviyo_data_push.Transform._compare_attr_prop_`
        '''
        self.logger.info(f'{self.current_prefix}{key}: Updating from {old_value if old_value and old_value != '' else 'blank'} to {db_value}')
        if isinstance(db_value, Decimal):
            db_value = float(db_value)
        # self._updated.append({f'{attr_or_prop}.{key}': {'old': old_value, 'new': db_value}})
        if attr_or_prop == 'properties':
            payload['data']['attributes']['properties'][key] = [db_value] if was_list else db_value
        else:
            payload['data']['attributes'][key] = [db_value] if was_list else db_value
        return payload

        


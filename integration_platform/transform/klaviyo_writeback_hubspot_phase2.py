from __future__ import annotations
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from integration_platform.pipelines.klaviyo_writeback_hubspot import KlaviyoWritebackHubspot
import logging
import polars as pl
from datetime import datetime
from integration_platform.config.klaviyo_hubspot_map import state_map, reversed_state_map

class TransformPhase2:
    def __init__(self, pipeline: KlaviyoWritebackHubspot):
        ''':class:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2`
        ---
        
        This transformation phase compares the values found from the contact record in Klaviyo to the one found in Hubspot
        
        
        Parameters
        ---
        :param (*KlaviyoWritebackHubspot*) `pipeline`: parent pipeline
        
        Returns
        ---
        :return `final_contacts_needing_update` (dict): _description_
        :return `no_update` (list): _description_
        
        <hr>
        
        Sets
        ---
        - self.`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2.pipeline`
        - self.`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2.logger`
        '''        
        self.pipeline = pipeline
        self.logger = logging.getLogger(f'{pipeline.pipeline_name}.TransformPhase2')
        pass

    #MARK: landing
    def landing(self, data_transformed: list):
        no_update = []
        self.prelim_contacts_needing_update = {}
        total = len(data_transformed)
        for i, contact in enumerate(data_transformed):
            self.prefix = f'{i+1}/{total} ({contact['db']['Email']}): '
            self._filter_no_updates_(contact)
        total = len(self.prelim_contacts_needing_update)
        bp = 'here'
        final_contacts_needing_update = {}
        for i, (hubspot_id, change_list) in enumerate(self.prelim_contacts_needing_update.items()):
            self.prefix = f'{i+1}/{total}, {hubspot_id}: '
            change_list = self._split_dual_keys_(values=change_list)
            change_list = self.comparer(values=change_list)
            change_list = self._format_for_hubspot_(values=change_list)
            if change_list != []:
                final_contacts_needing_update[hubspot_id] = change_list
            else: 
                no_update.append({'RecordID': hubspot_id, 'Payload': None})
            bp = 'here'
        bp = 'here'
        return final_contacts_needing_update, no_update

    #MARK: _filter_no_updates_
    def _filter_no_updates_(self, contact: dict):
        ''':class:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2`.:meth:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2._filter_no_updates_`
        ---
        
        Filters out any properties that we can immediately determine to not need an update
        
        Parameters
        ---
        :param (*dict*) `contact`: contact dict containing data from hubspot, klaviyo, database and the values that are differing

        <hr>
        
        Sets
        ---
        :attr:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2.prelim_contacts_needing_update`
        
        <hr>
        
        ## Upstream Calls (Methods/Functions Called by)
        
         ### :class:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2`.:meth:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2.landing`
        '''        
        updates = []
        if contact['hubspot'] == {} or not contact.get('diffs'):
            return
        for key, properties in contact['diffs'].items():
            bp = 'here'
            for prop_key, update_status in properties.items():
                bp = 'here'
                if update_status == {}:
                    continue
                if update_status['update_hubspot'] == False:
                    self.logger.info(f'{self.prefix}{key}.{prop_key}, No update needed')
                    continue
                if update_status['hubspot_key'] in self.pipeline.read_only:
                    self.logger.info(f'{update_status['hubspot_key']} is read only, skipping')
                    continue
                updates.append(update_status)
                bp ='here'
        self.prelim_contacts_needing_update[contact['hubspot']['id']] = updates

    #MARK: comparer
    def comparer(self, values):
        ''':class:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2`.:meth:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2.comparer`
        ---
        
        For each contact, this method compares each value found in the response from klaviyo to the one from hubspot.<br>If they are the same, the contact is skipped and will not be updated<br>If they differ, that property and the value from Klaviyo will be added to the payload sent to hubspot to update the contact
        
        Parameters
        ---
        :param (*_type_*) `values`: preliminary list of values to be updated for each contact. Each list entry is a dict containing the klaviyo value & key, hubspot value & key and whether or not the preliminary check determined if it may need an update
        
        Returns
        ---
        :return `values_to_update` (_type_): list of dicts (same format as entries in values) containing data for properties to update in hubspot
        
        <hr>
        
        Sets
        ---
        - #### ____replace_with_class_level_variable_pls____
        
        <hr>
        
        ## Upstream Calls (Methods/Functions Called by)
        
         ### :class:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2`.:meth:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2.landing`
        
          - Orchestrator method for class
        
        ## Downstream Calls (Methods/Functions called)
        
         ### :class:`~integration_platform.helpers.klaviyo_api_helper.KlaviyoAPIHelper`.:meth:`~integration_platform.helpers.klaviyo_api_helper.KlaviyoAPIHelper.__parse_and_compare_dates__`
        
          - Parses date strings from klaviyo to datetime so that we may compare them against other datetime values
        
         ### :class:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2`.:meth:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2._compare_zip_codes`
           
          - Compares zip code values. If the first 5 digits match, don't update hubspot
        
         ### :class:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2`.:meth:`~integration_platform.transform.klaviyo_writeback_hubspot_phase2.TransformPhase2._compare_strings_`
           
          - Compares standard string values
        '''        
        total_vals = len(values)
        record_prefix = self.prefix
        no_key = []
        for i, value in enumerate(values):
            self.prefix = f'{record_prefix}, ({i+1}/{total_vals} props): '
            self.current_value = value
            bp = 'here'
            v_hubspot = value['hubspot']
            v_klaviyo = value['klaviyo'] if 'date' not in value['klaviyo_key'].lower() else self.pipeline.klaviyo.helper.__parse_and_compare_dates__(klaviyo_date=value['klaviyo'])
            if not value['hubspot_key']:
                value['update_hubspot'] = False
                no_key.append(value)
                bp = 'here'
            elif v_klaviyo == None:
                value['update_hubspot'] = False
            elif value['hubspot_key'] in['phone', 'id'] or value['klaviyo_key'] == 'phone_number':
                value['update_hubspot'] = False
                continue
            elif value['klaviyo_key'] == 'zip' and value['hubspot_key'] in ['shipping_zip', 'billing_zip']:
                value['update_hubspot'] = self._compare_zip_codes(zip_hs=v_hubspot, zip_klaviyo=v_klaviyo)
            elif isinstance(v_klaviyo, str) and isinstance(v_hubspot, str):
                value['update_hubspot'] = self._compare_strings_(v_hubspot=v_hubspot, v_klaviyo=v_klaviyo)
                bp = 'here'
            elif not v_hubspot:
                self.logger.warning(f'{self.prefix}No value found in Hubspot {value['hubspot_key']} property, updating to {v_klaviyo}')
            bp = 'here'
            value['klaviyo'] = v_klaviyo
        values_to_update = [val for val in values if val['update_hubspot']]
        self.logger.info(f'{total_vals} -> {len(values_to_update)} values to update. Any trimmed did not have a hubspot key or were equal, but as different data types (str & date, etc)')
        bp = 'here'
        return values_to_update


    #MARK: _compare_strings_
    def _compare_strings_(self, v_hubspot: str, v_klaviyo: str):
        self.logger.info(f'{self.prefix}Comparing Klaviyo {self.current_value['klaviyo_key']} to Hubspot {self.current_value['hubspot']}')
        hs = self.pipeline.default_transformer.clean_string(string=v_hubspot) or ''
        k = self.pipeline.default_transformer.clean_string(v_klaviyo) or ''
        if k == '' and hs != '':
            return False
        if hs.lower() == k.lower():
            self.logger.info(f'{self.prefix}No {self.current_value['hubspot_key']} update needed')
            return False
        self.logger.warning(f'{self.prefix}Updating Hubspot {self.current_value['hubspot']} from {hs} to {k}')
        return True


    #MARK: _compare_zip_codes
    def _compare_zip_codes(self, zip_hs, zip_klaviyo):
        self.logger.info(f'{self.prefix}Comparing zipcodes...')
        bp = 'here'
        if zip_hs == None:
            self.logger.warning(f'{self.prefix}Updating Hubspot zipcode from {zip_hs} to {zip_klaviyo}')
            return True
        if zip_klaviyo == None:
            return False
        if len(zip_hs) != len(zip_klaviyo):
            if zip_hs[:5] != zip_klaviyo[:5]:
                self.logger.warning(f'{self.prefix}Updating Hubspot zipcode from {zip_hs} to {zip_klaviyo}')
                return True
            self.logger.info(f'{self.prefix}No zipcode update needed')
            return False 
        hs = self.pipeline.default_transformer.clean_string(string=zip_hs) or ''
        k = self.pipeline.default_transformer.clean_string(zip_klaviyo) or ''
        if hs == k:
            self.logger.info(f'{self.prefix}No zipcode update needed')
            return False
        self.logger.warning(f'{self.prefix}Updating hubspot zipcode from {zip_hs} to {zip_klaviyo}')
        return True


    def _split_dual_keys_(self, values):
        new_values = []
        for value in values:
            if value['hubspot_key'] and '//' in value['hubspot_key']:
                local_splits = [
                    {
                        **value,
                        'hubspot_key': key
                    }
                    for key in value['hubspot_key'].split('//')
                ]
                self.logger.warning(f'Split {value['hubspot_key']} to two entries: {', '.join(value['hubspot_key'].split('//'))}')
                for splitv in local_splits:
                    if splitv['hubspot_key'] in ['shipping_state', 'billing_state']:
                        state = self._format_states_(value=splitv)
                        if not state:
                            continue
                        splitv['klaviyo'] = state
                        bp = 'here'

                    if splitv['klaviyo'] and splitv['hubspot']:
                        if splitv['klaviyo'].lower() == splitv['hubspot'].lower():
                            continue
                        elif splitv['klaviyo'].lower() in splitv['hubspot']:
                            continue
                        else:
                            new_values.append(splitv)
                    elif splitv['klaviyo'] and not splitv['hubspot']:
                        new_values.append(splitv)
                    else:
                        continue
            else:
                new_values.append(value)
        bp = 'here'
        return new_values

    def _format_for_hubspot_(self, values):
        fmt_values = []
        contact_outside_of_us = False
        for value in values:
            k = value['klaviyo']
            if isinstance(k, datetime):
                value['klaviyo'] = k.strftime('%Y-%m-%d') if value['hubspot_key'].lower() in self.pipeline.date_types else str(int(k.timestamp()))
            elif isinstance(k, bool):
                value['klaviyo'] = 'true' if k else 'false'
            elif value['hubspot_key'] in ['hubspot_owner_id', 'favorite_features', 'call_disposition']:
                continue
            elif value['hubspot_key'] in ['phone_option', 'email_option']:
                if value['klaviyo'] == 'Opt-In':
                    value['klaviyo'] = True
                elif value['Klaviyo'] == 'Opt-Out':
                    value['klaviyo'] = False
                else:
                    continue
            elif isinstance(k, (int, float)):
                value['klaviyo'] = str(k)
            elif isinstance(k, str):
                if value['hubspot_key'] in ['shipping_state', 'billing_state']:
                    state = self._format_states_(value=value)
                    if not state: 
                        continue 
                    value['klaviyo'] = state
                elif value['hubspot_key'] in ['hs_lead_status']:
                    value['klaviyo'] = value['klaviyo'].upper()
            elif isinstance(k, list):
                value['klaviyo'] = ','.join(k)
            else:
                bp = 'here'
            fmt_values.append(value)
        return fmt_values

    def _format_states_(self, value):
        if not value['klaviyo']:
            self.logger.info(f'No {value['klaviyo_key']} value, skipping')
            return None
        full_name = state_map.get(value['klaviyo'].upper())
        second_check = reversed_state_map.get(value['klaviyo'].lower())

        if len(value['klaviyo']) == 2:
            if full_name:
                return full_name.upper()
            else:
                return None
        else:
            if second_check:
                return value['klaviyo'].upper()
            else: 
                return None

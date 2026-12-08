from __future__ import annotations
from typing import TYPE_CHECKING,  Any, Iterator
if TYPE_CHECKING:
    from integration_platform.pipelines import HubspotSnapshot, HubSpotProperties, HubspotContacts, HubspotCompanyRevenue, HubspotPropertyUpdate, HubspotLeadsToDbc, UCMI_HubspotCustomers, B2BZipCodes, KlaviyoWritebackHubspot
    from integration_platform.pipelines.archive.ucmi_hubspot_excel import UCMI_HubspotCustomersExcel
from integration_platform.config.settings import HUBSPOT
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
import requests
import logging
import time
from typing import Literal


class HubSpotAPI:
    def __init__(self, pipeline: HubspotSnapshot | HubSpotProperties | HubspotContacts | HubspotCompanyRevenue | HubspotPropertyUpdate | HubspotLeadsToDbc | UCMI_HubspotCustomers | B2BZipCodes | UCMI_HubspotCustomersExcel | KlaviyoWritebackHubspot | str):
        self.pipeline = pipeline
        if type(pipeline) == str:
            self.logger = logging.getLogger(f'{pipeline}.HubSpotAPI')
            self.default_transformer = None
        else:
            self.logger = logging.getLogger(f'{pipeline.pipeline_name}.HubSpotAPI') #type: ignore
        self.base_url = 'https://api.hubapi.com'
        self.session = self._set_session_()
        self.calls = 0
        self.lists = f'/crm/v3/lists'
        self.contact_property_str = 'firstname,lastname,lead_source,email,phone,emailaddress,keycode,product,adddate,createdate,notes_last_updated,hubspot_owner_id,call_summary,hs_lead_status,hs_marketable_status,lead_source_date,intents_during_call,toll_free__,bps,unitsperorder,totalorders,revenueperorder,totalunits,revenue,last_five9_call_disposition,last_five9_call_at,acumatica_product_list,who_is_the_chair_for,notes_last_contacted,notes_next_activity_date,num_contacted_notes,hs_analytics_source,hs_latest_source,date_and_time_added_to_outbound_list,lead_grade,date_added_to_outbound_list,budget_range,created_on_weekend,kustomer_id,sold,date_became_the_warm_lead'
        self.contact_properties_v2 = 'firstname,lastname,lead_source,email,phone,emailaddress,keycode,product,adddate,createdate,notes_last_updated,hubspot_owner_id,call_summary,hs_lead_status,hs_marketable_status,lead_source_date,intents_during_call,toll_free__,bps,unitsperorder,totalorders,revenueperorder,totalunits,revenue,last_five9_call_disposition,last_five9_call_at,acumatica_product_list,who_is_the_chair_for,notes_last_contacted,notes_next_activity_date,num_contacted_notes,hs_analytics_source,hs_latest_source,date_and_time_added_to_outbound_list,lead_grade,date_added_to_outbound_list,budget_range,created_on_weekend,kustomer_id,sold,date_became_the_warm_lead,s_call_summary,hs_createdate,hs_lastmodifieddate,acumatica_order_number_s_,acumatica_product_name,ai_agent,ai_weekly_review__contact_count,ai_weekly_review__generated_at,ai_weekly_review__html,ai_weekly_review__text,b2b_contact,billing_address,billing_city,billing_state,billing_zip,call_disposition,call_dispositions___five9,call_summary,call_transcript,company,contact_url_hs,country,createdate,date_became_the_dnc_lead_status,date_became_the_lead_exhausted_lead_status,date_became_the_new_lead_status,date_became_the_open_lead_lead_status,date_became_the_outbound_lead_status,date_became_the_reserved_lead_status,date_became_the_sold_lead_status,date_became_the_unqualified_lead_status,do_not_call,email_collection,email_option,first_conversion_date,first_conversion_event_name,firstname,hs_analytics_last_touch_converting_campaign,hs_analytics_num_page_views,hs_analytics_num_visits,hs_current_customer,hs_email_click,hs_email_delivered,hs_email_first_open_date,hs_email_last_send_date,hs_email_open,hs_email_optout,hs_email_optout_5436276,hs_email_optout_62421282,hs_email_optout_7434690,hs_email_optout_768616824,hs_email_replied,hs_email_sends_since_last_engagement,hs_emailconfirmationstatus,hs_lead_status,hs_linkedin_click_id,hs_marketable_status,hs_v2_date_entered_current_stage,hubspot_owner_id,inbound_call_disposition,intents_during_call,ip__ecomm_bridge__ecomm_synced,ip__ecomm_bridge__source_store_id,ip__shopify__accepts_marketing,ip__shopify__shopify_created_at,ip__shopify__verified_email,ip_country_code,ip_state,kustomer_id,kustomer_last_sync,kustomer_sync_error,kustomer_sync_needed,kustomer_sync_status,lastmodifieddate,lastname,lead_source,lead_source_date,notes_last_contacted,notes_last_updated,phone,recent_conversion_date,recent_conversion_event_name,shipping_address,shipping_city,shipping_state,shipping_zip,status,unsubscribe_to_mail,hs_createdate,hs_lastmodifieddate,hs_last_activity_date,hs_lead_source,hs_v2_date_entered_current_stage,hs_createdate,hs_lastmodifieddate,hs_task_last_contact_outreach,email_option,email_last_updated_by,email_last_updated_on_date,dfs_lead,phone_option,hs_merged_object_ids'
        self.errors = []
        self.prefix = ''
        if type(pipeline).__name__ == 'HubspotSnapshot':
            self._get_deal_pipelines_()
            self._get_owners_()
            self._set_snapshot_windows_()

    def _set_session_(self):        
        session = requests.Session()
        session.headers.update({
            'Authorization': f'Bearer {HUBSPOT["access_token"]}',
            'Content-Type': 'application/json',
        })
        return session
    
    #MARK: _request_
    def _request_(self, method: str, path: str, path_as_url: bool = False, log_label: str = '', **kwargs) -> dict[str, Any]:
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI._request_`
        ---

        Method that actually hits the HubSpot api with the method and args passed

        Parameters
        ---
        :param (*str*) `method`: API Method to perform
        :param (*str*) `path`: API endpoint

        <hr>

        Returns
        ---
        :return `response` (dict[str, Any]): Response from HubSpot API

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_list_with_membership`

          - Sends API call to retrieve list details and membership

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_contact_by_id`

          - Sends API call to retrieve contact details

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_properties`

          - Get all distinct properties

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search`

          - Search for the entity specified in the parameters passed

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.retrieve_companies`

          - Sends API call to search for companies

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_company_primary_contact`

          - Sends API calls to retrieve primary contact associations and each contact's details

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI._get_owners_`

          - Gets distinct owners

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI._get_deal_pipelines_`

          - Get each different deal pipeline
        '''
        url = f'{self.base_url}{path}' if not path_as_url else path
        if log_label == '':
            log_label = path
        backoff = [1, 2, 4, 8, 16]
        last_status: int | None = None
        for attempt in range(5):
            self.logger.info(f'{self.prefix}Sending {method} request to {log_label}')
            try:
                response = self.session.request(method, url, timeout=30, **kwargs)
            except:
                self.session = self._set_session_()
                response = self.session.request(method, url, timeout=30, **kwargs)
                bp = 'here'
            self.calls += 1
            last_status = response.status_code
            if response.status_code == 429:
                retry_after = int(response.headers.get('Retry-After', 10))
                self.logger.warning(
                    f'{self.prefix}[RATE]  429 on {method} {log_label}; sleeping {retry_after}s '
                    f'(attempt {attempt + 1}/5).'
                )
                time.sleep(retry_after)
                continue
            if 500 <= response.status_code < 600:
                delay = backoff[attempt]
                self.logger.warning(
                    f'{self.prefix}[5XX]   {response.status_code} on {method} {log_label}; '
                    f'sleeping {delay}s (attempt {attempt + 1}/5).'
                )
                time.sleep(delay)
                continue
            try:
                response.raise_for_status()
            except:
                return {}
            jresponse = response.json()
            self.logger.info(f'{self.prefix}Successfully parsed response from {log_label}')
            return jresponse
        self.logger.error(f'{self.prefix}Error! {method} request to {log_label} failed after five retries...{last_status}')
        return {}


    #MARK: get_list_with_membership_details
    def get_list_with_membership_details(self, list_id: int, object_type: str, limit: int=250, props: str = '', associations: str = '', object_data: dict = {}):
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_list_with_membership_details`
        ---
        
        Once complete, should be used in place of :meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_list_with_membership_contact_details`.

        Gets a hubspot list, all of its members and the details of those members
        
        Parameters
        ---
        :param (*int*) `list_id`: ID of hubspot list
        :param (*str*) `object_type`: ObjectType of hubspot entity
        
                
           ### ***Optional***
        :param (*str = ''*) `limit`: Limit of records to return
        :param (*str = ''*) `props`: Properties to return from each individual member of list
        :param (*str = ''*) `associations`: Properties to return from each individual member of list
        :param (*str = ''*) `object_data`: ObjectType 
        
        Returns
        ---
        
        <hr>
        
        ## Upstream Calls (Methods/Functions Called by)
        
         ### _______replace_me_______
        
          - Description
        
         ### _______replace_me_______
           
          - Description
        
        ## Downstream Calls (Methods/Functions called)
        
         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_list_with_membership`
        
          - Gets List and all its members(rows)
        
         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_object_by_id`
           
          - For each member(row), get its properties and associations
        '''
        list_data = self.get_list_with_membership(list_id, limit=limit)
        list_members = list_data['rows']
        rowlen = len(list_members)
        detailed_rows = []
        extracted_timestamp = datetime.now(ZoneInfo('America/New_York'))
        props = self.contact_property_str if props == '' else props
        for i, (id, data) in enumerate(list_members.items()):
            if i > 30:
                break
            self.prefix = f'{list_data['name']}, {i+1}/{rowlen}: '
            self.logger.info(f'{self.prefix}Retrieving details for {id}')
            member_details = self.get_object_by_id(object_id=id, object_type=object_type, props=props, associations=associations)
            data = {**member_details, 'membershipTimestamp': data['membershipTimestamp']}
            detailed_rows.append(data)
        list_data['detailed_rows'] = detailed_rows
        list_data['timestamp_extract'] = extracted_timestamp
        self.logger.info(f'{list_data['name']} parsed successfully, {len(list_data['detailed_rows'])} rows returned')
        return list_data



    #MARK: get_contact_owners
    def get_contact_owners(self):
        url = "https://api.hubapi.com/crm/v3/owners?limit=100&archived=false"
        after: str | None = None
        rows = {}
        while True:
            params: dict[str, Any] = {'limit': 100}
            if after:
                params['after'] = after
            data = self._request_('GET', url, params=params, path_as_url=True)
            users = data['results']
            
            for row in data.get('results', []):
                bp = 'here'
                if rows.get(row['id']) == None:
                    rows[row['id']] = row
            after = data.get('paging', {}).get('next', {}).get('after')
            if not after:
                break
        return rows

    #MARK: get_list_with_membership
    def get_list_with_membership(self, list_id: int, limit: int = 250):
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_list_with_membership`
        ---

        Given a list id, get that list's details and membership(rows)

        Parameters
        ---
        :param (*int*) `list_id`: HubSpotID of list

           ### ***Optional***
        :param (*int = 250*) `limit`: Number of membership records to retrieve per page

        <hr>

        Returns
        ---
        :return `list_data` (dict): Dict of data regarding Hubspot List, including membership of list

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_list_with_membership_contact_details`

          - Retrieves list data and membership before enriching each member with contact details

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI._request_`

          - Sends API call
        '''
        self.logger.info(f"Retrieving list {list_id}'s information and members")
        list_information = self._request_('get', f'{self.lists}/{list_id}')
        self.logger.info(f'List {list_id} resolved to {list_information['list']['name']}')
        path_to_row_data = f'{self.lists}/{list_id}/memberships?limit={limit}'
        after: str | None = None
        rows = {}
        while True:
            self.prefix = f'{list_information['list']['name']}, {len(rows)}/{list_information['list']['size']}: '
            params: dict[str, Any] = {'limit': limit}
            if after:
                params['after'] = after
            data = self._request_('GET', path_to_row_data, params=params)
            for row in data.get('results', []):
                bp = 'here'
                if rows.get(row['recordId']) == None:
                    rows[row['recordId']] = row
            after = data.get('paging', {}).get('next', {}).get('after')
            if not after:
                break
        self.logger.info(f'{self.prefix}{len(rows)} rows extracted')
        list_data = {
            **list_information['list'],
            'rows': rows 
        }
        self.logger.info(f'{list_data['name']} has {list_data['size']} rows')
        return list_data

    #MARK: get_contact_by_id
    def get_contact_by_id(self, contact_id: int, properties: str = 'firstname,lastname,email,phone,name'):
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_contact_by_id`
        ---

        Given a Hubspot ContactID, retrieve contact details, including the properties passed

        Parameters
        ---
        :param (*int*) `contact_id`: Hubspot ContactID

           ### ***Optional***
        :param (*str = 'firstname,lastname,email,phone,name'*) `properties`: Additional HubSpot contact properties to retrieve; appended to the base firstname,lastname,email,phone,name set

        <hr>

        Returns
        ---
        :return `contact_details` (dict): Response from HubSpot containing details corresponding to the passed contact_id value

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_list_with_membership_contact_details`

          - Retrieves contact details for each list member

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI._request_`

          - Sends API call
        '''
        if properties != 'firstname,lastname,email,phone,name':
            properties = 'firstname,lastname,email,phone,name,' + properties
        contact_details = self._request_(method='GET', path=f'/crm/v3/objects/contacts/{contact_id}', params={'properties': properties})
        return contact_details


    def get_object_by_id(self, object_id: int, object_type: str, object_data: dict = {}, props: str = 'firstname,lastname,email,phone,name', associations: str = ''):
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_object_by_id`
        ---
        
        Given a hubspot's object_id, retrieve its details, including the properties passed.

        Use in place of get_contact_by_id. Same functionality, but covers more object types 
        
        Parameters
        ---
        :param (*int*) `object_id`: Hubspot object id (contact_id, company_id, etc)
        :param (*str*) `object_type`: Object type (contact, company, etc)
        
                
           ### ***Optional***
        :param (*str = ''*) `log_prefix`: String to prepend to any logger outputs. Usually used when iterating, like `'keyvalue1, 1/150: '`, `'keyvalue2, 2/150: '` and so on 
        
        Returns
        ---
        :return `variablename` (_type_): _description_
        
        <hr>
        
        Sets
        ---
        - #### ____replace_with_class_level_variable_pls____
        
        <hr>
        
        ## Upstream Calls (Methods/Functions Called by)
        
         ### _______replace_me_______
        
          - Description
        
         ### _______replace_me_______
           
          - Description
        
        ## Downstream Calls (Methods/Functions called)
        
         ### _______replace_me_______
        
          - Description
        
         ### _______replace_me_______
           
          - Description
        '''        
        if props != 'firstname,lastname,email,phone,name' + object_type == 'contacts':
            props = 'firstname,lastname,email,phone,name,' + props
        path = f'/crm/v3/objects/{object_type}/{object_id}'
        params = {
            'properties': props
        }
        if associations != '':
            params['associations'] = associations
        object_details = self._request_(method='GET', path=path, params=params)
        if associations != '':
            object_details['associations'] = self._handle_object_associations_(object_details=object_details)
        return object_details


    def _handle_object_associations_(self, object_details: dict):
        bp = 'here'
        associations = []
        next_page: str | None = None
        total = 0
        if not object_details.get('associations'):
            return []
        for assoc_type, data in object_details['associations'].items():
            a_type = data['results'][0]['type']
            associations.extend([
                { 
                    'Type':  r['type'],
                    'Parent': self.pipeline.default_transformer.string_to_int(object_details['id']), #type: ignore
                    'Child': self.pipeline.default_transformer.string_to_int(object_details['id']), #type: ignore
                } 
                for r in data['results']
            ])
            while True:
                next_page = data.get('paging', {}).get('next', {}).get('link')
                if next_page:
                    data = self._request_(method='get', path=data['paging']['next']['link'], path_as_url=True, log_label='associations endpoint')
                else:
                    bp = 'here'
                for row in data.get('results', []):
                    bp = 'here'
                    associations.append(
                        {
                            'Type': row['type'],
                            'Parent': self.pipeline.default_transformer.string_to_int(object_details['id']), #type: ignore
                            'Child': self.pipeline.default_transformer.string_to_int(row['id']), #type: ignore
                        } 
                    )
                    total += 1    
                if not next_page:
                    break
                self.logger.info(f'{len(associations)} rows extracted')
        bp = 'here'
        return associations
























    
    #MARK: get_properties
    def get_properties(self, object_type: str, property_name: str = '', object_type_name: str = '') -> list[dict]:
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_properties`
        ---

        Method that drives the extraction of HubSpot properties from the **object_type** passed as a parameter

        Parameters
        ---
        :param (*str*) `object_type`: Hubspot Object Type to retrieve properties for (calls, contacts, emails, meetings, etc...)

           ### ***Optional***
        :param (*str = ''*) `property_name`: If provided, filters the results down to only the property matching this name
        :param (*str = ''*) `object_type_name`: Use when getting territories and zip_codes properties, otherwise dont pass
        
        <hr>

        Returns
        ---
        :return `results` (list[dict]): list of properties belonging to the specified object_type

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.pipelines.hubspot_properties.HubSpotProperties`.:meth:`~integration_platform.pipelines.hubspot_properties.HubSpotProperties.extract`

          - Retrieves properties for contacts, calls, emails, meetings, tasks and leads

         ### :class:`~integration_platform.pipelines.hubspot_property_update.HubspotPropertyUpdate`.:meth:`~integration_platform.pipelines.hubspot_property_update.HubspotPropertyUpdate.extract`

          - Retrieves the acumatica_product_list property for contacts

         ### :class:`~integration_platform.pipelines.hubspot_contacts.HubspotContacts`.:meth:`~integration_platform.pipelines.hubspot_contacts.HubspotContacts.extract`

          - Retrieves contact properties used to build the search request

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI._request_`

          - Method that hits the HubSpot API at the endpoint we pass
        '''
        data = self._request_('GET', f'/crm/v3/properties/{object_type}')
        results = data.get('results', [])
        if property_name != '':
            results = [r for r in results if r['name'] == property_name]
            return results
        for result in results:
            result['ObjectType'] = object_type
            result['otName'] = object_type if object_type_name == '' else object_type_name
        bp = 'here'
        return results


    
    #MARK: search
    def search(self, object_type: str, filter_groups: list[dict], properties: list[str], query: str = '', limit: int = 100) -> Iterator[dict]:
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search`
        ---

        Method that orchestrates how the request payload to the HubSpot API is actually delivered

        Parameters
        ---
        :param (*str*) `object_type`: Type of object that we are searching for (deals, calls, emails, meetings, etc)
        :param (*list[dict]*) `filter_groups`: How filtering of records should be performed
        :param (*list[str]*) `properties`: Additional properties that should be included in the response from API

           ### ***Optional***
        :param (*str = ''*) `query`: Value to search for in hubspot
        :param (*int = 100*) `limit`: Limit of records to return per page

        <hr>

        Returns
        ---
        :return `record` (Iterator[dict]): Yields each record found matching the search criteria, paging through HubSpot's /search results until exhausted

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_deals`

          - Used to search deals

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_activities`

          - Used to search calls, emails, meetings, tasks

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_new_contacts`

          - Used to search for newly created contacts

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_contacts`

          - Used to search contacts

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_by_phone`

          - Used to search for a record by phone number

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI._request_`

          - Method that goes out and hits the Hubspot API
        '''
        path = f'/crm/v3/objects/{object_type}/search'
        after: str | None = None
        total = 0
        results = []
        while True:
            body: dict[str, Any] = {
                'filterGroups': filter_groups,
                'properties': properties,
                'limit': limit,
            }
            if query != '':
                body['query'] = query
            if after:
                body['after'] = after
            data = self._request_('POST', path, json=body)
            if data == {}:
                self.logger.info(f'No records found!')
                return
            full_total = data['total']
            if total == 0:
                self.logger.info(f'{full_total} records found')
            for record in data.get('results', []):
                yield record
                results.append(record)
                total += 1                
                if full_total and total % max(1, full_total // 10) == 0:
                    self.logger.info(f'{total} records extracted')
            after = data.get('paging', {}).get('next', {}).get('after')
            if not after:
                break
            if total >= 10_000:
                # HubSpot /search caps at 10k results — caller must narrow the filter.
                self.logger.error(
                    f'[CAP]   /search on {object_type} reached 10k cap; '
                    f'narrow the date range and re-query. Stopping pagination.'
                )
                break
            bp = 'here'
        bp = 'here'

    
    #MARK: search_deals
    def search_deals(self) -> list[dict]:
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_deals`
        ---

        Searches HubSpot for B2B deals: open deals created within the last two years, plus deals closed (won or lost) since the start of the current fiscal year

        Returns
        ---
        :return `deals` (list[dict]): list of deals returned from Hubspot API

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.pipelines.hubspot_snapshot.HubspotSnapshot`.:meth:`~integration_platform.pipelines.hubspot_snapshot.HubspotSnapshot.extract`

          - deals -> data_extract['deals'] in HubspotSnapshot pipeline execution

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search`

          - Orchestrates how the deal search payload will be delivered to Hubspot API
        '''
        now = datetime.now(timezone.utc)
        two_years_ago_ms = str(int((now - timedelta(days=730)).timestamp() * 1000))

        filter_groups = [
            {
                "filters": [
                    {"propertyName": "pipeline",   "operator": "EQ",     "value": self.b2b_pipeline['id']},
                    {"propertyName": "createdate", "operator": "GTE",    "value": two_years_ago_ms},
                    {"propertyName": "dealstage",  "operator": "NOT_IN", "values": [self.b2b_closed_won['id'], self.b2b_closed_lost['id']]},
                ]
            },
            {
                "filters": [
                    {"propertyName": "pipeline",   "operator": "EQ",  "value": self.b2b_pipeline['id']},
                    {"propertyName": "createdate", "operator": "GTE", "value": self.fiscal_year_start_ms},
                    {"propertyName": "dealstage",  "operator": "IN",  "values": [self.b2b_closed_won['id'], self.b2b_closed_lost['id']]},
                ]
            },
        ]

        properties = [
            "dealname", "dealstage", "dealtype", "hubspot_owner_id", "createdate",
            "product", "amount", "closedate", "hs_last_activity_date", "notes_last_updated",
            "hs_deal_is_stalled", "closed_lost_reason", "primary_competitor",
            "lead_source", "order_number", 'hs_lead_status', 'inbound_call_disposition'
        ]

        seen: set[str] = set()
        deals: list[dict] = []
        deal_result = self.search('deals', filter_groups=filter_groups, properties=properties)
        for deal in deal_result:
            if deal['id'] not in seen:
                seen.add(deal['id'])
                deals.append(deal)
        return deals

    
    #MARK: search_activities
    def search_activities(self, object_type: str) -> list[dict]:
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_activities`
        ---

        Method to search activities in hubspot for the ***object_type*** passed to the method

        Parameters
        ---
        :param (*str*) `object_type`: HubSpot activity object type to search (calls, emails, meetings, tasks)

        <hr>

        Returns
        ---
        :return `activities` (list[dict]): Response from :meth:`~search` from the Hubspot API

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.pipelines.hubspot_snapshot.HubspotSnapshot`.:meth:`~integration_platform.pipelines.hubspot_snapshot.HubspotSnapshot.extract`

          - Called for calls, emails, meetings and tasks during HubspotSnapshot pipeline execution

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search`

          - Method that actually performs the API call
        '''
        self.logger.info(f'Extracting {object_type}...')
        fiscal_year_start_ms = str(int(self.fiscal_year_start.timestamp() * 1000))
        filter_groups = [
            {"filters": [{"propertyName": "hs_timestamp", "operator": "GTE", "value": self.fiscal_year_start_ms}]}
        ]
        return list(self.search(object_type, filter_groups=filter_groups, properties=["hs_timestamp", "hubspot_owner_id"]))

    
    #MARK: search_new_contacts
    def search_new_contacts(self, properties: list = ["createdate", "hubspot_owner_id"]) -> list[dict]:
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_new_contacts`
        ---

        Method to search Contacts in HubSpot specifically

        Parameters
        ---

           ### ***Optional***
        :param (*list = ["createdate", "hubspot_owner_id"]*) `properties`: Additional contact properties to include in the response from the API

        <hr>

        Returns
        ---
        :return `contacts` (list[dict]): Response from :meth:`~search` containing the contacts found with the Hubspot API

        <hr>

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search`

          - Method that actually performs the API call
        '''
        fiscal_year_start_ms = str(int(self.fiscal_year_start.timestamp() * 1000))
        filter_groups = [
            {"filters": [{"propertyName": "createdate", "operator": "GTE", "value": self.fiscal_year_start_ms}]}
        ]
        results = list(self.search('contacts', filter_groups=filter_groups, properties=properties))
        return results

    
    #MARK: search_contacts
    def search_contacts(self, filter_groups: list = [], properties: list = ["createdate", "hubspot_owner_id"]) -> list[dict]:
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_contacts`
        ---

        Method to search Contacts in HubSpot, optionally filtered by the given filter_groups

        Parameters
        ---

           ### ***Optional***
        :param (*list = []*) `filter_groups`: How filtering of records should be performed; when empty, defaults to contacts created since `self.contact_searching`
        :param (*list = ["createdate", "hubspot_owner_id"]*) `properties`: Additional contact properties to include in the response from the API

        <hr>

        Returns
        ---
        :return `contacts` (list[dict]): Response from :meth:`~search` containing the contacts found with the Hubspot API

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.pipelines.hubspot_contacts.HubspotContacts`.:meth:`~integration_platform.pipelines.hubspot_contacts.HubspotContacts.extract`

          - Called during data extraction in HubspotContacts pipeline execution

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search`

          - Method that actually performs the API call
        '''
        if filter_groups == []:
            filter_groups = [
                {"filters": [{"propertyName": "createdate", "operator": "GTE", "value": self.contact_searching}]}
            ]
        results = list(self.search('contacts', filter_groups=filter_groups, properties=properties))
        return results    


    
    #MARK: search_by_phone
    def search_by_phone(self, phone_value: str, object_type: str = 'contacts', filter_groups: list = [], properties: list = ["createdate", "hubspot_owner_id", "email", "phone"]) -> list[dict]:
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search_by_phone`
        ---

        Method to search HubSpot for records matching the given phone_value

        Parameters
        ---
        :param (*str*) `phone_value`: Phone number value to search for in Hubspot

           ### ***Optional***
        :param (*str = 'contacts'*) `object_type`: Type of object that we are searching for (contacts, calls, etc)
        :param (*list = []*) `filter_groups`: How filtering of records should be performed
        :param (*list = ["createdate", "hubspot_owner_id", "email", "phone"]*) `properties`: Additional properties that should be included in the response from API

        <hr>

        Returns
        ---
        :return `results` (list[dict]): Response from :meth:`~search` containing the records found matching phone_value

        <hr>

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.search`

          - Method that actually performs the API call
        '''
        # if filter_groups == []:
        #     filter_groups = [
        #         {"filters": [{"propertyName": "createdate", "operator": "GTE", "value": self.contact_searching}]}
        #     ]
        results = list(self.search(object_type=object_type, filter_groups=filter_groups, properties=properties, query=phone_value))
        return results


    # def search_companies(self):
    #     bp = 'here'
    #     object_type = 'Companies'
    #     properties = ['name', 'phone', 'email']
    #     results = list(self.search(object_type=object_type, filter_groups=[], properties=properties,))
    #     bp = 'here'


    #MARK: retrieve_companies    
    def retrieve_companies(self, limit: int = 100):
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.retrieve_companies`
        ---

        Gets companies, contacts and contact information from Hubspot

        Parameters
        ---

           ### ***Optional***
        :param (*int = 100*) `limit`: Number of companies to retrieve per page

        <hr>

        Returns
        ---
        :return `companies` (list[dict]): List of companies with contacts and contact information

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.pipelines.hubspot_company_revenue.HubspotCompanyRevenue`.:meth:`~integration_platform.pipelines.hubspot_company_revenue.HubspotCompanyRevenue.extract`

          - Called during data extraction in HubspotCompanyRevenue pipeline execution

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_company_primary_contact`

          - For each company, get all primary contacts. For each primary contact, lookup their contact information and return company data with contacts appended
        '''
        companies = []
        after: str | None = None
        while True:
            body: dict[str, Any] = {
                'properties': ['name', 'phone', 'email'],
                'limit': limit,
                # 'sorts': [{'propertyName': 'createdate', 'direction': 'DESCENDING'}],
                'sorts': [{'propertyName': 'hs_lastmodifieddate', 'direction': 'DESCENDING'}],
                'filterGroups': [],
            }
            if after:
                body['after'] = after
            self.logger.info(f'Retrieving companies...{self.calls} total hubspot api calls')
            data = self._request_('POST', '/crm/v3/objects/companies/search', json=body)
            last_extracted = datetime.now(ZoneInfo('America/New_York'))
            for company in data.get('results', []):
                name = company['properties']['name'].strip()
                self.prefix = f'{len(companies) + 1}, {name}: '
                self.logger.info(self.prefix)                
                company_id = company['id']
                if company_id in['9313832804', '7780863589']:
                    continue
                company = {
                    'id': company['id'],
                    'name': company['properties'].get('name'),
                    'phone': company['properties'].get('phone'),
                    'email': company['properties'].get('email'),
                    'create_date': company['createdAt'],
                    'update_data': company['updatedAt'],
                    'LastExtracted': last_extracted
                }
                company = self.get_company_primary_contact(company)
                companies.append(company)
            after = data.get('paging', {}).get('next', {}).get('after')
            if not after: #or len(companies) >= 10:
                break
        self.logger.info(f'{self.calls} total hubspot api calls')
        return companies
    

    #MARK: get_company_primary_contact
    def get_company_primary_contact(self, company: dict) -> dict:
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_company_primary_contact`
        ---

        Given a company, finds all primary contacts. Then for each contact, retrieves contact details (name, phone, email, etc.)

        Parameters
        ---
        :param (*dict*) `company`: dict of company data. Must contain ***id***

        <hr>

        Returns
        ---
        :return `company` (dict): returns dict that was passed, but with contact information added. *`company['contacts']`*

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.retrieve_companies`

          - Main entry point. Calls this method for each company

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI._request_`

          - Hits the Hubspot API to get all primary contacts, then for each one, hits the Hubspot API again to get the contact's contact info
        '''
        contacts = []
        self.logger.info(f'{self.prefix}retrieving primary contact...')
        data = self._request_('GET', f'/crm/v4/objects/companies/{company['id']}/associations/contacts')
        results = data.get('results', [])
        primary_contacts = [result['toObjectId'] for result in results for assoc_type in result.get('associationTypes', []) if assoc_type.get('label') == 'Contact with Primary Company']
        count_contacts = len(primary_contacts)
        self.logger.info(f'{self.prefix}{len(primary_contacts)} primary contacts found')
        for i, contact_id in enumerate(primary_contacts): 
            self.logger.info(f'{self.prefix}{i+1}/{count_contacts}: found primary contact, retrieving details...')
            contact = self._request_('GET', f'/crm/v3/objects/contacts/{contact_id}', params={
                'properties': 'firstname,lastname,email,phone,name'
            })
            time.sleep(.05)
            name = f"{contact['properties'].get('firstname', '') or ''} {contact['properties'].get('lastname', '') or ''}".strip()
            company_addition = {
                'pc_id': contact['id'],
                'pc_phone': contact['properties'].get('phone'),
                'pc_email':contact['properties'].get('email'),
                'pc_fname': contact['properties'].get('firstname'),
                'pc_lname': contact['properties'].get('lastname'),
                'pc_name': name if name != '' else None,
                'pc_create_date': contact['createdAt'],
                'pc_update_date': contact['updatedAt']
            }
            contacts.append(company_addition)
            self.logger.info(f'{self.prefix}parsed primary contact successfully!')
            
        company = {
            **company,
            'contacts': contacts
        }
        return company
    
    #MARK: update_company
    def update_company(self, company: dict, property_payload: dict):
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.update_company`
        ---

        Given a dict of company data and properties to update, update the specified properties for the passed company

        Parameters
        ---
        :param (*dict*) `company`: dict of company data. Must contain ***`id`*** and ***`name`***
        :param (*dict*) `property_payload`: properties and values to send to HubSpot

        <hr>

        Returns
        ---
        :return `company` (dict): dict that was passed, with `LastUpdated` timestamp set after a successful update

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.transform.hubspot_company_revenue.Transform`.:meth:`~integration_platform.transform.hubspot_company_revenue.Transform._update_payload`

          - Calls this after building property_payload for a matched company to push the update to HubSpot
        '''
        path = f'/crm/v3/objects/companies/{company['id']}'
        url = f'{self.base_url}{path}'
        browser_link = f'https://app.hubspot.com/contacts/5053729/record/0-2/{company['id']}'
        try:
            response = self.session.patch(url=url,json=property_payload)
        except Exception as e:
            self.logger.error(f"Error! Failed to update {company['name']}. {e}\n{browser_link}")
            return
        try:
            jresponse = response.json()
        except Exception as e:
            self.logger.error(f"Error! Couldn't parse response from hubspot api when updating {company['name']}. {e}\n{browser_link}")
            return
        self.logger.info(f'contact updated. {browser_link}') #type: ignore
        company['LastUpdated'] = datetime.now(ZoneInfo('America/New_York'))
        time.sleep(1)
        bp = 'here'
        return company


    #MARK: update_object_by_id
    def update_object_by_id(self, object_type: Literal['contacts', 'companies'], object_id, property_payload: dict, log_prefix: str = ''):
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.update_object_by_id`
        ---
        
        Given a company or contact, update it with properties specified in property_payload
        
        Parameters
        ---
        :param (*Literal[`contacts`, `companies`]*) `object_type`: type of object to update
        :param (*_type_*) `object_id`: id of company or contact 
        :param (*dict*) `property_payload`: properties to send to hubspot that will be updated

        <hr>
        
        ## Upstream Calls (Methods/Functions Called by)
        
         ### _______replace_me_______
        
          - Description
        '''        
        url = f'https://api.hubapi.com/crm/v3/objects/{object_type}/{object_id}'
        logging_browser_link = f'https://app.hubspot.com/contacts/5053729/record/0-2/{object_id}'

        try:
            response = self.session.patch(url, json=property_payload)
        except Exception as e:
            self.logger.error(f"{log_prefix}Error! Failed to update {object_id}. {e}\n{logging_browser_link}")
        try:
            jresponse = response.json()
            if response.status_code == 400:
                if jresponse.get('errors'):
                    self.logger.error(f'{log_prefix} Error! {', '.join([e for e in jresponse['errors']])}')
                    bp = 'here'
            elif response.status_code == 200:
                self.logger.info(f'{log_prefix}Successfully updated {object_id}!')
            elif response.status_code == 400:
                self.logger.warning(jresponse['message'])
            else:
                bp = 'here'
        except Exception as e:
            self.logger.error(f"{log_prefix}Error! Couldn't parse response from hubspot api when updating {object_id}. {e}\n{logging_browser_link}")
        bp = 'here'

        #hs_lead_status: new -> NEW

    #MARK: update_property_options
    def update_property_options(self, property: dict):
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.update_property_options`
        ---

        Given a property (Acumatica Items), update its dropdown options

        Parameters
        ---
        :param (*dict*) `property`: dict of property data with all existing options and new options appended. New options will be updated following successful update

        <hr>

        Returns
        ---
        :return `jresponse` (dict): json formatted response from Hubspot API

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.pipelines.hubspot_property_update.HubspotPropertyUpdate`.:meth:`~integration_platform.pipelines.hubspot_property_update.HubspotPropertyUpdate.load`

          - Called during load to push the updated dropdown options to HubSpot
        '''
        path = f'/crm/v3/properties/Contact/{property['name']}'
        url = f'{self.base_url}{path}'
        try:
            response = self.session.patch(url=url,json=property)
        except Exception as e:
            self.logger.error(f"Error! Failed to update {property['name']}. {e}")
            return
        try:
            jresponse = response.json()
        except Exception as e:
            self.logger.error(f"Error! Couldn't parse response from hubspot api when updating {property['name']}. {e}")
            return
        self.logger.info(f'{property['name']} updated successfully!') #type: ignore
        time.sleep(1)
        bp = 'here'
        return jresponse

    #TODO Pull in data on all the contacts
    #Track where they come from, attribute sales 
    #Here are the data points and how to structure 

    #Requirements around hubspot 



    #region HubspotCompanyRevenue
 
    #MARK: _get_owners_
    def _get_owners_(self) -> dict[str, str]:
        ''':class:`~HubSpotAPI`.:meth:`~_get_owners_`
        ---

        Method to retrieve Contact OwnerIDs from Hubspot API

        Parameters
        ---

        <hr>

        Returns
        ---
        :return `owners` (dict[str, str]): list of owners returned from HubSpot

        <hr>

        Sets
        ---
        - #### self.:attr:`~owners`

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.__init__`

          - Called during initialization when the pipeline is a hubspot-snapshot pipeline

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI._request_`

          - Method that actually hits the HubSpot API with args passed from here
        '''
        path = '/crm/v3/owners'
        after: str | None = None
        owners: dict[str, str] = {}
        while True:
            params: dict[str, Any] = {'limit': 100}
            if after:
                params['after'] = after
            data = self._request_('GET', path, params=params)
            for owner in data.get('results', []):
                name = f"{owner.get('firstName', '') or ''} {owner.get('lastName', '') or ''}".strip()
                owners[owner['id']] = name
            after = data.get('paging', {}).get('next', {}).get('after')
            if not after:
                break
        self.owners = owners
        return owners


    #MARK: _get_deal_pipelines_
    def _get_deal_pipelines_(self) -> list[dict]:
        data = self._request_('GET', '/crm/v3/pipelines/deals')
        bp = 'here'
        results = data['results']
        self.b2b_pipeline = next((result for result in results if result['label'].lower() == 'b2b'), {})
        self.b2b_closed_won = next((stage for stage in self.b2b_pipeline['stages'] if stage['label'].lower() == 'closed/won'), {})
        self.b2b_closed_lost = next((stage for stage in self.b2b_pipeline['stages'] if stage['label'].lower() == 'closed/lost'), {})
        
        self.ecom_pipeline = next((result for result in results if result['label'].lower() == 'ecommerce pipeline'), {})
        self.inbound_pipeline = next((result for result in results if result['label'].lower() == 'inbound sales'), {})
        self.outbound_pipeline = next((result for result in results if result['label'].lower() == 'outbound sales'), {})
        return data.get('results', [])
   
    #MARK: _set_snapshot_windows_ 
    def _set_snapshot_windows_(self):
        ''':class:`~HubSpotAPI`.:meth:`~_set_snapshot_windows_`
        ---

        Sets snapshot start windows for :class:`~integration_platform.pipelines.hubspot_snapshot.HubspotSnapshot`

        <hr>

        Sets
        ---
        - #### self.:attr:`~fiscal_year_start`
        - #### self.:attr:`~week_start`
        - #### self.:attr:`~month_start`

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.__init__`

          - Called during initialization when the pipeline is a hubspot-snapshot pipeline
        '''
        self.fiscal_year_start = datetime(year=datetime.now(ZoneInfo('America/New_York')).year, month=1, day=1)
        self.fiscal_year_start_ms = str(int(self.fiscal_year_start.timestamp() * 1000))
        self.week_start = datetime.now(ZoneInfo('America/New_York')).date() - timedelta(datetime.now(ZoneInfo('America/New_York')).date().weekday())
        self.month_start = datetime.now(ZoneInfo('America/New_York')).date() - timedelta(days=datetime.now(ZoneInfo('America/New_York')).date().day - 1)
        
        self.contact_searching = str(int((self.fiscal_year_start.timestamp() + 100000) * 1000))


    #endregion




    #MARK: get_list_with_membership_contact_details
    def get_list_with_membership_contact_details(self, list_id: int, limit: int=250, props: str = ''):
        ''':class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_list_with_membership_contact_details`
        ---

        Given a ListID, get list data, membership and contact details for each member

        Parameters
        ---
        :param (*int*) `list_id`: HubSpotID of list

           ### ***Optional***
        :param (*int = 250*) `limit`: Number of membership records to retrieve per page
        :param (*str = ''*) `props`: Contact properties to retrieve for each member; defaults to `self.contact_property_str` when empty

        <hr>

        Returns
        ---
        :return `list_data` (dict): List data with membership and contact details

        <hr>

        ## Upstream Calls (Methods/Functions Called by)

         ### :class:`~integration_platform.pipelines.ucmi_hubspot.UCMI_HubspotCustomers`.:meth:`~integration_platform.pipelines.ucmi_hubspot.UCMI_HubspotCustomers.extract`

          - Called during data extraction in UCMI_HubspotCustomers pipeline execution

         ### :class:`~integration_platform.pipelines.hubspot_leads_to_dbc.HubspotLeadsToDbc`.:meth:`~integration_platform.pipelines.hubspot_leads_to_dbc.HubspotLeadsToDbc.extract`

          - Called during data extraction in HubspotLeadsToDbc pipeline execution

        ## Downstream Calls (Methods/Functions called)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_list_with_membership`

          - Gets List data and membership(rows)

         ### :class:`~integration_platform.connectors.hubspot_api.HubSpotAPI`.:meth:`~integration_platform.connectors.hubspot_api.HubSpotAPI.get_contact_by_id`

          - For each row in our list, we pass its ContactID and retrieve contact details from Hubspot
        '''
        list_data = self.get_list_with_membership(list_id, limit=limit)
        list_members = list_data['rows']
        rowlen = len(list_members)
        detailed_rows = []
        extracted_timestamp = datetime.now(ZoneInfo('America/New_York'))
        props = self.contact_property_str if props == '' else props
        for i, (contact, data) in enumerate(list_members.items()):
            self.prefix = f'{list_data['name']}, {i+1}/{rowlen}: '
            self.logger.info(f'{self.prefix}Retrieving contact details for {contact}')
            contact_details = self.get_contact_by_id(contact_id=contact, properties=props)
            data = {**contact_details, 'membershipTimestamp': data['membershipTimestamp']}
            detailed_rows.append(data)
        list_data['detailed_rows'] = detailed_rows
        list_data['timestamp_extract'] = extracted_timestamp
        self.logger.info(f'{list_data['name']} parsed successfully, {len(list_data['detailed_rows'])} rows returned')
        return list_data
    
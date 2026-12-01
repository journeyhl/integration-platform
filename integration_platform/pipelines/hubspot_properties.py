from . import Pipeline
from integration_platform.transform.notify_fulfillment_ops import Transform
from integration_platform.connectors import HubSpotAPI
from datetime import datetime
from zoneinfo import ZoneInfo

class HubSpotProperties(Pipeline):    
    '''`HubSpotProperties`(Pipeline)
    ---
    <hr>

    Pipeline to load properties from main ObjectTypes in Hubspot to ***hs.Properties*** in db_CentralStore

    # Extraction
     - Extracts property data from Hubspot using :class:`~connectors.sql.HubSpotAPI`.:meth:`~connectors.sql.HubSpotAPI._get_properties`

    # Transformation
     - Transforms property extra into format needed for upsert to **hs.Properties**

    # Load
     - Upsert to **hs.Properties**

    # Results Logging
     - Upserts Acumatica API interactions to **_util.acu_api_log** 
    '''
    def __init__(self, function: str):
        super().__init__('hubspot-properties', function)
        self.transformer = Transform(self)
        self.hubapi = HubSpotAPI(self)


    def extract(self):
        contacts = self.hubapi.get_properties('contacts')
        calls = self.hubapi.get_properties('calls')
        emails = self.hubapi.get_properties('emails')
        meetings = self.hubapi.get_properties('meetings')
        tasks = self.hubapi.get_properties('tasks')
        # deals = self.hubapi._get_properties('deals')
        leads = self.hubapi.get_properties('leads')
        territories = self.hubapi.get_properties(object_type='2-67850902',object_type_name='territories') #territories
        zip_codes = self.hubapi.get_properties(object_type='2-61043340',object_type_name='zip_codes') #zip_codes
        data_extract = contacts + calls + emails + meetings + tasks +  leads + territories + zip_codes
        self.ts_extract = datetime.now(ZoneInfo('America/New_York'))
        return data_extract

    def transform(self, data_extract):
        properties = []
        property_options = []
        for item in data_extract:
            object_type = item['ObjectType']
            ot_name = item['otName']
            prop_name = item['name']            
            properties.append({
                'ObjectType': object_type,
                'otName': ot_name,
                'Name': prop_name,
                'Label': item['label'],
                'GroupName': item['groupName'],
                'Description': item['description'],
                'Type': item['type'],
                'FieldType': item['fieldType'],
                'CreatedUserId': item.get('createdUserId'),
                'UpdatedUserId': item.get('updatedUserId'),
                'DisplayOrder': item['displayOrder'],
                'Calculated': item['calculated'],
                'Archived': item.get('archived'),
                'Hidden': item['hidden'],
                'ReadOnly': item['modificationMetadata']['readOnlyValue'],
                'HubspotDefined': item.get('hubspotDefined'),
                'CreatedAt': item.get('createdAt'),
                'UpdatedAt': item.get('updatedAt'),
            })
            if item.get('options') != []:
                item_property_options = [
                    {
                        'ObjectType': object_type,
                        'otName': ot_name,
                        'PropertyName': prop_name,
                        'Label': option['label'],
                        'Value': option['value'],
                        'Description': self.default_transformer.clean_string(option.get('description')),
                        'DisplayOrder': option['displayOrder'],
                        'Hidden': option['hidden'],
                    }
                    for option in item['options']
                ]
                property_options.extend(item_property_options)
        data_transformed = {
            'hs.Properties': properties,
            'hs.PropertyOptions': property_options 
        }
        return data_transformed
    
    def load(self, data_transformed):
        now = datetime.now(ZoneInfo('America/New_York'))
        for table, data in data_transformed.items():
            data = self.default_loader.add_to_list(ldata=data, additions={'InsertedDT': now, 'LastChecked': self.ts_extract})
            bp = 'here'
            self.centralstore.merge_table_paginated(table_name=table, data=data)
        bp = 'here'

        # properties = self.default_loader.add_to_list(ldata=data_transformed, additions={'InsertedDT': now, 'LastChecked': self.ts_extract})
        # options = self.default_loader.add_to_list(ldata=data_transformed, additions={'InsertedDT': now, 'LastChecked': self.ts_extract})
        # self.centralstore.merge_table_paginated(table_name='hs.Properties', data=data_transformed)
        return data_transformed
    
    def log_results(self, data_loaded):
        pass
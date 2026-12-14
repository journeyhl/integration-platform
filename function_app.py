import azure.functions as af #type: ignore
app = af.FunctionApp()

@app.timer_trigger(
    schedule = '20,10/30 * * * *',
    arg_name = 'timer',
    run_on_startup = False    
)
#region rmi_send_shipment_return_pipeline
#            Send RMI Shipments & Returns
#                    3x/hour (10, 20, 40)
def rmi_send_shipment_return_pipeline(timer: af.TimerRequest):
    '''`rmi_send_shipment_return_pipeline`
    ---
    <hr>
    
    SendRMIShipments
    ===

    Queries *AcumaticaDb* for any **Open Shipments** for RMI that have **NOT** been sent to the warehouse

    Sends Shipment payload to RMI and upserts *_util.rmi_send_log*

    <hr>

    SendRMIReturns
    ===

    Queries *AcumaticaDb* for any **Open RC Orders** from RMI that have **NOT** been sent to the warehouse

    Sends Return Order payload to RMI and upserts *_util.rmi_send_log*

    <hr>

    Schedule
    ===
     *Runs at :10 and :40 every hour from 4am-11pm*
    '''
    from integration_platform.pipelines.rmi_send_shipments import SendRMIShipments #rmi-send-shipments,
    from integration_platform.pipelines.rmi_send_returns import SendRMIReturns #rmi-send-returns
    shipment_pipeline = SendRMIShipments('rmi_send_shipment_return_pipeline')
    shipment_pipeline.run()

    return_pipeline = SendRMIReturns('rmi_send_shipment_return_pipeline')
    return_pipeline.run()
#endregion rmi_send_shipment_return_pipeline



#region rmi_data_retrieval_pipeline
#            Retrieve data from RMI
#                      1x/hour (25)
@app.timer_trigger(
    schedule = '25 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def rmi_data_retrieval_pipeline(timer: af.TimerRequest):
    '''`rmi_data_retrieval_pipeline`
    ---
    <hr>
    
    GetClosedShipmentsFromRMI
    ===

    Hits RMI's *ClosedShipmentsV1* endpoint

    Upserts to **rmi_ClosedShipments**
    
    <hr>

    GetReceiptsFromRMI
    ===

    Hits RMI's *Receipts* endpoint

    Upserts results to **rmi_Receipts**
    
    <hr>


    GetRMAsFromRMI
    ===
    Pulls all RMAs from RMI's *rmas* endpoint

    Upserts results to **RMA_Statuses**

    <hr>

    Schedule
    ===
     *Runs at :25 every hour from 4am-11pm*
    '''
    from integration_platform.pipelines.get_closed_shipments_from_RMI import GetClosedShipmentsFromRMI #rmi-shipments
    closed_shipment_pipeline = GetClosedShipmentsFromRMI(function='rmi_data_retrieval_pipeline')
    closed_shipment_pipeline.run()
    
    rmi_api = closed_shipment_pipeline.rmi

    from integration_platform.pipelines.get_receipts_from_RMI import GetReceiptsFromRMI #rmi-receipts
    receipt_pipeline = GetReceiptsFromRMI('rmi_data_retrieval_pipeline', rmi_api=rmi_api)
    receipt_pipeline.run()

    from integration_platform.pipelines.get_rmas_from_RMI import GetRMAsFromRMI #rmi-rmas
    rma_pipeline = GetRMAsFromRMI('rmi_data_retrieval_pipeline', rmi_api=rmi_api)
    rma_pipeline.run()
#endregion rmi_data_retrieval_pipeline







#region redstag_send_shipment_pipeline
#             Redstag - Send Shipments 
#                 3x/hour (07, 37)
@app.timer_trigger(
    schedule = '53,7/30 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def redstag_send_shipment_pipeline(timer: af.TimerRequest):
    '''`redstag_send_shipment_return_pipeline`
    ---
    <hr>

    SendShipmentsRedStag
    ===
    
    Sends Shipments to RedStag. If successful, marks as SentToWH in Acumatica along with any other attributes specified

    <hr>

    Schedule
    ===
     *Runs at :05 and :35 every hour from 4am-11pm*
    '''
    from integration_platform.pipelines.redstag_send_shipments import SendShipmentsRedStag #redstag-send-shipments
    shipment_pipeline = SendShipmentsRedStag('redstag_send_shipment_pipeline')
    shipment_pipeline.run()
#endregion redstag_send_shipment_pipeline





#region redstag_inventory_retrieval
#      RedStag - Retrieve Inventory
#                    once/2hrs (10)
@app.timer_trigger(
    schedule = '10 */2 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def redstag_inventory_retrieval(timer: af.TimerRequest):
    '''`redstag_inventory_retrieval`
    ---
    <hr>
    
    Loads Detailed Inventory information from RedStag via API and Upserts to **RedStagInventorySummary** and **RedStagInventoryDetail**
    
    <hr>

    Schedule
    ===
     *Runs at ten after every hour from 4am-11pm*
    '''
    from integration_platform.pipelines.redstag_inventory import RedStagInventory #redstag-inventory
    redstag_inventory = RedStagInventory('redstag_inventory_retrieval')
    redstag_inventory.run()
#endregion redstag_inventory_retrieval













#region create_acu_receipts
# RMI/Acu - Create Receipts
#              1x/hour (50)
@app.timer_trigger(
    schedule = '50 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def create_acu_receipts(timer: af.TimerRequest):
    '''`create_acu_receipts`
    ---
    <hr>

    CreateAcuReceipt
    ===

    Queries CentralStore for any RMA orders with an RMAStatus of CLOSED and a DFStatus of RECEIVED
        * These orders should be Receipted in Acumatica if it's not already done so

    Queries Acudb for any RC Orders that are pending Receipt creation

    Matches Orders across datasets to find any Acumatica Orders that are ready to be Receipted.

    *For each* Matched Order:
    * Check if it has a *Receipt*(Shipment) or not via *Acumatica API*
        * If Receipt, retrieve details via *Acu API*
        * If no Receipt, create one via *Acu API* then retrieve details
    * For *each line* on the Shipment:
        * Verify the **Reason Code** is set to **RETURN**. If not, update via *Acu API*
    * If there's no **Package** *or* the # of lines on the Package != Line Details, create Package
    * Verify Shipment Details and Package Items and Quantities match
    * If all checks are passed, Confirm Shipment

    <hr>

    Schedule
    ===
     *Runs at :50 every hour from 8am-8pm*
    '''

    from integration_platform.pipelines.create_acu_receipt import CreateAcuReceipt #create-receipts
    create_receipt_pipeline = CreateAcuReceipt('create_acu_receipts')
    create_receipt_pipeline.run()
    
#endregion create_acu_receipts




#region     pack_shipments
#     Acu - Pack Shipments
#  4x/hour (0, 15, 30, 45)
@app.timer_trigger(
    schedule = '*/15 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def pack_shipments(timer: af.TimerRequest):
    '''`pack_shipments`
    ---
    <hr>

    *1. Queries CentralStore RedStag tables and json.RedStagEvents to find RedStag shipments ready to be packed and have tracking added.*

    >>> central_extract = self.centralstore.query_db(self.centralstore.queries.PackShipment.query)
    >>> redstag_event_extract = self.centralstore.query_db(self.centralstore.queries.RedStagEvents.query)

    *2. Queries AcumaticaDb for Open Shipments that have been sent to Warehouse but don't have a Tracking Nbr*

    >>> acu_extract = self.acudb.query_db(self.acudb.queries.PackShipment.query)
    
    *3. Matches results from Acumatica to one or both of the CentralStore extracts, then formats the Package payload to be sent to Acumatica's API*

    *4. Sends each Shipments Package Payload to Acumatica API*
    
    <hr>

    Schedule
    ===
     *Runs every 15 minutes from 4am-11pm*
    '''
    from integration_platform.pipelines.pack_shipments import PackShipments #pack-shipments
    pack_shipments = PackShipments('pack_shipments')
    pack_shipments.run()
#endregion pack_shipments




#region confirm_acu_shipments
#     Acu - Confirm Shipments
#         3x/hour (0, 20, 40)
@app.timer_trigger(
    schedule = '*/20 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def confirm_acu_shipments(timer: af.TimerRequest):
    '''`confirm_acu_shipments`
    ---
    <hr>
    
    *1. Pulls all Open RedStag Shipments that have a Tracking Number and are ready to be confirmed*

    *2. Formats payload for Shipment Confirmation via Acumatica API*

    *3. Sends payload to confirm each Shipment*

    <hr>

    Schedule
    ===
     *Runs every 20 minutes from 4am-11pm*
    '''
    from integration_platform.pipelines.confirm_open_shipments import ShipmentsReadyToConfirm #shipment-confirmations
    confirm_packed_shipments = ShipmentsReadyToConfirm('confirm_acu_shipments')
    confirm_packed_shipments.run()
#endregion confirm_acu_shipments


#region acu_deletions
# Acumatica Deletions
#        1x/hour (40)
@app.timer_trigger(
    schedule = '40 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_deletions(timer: af.TimerRequest):
    '''`order_deletions`
    ---
    <hr>

    Upserts records that were deleted in Acumatica to db_CentralStore

    Currently tracking SOOrder, SOLine, SOShipment, and SOOrderShipment tables
    
    <hr>

    Schedule
    ===
     *Runs at :40 every hour*
    '''
    from integration_platform.pipelines.acu_deletions import AcumaticaDeletions #acumatica-deletions
    acu_deletions = AcumaticaDeletions('acu_deletions')
    acu_deletions.run()
#endregion acu_deletions


#region address_validator
#       Address Validator
#           once/1hr (55)
@app.timer_trigger(
    schedule = '55 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def address_validator(timer: af.TimerRequest):
    '''`address_validator`
    ---
    <hr>

    Pulls any WB orders that are On Hold and do not have a validated address.

    Determines if the Billing and Shipping addresses are different or the same, then validates address(es) with Avalara AVS,.

    Compares Validated address(es) to original(s).

    Sends payload with updated address(es) to Acumatica API via target_api 
     - :meth:`~connectors.acu_api.AcumaticaAPI.target_api`

    Validates address(es)

    Removes hold from Order
    
    <hr>

    Schedule
    ===
     *Runs at :55 every hour*
    '''
    from integration_platform.pipelines.address_validator import AddressValidator #address-validator
    address_validator = AddressValidator('address_validator')
    address_validator.run()
#endregion address_validator


#region criteo_ads
#       Criteo Ads
#     once/hr (01)
@app.timer_trigger(
    schedule = '1 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def criteo_ads(timer: af.TimerRequest):
    '''`criteo_ads`
    ---
    <hr>

    Initializes an instance of the Criteo Pipeline, :class:`~pipelines.criteo.Criteo`, then hits :meth:`~pipelines.criteo.Criteo._re_init` with the parameters for loading ads *incrementally*

    1. Query **criteo.campaign_performance_daily** to get our current data

    2. Hit :class:`~connectors.criteo_api.CriteoAPI` with :meth:`~connectors.criteo_api.CriteoAPI.fetch_campaign_data`, 
    
    3. Parse response in :meth:`~transform.criteo.Transform.transform_criteo`

    4. Compare differences between parsed response and db in :meth:`~transform.criteo.Transform.find_differences`

    5. Upsert to **criteo.campaign_performance_daily** and **criteo.diff_log** via :meth:`~connectors.sql.SQLConnector.checked_upsert`
    
    <hr>

    Schedule
    ===
     *Runs at :01 every hour*
    '''
    from integration_platform.pipelines.criteo import Criteo #criteo
    from datetime import timedelta
    criteo_pipeline = Criteo('criteo_ads')
    criteo_pipeline._re_init(
        start_date =  criteo_pipeline.incremental_end - timedelta(days=criteo_pipeline.lookback_days - 1),
        end_date = criteo_pipeline.incremental_end,
        mode = 'incremental'
    )
    criteo_pipeline.run()
#endregion criteo_ads




#region     acu_to_dbc_sales_orders
#         Acu to dbc - Sales Orders
#   6x/hour (0, 10, 20, 30, 40, 50)
@app.timer_trigger(
    schedule = '*/10 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_sales_orders(timer: af.TimerRequest):
    '''`acu_to_dbc_sales_orders`
    ---
    <hr>

    AcuToDbcSalesOrders
    ===
    
    Loads Sales Orders from *AcumaticaDb* to **acu.SalesOrders** in *db_CentralStore*

    <hr>

    Schedule
    ===
     *Runs at :05 and :35 every hour from 4am-11pm*
    '''
    from integration_platform.pipelines.acu_to_dbc_sales_orders import AcuToDbcSalesOrders #acu-to-dbc-sales-orders
    sales_orders_pipeline = AcuToDbcSalesOrders('acu_to_dbc_sales_orders')
    sales_orders_pipeline.run()
#endregion acu_to_dbc_sales_orders

#region acu_to_dbc_quotes
#     Acu to dbc - Quotes
#         2x/hour (0, 30)
@app.timer_trigger(
    schedule = '*/30 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_quotes(timer: af.TimerRequest):
    '''`acu_to_dbc_quotes`
    ---
    <hr>

    AcuToDbcQuotes
    ===
    
    Loads Quotes from *AcumaticaDb* to **acu.Quotes** in *db_CentralStore*

    <hr>

    Schedule
    ===
     *Runs at :00 and :30 every hour*
    '''
    from integration_platform.pipelines.acu_to_dbc_quotes import AcuToDbcQuotes #acu-to-dbc-quotes
    quotes_pipeline = AcuToDbcQuotes('acu_to_dbc_quotes')
    quotes_pipeline.run()
#endregion acu_to_dbc_quotes







#region kustomer_order_ingest
#      Order data to Kustomer
# 5x/hour (0, 12, 24, 36, 48)
@app.timer_trigger(
    schedule = '*/12 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def kustomer_order_ingest(timer: af.TimerRequest):
    '''`kustomer_order_ingest`
    ---
    <hr>

    kustomer_order_ingest
    ===
    
    Runs the *ingest* variation of the SendOrderDetailsToKustomer Pipeline

    <hr>

    Schedule
    ===
        Currently runs every 12 minutes
    '''
    from integration_platform.pipelines.kustomer import SendOrderDetailsToKustomer #kustomer-orders
    kustomer_pipeline = SendOrderDetailsToKustomer('kustomer_order_ingest')
    kustomer_pipeline.logger.info(f'Starting ingest pipeline execution')
    kustomer_pipeline._re_init()
#endregion kustomer_order_ingest



#region kustomer_order_backfill
#        Order data to Kustomer
#           1x/hour
@app.timer_trigger(
    schedule = '43 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def kustomer_order_backfill(timer: af.TimerRequest):
    '''`kustomer_order_backfill`
    ---
    <hr>

    kustomer_order_backfill
    ===
    
    Runs the *backfill* variation of the SendOrderDetailsToKustomer Pipeline

    <hr>

    Schedule
    ===
        Runs every 43 mins
    '''
    from integration_platform.pipelines.kustomer import SendOrderDetailsToKustomer #kustomer-orders
    kustomer_pipeline = SendOrderDetailsToKustomer('kustomer_order_backfill')
    kustomer_pipeline.logger.info(f'Starting backfill pipeline execution')
    kustomer_pipeline._re_init('backfill') 

#endregion kustomer_order_ingest

#region             aftership_send
#   New Shipment data to Aftership
#     4x/hour (:02, :17, :32, :47)
@app.timer_trigger(
    schedule = '2/15 * * * * ',
    arg_name = 'timer',
    run_on_startup = False
)
def aftership_send(timer: af.TimerRequest):
    from integration_platform.pipelines.aftership_send import SendToAfterShip #aftership-send
    send_to_aftership = SendToAfterShip('aftership_send')
    send_to_aftership.run()

#endregion      aftership_send


#region             aftership_update
#Update existing Aftership shipments
#              3x/hr (:07, :27, :47)
@app.timer_trigger(
    schedule = '7/20 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def aftership_update(timer: af.TimerRequest):
    from integration_platform.pipelines.aftership_update import UpdateAfterShip #aftership-update
    update_aftership = UpdateAfterShip('aftership_update')
    update_aftership.run()
#endregion      aftership_update


#region             aftership_to_dbc
#Update existing Aftership shipments
#                             2x/day 
@app.timer_trigger(
    schedule = '38 7/12 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def aftership_to_dbc(timer: af.TimerRequest):
    from integration_platform.pipelines.aftership_to_dbc import AfterShipToDbc #aftership-to-dbc
    aftership_to_dbc = AfterShipToDbc('aftership_to_dbc')
    aftership_to_dbc.run()
#endregion          aftership_to_dbc





#region             hubspot_snapshots
#            Upsert HubSpot snapshots
#                       1x/day (11pm)
@app.timer_trigger(
    schedule = '0 23 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def hubspot_snapshots(timer: af.TimerRequest):
    from integration_platform.pipelines.hubspot_snapshot import HubspotSnapshot #hubspot-snapshot
    hubspot_snapshot_upsert = HubspotSnapshot('hubspot_snapshots')
    hubspot_snapshot_upsert.run()
#endregion      hubspot_snapshots

#region       hubspot_property_update
#    Update acu product list property
# 4x/day(12:57a, 7:57a, 2:57p, 9:57p)
@app.timer_trigger(
    schedule = '57 */7 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def hubspot_property_update(timer: af.TimerRequest):
    from integration_platform.pipelines.hubspot_property_update import HubspotPropertyUpdate #hubspot-property-update
    hubspot_property_update = HubspotPropertyUpdate('hubspot_property_update')
    hubspot_property_update.run()
#endregion      hubspot_property_update



#region             rmi_link_to_acumatica
# Update RMI shipments with RMA ID & link
#   4x/day (4:30a, 10:30a, 4:30p, 10:30p)
@app.timer_trigger(
    schedule = '30 4/6 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def rmi_link_to_acumatica(timer: af.TimerRequest):
    from integration_platform.pipelines.link_rmi_to_acu import RMILinkToAcu #rmi-link-to-acu
    rmi_link = RMILinkToAcu('rmi_link_to_acumatica')
    rmi_link.run()
#endregion          rmi_link_to_acumatica



#region               sales_order_cleaner
#       Clean orders with status mismatch
#   1x/day (1:05am)
@app.timer_trigger(
    schedule = '5 1 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def sales_order_cleaner(timer: af.TimerRequest):
    from integration_platform.pipelines.sales_order_cleaner import SalesOrderCleaner #sales-orders-cleaner
    sales_order_cleaner = SalesOrderCleaner('sales_order_cleaner') 
    sales_order_cleaner.run()
#endregion          sales_order_cleaner


#region          acu_to_dbc_phone_revenue
#           Upsert to acu.PhoneRevByMonth
# 4x/day (1:40am, 5:40am, 5:40pm, 9:40pm)
@app.timer_trigger(
    schedule = '40 1,5,17,21 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_phone_revenue(timer: af.TimerRequest):
    from integration_platform.pipelines.acu_to_dbc_phone_revenue import AcuToDbcPhoneRevenue #acu-to-dbc-phone-revenue
    phone_revenue = AcuToDbcPhoneRevenue('acu_to_dbc_phone_revenue')
    phone_revenue.run()
#endregion       acu_to_dbc_phone_revenue



#region            acu_to_dbc_shipments
#               Upsert to acu.Shipments
#                  3x/hour, 5am-11:40pm
@app.timer_trigger(
    schedule = '*/20 5-23 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_shipments(timer: af.TimerRequest):
    from integration_platform.pipelines.acu_to_dbc_shipments import AcuToDbcShipments #acu-to-dbc-shipments
    shipments = AcuToDbcShipments('acu_to_dbc_shipments')
    shipments.run()
#endregion       acu_to_dbc_shipments



#region            acu_to_dbc_customers
#               Upsert to acu.Customers
#6x/day (3:10am, 7:10am, 11:10pm, 3:10pm, 7:10pm, 11:10pm)
@app.timer_trigger(
    schedule = '10 3/4 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_customers(timer: af.TimerRequest):
    from integration_platform.pipelines.acu_to_dbc_customers import AcuToDbcCustomers #acu-to-dbc-customers
    customers = AcuToDbcCustomers('acu_to_dbc_customers')
    customers.run()
#endregion       acu_to_dbc_customers


#region            five9_call_segments
#          Upsert to Five9CallSegments
                        #2x/hour (:05, :35)
@app.timer_trigger(
    schedule = '5/30 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def five9_call_segments(timer: af.TimerRequest):
    from integration_platform.pipelines.five9_call_segments import Five9CallSegments #acu-to-dbc-customers
    five9 = Five9CallSegments('five9_call_segments')
    five9.run()
#endregion         five9_call_segments



#region            acu_to_dbc_backorders
#    Upsert to acu.BackordersPointInTime
#2x/day (8am, 11pm)
@app.timer_trigger(
    schedule = '10 7,14,23 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_backorders(timer: af.TimerRequest):
    from integration_platform.pipelines.acu_to_dbc_backorders import AcuToDbcBackordersPointInTime #acu-to-dbc-backorders
    backorders = AcuToDbcBackordersPointInTime('acu_to_dbc_backorders')
    backorders.run()
#endregion       acu_to_dbc_backorders


#region      ship_chair_removal_separate
#   Ensure no chair removals are shipping separately
# every 0:10 from 6am-10:50pm
@app.timer_trigger(
    schedule = '8/10 6-22 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def ship_chair_removal_separate(timer: af.TimerRequest):
    from integration_platform.pipelines.ship_chair_removal_separate import ShipChairRemovalSeparate #ship-chair-removal-separate
    chair_removals = ShipChairRemovalSeparate(function='ship_chair_removal_separate')
    chair_removals.run()
#endregion       ship_chair_removal_separate



#region            sharepoint_dm_tracker
#    Upsert SharePoint DM plan to dbo.src_dm_tracker
#                              1x/day (10am UTC)
@app.timer_trigger(
    schedule = '0 6 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def sharepoint_dm_tracker_pipeline(timer: af.TimerRequest):
    from integration_platform.pipelines.sharepoint_dm_tracker import SharepointDmTracker #sharepoint-dm-tracker
    sharepoint_dm = SharepointDmTracker(function='sharepoint_dm_tracker_pipeline')
    sharepoint_dm.run()
#endregion       sharepoint_dm_tracker



#region                     acu_to_dbc_trial_balance
#               Upsert Trial Balance to CentralStore
#                         2x/day (7:45am/7:45pm EST)
@app.timer_trigger(
    schedule = '45 7,19 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_trial_balance(timer: af.TimerRequest):
    from integration_platform.pipelines.acu_to_dbc_trial_balance import AcuToDbcTrialBalance
    trial_balance = AcuToDbcTrialBalance(function='acu_to_dbc_trial_balance') #acu-to-dbc-trial-balance
    trial_balance.run()
#endregion       jhl_trial_balance



#region                         metrics_call_center
#                       Upserts Call Center metrics
#                3x/day (7:55am/11:55am/7:55pm EST)
@app.timer_trigger(
    schedule = '55 7,11,19 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def metrics_call_center(timer: af.TimerRequest):
    from integration_platform.pipelines.metrics_call_center_mfr import CallCenterMetrics
    call_center = CallCenterMetrics(function='metrics_call_center') #call-center-metrics
    call_center.run()
#endregion                      metrics_call_center



#region                     metrics_sales_summary
#                           Upserts Sales metrics
#                3x/day (7:50am/11:50am/7:50pm EST)
@app.timer_trigger(
    schedule = '50 7,11,19 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def metrics_sales_summary(timer: af.TimerRequest):
    from integration_platform.pipelines.metrics_sales_summary import SalesSummaryMetrics
    sales_summary = SalesSummaryMetrics(function='metrics_sales_summary') #sales-summary-metrics
    sales_summary.run()
#endregion                  metrics_sales_summary

#region                                         metrics_b2b
#                               Upserts/Inserts B2B metrics
#                            3x/day (7:47am/11:47am/7:47pm)
@app.timer_trigger(
    schedule = '47 7,11,19 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def metrics_b2b(timer: af.TimerRequest):
    from integration_platform.pipelines.metrics_b2b import B2BMetrics
    b2b = B2BMetrics(function='metrics_b2b') #metrics-b2b
    b2b.run()
#endregion                                      metrics_b2b




#region                 acu_to_dbc_inventory_summary
#         Upsert InventorySummary to db_CentralStore
#                         2x/day (7:17am/5:17pm EST)
@app.timer_trigger(
    schedule = '17 7,17 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_inventory_summary(timer: af.TimerRequest):
    from integration_platform.pipelines.acu_to_dbc_inventory_summary import AcuToDbcInventorySummary
    inventory_summary = AcuToDbcInventorySummary(function='acu_to_dbc_inventory_summary') #acu-to-dbc-inventory-summary
    inventory_summary.run()
#endregion       acu_to_dbc_inventory_summary



#region                  acu_to_dbc_b2b_collections
#        Upserts B2B collections to db_CentralStore
#                         2x/day (7:23am/7:23pm EST)
@app.timer_trigger(
    schedule = '23 7,19 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_b2b_collections(timer: af.TimerRequest):
    from integration_platform.pipelines.acu_to_dbc_b2b_collections import AcuToDbcB2BCollections
    inventory_summary = AcuToDbcB2BCollections(function='acu_to_dbc_b2b_collections') #acu-to-dbc-b2b-collections
    inventory_summary.run()
#endregion       acu_to_dbc_inventory_summary



#region                                 mfr_inserts_export
#Exports "Inserts" MFR spend summary CSV to INC_MEDIA SFTP
#                              Weekly (Mondays 10:00am ET)
@app.timer_trigger(
    schedule = '0 10 * * 1',
    arg_name = 'timer',
    run_on_startup = False
)
def mfr_inserts_export(timer: af.TimerRequest):
    from integration_platform.pipelines.mfr_inserts_export import MFRInsertsExport
    mfr_export = MFRInsertsExport(function='mfr_inserts_export') #mfr-inserts-export
    mfr_export.run()
#endregion                              mfr_inserts_export



#region                                     cron_calendar
#     Exports current function_app.py cron schedule to db
#                           3x/day (5:05am,12:05pm,3:05pm)
@app.timer_trigger(
    schedule = '5 5,12,15 * * 1-5',
    arg_name = 'timer',
    run_on_startup = False
)
def cron_calendar(timer: af.TimerRequest):
    from integration_platform.pipelines.cron_calendar import CronCalendar
    cron_cal = CronCalendar(function='cron_calendar') #cron-calendar
    cron_cal.run()
#endregion                                  cron_calendar




#region                                     rmi_inventory
#                              Pulls RMI inventory to SQL
#                         3x/day (8:10am, 1:10pm, 6:10pm)
@app.timer_trigger(
    schedule = '10 8,13,18 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def rmi_inventory(timer: af.TimerRequest):
    from integration_platform.pipelines.rmi_inventory import RMIInventory
    rmi_inventory = RMIInventory(function='rmi_inventory') #RMIInventory
    rmi_inventory.run()
#endregion                                  rmi_inventory





#region                                     allocate_sales_orders
#                           Allocates stock for any RMI wb orders    
#                      3x/hr (:10, :30, :50) (once a day for now)
@app.timer_trigger(
    schedule = '11/20 * * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def allocate_sales_orders(timer: af.TimerRequest):
    from integration_platform.pipelines.allocate_sales_orders import AllocateSalesOrders
    sales_order_allocations = AllocateSalesOrders(function='allocate_sales_orders', env='prod') #AllocateSalesOrders
    sales_order_allocations.run()
#endregion                                  allocate_sales_orders



#region                                                 b2b_cohorts
# Pulls and derives current B2B Cohort data, loads to dbc, then Acu
#                                                  1x/day (11:30pm)
@app.timer_trigger(
    schedule = '35 23 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def b2b_cohorts(timer: af.TimerRequest):
    from integration_platform.pipelines.b2b_cohorts import B2BCohorts
    b2b_cohorts_to_dbc = B2BCohorts(function='b2b_cohorts', env='prod') #B2BCohorts
    b2b_cohorts_to_dbc.run()
    from integration_platform.pipelines.link_b2b_cohorts_to_acu import B2BCohortsLinkToAcu
    link_b2b_cohorts = B2BCohortsLinkToAcu(function='b2b_cohorts', env='prod') #B2BCohortsLinkToAcu
    link_b2b_cohorts.run()
#endregion                                               b2b_cohorts



#region                                                 link_aftership_to_acu
#                Populates AftershipID attribute in Acumatica from db_Central
#                                   4x/day (12:23am, 11:23am, 4:23pm, 7:23pm)
@app.timer_trigger(
    schedule = '23 0,11,4,7 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def link_aftership_to_acu(timer: af.TimerRequest):
    ''':func:`~function_app.link_aftership_to_acu`
    ---

    Pulls acumatica Orders that don't have an AftershipID but have been shipped from AcumaticaDb
    
    Pulls all AftershipIDs from db_CentralStore

    Joins two dataframes, then updates Acumatica and the AftershipID user defined field by updating the SOOrderKvExt table in AcumaticaDb

    <hr>
    
    ### Source
    AcumaticaDb, db_CentralStore

    ### Destination
    AcumaticaDb
    - 
    '''    
    from integration_platform.pipelines.link_aftership_to_acu import AftershipLinkToAcu
    aftership_link = AftershipLinkToAcu(function='link_aftership_to_acu', env='prod') #LinkAftershipToAcu
    aftership_link.run()

#endregion                                               link_aftership_to_acu







#MARK:                                                  acu_to_dbc_accounts
#         Loads Account, Sub and CashAccount tables from Acumatica into dbc
#                                                          1x/day @ 11:05pm
@app.timer_trigger(
    schedule = '05 23 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_accounts(timer: af.TimerRequest):
    ''':func:`~function_app.acu_to_dbc_accounts`
    ---
    
    Loads Account info tables from AcumaticaDb to db_CentralStore

    <hr>
    
    ### Source
    AcumaticaDb

    ### Destination
    db_CentralStore
    - acu.Account
    - acu.CashAccount
    - acu.Sub
    '''  
    from integration_platform.pipelines.acu_to_dbc import ModularAcuToDbc
    accounts = ModularAcuToDbc(function='acu_to_dbc_accounts', table_name='acu.Account') #ModularAcuToDbc
    accounts.run()
    accounts.rerun(table_name='acu.CashAccount')
    accounts.rerun(table_name='acu.Sub')


#MARK:                                             acu_to_dbc_bank_deposits
#                      Loads bank deposit(CA)tables from Acumatica into dbc
#                                                          1x/day @ 11:10pm
@app.timer_trigger(
    schedule = '10 23 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_bank_deposits(timer: af.TimerRequest):
    ''':func:`~function_app.acu_to_dbc_bank_deposits`
    ---
    
    Loads some Banking (CA) tables from AcumaticaDb to db_CentralStore

    <hr>
    
    ### Source
    AcumaticaDb

    ### Destination
    db_CentralStore
    - acu.CADeposit
    - acu.CADepositCharge
    - acu.CADepositDetail
    - acu.CATran
    '''  
    from integration_platform.pipelines.acu_to_dbc import ModularAcuToDbc
    deposits = ModularAcuToDbc(function='acu_to_dbc_bank_deposits', table_name='acu.CADeposit') #ModularAcuToDbc
    deposits.run()
    deposits.rerun(table_name='acu.CADepositCharge')
    deposits.rerun(table_name='acu.CADepositDetail')
    deposits.rerun(table_name='acu.CATran')

#MARK:                                       acu_to_dbc_accounts_receivable
#      Loads ARAdjust, ARRegister and ARTran tables from Acumatica into dbc
#                                                          1x/day @ 11:15pm
@app.timer_trigger(
    schedule = '15 23 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def acu_to_dbc_accounts_receivable(timer: af.TimerRequest):
    ''':func:`~function_app.acu_to_dbc_accounts_receivable`
    ---
    
    Loads some Accounts Receivable (AR) tables from AcumaticaDb to db_CentralStore

    <hr>
    
    ### Source
    AcumaticaDb

    ### Destination
    db_CentralStore
    - acu.ARAdjust
    - acu.ARRegister
    - acu.ARTran
    '''    
    from integration_platform.pipelines.acu_to_dbc import ModularAcuToDbc
    accts_receivable = ModularAcuToDbc(function='acu_to_dbc_accounts_receivable', table_name='acu.ARAdjust') #ModularAcuToDbc
    accts_receivable.run()
    accts_receivable.rerun(table_name='acu.ARRegister')
    accts_receivable.rerun(table_name='acu.ARTran')





#region                                                   klaviyo_newsletter
# Pulls Klaviyo profile data from members of newsletter list into db_Central
#                                                    2x/day (3:33am, 7:33pm)
@app.timer_trigger(
    schedule = '33 3,19 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def klaviyo_newsletter(timer: af.TimerRequest):
    ''':func:`~function_app.klaviyo_newsletter`
    ---
    
    Loads recently created or updated customers from Klaviyo to db_CentralStore. Also loads customers recently added to the Newsletter list

    <hr>
    
    ### Source
    Klaviyo

    ### Destination
    db_CentralStore
    - klaviyo.ProfileHeader
    - klaviyo.ProfileProperties
    - klaviyo.ProfileSubscriptions
    '''    
    from integration_platform.pipelines.klaviyo_newsletter import KlaviyoNewsletter
    from datetime import datetime, timedelta
    from zoneinfo import ZoneInfo
    cutoff = datetime.now(ZoneInfo('America/New_York')) - timedelta(days=1)
    cutoff_str = cutoff.strftime('%Y-%m-%dT%H:%M:%SZ')
    klaviyo_created_records = KlaviyoNewsletter('klaviyo_newsletter', is_newsletter=False, filter_if_not_newsletter=f"filter=greater-than(created,{cutoff_str})") #KlaviyoNewsletter
    klaviyo_created_records.run()
    klaviyo_updated_records = KlaviyoNewsletter('klaviyo_newsletter', is_newsletter=False, filter_if_not_newsletter=f"filter=greater-than(updated,{cutoff_str})") #KlaviyoNewsletter
    klaviyo_updated_records.run()
    klaviyo_newsletter = KlaviyoNewsletter('klaviyo_newsletter', is_newsletter=True) #KlaviyoNewsletter
    klaviyo_newsletter.run()
#endregion                                               klaviyo_newsletter



#region                                                         ucmi_shopify
#                   Loads all customers stored in Shopify to db_CentralStore
#                                                            1x/day (1:35am)
@app.timer_trigger(
    schedule = '35 1 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def ucmi_shopify(timer: af.TimerRequest):
    ''':func:`~function_app.ucmi_shopify`
    ---
    
    Loads all Shopify Customers with their orders and addresses to db_CentralStore

    <hr>
    
    ### Source
    Shopify

    ### Destination
    db_CentralStore
    - shop.Customers
    - shop.CustomerOrders
    - shop.CustomerAddresses
    '''  
    from integration_platform.pipelines.ucmi_shopify import UCMI_ShopifyCustomers
    shopify = UCMI_ShopifyCustomers(function='ucmi_shopify') #UCMI_ShopifyCustomers
    shopify.run()
#endregion



#region                                                                  ucmi_hubspot
# Loads customers in hubspot with recent activity and phone number to db_CentralStore
#                                                                     1x/day (2:35am)
@app.timer_trigger(
    schedule = '35 2 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def ucmi_hubspot(timer: af.TimerRequest):
    ''':func:`~function_app.ucmi_shopify`
    ---
    
    Loads Hubspot Customers and data to db_CentralStore

    <hr>
    
    ### Source
    Hubspot list: [All Phone Number is Known - Recent](https://app.hubspot.com/contacts/5053729/objectLists/3534/filters)

    ### Destination
    db_CentralStore
    - ucmiraw.HubspotCustomers
    '''  
    
    from integration_platform.pipelines.ucmi_hubspot import UCMI_HubspotCustomers
    hubspot = UCMI_HubspotCustomers(function='ucmi_hubspot') #UCMI_HubspotCustomers
    hubspot.run()
#endregion



#region                                                                 klaviyo_data_push
#                               Loads customer/contact data and consent status to klaviyo
#                                                                     1x/day (5:40am)
@app.timer_trigger(
    schedule = '40 5 * * *',
    arg_name = 'timer',
    run_on_startup = False
)
def klaviyo_data_push(timer: af.TimerRequest):
    ''':func:`~function_app.klaviyo_data_push`
    ---
    
    Loads customer data from db (originally from hubspot/klaviyo) to klaviyo and updates/creates profiles as needed. Updates marketing consent if neccessary

    <hr>
    
    ### Source
    UCMI.HubspotCustomers, klaviyo.ProfileHeader, klaviyo.ProfileProperties, klaviyo.ProfilesSubscriptions

    ### Destination
    Klaviyo
    db_CentralStore
    - klaviyo.DataPushLog

    '''  
    
    from integration_platform.pipelines.klaviyo_data_push import KlaviyoDataPush
    klaviyo = KlaviyoDataPush(function='klaviyo_data_push') #KlaviyoDataPush
    klaviyo.run()
#endregion


#region                                                        ucmi_acumatica_customers
#                                               Loads Acumatica customers to ucmi table
#                                                                        1x/day (4:40am)
@app.timer_trigger(
    schedule = '40 4 * * *',
    arg_name='timer',
    run_on_startup = False
)
def ucmi_acumatica_customers(timer: af.TimerRequest):
    from integration_platform.pipelines.ucmi_acumatica import UCMI_AcumaticaCustomers
    ucmi_acumatica = UCMI_AcumaticaCustomers(function='ucmi_acumatica_customers') #UCMI_AcumaticaCustomers
    ucmi_acumatica.run()
#endregion

#region                                                        five9_call_log
#                   Loads Five9 Call Log data to dbc as is scheduled in five9
#                       Hourly during business hours, every few hours outside
@app.timer_trigger(
    schedule = '59 3,5,7-11,13-19,21,23 * * *',
    arg_name='timer',
    run_on_startup = False
)
def five9_call_log(timer: af.TimerRequest):
    from integration_platform.pipelines.five9_call_log import Five9CallLog
    five9 = Five9CallLog(function='five9_call_log') #Five9CallLog
    five9.run()
#endregion

#region                                                     five9_call_log_7d
#                             Loads past 7 days of Five9 Call Log data to dbc
#                                                   Runs once at 1:55am daily
@app.timer_trigger(
    schedule = '55 1 * * *',
    arg_name='timer',
    run_on_startup = False
)
def five9_call_log_7d(timer: af.TimerRequest):
    from integration_platform.pipelines.five9_call_log import Five9CallLog
    five9 = Five9CallLog(function='five9_call_log_7d', load_window='7d') #Five9CallLog
    five9.run()
#endregion


#region                                               klaviyo_hubspot_orchestrator
#Runs UCMI_Hubspot then Klaviyo Newsletter (newsletter + created/updated contacts)
#Next, runs KlaviyoDataPush. Finally, runs KlaviyoWritebackHubspot
#Every 30 mins
@app.timer_trigger(
    schedule = '30 * * * *',
    arg_name='timer',
    run_on_startup = False
)
def klaviyo_hubspot_orchestrator(timer: af.TimerRequest):
    from integration_platform.orechestrators.klaviyo_hubspot import run
    orechestrator = run(function='klaviyo_hubspot_orchestrator', interval_mins=30) #klaviyo_hubspot_orchestrator
    #TODO: finish this
#endregion

#!!!!
#MARK: Need to add!!!!!!
#cosignment_reclassifications


#MARK: Need to finish!!

#ryder_to_dbc
#ucmi_hubspot - need to make live with actual hubspot api, version right now is using excel export of list
#hubspot_leads_to_dbc - Need to filter lists down
#hubspot stuff

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from integration_platform.pipelines.klaviyo_call_log import KlaviyoCallLog

call_log = KlaviyoCallLog('.debug')
call_log.run()

bp = 'here'



#Run order

  #UCMI
  #Klaviyo Data push
  #Klaviyo Writeback Hubspot
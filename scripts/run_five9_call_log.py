import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from integration_platform.pipelines.five9_call_log import Five9CallLog

five9 = Five9CallLog('.debug')
five9.run()
bp = 'here'
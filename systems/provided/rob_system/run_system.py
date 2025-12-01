"""
import matplotlib
matplotlib.use("TkAgg")
"""
from syscore.constants import arg_not_supplied

from sysdata.sim.csv_futures_sim_data import csvFuturesSimData
from sysdata.sim.db_futures_sim_data import dbFuturesSimData
from sysdata.config.configdata import Config

from systems.forecasting import Rules
from systems.basesystem import System
from systems.forecast_combine import ForecastCombine
from systems.provided.attenuate_vol.vol_attenuation_forecast_scale_cap import (
    volAttenForecastScaleCap,
)
from systems.provided.rob_system.rawdata import myFuturesRawData
from systems.positionsizing import PositionSizing
from systems.portfolio import Portfolios
from systems.provided.dynamic_small_system_optimise.optimised_positions_stage import (
    optimisedPositions,
)
from systems.risk import Risk
from systems.provided.dynamic_small_system_optimise.accounts_stage import (
    accountForOptimisedStage,
)


def futures_system(
    sim_data=arg_not_supplied,
    config_filename="systems.provided.rob_system.config.yaml",
    # config_filename="systems.provided.futures_chapter15.futuresconfig.yaml",
    rules=arg_not_supplied,
):
    if sim_data is arg_not_supplied:
        sim_data = dbFuturesSimData()

    config = Config(config_filename)

    if rules is arg_not_supplied:
        rules = Rules()

    system = System(
        [
            Risk(),
            accountForOptimisedStage(),
            optimisedPositions(),
            Portfolios(),
            PositionSizing(),
            myFuturesRawData(),
            ForecastCombine(),
            volAttenForecastScaleCap(),
            rules,
        ],
        sim_data,
        config,
    )

    return system


if __name__ == "__main__":
    x = futures_system()

print("test")

"""
NOTES:

System() loops through stage list and assigns attributes to name - setattr(self, current_stage_name, stage)
e.g. x.rules contains all methods/attributes in Rules() and inherited ones from SystemStage()

CHANGE PARAMETER VALUES:
x.config.forecast_weights['ALUMINIUM']['carry10'] = 0.032 

GET INSTRUMENT LIST:
list(x.config.instrument_weights.keys())
or
x.get_instrument_list()

MongoDB for static data
Parquet for time series data
(data transferred from CSVs using loader scripts, repocsv_... in sysinit/futures)
note - no default for futures price data

VIEW BACKTEST RESULTS AS DATAFRAME:
x.accounts.pandl_across_subsystems().to_frame() - all instruments
x.accounts.pandl_for_subsystem("DAX").to_frame() - single instrument
x.accounts.pandl_for_all_trading_rules().to_frame() - PnL broken down by rules across all instrument

VIEW GROSS, NET AND COST DATAFRAME:
x.accounts.pandl_for_subsystem("DAX").to_ncg_frame()

FINALISE CONFIG PARAMETERS:
from systems.diagoutput import systemDiag
sysdiag = systemDiag(system)
sysdiag.yaml_config_with_estimated_parameters('someyamlfile.yaml',
                                              attr_names=['forecast_scalars',
                                                                  'forecast_weights',
                                                                  'forecast_div_multiplier',
                                                                  'forecast_mapping',
                                                                  'instrument_weights',
                                                                  'instrument_div_multiplier'])
                                                                  
                                                     
DATA FLOW:
[CSV / IB / Barchart]
      ↓
[Contract Prices]
  (OHLCV per contract)
      ↓
[Roll Calendar]
  (when to switch contracts)
      ↓
[Multiple Prices]
  (PRICE, FORWARD, CARRY + contract IDs)
      ↓
[Adjusted Prices]
  (back-adjusted continuous series)
      ↓
[Trading System]
  (signals, carry rule, trend rule, PnL)
  
RUN MONGO FROM TERMINAL:
C:\MongoDB\mongodb-win32-x86_64-windows-8.2.0\bin\mongod.exe --dbpath "C:\data\db"



"""

"""
This is a metals futures system
A system consists of a system object plus a config file.
It uses pre-adjusted CSV price data for LME base metals.
"""
from matplotlib import pyplot as plt
from syscore.constants import arg_not_supplied
from sysdata.sim.csv_futures_sim_data import csvFuturesSimData
from sysdata.config.configdata import Config
from systems.forecasting import Rules
from systems.basesystem import System
from systems.forecast_combine import ForecastCombine
from systems.forecast_scale_cap import ForecastScaleCap
from systems.rawdata import RawData
from systems.positionsizing import PositionSizing
from systems.portfolio import Portfolios
from systems.accounts.accounts_stage import Account
from syscore.constants import arg_not_supplied
from sysdata.sim.csv_futures_sim_data import csvFuturesSimData
from sysdata.sim.db_futures_sim_data import dbFuturesSimData
from sysdata.config.configdata import Config
from systems.provided.dynamic_small_system_optimise.optimised_positions_stage import (
    optimisedPositions,
)
from systems.risk import Risk
from systems.provided.dynamic_small_system_optimise.accounts_stage import (
    accountForOptimisedStage,
)


def metals_system(
    data=arg_not_supplied,
    config=arg_not_supplied,
    trading_rules=arg_not_supplied,
):
    if data is arg_not_supplied:
        # data = csvFuturesSimData()
        data = dbFuturesSimData()

    if config is arg_not_supplied:
        config = Config("systems.provided.oscar_system.metals_config.yaml")
        # config = Config("systems.provided.futures_chapter15.futuresconfig.yaml")

    rules = Rules(trading_rules)

    system = System(
        [
            # Account(),  # PnL and cash tracking (use this or accountForOptimisedStage)
            Portfolios(),  # Multi-portfolio support
            PositionSizing(),  # Converts forecasts to positions
            Risk(),  # Risk targeting and leverage control
            accountForOptimisedStage(),  # Adjusts positions for optimised weights
            optimisedPositions(),  # Enables get_optimised_weights()
            RawData(),  # Loads prices, costs, volatility
            ForecastCombine(),  # Combines multiple forecasts
            ForecastScaleCap(),  # Applies forecast scaling and capping
            rules,  # Forecasting rules
        ],
        data,  # Your simData object (e.g. futuresSimData)
        config,  # Your system config
    )

    return system


if __name__ == "__main__":
    system = metals_system()
    pnl_df = system.accounts.pandl_across_subsystems().to_frame()

    for instrument in system.get_instrument_list():
        pnl_df[instrument].cumsum().plot()
        plt.title("Cumulative PnL (USD)")
        plt.ylabel("PnL in USD")
        plt.xlabel("Date")
        plt.grid(True)
        plt.legend()
        plt.tight_layout()

    stats = system.accounts.portfolio().stats()
    stats_dict = dict(stats[0])

    plt.figure()
    system.accounts.portfolio().curve().plot()
    plt.title("curve")
    plt.figure()
    system.accounts.portfolio().rolling_ann_std().plot()
    plt.title("rolling_ann_std")
    plt.figure()
    system.accounts.portfolio().drawdown().plot()
    plt.title("drawdown")
    plt.figure()

    total = []
    for metal in system.get_instrument_list():
        print(f"{metal} made: ${pnl_df[metal].sum()}")
        total.append(pnl_df[metal].sum())
    print(f"System made a total pnl of ${sum(total)}")

    plt.show()

    from systems.diagoutput import systemDiag

    sysdiag = systemDiag(system)
    sysdiag.yaml_config_with_estimated_parameters(
        "base_precious_and_ags_weights.yaml",
        attr_names=[
            "forecast_scalars",
            "forecast_weights",
            "forecast_div_multiplier",
            "forecast_mapping",
            "instrument_weights",
            "instrument_div_multiplier",
        ],
    )

print("test")

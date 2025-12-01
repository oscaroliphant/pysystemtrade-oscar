from systems.provided.oscar_system.run_metals_system import metals_system
from sysdata.sim.db_futures_sim_data import dbFuturesSimData
from sysdata.config.configdata import Config


def run_backtest(
    config_filename="systems.provided.oscar_system.metals_config.yaml",
    data=None,
    **kwargs,
):
    """
    Entry point for pysystemtrade backtest runner.
    Accepts kwargs so strategyRunner doesn't choke.
    """
    # If no data passed, use DB-backed simData (Mongo + Parquet)
    if data is None:
        data = dbFuturesSimData()

    # Load config from YAML
    config = Config(config_filename)

    # Build the system
    system = metals_system(data=data, config=config)
    return system


print("testing")

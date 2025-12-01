from sysdata.data_blob import dataBlob
from syscontrol.strategy_tools import strategyRunner
from sysproduction.data.control_process import get_list_of_strategies_for_process


def run_process(process_name, method_name):
    with dataBlob(log_name=f"{process_name}_{method_name}") as data:
        strategies = get_list_of_strategies_for_process(data, process_name)
        for strategy in strategies:
            runner = strategyRunner(data, strategy, process_name, method_name)
            runner.run_strategy_method()


if __name__ == "__main__":
    print("🔁 Running capital updates...")
    run_process("run_capital_updates", "update_total_capital")
    run_process("run_capital_updates", "update_strategy_capital")

    print("📊 Running system backtests...")
    run_process("run_systems", "run_backtest")

    print("🧮 Generating strategy orders...")
    run_process("run_strategy_order_generator", "update_strategy_orders")

    print("📈 Executing stack handler...")
    run_process("run_stack_handler", "run_stack_handler")

    print("📝 Running reports...")
    run_process("run_reports", "run_reports")

    print("✅ Production pipeline complete.")

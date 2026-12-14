"""Runnable demonstrations for Task 1."""
from src.error_agent import SalesAgent

def main():
    scenarios = [
        ("1. Invalid month corrected", [
            '{"month":"Marchh"}', '{"month":"March"}'
        ]),
        ("2. Invalid JSON handled safely", [
            '{"month": March}', '{"month":"March"}'
        ]),
        ("3. Retry limit reached", [
            '{"month":"Marchh"}', '{"month":"Januarry"}',
            '{"month":"Febuary"}', '{"month":"March"}'
        ]),
        ("4. Valid month", ['{"month":"April"}']),
    ]
    for title, arguments in scenarios:
        print(f"\n=== {title} ===")
        result = SalesAgent(max_retries_per_tool=2).run(arguments)
        for step in result.steps:
            print(step)
        print(f"Final result: status={result.status}, sales={result.result}, retries={result.retries}")

if __name__ == "__main__":
    main()

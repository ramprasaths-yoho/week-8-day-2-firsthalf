"""Tool execution and bounded error-recovery agent."""
import json
from dataclasses import dataclass, field

MONTHS = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)
SALES = {
    "January": 410000, "February": 435000, "March": 482000,
    "April": 461000, "May": 498000, "June": 510000,
    "July": 525000, "August": 519000, "September": 530000,
    "October": 548000, "November": 572000, "December": 601000,
}

def get_sales(month: str) -> int:
    """Return monthly sales or raise a useful validation error."""
    if not isinstance(month, str) or month not in MONTHS:
        raise ValueError(
            f"Error - {month!r} is not a valid month. Valid: January..December"
        )
    return SALES[month]

def safe_parse_arguments(raw_arguments: str) -> dict:
    """Parse JSON object arguments without eval or unsafe execution."""
    try:
        parsed = json.loads(raw_arguments)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ValueError(f"Invalid JSON arguments: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("Tool arguments must be a JSON object.")
    return parsed

@dataclass
class AgentResult:
    status: str
    observations: list[str] = field(default_factory=list)
    steps: list[str] = field(default_factory=list)
    retries: int = 0
    result: int | None = None

class SalesAgent:
    def __init__(self, max_retries_per_tool: int = 2):
        self.max_retries_per_tool = max_retries_per_tool

    def run(self, argument_sequence: list[str]) -> AgentResult:
        """Execute model-proposed JSON arguments; retry only within the limit."""
        result = AgentResult(status="running")
        retries = 0
        for raw in argument_sequence:
            try:
                args = safe_parse_arguments(raw)
                if set(args) != {"month"}:
                    raise ValueError("Arguments must contain only the 'month' field.")
                month = args["month"]
                try:
                    sales = get_sales(month)
                except ValueError as exc:
                    observation = str(exc)
                    result.observations.append(observation)
                    result.steps.append(f"Observation: {observation}")
                    if retries >= self.max_retries_per_tool:
                        result.status = "retry_limit"
                        result.retries = retries
                        result.steps.append(
                            f"Retry limit reached for get_sales ({self.max_retries_per_tool})."
                        )
                        return result
                    retries += 1
                    result.steps.append(f"LLM correction: retrying with a valid month (attempt {retries}).")
                    continue
                result.result = sales
                result.status = "success"
                result.retries = retries
                result.steps.append(f"get_sales({month!r}) -> {sales}")
                return result
            except ValueError as exc:
                observation = str(exc)
                result.observations.append(observation)
                result.steps.append(f"Observation: {observation}")
                if retries >= self.max_retries_per_tool:
                    result.status = "retry_limit"
                    result.retries = retries
                    result.steps.append(
                        f"Retry limit reached for get_sales ({self.max_retries_per_tool})."
                    )
                    return result
                retries += 1
                result.steps.append(f"LLM correction: retrying after argument error (attempt {retries}).")
        result.status = "error"
        result.retries = retries
        return result

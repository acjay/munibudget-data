"""The checks that a town's file lists: each compares a figure with another that should agree with it."""

# Amounts that should be equal may differ by less than this, because sums of cents are not exact.
CENT = 0.01

# The tolerance where a source rounds to whole dollars.
DOLLAR = 1


def check(name: str, has_passed: object, detail: str) -> dict:
    """The result of a check. `detail` gives the figures that were compared."""
    return {'name': name, 'result': 'passed' if has_passed else 'failed', 'detail': detail}


def check_not_run(name: str, reason: str) -> dict:
    """A check that could not be made, and why."""
    return {'name': name, 'result': 'not run', 'detail': reason}


def with_prefix(prefix: str, checks: list[dict]) -> list[dict]:
    """The same checks, with what they are about added to the start of their names."""
    return [{**result, 'name': prefix + result['name']} for result in checks]


def format_amount(amount: float) -> str:
    return f'{amount:,.2f}'

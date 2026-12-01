"""Retry with exponential backoff. Plan day 10. Status: not run."""

import time


def with_backoff(fn, attempts=5, base=0.5, retry_on=(ConnectionError, TimeoutError), sleep=time.sleep):
    """Call fn until it succeeds. Waits base, 2*base, 4*base... between tries. Re-raises the last error."""
    for i in range(attempts):
        try:
            return fn()
        except retry_on:
            if i == attempts - 1:
                raise
            sleep(base * (2 ** i))
    return None

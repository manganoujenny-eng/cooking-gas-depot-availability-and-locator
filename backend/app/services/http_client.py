"""Shared helper for calling external providers (Nominatim, openrouteservice)."""
import asyncio
import httpx
from ..errors import ApiProblem
from ..settings import get_settings

TIMEOUT_SECONDS = 5.0
MAX_ATTEMPTS = 3
BACKOFF_SECONDS = 1.0  # wait 1 s, then 2 s: also respects Nominatim's limit of 1 request per second

def user_agent() -> str:
    contact = get_settings().nominatim_contact
    return f'IUC-Gas-Depot-Locator/1.0 ({contact or "educational project"})'

async def get_json(url: str, params: dict):
    """GET a URL and return its JSON. Timeouts and 5xx errors are retried; 4xx errors are not."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        last_attempt = attempt == MAX_ATTEMPTS
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS, follow_redirects=False) as client:
                response = await client.get(url, params=params, headers={'User-Agent': user_agent()})
                response.raise_for_status()
                return response.json()
        except httpx.HTTPStatusError as exc:
            if last_attempt or exc.response.status_code < 500:
                raise ApiProblem(502, 'UPSTREAM_ERROR', 'External provider is unavailable')
        except httpx.TimeoutException:
            if last_attempt:
                raise ApiProblem(503, 'SERVICE_UNAVAILABLE', 'External provider request timed out')
        except httpx.TransportError:
            if last_attempt:
                raise ApiProblem(502, 'UPSTREAM_ERROR', 'External provider is unavailable')
        except ValueError:
            raise ApiProblem(502, 'UPSTREAM_ERROR', 'External provider sent an invalid response')
        await asyncio.sleep(BACKOFF_SECONDS * attempt)

"""Tests of the shared provider helper. The provider is mocked: no real internet call is made."""
import asyncio
import httpx
import pytest
from app.errors import ApiProblem
from app.services import http_client

URL = 'https://provider.example/search'

@pytest.fixture
def provider(monkeypatch):
    """Replace the network by a list of prepared answers and count the calls."""
    calls = []
    answers = []
    def handle(request):
        calls.append(request)
        answer = answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer
    real_client = httpx.AsyncClient
    monkeypatch.setattr(http_client.httpx, 'AsyncClient',
                        lambda **kw: real_client(transport=httpx.MockTransport(handle), **kw))
    monkeypatch.setattr(http_client, 'BACKOFF_SECONDS', 0)
    return calls, answers

def fetch():
    return asyncio.run(http_client.get_json(URL, {'q': 'Douala'}))

def test_success_sends_our_user_agent(provider):
    calls, answers = provider
    answers.append(httpx.Response(200, json=[{'lat': '4.05'}]))
    assert fetch() == [{'lat': '4.05'}]
    assert calls[0].headers['User-Agent'].startswith('IUC-Gas-Depot-Locator')

def test_temporary_error_is_retried(provider):
    calls, answers = provider
    answers += [httpx.Response(503), httpx.Response(200, json=[])]
    assert fetch() == []
    assert len(calls) == 2

def test_timeout_gives_503_after_three_attempts(provider):
    calls, answers = provider
    answers += [httpx.ReadTimeout('slow')] * 3
    with pytest.raises(ApiProblem) as error:
        fetch()
    assert error.value.status == 503
    assert len(calls) == 3

def test_client_error_is_not_retried(provider):
    calls, answers = provider
    answers.append(httpx.Response(403))
    with pytest.raises(ApiProblem) as error:
        fetch()
    assert error.value.status == 502
    assert len(calls) == 1

from app.tools.github import GitHubCreateIssueTool, GitHubGetIssueTool, GitHubSearchIssuesTool
from app.tools.registry import create_default_tool_registry


class FakeGitHubClient:
    token = "token"

    def __init__(self, response):
        self.response = response
        self.calls = []

    def request(self, method, path, payload=None):
        self.calls.append((method, path, payload))
        return self.response


def test_registry_includes_github_tools():
    registry = create_default_tool_registry()
    tool_names = {tool["tool_name"] for tool in registry.list_tools()}
    assert "github.search_issues" in tool_names
    assert "github.get_issue" in tool_names
    assert "github.create_issue" in tool_names


def test_search_issues_returns_structured_results():
    client = FakeGitHubClient(
        {
            "ok": True,
            "status_code": 200,
            "elapsed_ms": 12,
            "data": {
                "items": [
                    {
                        "number": 42,
                        "title": "Purchase order approval",
                        "body": "Route high-value orders.",
                        "state": "open",
                        "labels": [{"name": "po"}],
                        "html_url": "https://github.com/example/repo/issues/42",
                    }
                ]
            },
        }
    )
    output = GitHubSearchIssuesTool(client).execute({"owner": "example", "repo": "repo", "query": "purchase", "limit": 5})
    assert output["ok"] is True
    assert output["count"] == 1
    assert output["issues"][0]["issue_number"] == 42
    assert "/search/issues?" in client.calls[0][1]


def test_get_issue_returns_structured_issue():
    client = FakeGitHubClient(
        {
            "ok": True,
            "status_code": 200,
            "elapsed_ms": 9,
            "data": {"number": 7, "title": "Audit trail", "body": "", "state": "open", "labels": [], "html_url": "url"},
        }
    )
    output = GitHubGetIssueTool(client).execute({"owner": "example", "repo": "repo", "issue_number": 7})
    assert output["issue"]["title"] == "Audit trail"


def test_create_issue_requires_token(monkeypatch):
    client = FakeGitHubClient({"ok": True, "status_code": 201, "elapsed_ms": 5, "data": {}})
    client.token = ""
    output = GitHubCreateIssueTool(client).execute({"owner": "example", "repo": "repo", "title": "New issue"})
    assert output["ok"] is False
    assert output["error"]["type"] == "missing_token"

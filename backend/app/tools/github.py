import json
import logging
import time
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app.core.config import settings
from app.tools.mcp_base import MCPBaseTool

logger = logging.getLogger(__name__)


class GitHubClient:
    base_url = "https://api.github.com"

    def __init__(
        self,
        token: str = settings.github_token,
        timeout_seconds: int = settings.github_timeout_seconds,
    ) -> None:
        self.token = token
        self.timeout_seconds = timeout_seconds

    def request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        started = time.perf_counter()
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "po-agent-local-demo",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        body = None
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        request = Request(f"{self.base_url}{path}", data=body, headers=headers, method=method)
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                raw = response.read().decode("utf-8")
                data = json.loads(raw) if raw else {}
                return {
                    "ok": True,
                    "status_code": response.status,
                    "data": data,
                    "rate_limit_remaining": response.headers.get("x-ratelimit-remaining"),
                    "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
                }
        except HTTPError as exc:
            raw_error = exc.read().decode("utf-8")
            try:
                error_data = json.loads(raw_error)
            except json.JSONDecodeError:
                error_data = {"message": raw_error}
            rate_remaining = exc.headers.get("x-ratelimit-remaining")
            logger.warning("GitHub API error: status=%s path=%s", exc.code, path)
            return {
                "ok": False,
                "status_code": exc.code,
                "error": {
                    "type": "rate_limited" if exc.code in {403, 429} and rate_remaining == "0" else "http_error",
                    "message": error_data.get("message", "GitHub API request failed."),
                },
                "rate_limit_remaining": rate_remaining,
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
            }
        except URLError as exc:
            logger.warning("GitHub network error for path=%s", path)
            return {
                "ok": False,
                "status_code": 0,
                "error": {"type": "network_error", "message": str(exc.reason)},
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
            }
        except TimeoutError:
            logger.warning("GitHub timeout for path=%s", path)
            return {
                "ok": False,
                "status_code": 0,
                "error": {"type": "timeout", "message": "GitHub API request timed out."},
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
            }


def _repo_from_input(tool_input: dict[str, Any]) -> tuple[str, str]:
    owner = str(tool_input.get("owner") or settings.github_repo_owner).strip()
    repo = str(tool_input.get("repo") or settings.github_repo_name).strip()
    if not owner or not repo:
        raise ValueError("GitHub owner and repo are required via input or environment.")
    return owner, repo


def _issue_summary(issue: dict[str, Any]) -> dict[str, Any]:
    return {
        "issue_number": issue.get("number"),
        "title": issue.get("title", ""),
        "body": issue.get("body") or "",
        "state": issue.get("state"),
        "labels": [label.get("name", label) for label in issue.get("labels", [])],
        "url": issue.get("html_url", ""),
        "api_url": issue.get("url", ""),
        "created_at": issue.get("created_at"),
        "updated_at": issue.get("updated_at"),
    }


class GitHubSearchIssuesTool(MCPBaseTool):
    tool_name = "github.search_issues"
    display_name = "GitHub Search Issues"
    description = "Search issues in a configured GitHub repository using the REST API."
    input_schema = {
        "query": "Search text. Optional; defaults to open issues.",
        "owner": "Repository owner. Optional when GITHUB_REPO_OWNER is set.",
        "repo": "Repository name. Optional when GITHUB_REPO_NAME is set.",
        "state": "open, closed, or all. Default: open.",
        "limit": "Maximum issues to return. Default: 5, max: 20.",
    }
    output_schema = {
        "issues": "List of structured GitHub issue summaries.",
        "count": "Number of issues returned.",
        "error": "Structured error when the request fails.",
    }

    def __init__(self, client: GitHubClient | None = None) -> None:
        self.client = client or GitHubClient()

    def execute(self, tool_input: dict[str, Any]) -> dict[str, Any]:
        owner, repo = _repo_from_input(tool_input)
        query = str(tool_input.get("query", "")).strip()
        state = str(tool_input.get("state", "open")).strip() or "open"
        limit = min(max(int(tool_input.get("limit", 5)), 1), 20)
        search_query = f"repo:{owner}/{repo} is:issue state:{state}"
        if query:
            search_query = f"{query} {search_query}"
        params = {"q": search_query, "per_page": limit}
        result = self.client.request("GET", f"/search/issues?{urlencode(params)}")
        if not result["ok"]:
            return {**result, "issues": [], "count": 0}
        issues = [_issue_summary(issue) for issue in result["data"].get("items", []) if "pull_request" not in issue]
        return {**result, "issues": issues, "count": len(issues), "data": None}


class GitHubGetIssueTool(MCPBaseTool):
    tool_name = "github.get_issue"
    display_name = "GitHub Get Issue"
    description = "Retrieve one GitHub issue from a configured repository."
    input_schema = {
        "issue_number": "Issue number to retrieve.",
        "owner": "Repository owner. Optional when GITHUB_REPO_OWNER is set.",
        "repo": "Repository name. Optional when GITHUB_REPO_NAME is set.",
    }
    output_schema = {
        "issue": "Structured GitHub issue detail.",
        "error": "Structured error when the request fails.",
    }

    def __init__(self, client: GitHubClient | None = None) -> None:
        self.client = client or GitHubClient()

    def execute(self, tool_input: dict[str, Any]) -> dict[str, Any]:
        owner, repo = _repo_from_input(tool_input)
        issue_number = int(tool_input["issue_number"])
        result = self.client.request("GET", f"/repos/{owner}/{repo}/issues/{issue_number}")
        if not result["ok"]:
            return {**result, "issue": None}
        return {**result, "issue": _issue_summary(result["data"]), "data": None}


class GitHubCreateIssueTool(MCPBaseTool):
    tool_name = "github.create_issue"
    display_name = "GitHub Create Issue"
    description = "Create a GitHub issue in the configured repository. Requires a token with issue write access."
    input_schema = {
        "title": "Issue title.",
        "body": "Issue body.",
        "labels": "Optional list of labels.",
        "owner": "Repository owner. Optional when GITHUB_REPO_OWNER is set.",
        "repo": "Repository name. Optional when GITHUB_REPO_NAME is set.",
    }
    output_schema = {
        "issue": "Structured created GitHub issue.",
        "error": "Structured error when the request fails.",
    }

    def __init__(self, client: GitHubClient | None = None) -> None:
        self.client = client or GitHubClient()

    def execute(self, tool_input: dict[str, Any]) -> dict[str, Any]:
        if not settings.github_token and not self.client.token:
            return {
                "ok": False,
                "status_code": 401,
                "error": {"type": "missing_token", "message": "GITHUB_TOKEN is required to create issues."},
                "issue": None,
            }
        owner, repo = _repo_from_input(tool_input)
        payload = {
            "title": str(tool_input["title"]),
            "body": str(tool_input.get("body", "")),
        }
        labels = tool_input.get("labels")
        if isinstance(labels, list):
            payload["labels"] = labels
        result = self.client.request("POST", f"/repos/{owner}/{repo}/issues", payload)
        if not result["ok"]:
            return {**result, "issue": None}
        return {**result, "issue": _issue_summary(result["data"]), "data": None}

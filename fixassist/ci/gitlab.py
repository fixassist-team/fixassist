"""Client GitLab tối thiểu cho gate_mr: đọc diff MR và post note. COMMENT-ONLY: không có hàm merge/approve."""
from __future__ import annotations
import json, os
import urllib.parse, urllib.request
from pathlib import Path


def changes_to_diff(changes: list[dict]) -> str:
    """Ghép danh sách `changes` của API /merge_requests/:iid/changes thành unified diff cho `git apply`."""
    out = []
    for c in changes:
        old, new = c["old_path"], c["new_path"]
        out.append(f"diff --git a/{old} b/{new}")
        if c.get("new_file"):
            out.append("new file mode 100644")
        elif c.get("deleted_file"):
            out.append("deleted file mode 100644")
        elif c.get("renamed_file"):
            out += [f"rename from {old}", f"rename to {new}"]
        body = c.get("diff", "")
        if body:
            out.append("--- /dev/null" if c.get("new_file") else f"--- a/{old}")
            out.append("+++ /dev/null" if c.get("deleted_file") else f"+++ b/{new}")
            out.append(body.rstrip("\n"))
    return "\n".join(out) + "\n"


class GitLabClient:
    """GitLab REST v4. Token lấy từ env (mặc định GITLAB_TOKEN), không bao giờ hard-code."""

    def __init__(self, base_url: str, token_env: str = "GITLAB_TOKEN"):
        self.base_url = base_url.rstrip("/") + "/api/v4"
        self.token = os.environ.get(token_env, "")
        if not self.token:
            raise RuntimeError(f"thiếu token GitLab: đặt biến môi trường {token_env}")

    def _project_url(self, project: str | int) -> str:
        return f"{self.base_url}/projects/{urllib.parse.quote(str(project), safe='')}"   # "grp/repo" -> "grp%2Frepo"

    def _url(self, project: str | int, mr_iid: int, tail: str) -> str:
        return f"{self._project_url(project)}/merge_requests/{mr_iid}/{tail}"

    def list_mrs(self, project: str | int, state: str = "opened", updated_after: str = "",
                 target_branch: str = "") -> list[dict]:
        """GET /projects/:id/merge_requests?state=... (≤ 100 MR mới cập nhật nhất). Chỉ đọc."""
        q = {"state": state, "order_by": "updated_at", "sort": "desc", "per_page": 100}
        q.update({k: v for k, v in (("updated_after", updated_after), ("target_branch", target_branch)) if v})
        return self._request("GET", f"{self._project_url(project)}/merge_requests?{urllib.parse.urlencode(q)}")

    def list_open_mrs(self, project: str | int, updated_after: str = "") -> list[dict]:
        return self.list_mrs(project, "opened", updated_after)

    def get_mr(self, project: str | int, mr_iid: int) -> dict:
        """GET /projects/:id/merge_requests/:iid (có `diff_refs`, danh sách thì không)."""
        return self._request("GET", f"{self._project_url(project)}/merge_requests/{mr_iid}")

    def _request(self, method: str, url: str, payload: dict | None = None) -> dict:
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"PRIVATE-TOKEN": self.token, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode("utf-8"))

    def get_mr_diff(self, project: str | int, mr_iid: int) -> dict:
        """GET /projects/:id/merge_requests/:iid/changes → dict có `changes` và `diff_refs`."""
        return self._request("GET", self._url(project, mr_iid, "changes"))

    def post_note(self, project: str | int, mr_iid: int, body: str) -> dict:
        """POST /projects/:id/merge_requests/:iid/notes."""
        return self._request("POST", self._url(project, mr_iid, "notes"), {"body": body})


class MockGitLabClient:
    """Bản mock tuần 1: không gọi mạng. Diff MR lấy từ dict truyền vào; note được ghi ra file."""

    def __init__(self, out_dir: str | Path = "results/mr_notes", mrs: dict[int, dict] | None = None):
        self.out_dir = Path(out_dir)
        self.mrs = mrs or {}
        self.notes: list[dict] = []

    def list_mrs(self, project: str | int, state: str = "opened", updated_after: str = "",
                 target_branch: str = "") -> list[dict]:
        return [m for m in self.mrs.values() if m.get("state", "opened") == state
                and (not updated_after or m.get("updated_at", "") > updated_after)
                and (not target_branch or m.get("target_branch") == target_branch)]

    def list_open_mrs(self, project: str | int, updated_after: str = "") -> list[dict]:
        return self.list_mrs(project, "opened", updated_after)

    def get_mr(self, project: str | int, mr_iid: int) -> dict:
        return self.mrs[mr_iid]

    def get_mr_diff(self, project: str | int, mr_iid: int) -> dict:
        if mr_iid not in self.mrs:
            raise KeyError(f"mock: không có MR !{mr_iid} của {project}")
        return self.mrs[mr_iid]

    def post_note(self, project: str | int, mr_iid: int, body: str) -> dict:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        safe = str(project).replace("/", "_")
        path = self.out_dir / f"{safe}_mr{mr_iid}_note{len(self.notes) + 1}.md"
        path.write_text(body, encoding="utf-8")
        note = {"id": len(self.notes) + 1, "body": body, "path": str(path)}
        self.notes.append(note)
        return note

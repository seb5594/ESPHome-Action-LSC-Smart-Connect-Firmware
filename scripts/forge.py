"""Where the API of GitHub differs from the one of Gitea.

publish_collection.py and download_stats.py talk to both with the same calls (releases, the files of a release,
the files of a repository). A Forge knows the few paths and bodies that are not the same. `forge_of` picks it from
the API address: api.github.com is GitHub, everything else is Gitea.

    Gitea   https://host/api/v1/repos/owner/repo
    GitHub  https://api.github.com/repos/owner/repo
"""

import urllib.parse
import uuid
from urllib.parse import urlsplit

GITHUB_API_HOST = "api.github.com"


class Gitea:
    name = "Gitea"

    def __init__(self, base=""):
        self.base = base.rstrip("/")

    def auth(self, token):
        return {"Authorization": f"token {token}"} if token else {}

    def download_auth(self, token):
        """Release files are public in the Collection, the token only helps with a private repository."""
        return self.auth(token)

    def asset_path(self, release_id, asset_id):
        return f"/releases/{release_id}/assets/{asset_id}"

    def upload_request(self, release_id, name, content, content_type):
        """-> (path, body, headers) of the call that attaches a file to a release."""
        boundary = uuid.uuid4().hex
        head = (f'--{boundary}\r\nContent-Disposition: form-data; name="attachment"; filename="{name}"\r\n'
                f"Content-Type: {content_type}\r\n\r\n").encode()
        return (f"/releases/{release_id}/assets?name={urllib.parse.quote(name)}",
                head + content + f"\r\n--{boundary}--\r\n".encode(),
                {"Content-Type": f"multipart/form-data; boundary={boundary}"})

    def write_file_method(self, exists):
        """Gitea creates a file with POST and changes it with PUT."""
        return "PUT" if exists else "POST"

    def download_url(self, tag, name):
        host, _, repo = self.base.partition("/api/v1/repos/")
        return f"{host}/{repo}/releases/download/{urllib.parse.quote(tag)}/{urllib.parse.quote(name)}"


class GitHub(Gitea):
    name = "GitHub"

    def auth(self, token):
        headers = {"Accept": "application/vnd.github+json", "User-Agent": "firmware-collection"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        return headers

    def download_auth(self, token):
        # GitHub hands the file over to another host; a token sent along there is refused.
        return {}

    def asset_path(self, release_id, asset_id):
        return f"/releases/assets/{asset_id}"

    def upload_request(self, release_id, name, content, content_type):
        # Files go to their own host, as the plain bytes of the file.
        uploads = self.base.replace(f"https://{GITHUB_API_HOST}", "https://uploads.github.com")
        return (f"{uploads}/releases/{release_id}/assets?name={urllib.parse.quote(name)}", content,
                {"Content-Type": content_type})

    def write_file_method(self, exists):
        return "PUT"

    def download_url(self, tag, name):
        repo = self.base.partition(f"https://{GITHUB_API_HOST}/repos/")[2]
        return f"https://github.com/{repo}/releases/download/{urllib.parse.quote(tag)}/{urllib.parse.quote(name)}"


def forge_of(api):
    """The Forge of an Api (or of anything with a `forge` attribute); Gitea when it has none."""
    return getattr(api, "forge", None) or Gitea()


def forge_for(base):
    return GitHub(base) if urlsplit(base).hostname == GITHUB_API_HOST else Gitea(base)

import os
import shutil
import subprocess
from pathlib import Path
from urllib.parse import quote

from dotenv import load_dotenv


load_dotenv()


class GitHubCloner:

    def _auth_hint(self, stderr: str):

        text = stderr.lower()

        if "invalid username or token" in text:

            return (
                "GITHUB_PAT is missing, malformed, or expired. A GitHub token "
                "starts with 'ghp_' (classic) or 'github_pat_' (fine-grained)."
            )

        if "write access to repository not granted" in text or " 403" in text:

            return (
                "GITHUB_PAT authenticated but is not authorized for this "
                "repository. For a fine-grained token, set its resource owner "
                "to the repository's organization, select this repository, "
                "grant 'Contents: Read-only', and have an org admin approve "
                "it. A classic token with the 'repo' scope skips the approval "
                "step."
            )

        if "repository not found" in text:

            return (
                "Repository not found. Check the URL, and that GITHUB_PAT can "
                "see private repositories in this organization."
            )

        return (
            "Check that GITHUB_PAT is set in .env, is not expired, "
            "and can read this repository."
        )

    def clone(self, repo_url: str):

        repo_name = repo_url.rstrip("/").split("/")[-1]

        if repo_name.endswith(".git"):
            repo_name = repo_name[:-4]

        clone_dir = Path("temp") / repo_name

        if (clone_dir / ".git").exists():

            print(f"Repository already exists: {clone_dir}")

            return str(clone_dir)

        # A previous run may have left behind a partial clone
        if clone_dir.exists():

            shutil.rmtree(clone_dir, ignore_errors=True)

        clone_dir.parent.mkdir(exist_ok=True)

        pat = os.getenv("GITHUB_PAT")

        if pat:

            authenticated_url = repo_url.replace(
                "https://",
                f"https://x-access-token:{quote(pat, safe='')}@"
            )

        else:

            authenticated_url = repo_url

        print(f"Cloning repository...\n{repo_url}")

        # Never let git block on an interactive credential prompt,
        # otherwise the clone hangs silently with no output.
        env = {
            **os.environ,
            "GIT_TERMINAL_PROMPT": "0",
            "GCM_INTERACTIVE": "never",
        }

        result = subprocess.run(
            [
                "git",
                "-c", "credential.helper=",
                "clone",
                "--depth", "1",
                authenticated_url,
                str(clone_dir)
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=300
        )

        if result.returncode != 0:

            shutil.rmtree(clone_dir, ignore_errors=True)

            # Keep the token out of the error message. The URL carries the
            # percent-encoded form, so redact both spellings.
            details = result.stderr

            if pat:

                for secret in (pat, quote(pat, safe="")):

                    details = details.replace(secret, "***")

            raise RuntimeError(
                f"Failed to clone {repo_url}\n"
                f"{details.strip()}\n"
                f"{self._auth_hint(details)}"
            )

        print(f"Repository cloned to {clone_dir}")

        return str(clone_dir)
import os
import subprocess
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


class GitHubCloner:

    def clone(self, repo_url: str):

        repo_name = repo_url.rstrip("/").split("/")[-1]

        if repo_name.endswith(".git"):
            repo_name = repo_name[:-4]

        clone_dir = Path("temp") / repo_name

        if clone_dir.exists():

            print(f"Repository already exists: {clone_dir}")

            return str(clone_dir)

        clone_dir.parent.mkdir(exist_ok=True)

        pat = os.getenv("GITHUB_PAT")

        if pat:

            authenticated_url = repo_url.replace(
                "https://",
                f"https://{pat}@"
            )

        else:

            authenticated_url = repo_url

        print(f"Cloning repository...\n{repo_url}")

        subprocess.run(
            [
                "git",
                "clone",
                authenticated_url,
                str(clone_dir)
            ],
            check=True
        )

        print(f"Repository cloned to {clone_dir}")

        return str(clone_dir)
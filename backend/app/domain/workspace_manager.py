import os
import shutil
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

# Base directory for all project workspaces
WORKSPACES_DIR = os.getenv("WORKSPACES_DIR", "/app/workspaces")

class WorkspaceManager:
    def __init__(self, project_id: str):
        self.project_id = project_id
        self.workspace_path = os.path.join(WORKSPACES_DIR, project_id)
        self.init_workspace()

    def init_workspace(self):
        """Creates the workspace directory if it doesn't exist."""
        if not os.path.exists(self.workspace_path):
            os.makedirs(self.workspace_path)
            logger.info(f"Created workspace for project {self.project_id} at {self.workspace_path}")

    def get_full_path(self, relative_path: str) -> str:
        """Securely join paths to prevent directory traversal attacks."""
        clean_path = os.path.normpath(relative_path.lstrip('/'))
        full_path = os.path.abspath(os.path.join(self.workspace_path, clean_path))
        if not full_path.startswith(os.path.abspath(self.workspace_path)):
            raise PermissionError("Access denied: path escapes workspace bounds")
        return full_path

    def write_file(self, relative_path: str, content: str) -> bool:
        """Writes string content to a file in the workspace."""
        try:
            full_path = self.get_full_path(relative_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info(f"Wrote file: {relative_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to write file {relative_path}: {e}")
            return False

    def read_file(self, relative_path: str) -> str:
        """Reads file content from the workspace."""
        try:
            full_path = self.get_full_path(relative_path)
            with open(full_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Failed to read file {relative_path}: {e}")
            raise

    def list_files(self) -> List[Dict[str, Any]]:
        """Returns a hierarchical list of files and directories."""
        result = []
        for root, dirs, files in os.walk(self.workspace_path):
            rel_root = os.path.relpath(root, self.workspace_path)
            if rel_root == ".":
                rel_root = ""
            for name in files:
                rel_path = os.path.join(rel_root, name).replace("\\", "/")
                result.append({"name": name, "path": rel_path, "type": "file"})
            for name in dirs:
                rel_path = os.path.join(rel_root, name).replace("\\", "/")
                result.append({"name": name, "path": rel_path, "type": "directory"})
        return result

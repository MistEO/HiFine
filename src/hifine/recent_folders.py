"""The last photo viewed in each of the user's ten most recent folders."""

from contextlib import closing, contextmanager
import os
from pathlib import Path
import sqlite3

from PySide6.QtCore import QStandardPaths


class RecentFolders:
    limit = 10

    def __init__(self, database=None):
        if database is None:
            folder = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
            database = Path(folder) / "recent-folders.sqlite3"
        self.database = Path(database)

    @contextmanager
    def _connect(self):
        self.database.parent.mkdir(parents=True, exist_ok=True)
        try:
            with closing(sqlite3.connect(self.database, timeout=1)) as db, db:
                db.execute("CREATE TABLE IF NOT EXISTS recent (folder TEXT PRIMARY KEY, photo TEXT NOT NULL)")
                yield db
        except sqlite3.Error as exc:
            raise OSError(str(exc)) from exc

    def photos(self) -> list[Path]:
        if not self.database.exists():
            return []
        with self._connect() as db:
            return [Path(photo) for (photo,) in db.execute("SELECT photo FROM recent ORDER BY rowid DESC")]

    def remember(self, photo: Path) -> None:
        photo = Path(os.path.abspath(photo))
        with self._connect() as db:
            # Replacing a folder gives it the newest rowid. Trim in the same transaction
            # so two viewer processes can update their folders independently.
            db.execute("INSERT OR REPLACE INTO recent (folder, photo) VALUES (?, ?)",
                       (os.path.normcase(str(photo.parent)), str(photo)))
            db.execute("DELETE FROM recent WHERE rowid IN "
                       "(SELECT rowid FROM recent ORDER BY rowid DESC LIMIT -1 OFFSET ?)", (self.limit,))

    def clear(self) -> None:
        if self.database.exists():
            with self._connect() as db:
                db.execute("DELETE FROM recent")

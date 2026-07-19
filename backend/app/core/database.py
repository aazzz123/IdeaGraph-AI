from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.core.config import get_settings


def dict_factory(cursor: sqlite3.Cursor, row: tuple) -> dict:
    return {column[0]: row[index] for index, column in enumerate(cursor.description)}


def adapt_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False)


def convert_json(value: bytes) -> object:
    if not value:
        return None
    return json.loads(value.decode("utf-8"))


sqlite3.register_adapter(dict, adapt_json)
sqlite3.register_adapter(list, adapt_json)


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS projects (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  scenario TEXT NOT NULL,
  target_market TEXT NOT NULL,
  target_users TEXT NOT NULL,
  price_min REAL,
  price_max REAL,
  exploration_goal TEXT NOT NULL,
  constraints TEXT NOT NULL,
  status TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS source_files (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  filename TEXT NOT NULL,
  file_type TEXT NOT NULL,
  source_type TEXT NOT NULL,
  file_path TEXT NOT NULL,
  mime_type TEXT,
  parse_status TEXT NOT NULL,
  parse_error TEXT,
  parsed_text_path TEXT,
  created_at TEXT NOT NULL,
  FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS evidence_units (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  source_file_id TEXT,
  original_text TEXT NOT NULL,
  summary TEXT NOT NULL,
  evidence_type TEXT NOT NULL,
  user_type TEXT,
  scenario TEXT,
  product_name TEXT,
  quality_level TEXT NOT NULL,
  source_location TEXT NOT NULL,
  metadata TEXT NOT NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS opportunities (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  title TEXT NOT NULL,
  target_user TEXT NOT NULL,
  scenario TEXT NOT NULL,
  user_job TEXT NOT NULL,
  current_problem TEXT NOT NULL,
  existing_solution_gap TEXT NOT NULL,
  potential_value TEXT NOT NULL,
  supporting_evidence_ids TEXT NOT NULL,
  uncertainty_items TEXT NOT NULL,
  score_detail TEXT NOT NULL,
  rank_order INTEGER NOT NULL,
  selected INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS concepts (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  source_opportunity_id TEXT NOT NULL,
  version INTEGER NOT NULL,
  name TEXT NOT NULL,
  target_user TEXT NOT NULL,
  target_scenario TEXT NOT NULL,
  positioning TEXT NOT NULL,
  core_value TEXT NOT NULL,
  product_form TEXT NOT NULL,
  key_features TEXT NOT NULL,
  differentiation TEXT NOT NULL,
  assumptions TEXT NOT NULL,
  risks TEXT NOT NULL,
  status TEXT NOT NULL,
  revision_reason TEXT,
  round_number INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL,
  FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS evaluations (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  concept_id TEXT NOT NULL,
  evaluator_type TEXT NOT NULL,
  evaluator_name TEXT NOT NULL,
  round_number INTEGER NOT NULL,
  result TEXT NOT NULL,
  score REAL,
  created_at TEXT NOT NULL,
  FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS workflow_runs (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  current_step TEXT NOT NULL,
  progress INTEGER NOT NULL,
  status TEXT NOT NULL,
  error TEXT,
  summary TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS proposals (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  final_concept_id TEXT,
  content TEXT NOT NULL,
  version INTEGER NOT NULL,
  docx_path TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY(project_id) REFERENCES projects(id)
);

CREATE TABLE IF NOT EXISTS exports (
  id TEXT PRIMARY KEY,
  project_id TEXT NOT NULL,
  proposal_id TEXT NOT NULL,
  file_path TEXT NOT NULL,
  created_at TEXT NOT NULL,
  FOREIGN KEY(project_id) REFERENCES projects(id)
);
"""


def initialize_database() -> None:
    settings = get_settings()
    with sqlite3.connect(settings.database_path) as connection:
        connection.executescript(SCHEMA_SQL)
        connection.commit()


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    settings = get_settings()
    connection = sqlite3.connect(Path(settings.database_path))
    connection.row_factory = dict_factory
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


# Rooms and students reports

This script loads rooms and students from JSON files into PostgreSQL, runs the required reports in SQL, and writes the result as JSON or XML.

Many students can live in one room. Age, counts, and sex comparisons are calculated in the database, not in Python. SQL is sent with `psycopg2`; there is no ORM.

## Reports

The script builds four reports:

- List of rooms and the number of students in each room
- Five rooms with the smallest average student age
- Five rooms with the largest difference in student age
- List of rooms where students of different sexes live

## Data model

Tables are created from [`sql/schema.sql`](sql/schema.sql).

- `rooms` (`room_id`, `name`)
- `students` (`student_id`, `name`, `birthday`, `sex`, `room_id`)

`students.room_id` is a foreign key to `rooms.room_id` (`ON DELETE CASCADE`). `sex` is `M` or `F`.

Table and column names are lowercase snake_case. Each run drops and recreates the tables from [`sql/schema.sql`](sql/schema.sql), so an existing database picks up renamed columns. The JSON input files keep their own field names (`id`, `room`); the loader maps those onto `room_id` and `student_id`.

Indexes that support the report queries live in [`sql/indexes.sql`](sql/indexes.sql). Each run drops them with [`sql/drop_indexes.sql`](sql/drop_indexes.sql) before the load, then creates them again after the rows are inserted. Building the indexes once after the data is in is cheaper than updating them on every inserted row. Primary keys and the foreign key stay on the tables during the load.

- `idx_students_room_birthday` on `students (room_id, birthday)` — grouping and age calculations by room
- `idx_students_room_inc_sex` on `students (room_id) INCLUDE (sex)` — finding rooms with more than one sex

## Architecture

Each class has one job. `Database` is an abstract connection layer; `PostgresDatabase` is the PostgreSQL implementation. Report code depends on that interface and on SQL strings.

| Module | Role |
| --- | --- |
| [`main.py`](main.py) | Runs the sequence: parse arguments, create tables, drop indexes, load data, create indexes, run reports, and export |
| [`src/cli.py`](src/cli.py) | Parses `--students`, `--rooms`, `--format`, and `--debug` |
| [`src/reader.py`](src/reader.py) | Reads the rooms and students JSON files |
| [`src/settings.py`](src/settings.py) | Loads `.env` and the five database variables |
| [`src/schema.py`](src/schema.py) | Applies `sql/schema.sql`, `sql/drop_indexes.sql`, and `sql/indexes.sql` |
| [`src/loader.py`](src/loader.py) | Truncates tables and bulk-inserts rooms, then students |
| [`src/database.py`](src/database.py) | `Database` and `PostgresDatabase` |
| [`src/reports.py`](src/reports.py) | The four SQL reports |
| [`src/exporter.py`](src/exporter.py) | `JsonExporter`, `XmlExporter`, the format names the CLI accepts, and writing `output/report.{format}` |

## Setup

Python 3.12 and a running PostgreSQL server are required. The database named in `.env` must already exist. The script drops and recreates `rooms` and `students` on each run.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy [`.env.example`](.env.example) to `.env` in the project root and fill in your PostgreSQL connection. `.env` is gitignored. All five variables are required: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD`.

## Usage

```text
python main.py --students data/students.json --rooms data/rooms.json --format json
```

| Argument | Meaning |
| --- | --- |
| `-s`, `--students` | Path to the students JSON file |
| `-r`, `--rooms` | Path to the rooms JSON file |
| `-f`, `--format` | `json` or `xml` |
| `--debug` | Log SQL queries. Without this flag the log level stays at info |

The report is written to `output/report.json` or `output/report.xml`.

Each run recreates `rooms` and `students`, drops the report indexes, replaces the rows, recreates the indexes, then rebuilds the report.

### Input files

Rooms:

```json
{ "id": 0, "name": "Room #0" }
```

Students:

```json
{
  "id": 0,
  "name": "Peggy Ryan",
  "birthday": "2011-08-22T00:00:00.000000",
  "sex": "M",
  "room": 473
}
```

`room` is the room id. Sample files are in [`data/rooms.json`](data/rooms.json) and [`data/students.json`](data/students.json).

### Output

JSON is one object with four lists:

- `rooms_with_students_count` — `room_id`, `name`, `students_count`
- `top_5_smallest_avg_age_rooms` — `room_id`, `name`, `avg_age`
- `top_5_largest_age_diff_rooms` — `room_id`, `name`, `age_diff`
- `mixed_sex_rooms` — `room_id`, `name`

XML uses the same section names under a `report` root, with one `item` element per row.

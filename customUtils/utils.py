'''
     returns SP definition for supplied name(s) for multiple supply a python list of SP names
'''
from pathlib import Path

def getSPDefinitionByName(sp_names):
    if isinstance(sp_names, str):
        sp_names = [sp_names]
    elif not isinstance(sp_names, (list, tuple)):
        raise TypeError("SP names must be a string, list, or tuple")

    names = [name.strip() for name in sp_names if isinstance(name, str) and name.strip()]
    if not names:
        raise ValueError("At least one stored procedure name is required")
    if len(names) != len(sp_names):
        raise ValueError("Stored procedure names must be non-empty strings")

    quoted_names = ", ".join("'" + name.replace("'", "''") + "'" for name in names)
    query_path = Path(__file__).resolve().parents[1] / "General DB Queries" / "getSPDefinitionByName.sql"
    return readFile(query_path).replace("@ProcedureName", quoted_names)


def readFile(file_path):
    return Path(file_path).read_text(encoding="utf-8")

def writeFile(file_path, content):
    Path(file_path).write_text(content, encoding="utf-8")
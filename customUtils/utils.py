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

def normalizeSqlDefinition(definition):
    normalized_lines = []
    quote = None
    block_comment_depth = 0
    previous_blank = False

    for line in definition.splitlines(keepends=True):
        if line.endswith("\r\n"):
            content, line_ending = line[:-2], "\r\n"
        elif line.endswith(("\r", "\n")):
            content, line_ending = line[:-1], line[-1]
        else:
            content, line_ending = line, ""

        if not content.strip(" \t") and quote is None and block_comment_depth == 0:
            if not previous_blank:
                normalized_lines.append(line_ending)
            previous_blank = True
            continue

        previous_blank = False
        index = 0
        compacted = []

        if quote is None and block_comment_depth == 0:
            indentation_end = len(content) - len(content.lstrip(" \t"))
            compacted.append(content[:indentation_end])
            index = indentation_end

        pending_space = False
        while index < len(content):
            pair = content[index:index + 2]
            char = content[index]

            if block_comment_depth:
                if pair == "/*":
                    block_comment_depth += 1
                    compacted.extend(pair)
                    index += 2
                elif pair == "*/":
                    block_comment_depth -= 1
                    compacted.extend(pair)
                    index += 2
                else:
                    compacted.append(char)
                    index += 1
            elif quote:
                if char == quote:
                    if pair == quote * 2:
                        compacted.extend(pair)
                        index += 2
                    else:
                        compacted.append(char)
                        quote = None
                        index += 1
                else:
                    compacted.append(char)
                    index += 1
            elif pair == "--":
                if pending_space and compacted and compacted[-1] not in " \t":
                    compacted.append(" ")
                compacted.extend(content[index:])
                break
            elif pair == "/*":
                if pending_space and compacted and compacted[-1] not in " \t":
                    compacted.append(" ")
                compacted.extend(pair)
                block_comment_depth = 1
                index += 2
            elif char in ("'", '"'):
                if pending_space and compacted and compacted[-1] not in " \t":
                    compacted.append(" ")
                compacted.append(char)
                quote = char
                pending_space = False
                index += 1
            elif char == "[":
                if pending_space and compacted and compacted[-1] not in " \t":
                    compacted.append(" ")
                compacted.append(char)
                quote = "]"
                pending_space = False
                index += 1
            elif char in " \t":
                pending_space = True
                index += 1
            else:
                if pending_space and compacted and compacted[-1] not in " \t":
                    compacted.append(" ")
                compacted.append(char)
                pending_space = False
                index += 1

        if quote is None:
            normalized_lines.append("".join(compacted).rstrip(" \t") + line_ending)
        else:
            normalized_lines.append("".join(compacted) + line_ending)

    return "".join(normalized_lines)
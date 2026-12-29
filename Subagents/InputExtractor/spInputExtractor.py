# %pip install sqlparse

import re
import json
import uuid
from datetime import datetime, date
import sqlparse


class SPInputAgent:

    def __init__(self):
        self.sample_values = {
            "INT": 100,
            "BIGINT": 1000,
            "SMALLINT": 10,
            "TINYINT": 1,
            "BIT": 1,
            "FLOAT": 12.5,
            "REAL": 12.5,
            "DECIMAL": 123.45,
            "NUMERIC": 123.45,
            "MONEY": 100.50,
            "SMALLMONEY": 50.25,
            "VARCHAR": "SampleText",
            "NVARCHAR": "SampleText",
            "CHAR": "ABC",
            "NCHAR": "ABC",
            "TEXT": "SampleText",
            "NTEXT": "SampleText",
            "DATE": date.today().isoformat(),
            "DATETIME": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "DATETIME2": datetime.now().isoformat(timespec="seconds"),
            "SMALLDATETIME": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "TIME": "12:30:00",
            "UNIQUEIDENTIFIER": str(uuid.uuid4()),
            "VARBINARY": "0x010203",
            "BINARY": "0x010203",
            "XML": "<root><value>Sample</value></root>"
        }

    def extract_parameters(self, sp_definition):

        # Remove comments before parsing
        sql = sqlparse.format(
            sp_definition,
            strip_comments=True
        )

        # Extract parameter section before AS
        match = re.search(
            r"\b(?:CREATE|ALTER)\s+(?:OR\s+ALTER\s+)?"
            r"PROC(?:EDURE)?\s+"
            r"(?:\[[^\]]+\]|[\w.]+)"
            r"\s*(.*?)\bAS\b",
            sql,
            re.IGNORECASE | re.DOTALL
        )

        if not match:
            raise ValueError("Unable to identify stored procedure parameters")

        param_section = match.group(1)

        # Extract parameters, data types and defaults
        pattern = re.compile(
            r"(@\w+)\s+"
            r"([\w.]+)"
            r"(\s*\([^)]*\))?"
            r"(?:\s*=\s*([^,\r\n]+))?"
            r"(\s+(?:OUT|OUTPUT))?",
            re.IGNORECASE
        )

        parameters = []

        for match in pattern.finditer(param_section):

            name = match.group(1)
            datatype = match.group(2).upper()
            size = match.group(3)
            default = match.group(4)
            output = bool(match.group(5))

            parameters.append({
                "parameter": name,
                "datatype": datatype,
                "size": size.strip() if size else None,
                "default": default.strip() if default else None,
                "direction": "OUTPUT" if output else "INPUT"
            })

        return parameters

    def generate_sample_value(self, datatype, size=None):

        value = self.sample_values.get(datatype, None)

        if isinstance(value, str) and size:
            length_match = re.search(r"\((\d+)\)", size)

            if length_match and datatype in (
                "VARCHAR", "NVARCHAR", "CHAR", "NCHAR"
            ):
                length = int(length_match.group(1))
                value = value[:length]

        return value

    def generate_payload(self, sp_definition):

        parameters = self.extract_parameters(sp_definition)

        payload = {}

        for param in parameters:

            if param["direction"] == "OUTPUT":
                continue

            name = param["parameter"].replace("@", "")

            payload[name] = self.generate_sample_value(
                param["datatype"],
                param["size"]
            )

        return {
            "parameters": parameters,
            "payload": payload
        }

    def run(self, sp_definition):

        result = self.generate_payload(sp_definition)

        print("EXTRACTED PARAMETERS")
        print(json.dumps(result["parameters"], indent=4))

        print("\nGENERATED INPUT PAYLOAD")
        print(json.dumps(result["payload"], indent=4))

        return result

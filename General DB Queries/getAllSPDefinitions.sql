-- provided with database and schema name, this query will return all stored procedures and their definitions in the specified schema.
declare @SchemaName nvarchar(128) = 'dbo'; 
select
    p.name as ProcedureName,
    m.definition as ProcedureDefinition
from sys.procedures as p
inner join sys.sql_modules as m
    on m.object_id = p.object_id
inner join sys.schemas as s
    on s.schema_id = p.schema_id
where s.name = @SchemaName
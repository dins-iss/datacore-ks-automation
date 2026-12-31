-- provided with database and schema name and procedure name, this query will return the definition of the specified stored procedure.
declare @SchemaName nvarchar(128) = 'dbo';
-- 'ProcedureName' would be external input applied directly by replace script in the placeholder value
select
    p.name as ProcedureName,
    m.definition as ProcedureDefinition
from sys.procedures as p
inner join sys.sql_modules as m
    on m.object_id = p.object_id
inner join sys.schemas as s
    on s.schema_id = p.schema_id
where s.name = @SchemaName
    and p.name in (@ProcedureName)
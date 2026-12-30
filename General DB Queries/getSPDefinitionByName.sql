-- provided with database and schema name and procedure name, this query will return the definition of the specified stored procedure.
declare @DatabaseName nvarchar(128) = 'Datacore';
declare @SchemaName nvarchar(128) = 'dbo';
-- 'ProcedureName' would be external input applied directly by replace script in the placeholder value
select
    ROUTINE_NAME as ProcedureName,
    ROUTINE_DEFINITION as ProcedureDefinition
from 
    INFORMATION_SCHEMA.ROUTINES
where 
    ROUTINE_TYPE = 'PROCEDURE' 
    and ROUTINE_SCHEMA = @SchemaName
    and ROUTINE_CATALOG = @DatabaseName
    and ROUTINE_NAME in (@ProcedureName)
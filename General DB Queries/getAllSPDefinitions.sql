-- provided with database and schema name, this query will return all stored procedures and their definitions in the specified schema.
declare @DatabaseName nvarchar(128) = 'Datacore';
declare @SchemaName nvarchar(128) = 'dbo'; 
select
    ROUTINE_NAME as ProcedureName,
    ROUTINE_DEFINITION as ProcedureDefinition
from 
    INFORMATION_SCHEMA.ROUTINES
where 
    ROUTINE_TYPE = 'PROCEDURE' 
    and ROUTINE_SCHEMA = @SchemaName
    and ROUTINE_CATALOG = @DatabaseName
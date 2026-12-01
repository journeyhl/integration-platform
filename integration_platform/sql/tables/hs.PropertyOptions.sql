
if not exists(
    select *
    from sys.schemas s
    where s.name = 'hs'
)
begin
    exec('create schema hs');
end
if not exists(
    select * 
    from sys.tables t 
    inner join sys.schemas s on t.schema_id = s.schema_id
    where t.name = 'PropertyOptions' and s.name = 'hs'
)
begin
    create table hs.PropertyOptions(
    ObjectType varchar(45) not null,
    otName varchar(45),
    PropertyName varchar(255) not null,
    Label varchar(255),
    Value varchar(255) not null,
    Description nvarchar(max),
    DisplayOrder int,
    Hidden bit,
    primary key(ObjectType, PropertyName, Value))
end

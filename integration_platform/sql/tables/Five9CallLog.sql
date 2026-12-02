
if not exists(
    select * 
    from sys.tables t 
    inner join sys.schemas s on t.schema_id = s.schema_id
    where t.name = 'Five9CallLog' and s.name = 'dbo'
)
begin
    create table Five9CallLog(
    DNIS varchar(12),
    ANI varchar(12),
    CallID varchar(20) not null,
    Date date,
    Timestamp datetime not null,
    Campaign varchar(255),
    Skill varchar(255),
    Agent varchar(155),
    AgentName varchar(255),
    Disposition varchar(255),
    CustomerName varchar(255),
    CallDuration varchar(30),
    BillDuration varchar(30),
    IVRDuration varchar(30),
    IVRPath nvarchar(max),
    QueueWaitDuration varchar(30),
    RingDuration varchar(30),
    TalkDuration varchar(30),
    HoldDuration varchar(30),
    ParkDuration varchar(30),
    AfterCallWorkDuration varchar(30),
    Transfers int,
    Conferences int,
    Holds int,
    Abandoned bit,
    Recordings varchar(255),
    primary key (CallID, Timestamp))
end



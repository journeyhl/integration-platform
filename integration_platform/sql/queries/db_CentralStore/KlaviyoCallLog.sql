with Five9 as(
select distinct f.DNIS
	 , concat('+1', f.ANI) FullPhone
	 , f.CallID
	 , f.Timestamp CallTimestamp
	 , f.Campaign
	 , f.Skill
	 , f.Agent Call_Agent
	 , f.Disposition
	 , f.CallDuration
	 , case when Skill = 'SA-AirElite' then 'Air Elite'
		when Skill in('SA-Catalog') then 'Catalog'
		when Skill in('SA-Fusion') then 'Fusion'
		when Skill in('SA-General') then 'General'
		when Skill in('SA-Internet', 'SA-Internet2') then 'Internet'
		when Skill in('SA-LeadGen') then 'LeadGen'
		when Skill in('SA-MemberPub') then 'Member Publication'
		when Skill in('SA-Retail') then 'Retail'
		when Skill in('SA-SleepChair') then 'Perfect Sleep Chair'
		when Skill in('SA-SLScooter', 'SA-SLScooterTV') then 'SoLite Scooter'
		when Skill in('SA-Standard') then 'Standard'
		when Skill in('SA-UpBed', 'SA-UpBedIndependence') then 'UpBeds'
		when Skill in('SA-UpWalker') then 'UpWalker'
		when Skill in('SA-Wow') then 'WOW Computer'
		when Skill in('SA-Zinger', 'SA-ZingerTV') then 'Zinger'
		when Skill in('SA-Zoomer', 'SA-ZoomerTV') then 'Zoomer'
		else null end Call_Product_Interest
	 , f.ANI
	 , row_number() over(order by CallID) RowNum
	 , row_number() over(partition by ANI order by Timestamp desc) CallOrder_RecentFirst
	 , count(CallID) over(partition by ANI) TimesCalled
from Five9CallLog f
where Skill in('SA-AirElite', 'SA-SleepChair') and Agent != '[None]'
--and Campaign = 'Inbound Calls'
--and Skill not in('[None]', 'Test') and left(Skill, 2) != 'CS' 
)

, Main as(
select f.DNIS
	 , f.FullPhone
	 , h.Email
	 , case when RowNum % 2 = 0 then 'Control' else 'Test' end Call_Test_Group
	 , case when s.Mkt_Email_Consent = 'Subscribed' then 'Yes'
			else 'No' end Email_Consent
	 , s.Mkt_Email_ConsentTimestamp Email_Consent_Timestamp
	 , s.Mkt_Email_Method
	 --, s.Mkt_Email_CustomMethodDetail
	 , case when s.Mkt_SMS_Consent = 'Subscribed' then 'Yes'
			else 'No' end SMS_Consent
	 , s.Mkt_SMS_ConsentTimestamp
	 , s.Mkt_SMS_Consent
	 , s.Mkt_SMS_Method
	 , f.CallID
	 , f.CallTimestamp
	 , f.Campaign
	 , f.Skill
	 , f.Call_Agent
	 , f.Disposition
	 , f.CallDuration
	 , f.Call_Product_Interest
	 , f.ANI
	 , RowNum
	 , concat('https://www.klaviyo.com/profile/', h.ID) Link
	 , h.ID
	 , TimesCalled
	 , f.CallOrder_RecentFirst
from Five9 f
inner join klaviyo.ProfileHeader h on f.ANI = h.PhoneNumber
inner join klaviyo.ProfileProperties p on h.ID = p.ID
inner join klaviyo.ProfileSubscriptions s on h.ID = s.ID
left join klaviyo.EmailSuppressions es on h.ID = es.ID
where (es.Reason not in('HARD_BOUNCE', 'INVALID_EMAIL') or es.Reason is null)
and (h.IsDeleted = 0 or h.IsDeleted is null)
)
select *
from Main m
order by CallTimestamp desc, CallOrder_RecentFirst


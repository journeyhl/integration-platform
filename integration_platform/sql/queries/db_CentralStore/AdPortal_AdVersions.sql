with TopLevel as(

select AdversionID
	 , PrimaryVersionName
	 , SecondaryVersionName
	 , Product
     , case when PrimaryVersionName is not null and SecondaryVersionName is not null
	        then concat(PrimaryVersionName, ' - ', SecondaryVersionName)
        when PrimaryVersionName is not null and SecondaryVersionName is null 
	        then PrimaryVersionName
        when PrimaryVersionName is null and SecondaryVersionName is not null
	        then SecondaryVersionName
        else null end VersionName
from AdVersionDetails)
select *
     , concat(t.AdVersionID, ' / ', t.Product, case when t.VersionName is not null then concat(' / ', t.VersionName) else '' end) Display
from TopLevel t
select c.Email
	 , concat(c.FirstName, ' ', c.LastName) Name
	 , count(c.Email) Registrations
from ucmiraw.HubspotCustomers h
left join hs.ContactOwners c on h.EmailLastUpdatedBy = c.ID
where EmailLastUpdatedDatetime is not null and EmailLastUpdatedBy is not null
-- and cast(EmailLastUpdatedDatetime as date) >= '20261101' and EmailLastUpdatedDatetime < '20261201'
and cast(EmailLastUpdatedDatetime as date) >= '20261201'
group by c.Email
	 , c.FirstName
	 , c.LastName
order by Registrations desc